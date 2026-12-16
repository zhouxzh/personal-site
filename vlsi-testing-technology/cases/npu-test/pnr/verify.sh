#!/bin/bash
set -eu
h=$1
d=build/pnr/h$h/vlt
mkdir -p "$d"
export VERILATOR_ROOT=$PWD/build/pnr-tools/usr/share/verilator
sed -n '/^module TRELLIS_FF(/,/^endmodule/p' build/tmr-tools/usr/share/yosys/ecp5/cells_sim.v >"$d/ff.v"
build/pnr-tools/usr/bin/verilator_bin --binary --timing --top-module tb -GH="$h" -Wno-fatal -j 1 --Mdir "$d" "$d/ff.v" verification/pnr/{array.sv,macpe.v,tb.sv} >"$d/build.log" 2>&1
"$d/Vtb" > "$d/result.log"
grep '^PASS' "$d/result.log"
