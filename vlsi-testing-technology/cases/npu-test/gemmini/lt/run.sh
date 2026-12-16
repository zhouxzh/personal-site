#!/bin/bash
set -eu
cd "$(dirname "$0")"
root=$(realpath ..)
batch=${BATCH:-16}
case "$batch" in 1) dest=single ;; 16) dest=results ;; *) exit 2 ;; esac
mkdir -p "$dest"
for arch in arm rv64; do (
export PATH=/usr/bin:/bin
case $arch in
arm) cc=aarch64-linux-gnu-gcc; flags=(-mgeneral-regs-only); lua=arm ;;
rv64) export PATH="$root/build/rv-tools/usr/bin:$PATH"
cc=riscv64-unknown-elf-gcc; flags=(-march=rv64im -mabi=lp64 -mcmodel=medany -msmall-data-limit=0 -mno-relax); lua=riscv ;;
esac
prefix=$root/build/$arch/install
dir=build/$arch-$batch
mkdir -p "$dir"
cp "$lua.lua" "$dir/platform.lua"
cmake -S . -B "$dir/vp" -DCMAKE_PREFIX_PATH="$prefix" -DCMAKE_BUILD_TYPE=Release >$dest/$arch.build 2>&1
cmake --build "$dir/vp" --parallel 2 >>$dest/$arch.build 2>&1
"$cc" -DBATCH="$batch" -O2 "${flags[@]}" -mstrict-align -ffreestanding -fno-stack-protector -nostdlib -static -Wl,--build-id=none -Wl,-n -T firmware.ld firmware.c -o "$dir/gemmini.elf"
export LD_LIBRARY_PATH="$prefix/lib:$prefix/lib/libqemu"
export GEMMINI_TRACE="$PWD/$dest/$arch.bin"
timeout -k 3 120 stdbuf -oL "./$dir/vp/gemmini-vp" --gs_luafile "$PWD/$dir/platform.lua" </dev/null >$dest/$arch.log 2>&1
grep -E 'DONE|ERROR|^RES,[01],0,' $dest/$arch.log
grep -q 'DONE' $dest/$arch.log
) ;done
