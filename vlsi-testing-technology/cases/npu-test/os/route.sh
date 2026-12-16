#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=$PWD/build/pnr-tools/usr/lib/x86_64-linux-gnu
export PATH="$PWD/build/pnr-tools:$PWD/build/tmr-tools/usr/bin:$PATH"
variant=$1
h=$2 p=$3
d=build/os/$variant-$h-$p
r=results/os/$variant-$h-$p
mkdir -p "$d" "$r"
case $variant in
  os) files=verification/os/os.sv; top=os_top;;
  ws) files="build/pair/array.sv verification/pair/macpe.v"; top=array_top;;
  *) exit 2;;
esac
yosys -Q -p "read_verilog -sv $files; chparam -set H $h -set P $p $top; synth_ecp5 -top $top -json $d/net.json; stat" >"$d/synth.log" 2>&1
route(){
 local seed=$1
 nextpnr-ecp5 --85k --package CABGA756 --speed 6 --freq 100 --seed "$seed" --threads 1 --timing-allow-fail --json "$d/net.json" --report "$r/s$seed.json" --textcfg "$d/s$seed.cfg" >"$d/s$seed.log" 2>&1
 echo "$variant $h $p $seed $(grep 'Max frequency' "$d/s$seed.log"|tail -1)"
}
for i in 1 2 3;do route "$i" & jobs[$i]=$!;done
for pid in "${jobs[@]}";do wait "$pid";done
