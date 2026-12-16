#!/bin/bash
set -euo pipefail
d=build/os/ws-10-11/col
mkdir -p "$d"
export VERILATOR_ROOT=$PWD/build/pnr-tools/usr/share/verilator
sed 's/\.H(8)/.H(10),.P(11)/' verification/pipeline/column.sv > "$d/column.sv"
build/pnr-tools/usr/bin/verilator_bin --cc --exe --build -j 2 --top-module column -Wno-fatal --Mdir "$d" -CFLAGS "-I$PWD/build/cycles" build/pipeline/ff.v build/pair/bank.sv build/pair/fi.sv "$d/column.sv" "$PWD/verification/pipeline/column.cpp" >"$d/build.log" 2>&1
for i in {0..3};do
    "$d/Vcolumn" $((i*1280+1)) $(((i+1)*1280)) >"$d/$i.csv" &
    jobs[$i]=$!
done
for pid in "${jobs[@]}";do wait "$pid";done
awk 'FNR==1&&NR!=1{next}1' "$d"/{0,1,2,3}.csv >results/os/ws-10-11/faults.csv
