#!/bin/sh
# build module $1, print docs with prefix $2 to $3 and dump the visible text
cd "$(dirname "$0")/.." && python3 gen/build.py $1
for n in $2; do sh gen/pdf.sh "$3" $n; [ "$4" = t ] && pdftotext -layout "$3"/$n-*.pdf - | grep -v '^\s*$' | sed 's/   */  /g'; done
