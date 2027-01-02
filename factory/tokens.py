"""Token health for every channel in factory/channels.json (spec 008, ADR 0014).

  python -m factory.tokens check               # YouTube + Instagram status per channel (read-only)
  python -m factory.tokens refresh-instagram   # renew 60-day Instagram tokens and save them as GitHub secrets

Reads tokens from env vars (GitHub Actions secrets) or the local token files. Prints statuses only, never values:
the repository is public, so its workflow logs are too.
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GRAPH_VERSION = "v25.0"  # supported until 2028-07-29
EXPIRY_WARN_DAYS = 14

OK, MISSING, EXPIRED, EXPIRING, INVALID, UNKNOWN = "ok", "missing", "expired", "expiring", "invalid", "unknown"
BROKEN = {EXPIRED, INVALID}  # a token that is saved but no longer works


def load_channels(path: Path | None = None) -> list[dict]:
    return json.loads((path or ROOT / "factory" / "channels.json").read_text(encoding="utf-8"))["channels"]


def youtube_secret(channel: dict) -> str:
    """Marathi Sense was the first channel and keeps the unprefixed name."""
    return "YOUTUBE_TOKEN_JSON" if channel["id"] == "marathi_sense" else f"{channel['secret_prefix']}_YOUTUBE_TOKEN_JSON"


def instagram_secrets(channel: dict) -> tuple[str, str]:
    return f"{channel['secret_prefix']}_IG_ACCESS_TOKEN", f"{channel['secret_prefix']}_IG_USER_ID"


def youtube_token_raw(channel: dict, root: Path = ROOT) -> str:
    """Same lookup order as upload.py: env var, then the local token file."""
    raw = os.environ.get(youtube_secret(channel), "").strip()
    if raw:
        return raw
    path = root / "token.json" if channel["id"] == "marathi_sense" else root / "secrets" / "youtube" / f"{channel['id']}.json"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def graph_base(token: str) -> str:
    """Instagram Login tokens (IG...) and Facebook Login tokens (EA...) use different hosts."""
    host = "graph.instagram.com" if token.startswith("IG") else "graph.facebook.com"
    return f"https://{host}/{GRAPH_VERSION}"


def _http_json(url: str, *, form: dict | None = None, token: str = "") -> tuple[int, dict]:
    """(HTTP status, JSON body). Status 0 means the network failed. Never raises with the URL, which may hold a token."""
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    data = urllib.parse.urlencode(form).encode() if form else None
    try:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=30) as r:
                status, body = r.status, r.read()
        except urllib.error.HTTPError as e:
            with e:
                status, body = e.code, e.read()
    except (OSError, http.client.HTTPException):
        return 0, {}
    try:
        parsed = json.loads(body)
    except ValueError:
        parsed = {}
    return status, parsed if isinstance(parsed, dict) else {}


def _malformed(token: str) -> bool:
    return not token.isascii() or any(c.isspace() for c in token)


def check_youtube(raw: str) -> tuple[str, str]:
    """Ask Google for an access token. This is the same call every upload makes and changes nothing."""
    if not raw:
        return MISSING, "no token saved"
    try:
        info = json.loads(raw)
        form = {k: info[k] for k in ("client_id", "client_secret", "refresh_token")}
    except (ValueError, KeyError, TypeError):
        return INVALID, "not a complete token file (needs client_id, client_secret, refresh_token)"
    if not form["refresh_token"]:
        return INVALID, "no refresh token, so it cannot renew itself"
    status, body = _http_json(GOOGLE_TOKEN_URL, form={**form, "grant_type": "refresh_token"})
    if status == 200 and body.get("access_token"):
        left = body.get("refresh_token_expires_in")  # Google sends this only for time-limited sign-ins
        if left is not None:
            return EXPIRING, (f"works, but the sign-in ends in {int(left) // 3600} hours: "
                              "publish the OAuth app in Google Cloud (not 'Testing'), then sign in again")
        scopes = sorted(s.rsplit("/", 1)[-1] for s in str(body.get("scope", "")).split())
        return OK, "renews itself; scopes: " + (", ".join(scopes) or "not reported")
    error = str(body.get("error", ""))[:40]
    if error == "invalid_grant":
        return EXPIRED, "Google says expired or revoked; sign in again"
    if error in ("invalid_client", "unauthorized_client", "deleted_client"):
        return INVALID, f"Google rejected the OAuth client ({error})"
    return UNKNOWN, f"Google did not give a clear answer (HTTP {status})"


def check_instagram(token: str, user_id: str = "", now: float | None = None) -> tuple[str, str]:
    """IG... tokens know their own account; Facebook Login tokens also need the account id."""
    if not token:
        return MISSING, "no token saved"
    if _malformed(token):
        return INVALID, "the saved value is not a token (spaces or odd characters); paste it again"
    own = token.startswith("IG")
    if not own and not user_id:
        return MISSING, "token saved, user id missing"
    target = "me" if own else urllib.parse.quote(user_id, safe="")
    status, body = _http_json(f"{graph_base(token)}/{target}?fields=username", token=token)
    if status != 200:
        error = body.get("error")
        code = error.get("code") if isinstance(error, dict) else None
        if code == 190:
            return EXPIRED, "Meta says expired or revoked; make a new token"
        if code in (10, 100, 200):
            return INVALID, f"Meta refused this token for this account (error {code})"
        return UNKNOWN, f"Meta did not give a clear answer (HTTP {status}, error {code})"
    if token.startswith("IG"):
        return OK, "works; the weekly run renews it"
    _, dbg = _http_json(f"{graph_base(token)}/debug_token?" + urllib.parse.urlencode({"input_token": token}), token=token)
    expires_at = (dbg.get("data") or {}).get("expires_at")
    if expires_at is None:
        return OK, "works; expiry date not reported"
    if expires_at == 0:
        return OK, "works; does not expire"
    days = int((expires_at - (now or time.time())) // 86400)
    if days < EXPIRY_WARN_DAYS:
        return EXPIRING, f"works, but ends in {days} days and Meta cannot renew this type without a new login"
    return OK, f"works; ends in {days} days"


def check_all(channels: list[dict]) -> list[dict]:
    rows = []
    for ch in channels:
        platforms = ch.get("platforms", [])
        if "youtube" in platforms:
            status, note = check_youtube(youtube_token_raw(ch))
            rows.append({"channel": ch["name"], "platform": "YouTube", "status": status, "note": note})
        if "instagram" in platforms:
            token, user = (os.environ.get(n, "").strip() for n in instagram_secrets(ch))
            status, note = check_instagram(token, user)
            rows.append({"channel": ch["name"], "platform": "Instagram", "status": status, "note": note})
    return rows


def refresh_instagram_token(token: str) -> tuple[str, int] | None:
    """(new token, seconds it lasts), or None when Meta did not renew it (for example, it is under 24 h old)."""
    if _malformed(token):
        return None
    query = urllib.parse.urlencode({"grant_type": "ig_refresh_token", "access_token": token})
    status, body = _http_json(f"https://graph.instagram.com/refresh_access_token?{query}")
    if status == 200 and body.get("access_token"):
        return str(body["access_token"]), int(body.get("expires_in", 0))
    return None


def save_github_secret(name: str, value: str, repo: str, admin_token: str) -> bool:
    """The value goes over stdin, so it never appears in a process list or a log."""
    res = subprocess.run(["gh", "secret", "set", name, "--repo", repo], input=value, text=True,
                         capture_output=True, env={**os.environ, "GH_TOKEN": admin_token})
    return res.returncode == 0


def refresh_all_instagram(channels: list[dict]) -> int:
    """Returns how many renewals failed. `check` decides whether a token is dead, so this only warns."""
    todo = []
    for ch in channels:
        name = instagram_secrets(ch)[0]
        token = os.environ.get(name, "").strip()
        if token.startswith("IG"):
            todo.append((ch["name"], name, token))
    if not todo:
        print("No renewable Instagram tokens are saved.")
        return 0
    admin, repo = os.environ.get("SECRETS_ADMIN_TOKEN", "").strip(), os.environ.get("GITHUB_REPOSITORY", "")
    if not admin or not repo:
        print("::warning::Cannot save renewed tokens: the SECRETS_ADMIN_TOKEN secret is missing (see docs/SECRETS.md).")
        return len(todo)
    failed = 0
    for label, name, token in todo:
        new = refresh_instagram_token(token)
        if not new:
            failed += 1
            print(f"::warning::{label}: Meta did not renew the token (expired, or less than 24 hours old).")
        elif not save_github_secret(name, new[0], repo, admin):
            failed += 1
            print(f"::warning::{label}: renewed, but GitHub refused to save {name}.")
        else:
            print(f"{label}: renewed for {new[1] // 86400} days.")
    return failed


def as_markdown(rows: list[dict]) -> str:
    lines = ["| Channel | Platform | Status | Detail |", "|---|---|---|---|"]
    return "\n".join(lines + [f"| {r['channel']} | {r['platform']} | {r['status']} | {r['note']} |" for r in rows])


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m factory.tokens")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("refresh-instagram")
    a = p.parse_args(argv)
    if (ROOT / ".env").is_file():  # as upload.py does on the Mac
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    channels = load_channels()
    if a.cmd == "refresh-instagram":
        refresh_all_instagram(channels)
        return 0
    rows = check_all(channels)
    table = as_markdown(rows)
    print(table)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("### Channel tokens\n" + table + "\n")
    return 1 if any(r["status"] in BROKEN for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
