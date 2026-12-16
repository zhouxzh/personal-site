#!/bin/bash
set -euo pipefail
source env.sh
B=$T/riscv-tests/benchmarks/common
P=$RISCV/lib/picolibc/riscv64-unknown-elf
mkdir -p fi/bin fi/cross
dest=fi/bin
if [[ ${CROSS:-0} == 1 ]];then dest=fi/cross;fi
for target in "$@";do
  src=$T/bareMetalC/$target.c
  opts=()
  case "$target" in
    digits_ws) src=fi/digits.c;if [[ $dest == fi/cross ]];then src=fi/check.c;fi;opts=(-DFLOW=WS);;
    digits_os) src=fi/digits.c;if [[ $dest == fi/cross ]];then src=fi/check.c;fi;opts=(-DFLOW=OS);;
    matmul_fast) src=$T/bareMetalC/matmul.c;opts=(-DFAST);;
  esac
  riscv64-unknown-elf-gcc "${opts[@]}" -DPREALLOCATE=1 -DMULTITHREAD=1 -mcmodel=medany -std=gnu99 -O2 -ffast-math -fno-common -fno-builtin-printf -fno-tree-loop-distribute-patterns -march=rv64gc -mabi=lp64d -I$T/riscv-tests -I$T/riscv-tests/env -I$T -I$B -I../build/cycles -isystem $P/include -DPRINT_TILE=0 -nostdlib -nostartfiles -static -T $B/test.ld -DBAREMETAL=1 "$src" $B/syscalls.c $B/crt.S -L$P/lib -lm -lgcc -o $dest/$target
  riscv64-unknown-elf-size $dest/$target
done
