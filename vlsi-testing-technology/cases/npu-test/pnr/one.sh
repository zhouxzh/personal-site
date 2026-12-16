#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=$PWD/build/pnr-tools/usr/lib/x86_64-linux-gnu
export PATH="$PWD/build/pnr-tools:$PWD/build/tmr-tools/usr/bin:$PATH"
h=$1
seed=$2
d=build/pnr/h$h
r=results/pnr/h$h
mkdir -p "$d" "$r"
if [[ $seed == 1 ]]; then
    yosys -Q -p "read_verilog -sv verification/pnr/array.sv verification/pnr/macpe.v; chparam -set H $h array_top; synth_ecp5 -top array_top -json $d/net.json; stat" >"$d/synth.log" 2>&1
fi
nextpnr-ecp5 --85k --package CABGA756 --speed 6 --freq 100 --seed "$seed" --threads 1 --timing-allow-fail --json "$d/net.json" --report "$r/s$seed.json" --textcfg "$d/s$seed.cfg" >"$d/s$seed.log" 2>&1
grep 'Max frequency' "$d/s$seed.log"|tail -1
