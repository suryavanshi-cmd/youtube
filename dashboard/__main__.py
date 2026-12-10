"""python -m dashboard serve | scan | upload <key> | auth <channel> | sync | status"""
from __future__ import annotations

import argparse
import json
import os

from . import config, db, library, worker, youtube


def main() -> None:
    config.load_env()
    p = argparse.ArgumentParser(prog="python -m dashboard")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve", help="run the always-on dashboard + background worker")
    s.add_argument("--host", default=os.environ.get("DASHBOARD_HOST", "127.0.0.1"))
    s.add_argument("--port", type=int, default=int(os.environ.get("DASHBOARD_PORT", "8790")))
    s.add_argument("--no-worker", action="store_true")
    sub.add_parser("scan", help="copy new renders from videos/ into library/ (no upload)")
    u = sub.add_parser("upload", help="upload one library video as a PRIVATE draft")
    u.add_argument("key")
    a = sub.add_parser("auth", help="authorize one channel (opens browser once)")
    a.add_argument("channel")
    sub.add_parser("sync", help="refresh YouTube stats now")
    sub.add_parser("status", help="print summary")
    args = p.parse_args()

    if args.cmd == "serve":
        from .server import serve
        serve(args.host, args.port, run_worker=not args.no_worker)
    elif args.cmd == "scan":
        db.conn()
        print("\n".join(library.scan()) or "nothing new")
    elif args.cmd == "upload":
        db.conn()
        print(worker.upload_draft(args.key))
    elif args.cmd == "auth":
        print(json.dumps(youtube.authorize(args.channel), ensure_ascii=False))
    elif args.cmd == "sync":
        db.conn()
        worker.tick(do_stats=True)
        print("ok")
    elif args.cmd == "status":
        from .server import state
        db.conn()
        st = state()
        print(json.dumps({"totals": st["totals"], "channels": [{k: c.get(k) for k in ("id", "generated", "drafts", "public", "authorized")} for c in st["channels"]],
                          "tts_inr_total": st["costs"]["total_tts_inr"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
