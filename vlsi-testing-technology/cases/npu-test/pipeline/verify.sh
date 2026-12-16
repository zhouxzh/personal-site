#!/bin/bash
set -euo pipefail
mkdir -p build/pipeline results/pipeline
python3 verification/pnr/vectors.py
python3 verification/pipeline/instrument.py
export VERILATOR_ROOT=$PWD/build/pnr-tools/usr/share/verilator
sed -n '/^module TRELLIS_FF(/,/^endmodule/p' build/tmr-tools/usr/share/yosys/ecp5/cells_sim.v >build/pipeline/ff.v
build(){
    local d=build/pipeline/$1/vlt
    mkdir -p "$d"
    build/pnr-tools/usr/bin/verilator_bin --binary --timing --top-module tb -GPIPE="$2" -Wno-fatal -j 2 --Mdir "$d" build/pipeline/ff.v "$3" "$4" verification/pipeline/tb.sv >"$d/build.log" 2>&1
    "$d/Vtb" > "$d/result.log"
    grep '^RESULT' "$d/result.log"
}
build base 0 verification/pnr/array.sv verification/pnr/macpe.v & a=$!
build pipe 1 verification/pnr/array.sv verification/pipeline/macpe.v & b=$!
build safe 1 verification/pnr/array.sv verification/pipeline/safe.v & c=$!
build fi_pipe 1 build/pipeline/inject.sv build/pipeline/pipe/inject_pe.sv & d=$!
build fi_safe 1 build/pipeline/inject.sv build/pipeline/safe/inject_pe.sv
wait "$a"; wait "$b"; wait "$c"; wait "$d"
for v in base pipe safe fi_pipe fi_safe; do echo "$v $(grep '^RESULT' build/pipeline/$v/vlt/result.log)"; done >results/pipeline/clean.log
