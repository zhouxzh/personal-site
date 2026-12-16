#!/bin/bash
set -eu
cd "$(dirname "$0")"
unset LD_LIBRARY_PATH
cmake -G Ninja -S ../third_party/systemc -B sc-build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_STANDARD=17 -DCMAKE_INSTALL_PREFIX="$PWD/systemc" -DCMAKE_INSTALL_LIBDIR=lib -DBUILD_SHARED_LIBS=ON
cmake --build sc-build --target install -j 9
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O2"
cmake --build build -j8
