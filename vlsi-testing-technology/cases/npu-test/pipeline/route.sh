#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=$PWD/build/pnr-tools/usr/lib/x86_64-linux-gnu
export PATH="$PWD/build/pnr-tools:$PWD/build/tmr-tools/usr/bin:$PATH"
variant=$1
d=build/pipeline/$variant
r=results/pipeline/$variant
mkdir -p "$d" "$r"
case "$variant" in
    base) pe=verification/pnr/macpe.v ;;
    pipe) pe=verification/pipeline/macpe.v ;;
    safe) pe=verification/pipeline/safe.v ;;
    *) exit 2 ;;
esac
yosys -Q -p "read_verilog -sv verification/pnr/array.sv $pe; chparam -set H 8 array_top; synth_ecp5 -top array_top -json $d/net.json; stat" >"$d/synth.log" 2>&1
route() {
    local seed=$1
    nextpnr-ecp5 --85k --package CABGA756 --speed 6 --freq 100 --seed "$seed" --threads 1 --timing-allow-fail --json "$d/net.json" --report "$r/s$seed.json" --textcfg "$d/s$seed.cfg" >"$d/s$seed.log" 2>&1
    grep 'Max frequency' "$d/s$seed.log"|tail -1
}
for s in 1 2 3; do route "$s" & pids[$s]=$!; done
for p in "${pids[@]}"; do wait "$p"; done
