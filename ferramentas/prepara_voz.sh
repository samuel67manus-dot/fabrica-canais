#!/usr/bin/env bash
# Prepara a voz H (VoxCPM2): ambiente Python separado e modelo conferido, em ~/.cache/fabrica-voxcpm. Chamado pelo fabrica.yml e pelo voz.yml.
set -euo pipefail
D="${FABRICA_VOXCPM:-$HOME/.cache/fabrica-voxcpm}"
mkdir -p "$D"
python -m venv "$D/venv"
"$D/venv/bin/pip" install -q "torch==2.8.0" "torchaudio==2.8.0" --index-url https://download.pytorch.org/whl/cpu
"$D/venv/bin/pip" install -q -r requirements-voxcpm.txt
"$D/venv/bin/pip" install -q --no-deps "voxcpm==2.0.3"
"$D/venv/bin/python" -m fabrica.voz_voxcpm
