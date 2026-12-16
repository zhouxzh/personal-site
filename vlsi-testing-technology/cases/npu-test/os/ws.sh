#!/bin/bash
set -euo pipefail
export VERILATOR_ROOT=$PWD/build/pnr-tools/usr/share/verilator
g++ -O3 -Ibuild/cycles verification/os/reference.cpp -o build/os/reference
for config in "0 0" "8 9" "10 11";do
    read -r a p <<<"$config"
    for v in ws os;do
        mkdir -p "results/os/$v-$a-$p"
        build/os/reference "$v" "$a" "$p" > "results/os/$v-$a-$p/sites.csv"
    done
    d=build/os/ws-$a-$p/vlt
    mkdir -p "$d"
    sed "s/.H(H)/.H(H),.P($p)/" verification/pipeline/tb.sv >"$d/tb.sv"
    build/pnr-tools/usr/bin/verilator_bin --binary --timing --top-module tb -GH="$a" -Wno-fatal -j 2 --Mdir "$d" build/pipeline/ff.v build/pair/array.sv verification/pair/macpe.v "$d/tb.sv" >"$d/build.log" 2>&1
    "$d/Vtb" |grep '^RESULT' >"results/os/ws-$a-$p/clean.txt"
    grep -q '^RESULT 0 109800 344 1048214491$' "results/os/ws-$a-$p/clean.txt"
done
sha256sum build/cycles/vectors.h >results/os/model.sha256
