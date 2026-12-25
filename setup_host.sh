#!/bin/bash
set -eu
cd "$HOME/dineflow"
python3.12 -m venv "$HOME/dineflow-env"
source "$HOME/dineflow-env/bin/activate"
python -m pip install --no-cache-dir 'Flask>=3,<4' 'qrcode[pil]>=8,<9'
python setup_host.py
