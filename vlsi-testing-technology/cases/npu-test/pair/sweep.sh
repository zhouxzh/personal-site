#!/bin/bash
set -euo pipefail
mkdir -p build/pair results/pair
sed 's/parameter H=0/parameter H=0, parameter P=0/;s/\.H(H)/.H(H),.P(P)/' verification/pnr/array.sv >build/pair/array.sv
python3 verification/pair/screen.py
for seed in 1 2 3;do
    awk -v s="$seed" '{print $1,$2,s}' results/pair/pairs.txt | xargs -n3 -P "${JOBS:-10}" bash verification/pair/route.sh
done
