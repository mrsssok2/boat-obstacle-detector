#!/usr/bin/env bash
# Download MODD v1.0 into data/raw. Tries every 30 minutes until the server answers; continues a half-finished file (-C -).
# Usage: scripts/download_modd.sh [max_tries]
set -u
cd "$(dirname "$0")/.." && mkdir -p data/raw
url=https://vision.fe.uni-lj.si/RESEARCH/modd/modd_dataset1.0.zip
out=data/raw/modd_dataset1.0.zip
[ -f "$out" ] && { echo "already there: $out"; exit 0; }
for i in $(seq 1 "${1:-150}"); do
  if nice -n 19 curl -fsSL --connect-timeout 20 --speed-limit 1000 --speed-time 60 -C - -o "$out.part" "$url"; then
    mv "$out.part" "$out"; sha256sum "$out"; exit 0
  fi
  echo "$(date '+%F %T') try $i failed"
  sleep 1800
done
echo "gave up"; exit 1
