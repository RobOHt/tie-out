#!/bin/sh
# Optional layout check: prints each document to PDF in $1 with a headless Chromium and shows the page count.
OUT="$1"; mkdir -p "$OUT"
CH=$(ls -d "$HOME"/Library/Caches/ms-playwright/chromium_headless_shell-*/*/*headless* | grep -v '\.' | tail -1)
[ -x "$CH" ] || CH=$(find "$HOME/Library/Caches/ms-playwright" -type f -name '*headless*shell' | tail -1)
HERE=$(cd "$(dirname "$0")/.." && pwd)
for f in "$HERE"/html/${2:-}*.html; do
  b=$(basename "$f" .html)
  "$CH" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$OUT/$b.pdf" "file://$f" >/dev/null 2>&1
  echo "$b sections=$(grep -c '<section' "$f") pdf=$(pdfinfo "$OUT/$b.pdf" | awk '/^Pages/{print $2}')"
done
