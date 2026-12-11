#!/bin/bash
# One-command site sync: repo -> content -> build -> Vercel (prebuilt) -> verify live.
# Run weekly (automation) and after any repo push that should go live.
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.cargo/bin:$PATH"
./sync.sh
python3 build.py
fail=0
grep -q "<title>60-second tour" dist/index.html || { echo "FAIL: homepage title wrong (INDEX clash?)"; fail=1; }
grep -q "<title>Index — read this repo in order" dist/index-page.html || { echo "FAIL: index-page missing/wrong"; fail=1; }
[ "$fail" = 0 ] || exit 1
if [ ! -f .vercel/project.json ]; then vercel pull --yes --environment=production; fi
vercel build --prod
vercel deploy --prebuilt --prod --yes
sleep 3
for u in "/" "/index-page" "/TOUR" "/docs/bk-curves-and-classical-break-claims" "/assets/signature-sizes.svg"; do
  code=$(curl -sL -o /dev/null -w '%{http_code}' "https://bitcoin-pqc-lab-site.vercel.app$u")
  echo "$u -> $code"; [ "$code" = 200 ] || fail=1
done
curl -s https://bitcoin-pqc-lab-site.vercel.app/ | grep -q "<title>60-second tour" || fail=1
[ "$fail" = 0 ] && echo "SYNC OK: site matches repo" || { echo "SYNC FAIL"; exit 1; }
