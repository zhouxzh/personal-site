#!/bin/bash
set -euo pipefail
export VERILATOR_ROOT=$PWD/build/pnr-tools/usr/share/verilator
d=build/pipeline
r=results/pipeline
g++ -O3 -Ibuild/cycles verification/pipeline/oracle.cpp -o "$d/oracle"
"$d/oracle" >"$r/oracle.csv"
sed -n '/^module bank /,/^endmodule/p' verification/pnr/array.sv >"$d/bank.sv"
run(){
    local v=$1
    local w=$d/$v/column
    mkdir -p "$w"
    build/pnr-tools/usr/bin/verilator_bin --cc --exe --build -j 3 --top-module column -Wno-fatal --Mdir "$w" -CFLAGS "-I$PWD/build/cycles" "$d/ff.v" "$d/bank.sv" "$d/$v/col_pe.sv" verification/pipeline/column.sv "$PWD/verification/pipeline/column.cpp" >"$w/build.log" 2>&1
    for i in {0..3}; do
        "$w/Vcolumn" $((i*1280+1)) $((i*1280+1280)) >"$w/$i.csv" &
        jobs[$i]=$!
    done
    for p in "${jobs[@]}";do wait "$p";done
    awk 'FNR==1 && NR!=1{next}1' "$w"/{0,1,2,3}.csv > "$r/$v/faults.csv"
}
run pipe & a=$!
run safe
wait "$a"
