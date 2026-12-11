#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
SRC="/Users/raveculture/Documents/Apps im building/bitcoin-pqc-lab"
DST="$(pwd)/content"
mkdir -p "$DST/docs" "$DST/research" "$DST/assets"
cp "$SRC"/*.md "$DST"/ 2>/dev/null || true
cp "$SRC"/docs/*.md "$DST/docs/" 2>/dev/null || true
cp "$SRC"/research/*.md "$DST/research/" 2>/dev/null || true
cp "$SRC"/assets/*.svg "$DST/assets/" 2>/dev/null || true
cp "$SRC"/research/inventory.py "$DST/research/" 2>/dev/null || true
echo "synced $(find "$DST" -type f | wc -l | tr -d ' ') files at $(date -u +%FT%TZ)"
