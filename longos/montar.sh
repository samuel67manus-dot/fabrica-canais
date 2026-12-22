#!/bin/bash
# Vídeo longo 16:9 + cortes 9:16 de um piloto em longos/<piloto>/ (roda no GitHub Actions: workflow longo.yml).
# Fotos livres do Wikimedia Commons (só domínio público e CC), voz Kokoro, trilha própria; nada é publicado.
set -euo pipefail
PILOTO="$1"; RAIZ="$(cd "$(dirname "$0")/.." && pwd)"; R="$RAIZ/render"; P="$RAIZ/longos/$PILOTO"; S="$RAIZ/saida-longo/$PILOTO"
mkdir -p "$S/props" "$S/final" "$R/public/longo/audio"
python3 "$RAIZ/longos/fotos_commons.py" "$P/roteiro.json" "$R/public" "$S/creditos-fotos.txt" || echo "fotos: falhou, sigo sem fotos"
cp "$R/public/fotos/creditos.json" "$S/" 2>/dev/null || true
RENDER_PUBLIC="$R/public" python3 "$RAIZ/longos/vozes.py" "$P/roteiro.json" "$MODELO_TTS/kokoro-v1.0.onnx" "$MODELO_TTS/voices-v1.0.bin" "$S/props" | tee "$S/vozes.log"
python3 "$RAIZ/longos/musica.py" 600 "$S/props/audio/musica.wav"
python3 - "$S/props" "$R/public/longo" <<'PY'
import glob, json, sys
for f in glob.glob(sys.argv[1] + "/*.json"):
    d = json.load(open(f)); d["audio"] = "longo/" + d["audio"]; d["musica"] = "longo/audio/musica.wav"
    json.dump(d, open(sys.argv[2] + "/" + f.split("/")[-1], "w"), ensure_ascii=False)
PY
cp "$S/props/audio/"* "$R/public/longo/audio/"
cd "$R"
for f in public/longo/corte*.json; do n=$(basename "$f" .json)
  npx remotion render src/index.ts Corte "$S/$n-bruto.mp4" --props="$f" --log=error; done
npx remotion render src/index.ts Longo "$S/longo-bruto.mp4" --props=public/longo/longo.json --log=error
cd "$S"
for f in *-bruto.mp4; do n=${f%-bruto.mp4}
  ffmpeg -loglevel error -y -i "$f" -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -movflags +faststart "final/$n.mp4"; rm "$f"; done
# descrição com os créditos das fotos (CC BY / BY-SA pedem autor, licença e link)
cat "$P/descricao-longo.txt" > final/descricao-longo.txt
[ -s creditos-fotos.txt ] && { echo; cat creditos-fotos.txt; } >> final/descricao-longo.txt
# quadros para conferir sem baixar o vídeo inteiro: 1 a cada 30 s do longo e o 1º quadro de cada corte
ffmpeg -loglevel error -y -i final/longo.mp4 -vf "fps=1/30,scale=640:-1,tile=4x3" -frames:v 1 final/quadros-longo.jpg
for c in final/corte*.mp4; do ffmpeg -loglevel error -y -ss 0.5 -i "$c" -frames:v 1 -vf scale=360:-1 "${c%.mp4}-quadro0.jpg"; done
ls -la final
echo MONTAR_OK
