#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
unset LD_LIBRARY_PATH
root=$(realpath ..)
g=$root/gemmini-tlm
export PATH=$root/build/rv-tools/usr/bin:$PATH
ulimit -c 0
if [[ ${1:-} == --compare ]]; then
 prefix=$root/build/rv64/install
 cmake -S "$g" -B build-qbox -DCMAKE_PREFIX_PATH="$prefix" -DCMAKE_BUILD_TYPE=Release
 cmake --build build-qbox --parallel 2
fi
for batch in 1 4 8 16; do
 for mode in 0 1; do
 d=$PWD/perf/$batch-$mode
 mkdir -p "$d"
 riscv64-unknown-elf-gcc -march=rv64gc -mabi=lp64d -DBATCH=$batch -DOVERLAP=$mode -O2 -mcmodel=medany -msmall-data-limit=0 -mno-relax -mstrict-align -ffreestanding -fno-stack-protector -nostdlib -static -Wl,--build-id=none -Wl,-n -T "$g/firmware.ld" "$PWD/performance.c" -I"$g" -o "$d/gemmini.elf"
 (cd "$d"; sha256sum gemmini.elf >elf.sha256)
 riscv64-unknown-elf-readelf -A "$d/gemmini.elf" > "$d/isa.txt"
 GEMMINI_TRACE="$d/vp.bin" timeout 90 ./build/gemmini64 "$d/gemmini.elf" >"$d/vp.log" 2>&1
 grep -q DONE "$d/vp.log"
 if [[ ${1:-} == --compare ]]; then
 cp "$g/riscv.lua" "$d/platform.lua"
 LD_LIBRARY_PATH="$prefix/lib:$prefix/lib/libqemu" GEMMINI_TRACE="$d/qbox.bin" timeout 90 stdbuf -oL "$PWD/build-qbox/gemmini-vp" --gs_luafile "$d/platform.lua" </dev/null >"$d/qbox.log" 2>&1
 grep -q DONE "$d/qbox.log"
 cmp "$d/vp.bin" "$d/qbox.bin"
 fi
 echo "completed $batch $mode"
 done
done
python3 performance.py "$@"
