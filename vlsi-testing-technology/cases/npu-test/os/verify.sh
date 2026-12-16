#!/bin/bash
set -euo pipefail
export VERILATOR_ROOT=$PWD/build/pnr-tools/usr/share/verilator
h=$1 p=$2
r=results/os/os-$h-$p
d=build/os/os-$h-$p
mkdir -p "$d" "$r"
for mode in plain injected;do
    w=$d/${mode}_rtl
    mkdir -p "$w"
    opt=()
    if [[ $mode == injected ]];then opt=(-DFI);fi
    build/pnr-tools/usr/bin/verilator_bin --cc --exe --build -j 2 --top-module os_top -GH="$h" -GP="$p" "${opt[@]}" -Wno-fatal --Mdir "$w" -CFLAGS "-I$PWD/build/cycles ${opt[*]}" build/pipeline/ff.v verification/os/os.sv "$PWD/verification/os/bench.cpp" >"$w/build.log" 2>&1
    for b in 1 2 4 8;do "$w/Vos_top" "$b" 0 0;done | awk 'NR==1||!/^batch/' >"$w/clean.csv"
    cp "$d/plain_rtl/clean.csv" "$r/clean.csv"
done
cmp "$d/injected_rtl/clean.csv" "$r/clean.csv"
for i in {0..4};do
    "$d/injected_rtl/Vos_top" 8 $((i*1024+1)) $(((i+1)*1024)) >"$d/f$i.csv" &
    jobs[$i]=$!
done
for pid in "${jobs[@]}";do wait "$pid";done
awk 'FNR==1&&NR!=1{next}1' "$d"/f{0,1,2,3,4}.csv > "$r/faults.csv"
wc -l "$r/faults.csv"
