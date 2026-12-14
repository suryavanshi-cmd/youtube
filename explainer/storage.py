"""Zero-dependency Cloudflare R2 (S3-compatible) uploader & presigned HTTPS URL generator.

Used to stage rendered MP4s so Instagram Reels Graph API (`explainer.instagram`)
can fetch a public `https://` URL without needing boto3.

Env vars:
  MX_R2_ACCOUNT_ID         Cloudflare account ID (32-char hex)
  MX_R2_ACCESS_KEY_ID      R2 API token Access Key ID
  MX_R2_SECRET_ACCESS_KEY  R2 API token Secret Access Key
  MX_R2_BUCKET             R2 bucket name
  MX_R2_PUBLIC_BASE_URL    Optional custom public bucket URL (e.g. https://media.example.com)
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def _hmac_sha256(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def _signing_key(secret: str, date_stamp: str, region: str = "auto", service: str = "s3") -> bytes:
    k_date = _hmac_sha256(("AWS4" + secret).encode("utf-8"), date_stamp)
    k_region = _hmac_sha256(k_date, region)
    k_service = _hmac_sha256(k_region, service)
    return _hmac_sha256(k_service, "aws4_request")


def _normalize_account_id(raw: str) -> str:
    val = (raw or "").strip()
    m = re.search(r"([0-9a-fA-F]{32})", val)
    return m.group(1).lower() if m else val


def r2_config() -> dict[str, str]:
    return {
        "account_id": _normalize_account_id(os.environ.get("MX_R2_ACCOUNT_ID", "")),
        "access_key": os.environ.get("MX_R2_ACCESS_KEY_ID", "").strip(),
        "secret_key": os.environ.get("MX_R2_SECRET_ACCESS_KEY", "").strip(),
        "bucket": os.environ.get("MX_R2_BUCKET", "").strip(),
        "public_base": os.environ.get("MX_R2_PUBLIC_BASE_URL", "").strip().rstrip("/"),
    }


def r2_ready(cfg: dict[str, str] | None = None) -> tuple[bool, list[str]]:
    c = cfg or r2_config()
    missing = [k for k in ("account_id", "access_key", "secret_key", "bucket") if not c.get(k)]
    return (not missing), missing


def presign_r2_get(
    key: str,
    *,
    cfg: dict[str, str] | None = None,
    expires: int = 86400,
    now: datetime | None = None,
) -> str:
    """Generate a deterministic AWS SigV4 presigned GET URL for an R2 object."""
    c = cfg or r2_config()
    ok, missing = r2_ready(c)
    if not ok:
        raise RuntimeError(f"Missing R2 config: {', '.join(missing)}")
    dt = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    amz_date = dt.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = dt.strftime("%Y%m%d")
    host = f"{c['account_id']}.r2.cloudflarestorage.com"
    object_path = "/" + urllib.parse.quote(f"{c['bucket']}/{key.lstrip('/')}", safe="/")
    scope = f"{date_stamp}/auto/s3/aws4_request"
    query = {
        "X-Amz-Algorithm": "AWS4-HMAC-SHA256",
        "X-Amz-Credential": f"{c['access_key']}/{scope}",
        "X-Amz-Date": amz_date,
        "X-Amz-Expires": str(max(60, min(604800, int(expires)))),
        "X-Amz-SignedHeaders": "host",
    }
    canon_query = urllib.parse.urlencode(sorted(query.items()), quote_via=urllib.parse.quote)
    canon_req = "\n".join(["GET", object_path, canon_query, f"host:{host}\n", "host", "UNSIGNED-PAYLOAD"])
    sts = "\n".join(["AWS4-HMAC-SHA256", amz_date, scope, hashlib.sha256(canon_req.encode("utf-8")).hexdigest()])
    sig = hmac.new(_signing_key(c["secret_key"], date_stamp), sts.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"https://{host}{object_path}?{canon_query}&X-Amz-Signature={sig}"


def upload_to_r2(
    file_path: Path,
    key: str | None = None,
    *,
    cfg: dict[str, str] | None = None,
    expires: int = 86400,
    dry_run: bool = True,
) -> dict:
    """Upload MP4/asset to Cloudflare R2 via SigV4 PUT and return public/presigned HTTPS URL."""
    file_path = Path(file_path)
    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")
    c = cfg or r2_config()
    ok, missing = r2_ready(c)
    obj_key = (key or f"videos/{file_path.name}").lstrip("/")
    if dry_run:
        return {
            "dry_run": True,
            "configured": ok,
            "missing": missing,
            "bucket": c.get("bucket") or "<MX_R2_BUCKET>",
            "key": obj_key,
            "bytes": file_path.stat().st_size,
            "url": (
                f"{c['public_base']}/{obj_key}" if c.get("public_base")
                else (presign_r2_get(obj_key, cfg=c, expires=expires) if ok else f"https://<account>.r2.cloudflarestorage.com/<bucket>/{obj_key}")
            ),
        }
    if not ok:
        raise RuntimeError(f"Set R2 env vars first (missing: {', '.join(missing)})")

    data = file_path.read_bytes()
    payload_hash = hashlib.sha256(data).hexdigest()
    dt = datetime.now(timezone.utc)
    amz_date = dt.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = dt.strftime("%Y%m%d")
    host = f"{c['account_id']}.r2.cloudflarestorage.com"
    object_path = "/" + urllib.parse.quote(f"{c['bucket']}/{obj_key}", safe="/")
    scope = f"{date_stamp}/auto/s3/aws4_request"
    headers = {
        "host": host,
        "x-amz-content-sha256": payload_hash,
        "x-amz-date": amz_date,
    }
    signed_headers = ";".join(sorted(headers))
    canon_headers = "".join(f"{k}:{headers[k]}\n" for k in sorted(headers))
    canon_req = "\n".join(["PUT", object_path, "", canon_headers, signed_headers, payload_hash])
    sts = "\n".join(["AWS4-HMAC-SHA256", amz_date, scope, hashlib.sha256(canon_req.encode("utf-8")).hexdigest()])
    sig = hmac.new(_signing_key(c["secret_key"], date_stamp), sts.encode("utf-8"), hashlib.sha256).hexdigest()
    auth = f"AWS4-HMAC-SHA256 Credential={c['access_key']}/{scope}, SignedHeaders={signed_headers}, Signature={sig}"
    req = urllib.request.Request(
        f"https://{host}{object_path}",
        data=data,
        method="PUT",
        headers={
            "Authorization": auth,
            "Content-Type": "video/mp4" if file_path.suffix.lower() == ".mp4" else "application/octet-stream",
            "x-amz-content-sha256": payload_hash,
            "x-amz-date": amz_date,
        },
    )
    try:
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=180, context=ctx) as resp:
            if resp.status not in (200, 201, 204):
                raise RuntimeError(f"R2 upload returned HTTP {resp.status}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"R2 upload HTTP {e.code}: {e.read()[:300].decode('utf-8', 'replace')}") from e

    url = f"{c['public_base']}/{obj_key}" if c.get("public_base") else presign_r2_get(obj_key, cfg=c, expires=expires)
    return {"dry_run": False, "bucket": c["bucket"], "key": obj_key, "bytes": len(data), "url": url}
