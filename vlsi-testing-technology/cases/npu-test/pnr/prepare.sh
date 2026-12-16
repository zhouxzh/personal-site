#!/bin/bash
set -eu
mkdir -p build/pnr-tools
(
cd build/pnr-tools
apt-get download verilator nextpnr-ecp5 nextpnr-ecp5-chipdb libboost-filesystem1.83.0 libboost-program-options1.83.0
for pkg in verilator*.deb nextpnr*.deb libboost*.deb; do dpkg-deb -x "$pkg" .; done
)
ln -sfn pnr-tools/usr/share/nextpnr build/ecp5-db
# Relocate the distribution's hard-coded chip database directory in a project-local copy.
python3 - <<'PY'
from pathlib import Path
a=b'/usr/share/nextpnr/'
b=b'build/ecp5-db/'.ljust(len(a),b'/')
s=Path('build/pnr-tools/usr/bin/nextpnr-ecp5').read_bytes()
assert s.count(a)==1
p=Path('build/pnr-tools/nextpnr-ecp5')
p.write_bytes(s.replace(a,b))
p.chmod(0o755)
PY
