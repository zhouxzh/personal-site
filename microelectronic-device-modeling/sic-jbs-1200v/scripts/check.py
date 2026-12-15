"""Check the self-contained decks and figures against the dated ATLAS archive."""
import csv
from pathlib import Path
import argparse
import shutil

root = Path(__file__).resolve().parents[1]
run = root / 'results/2026-12-15/run/v1200'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--export', action='store_true', help='refresh selected files from the archive')
args = parser.parse_args()
files = {
    'inputs/leakage.in': 'local/jbs.in',
    'inputs/curvetrace.in': 's/jbs.in',
    'inputs/no-rings.in': 'norings/jbs.in',
    'inputs/four-rings.in': 'dc/jbs.in',
    'figures/structure.png': 'local/png/0000_rings.png',
    'figures/field-1200V.png': 'local/png/1200_field.png',
    'figures/potential-1200V.png': 'local/png/1200_potential.png',
    'figures/leakage.png': 'leakage.png',
    'figures/breakdown.png': 'breakdown.png',
    'figures/mesh.png': 'mesh.png',
}
for target, source in files.items():
    if args.export:
        (root / target).parent.mkdir(exist_ok=True)
        shutil.copyfile(run / source, root / target)
    if (root / target).read_bytes() != (run / source).read_bytes():
        raise SystemExit(f'Archive mismatch: {target}')
with (run / 'leakage.csv').open(encoding='utf-8-sig', newline='') as stream:
    rows = list(csv.reader(stream))[1:]
voltages = [float(row[0]) for row in rows]
if len(rows) != 20 or voltages != sorted(set(voltages)) or voltages[-1] != 1200:
    raise SystemExit('Unexpected leakage table')
print(f'{len(files)} exports verified. 1200 V: {rows[-1][10]} fA/um (local mesh)')
