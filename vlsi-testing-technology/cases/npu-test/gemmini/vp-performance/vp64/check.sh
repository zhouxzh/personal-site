#!/bin/bash
set -eu
unset LD_LIBRARY_PATH
ldd build/gemmini64 | tee deps.txt
grep -q "$PWD/systemc/lib" deps.txt
if grep -Ei 'qbox|qemu|/build/rv64/install' deps.txt; then exit 1; fi
bash run.sh
bash run.sh --compare
