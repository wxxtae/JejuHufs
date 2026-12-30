#!/usr/bin/env bash
# JejuHufs Frontend Quality Gate (Harness x Impeccable x Hallmark x Domain RTL)
# Usage: bash .harness/verify-fe.sh [target1.html target2.html ...]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

IMPECCABLE="/Users/taewoo/.gemini/config/skills/impeccable/scripts/impeccable"
SLOPLINT="/Users/taewoo/.agents/skills/hallmark/scripts/sloplint.mjs"
TOKENS_CSS="src/jejuhufs/web/static/tokens.css"

if [ "$#" -gt 0 ]; then
  TARGETS=("$@")
else
  TARGETS=(
    "src/jejuhufs/web/static/app.html"
    "src/jejuhufs/web/static/draft-a.html"
    "src/jejuhufs/web/static/draft-b.html"
    "src/jejuhufs/web/static/draft-c.html"
  )
fi

echo "==> [1/3] Impeccable Anti-Slop & Contrast Gate"
if [ -x "$IMPECCABLE" ]; then
  IMP_OUT="$("$IMPECCABLE" detect --json "${TARGETS[@]}")"
  echo "$IMP_OUT"
  if [ "$IMP_OUT" != "[]" ]; then
    echo "FAIL: impeccable detect reported findings"
    exit 1
  fi
else
  echo "FAIL: impeccable binary not found at $IMPECCABLE"
  exit 1
fi

echo "==> [2/3] Hallmark Sloplint Gate (--scope app --tier floor)"
if command -v node >/dev/null 2>&1 && [ -f "$SLOPLINT" ]; then
  for t in "${TARGETS[@]}"; do
    echo "--- sloplint: $t"
    node "$SLOPLINT" "$TOKENS_CSS" "$t" --scope app --tier floor
  done
else
  echo "FAIL: node or sloplint.mjs not found"
  exit 1
fi

echo "==> [3/3] JejuHufs Domain & RTL Guardrail Gate"
python3 - "$TOKENS_CSS" "${TARGETS[@]}" <<'PY'
import sys
from pathlib import Path

tokens_path = Path(sys.argv[1])
targets = [Path(p) for p in sys.argv[2:]]

tokens_css = tokens_path.read_text(encoding="utf-8")
required_token_rules = [
    "unicode-bidi: isolate",
    "word-break: keep-all",
    "prefers-reduced-motion",
    "overflow-x: clip",
]
errors = []
for rule in required_token_rules:
    if rule not in tokens_css:
        errors.append(f"{tokens_path}: missing required rule '{rule}'")

for t in targets:
    src = t.read_text(encoding="utf-8")
    if 'href="/tokens.css"' not in src:
        errors.append(f"{t}: missing link to /tokens.css")
    if "حلال" in src:
        errors.append(f"{t}: forbidden uncertified literal 'حلال' found")

if errors:
    for e in errors:
        print("FAIL:", e)
    sys.exit(1)

print(f"Domain & RTL Gate OK ({len(targets)} files)")
PY

echo "VERIFY FE OK: JejuHufs (${#TARGETS[@]} targets)"
