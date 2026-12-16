#!/bin/bash
set -euo pipefail
mkdir -p build/pnr results/pnr
python3 verification/pnr/vectors.py
seq 0 16 | xargs -P 5 -I{} nice -n 5 bash verification/pnr/verify.sh {}
for h in {0..16}; do grep '^PASS' "build/pnr/h$h/vlt/result.log"; done >results/pnr/rtl.log
