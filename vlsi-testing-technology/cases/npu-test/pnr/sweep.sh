#!/bin/bash
set -euo pipefail
mkdir -p build/pnr results/pnr
export LC_ALL=C
for seed in 1 2 3; do
    seq 0 16 | xargs -P 8 -I{} bash -c 'echo "start H=$1 seed=$2"; bash verification/pnr/one.sh "$1" "$2" && echo "done H=$1 seed=$2"' _ {} "$seed"
done
