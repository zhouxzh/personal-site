#!/bin/bash
set -euo pipefail
# Include the original and new minima, plus the bit 7 boundary.
for v in pipe safe; do
  printf '%s\n' 1 80 2560 2561 2640 2734 4090 5120 | xargs -P 6 -I{} build/pipeline/fi_$v/vlt/Vtb +fault={} | grep '^RESULT ' | sort -nk2 >"results/pipeline/$v/array.log"
done
