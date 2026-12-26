#!/usr/bin/env bash
# Örnek filmi denetler, render eder ve README'deki GIF'i yeniden üretir. Depo kökünden: bash ornekler/film/uret.sh
# İster: Node 22+, Chrome, ffmpeg, Python 3. Ağ ve paket kurulumu istemez. MP4 depoya girmez (geçici klasöre yazılır).
set -euo pipefail
cd "$(dirname "$0")/../.."
R=skills/video/film-atolyesi/betik
F=ornekler/film/film.html
G=$(mktemp -d)
trap 'rm -rf "$G"' EXIT

node $R/render.mjs kontrol $F
node $R/render.mjs okunur $F
node $R/render.mjs hareket $F
node $R/render.mjs video $F --cikti "$G/film.mp4"
python3 $R/teslim.py "$G/film.mp4"
ffmpeg -v error -y -i "$G/film.mp4" -filter_complex \
  "fps=10,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=48:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" \
  gorseller/ornek-film.gif
ls -l gorseller/ornek-film.gif
