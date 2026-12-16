#!/bin/bash
set -euo pipefail
python3 verification/pair/proof.py
bash verification/pair/verify.sh
python3 verification/pair/verify_net.py
python3 verification/pair/analyze.py
