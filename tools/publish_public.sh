#!/usr/bin/env bash
# Public upload of finished explainers. Run by the owner in their own terminal:
#   bash tools/publish_public.sh qr-code-marathi zero-to-ai-07-llm-training
# Needs the owner's YouTube OAuth already authorised (python upload.py --authorize).
# Not made for kids (general audience). Add the synthetic-content disclosure in YouTube Studio afterwards.
set -euo pipefail
cd "$(dirname "$0")/.."
export YT_PUBLISH_APPROVED=1          # the owner's explicit approval, for this run only
[ $# -ge 1 ] || { echo "usage: $0 <video-id> [<video-id> ...]"; exit 2; }
for id in "$@"; do
  f="videos/$id.mp4"; [ -f "$f" ] || { echo "missing $f"; exit 1; }
  title=$(.venv/bin/python - "$id" <<'PY'
import json,sys; print(json.load(open(f"explainers/{sys.argv[1]}/brief.json"))["title"])
PY
)
  desc=$(.venv/bin/python - "$id" <<'PY'
import json,sys
b=json.load(open(f"explainers/{sys.argv[1]}/brief.json"))
d=b.get("description","")
s=[x if isinstance(x,str) else x.get("url","") for x in b.get("sources",[])]
print(d + ("\n\nस्रोत (Sources):\n" + "\n".join(s) if s else ""))
PY
)
  tags=$(.venv/bin/python - "$id" <<'PY'
import json,sys; print("\n".join(json.load(open(f"explainers/{sys.argv[1]}/brief.json")).get("tags",[])))
PY
)
  tagargs=(); while IFS= read -r t; do [ -n "$t" ] && tagargs+=("$t"); done <<< "$tags"
  echo "Uploading PUBLIC: $id ($(wc -c < "$f") bytes)"
  .venv/bin/python upload.py --file "$f" --title "$title" --description "$desc" \
    --tags "${tagargs[@]}" --privacy public --approve-publish --not-made-for-kids
done
