#!/usr/bin/env bash
# isolado.sh <pasta de trabalho> <arquivo.mjs> <argumento>: roda o desenho sem rede, sem segredo e sem ver a fábrica (código de peça encomendada vem de IA).
# isolado.sh --testa: sai com 0 se esta máquina consegue fechar a caixa. LIMITE (segundos, padrão 60) mata a caixa inteira.
# Dentro da caixa: /media/t = pasta de trabalho (só ela grava), /media/m = esta pasta (só leitura), /media/n = node. Precisa de root (nuvem) ou sudo sem senha (GitHub).
set -euo pipefail
S=""; [ "$(id -u)" = 0 ] || S="sudo -n"
if [ "${1:-}" = --testa ]; then exec $S unshare -n -m -p -i --fork --kill-child --mount-proc bash -c 'mount --make-rprivate / && mount -t tmpfs tmpfs /media && exec setpriv --reuid=65534 --regid=65534 --clear-groups --no-new-privs true'; fi
T="$(cd "$1" && pwd)"; M="$(cd "$(dirname "$0")" && pwd)"; N="$(dirname "$(dirname "$(readlink -f "$(command -v node)")")")"; DONO="$(stat -c %u:%g "$T")"; shift
$S chown -R 65534:65534 "$T"; trap '$S chown -R "$DONO" "$T"' EXIT
$S timeout -s KILL "${LIMITE:-60}" unshare -n -m -p -i --fork --kill-child --mount-proc bash -c '
  set -e; T="$1"; M="$2"; N="$3"; SUAVE="$4"; shift 4
  mount --make-rprivate / ; mount -t tmpfs -o size=1m tmpfs /media; mkdir /media/t /media/m /media/n
  mount --bind "$T" /media/t; mount --bind "$M" /media/m; mount -o remount,bind,ro /media/m; mount --bind "$N" /media/n; mount -o remount,bind,ro /media/n
  for d in /root /home /mnt /srv /tmp /run /var/tmp; do [ -d $d ] && mount -t tmpfs -o size=2g,mode=1777 tmpfs $d; done
  mount -o remount,bind,ro / 2>/dev/null || true
  cd /media/t; A="$1"; shift
  exec setpriv --reuid=65534 --regid=65534 --clear-groups --no-new-privs env -i PATH=/usr/bin:/bin HOME=/tmp LANG=C.UTF-8 MASSINHA_MSAA="$SUAVE" /media/n/bin/node "/media/m/$A" "$@"
' _ "$T" "$M" "$N" "${MASSINHA_MSAA:-}" "$@"
