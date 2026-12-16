#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=$PWD/build/pnr-tools/usr/lib/x86_64-linux-gnu
export PATH="$PWD/build/pnr-tools:$PWD/build/tmr-tools/usr/bin:$PATH"
h=$1 p=$2 seed=$3
d=build/pair/a${h}p${p}
r=results/pair/a${h}p${p}
mkdir -p "$d" "$r"
if [[ ! -s $d/net.json ]];then
    yosys -Q -p "read_verilog -sv build/pair/array.sv verification/pair/macpe.v; chparam -set H $h -set P $p array_top; synth_ecp5 -top array_top -json $d/net.tmp; stat" >"$d/synth.log" 2>&1
    mv "$d/net.tmp" "$d/net.json"
fi
if [[ -s $r/s$seed.json ]] && grep -q 'Program finished normally' "$d/s$seed.log";then exit 0;fi
nextpnr-ecp5 --85k --package CABGA756 --speed 6 --freq 100 --seed "$seed" --threads 1 --timing-allow-fail --json "$d/net.json" --report "$r/s$seed.json" --textcfg "$d/s$seed.cfg" >"$d/s$seed.log" 2>&1
echo "$h $p $seed $(grep 'Max frequency' "$d/s$seed.log" |tail -1)"
