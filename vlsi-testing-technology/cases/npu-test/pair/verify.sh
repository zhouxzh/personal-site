#!/bin/bash
# Prerequisites: verification/pipeline/verify.sh, and array.sv from sweep.sh
set -euo pipefail
d=build/pair
export VERILATOR_ROOT=$PWD/build/pnr-tools/usr/share/verilator
verilator=build/pnr-tools/usr/bin/verilator_bin
sed 's/\.H(H)/.H(H),.P(9)/' verification/pipeline/tb.sv > "$d/tb.sv"
mkdir -p "$d/full"
"$verilator" --binary --timing --top-module tb -Wno-fatal -j 2 --Mdir "$d/full" build/pipeline/ff.v "$d/array.sv" verification/pair/macpe.v "$d/tb.sv" >"$d/full/build.log" 2>&1
"$d/full/Vtb" |grep '^RESULT' >results/pair/full.txt
grep -q '^RESULT 0 109800 344 1048214491$' results/pair/full.txt
# Use the same injection taps as the prior study, before the two voters.
python3 - <<'PY'
from pathlib import Path
s=Path('verification/pair/macpe.v').read_text().replace('parameter P=0','parameter P=0, parameter SITE=0')
fi=Path('build/pipeline/safe/col_pe.sv').read_text()
s=s.replace('    wire signed [15:0] product',fi[fi.index('    // 1..'):fi.index('    wire signed [15:0] product')]+'    wire signed [15:0] product')
s=s.replace('wire [15:0] prod_a, product_q;', 'wire [15:0] product_q;\n'+fi[fi.index('    wire [15:0] rawprod;'):fi.index('    wire [8:0] prod_b')]).replace('PA(clk,product,prod_a)','PA(clk,product,rawprod)')
s=s.replace('wire [15:0] a;',fi[fi.index('    wire [15:0] raw;'):fi.index('    (* keep *) bank #(.N(16)) A(')]).replace(' A(clk,d,a)',' A(clk,d,raw)')
Path('build/pair/fi.sv').write_text(s)
PY
sed -n '/^module bank /,/^endmodule/p' verification/pnr/array.sv >"$d/bank.sv"
for spec in 0:0 8:9;do
    a=${spec%:*}; p=${spec#*:}
    w=$d/col-$a-$p
    mkdir -p "$w"
    sed "s/.H(8)/.H($a),.P($p)/" verification/pipeline/column.sv > "$w/column.sv"
    "$verilator" --cc --exe --build -j 2 --top-module column -Wno-fatal --Mdir "$w" -CFLAGS "-I$PWD/build/cycles" build/pipeline/ff.v "$d/bank.sv" "$d/fi.sv" "$w/column.sv" "$PWD/verification/pipeline/column.cpp" >"$w/build.log" 2>&1
    "$w/Vcolumn" 1 2560 > "$w/first.csv" & job=$!
    "$w/Vcolumn" 2561 5120 > "$w/last.csv"
    wait "$job"
    awk 'FNR==1 && NR!=1{next}1' "$w/first.csv" "$w/last.csv" >"results/pair/replay-$a-$p.csv"
    wc -l "results/pair/replay-$a-$p.csv"
done
