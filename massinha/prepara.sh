#!/usr/bin/env bash
# prepara.sh: instala o motor (three, gl, pngjs em versão travada, sem script de pacote) e baixa o único binário, o WebGL sem tela, conferido por sha256. Node 22+.
set -euo pipefail
cd "$(dirname "$0")"; SOMA=6f785ad0a23bd7465342bafc28f9aea295560d6c7e42eb607096e4ec8dec6904; BIN=node_modules/gl/build/Release/webgl.node
if ! echo "$SOMA  $BIN" | sha256sum -c --status 2>/dev/null; then
  npm ci --ignore-scripts --no-audit --no-fund
  (cd node_modules/gl && node ../prebuild-install/bin.js)
fi
echo "$SOMA  $BIN" | sha256sum -c - || { rm -rf node_modules; echo "binário do gl diferente do conferido"; exit 1; }
echo "massinha pronta"
