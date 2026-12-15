set -eu
cd "$(dirname "$0")"
if [ ! -f .build/usr/include/z3++.h ] || [ ! -f .build/usr/include/systemc ]; then
    (cd .build
     apt-get download libsystemc-dev libsystemc libz3-dev libz3-4
     for f in *.deb; do dpkg-deb -x "$f" .; done)
fi
lib="$PWD/.build/usr/lib/x86_64-linux-gnu"
g++ -std=c++17 -Wall -Wextra -isystem .build/usr/include demo.cpp -L"$lib" -Wl,-rpath,"$lib" -lsystemc -lz3 -o .build/demo
.build/demo
