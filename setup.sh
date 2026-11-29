#!/bin/bash
# One-time setup on a new computer or cloud session:   bash setup.sh
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r requirements.txt
# Potter et al. code (third party, not part of this repo)
mkdir -p external
[ -d external/peer-preservation ] || git clone --quiet --depth 1 https://github.com/peer-preservation/main.git external/peer-preservation
(cd external/peer-preservation && "$OLDPWD/.venv/bin/uv" sync --quiet)
.venv/bin/python smoke_mock.py | head -5
echo "Setup done. Before running experiments:  . ./env.sh"
