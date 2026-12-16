#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p build/cycles results/cycles
python3 verification/cycles/decode.py
inc=$PWD/build/arm/install
python3 networks/digits/export.py >build/cycles/vectors.h
g++ -O3 -Wall -std=c++17 -Ibuild/cycles -I"$inc/include" verification/cycles/sim.cpp -o build/cycles/sim -L"$inc/lib" -Wl,-rpath,"$inc/lib" -lsystemc
