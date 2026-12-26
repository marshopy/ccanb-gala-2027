#!/bin/bash
# Walking-away shot, take 2: turn Grandpa's robe from plum back to indigo, only in a soft area that follows him.
# usage: bash fix_robe.sh      writes edit_test/clean/GRANDPA_walkaway_seedance2.6flash_t2_indigo.mp4 (never overwrites)
set -e
here="$(cd "$(dirname "$0")" && pwd)"; v="$here/../.."; t="$(mktemp -d)"
python3 "$here/make_robe_lut.py" "$t/robe.cube"
ffmpeg -v error -n -i "$v/clips/GRANDPA_walkaway_seedance2.6flash_t2.mp4" -f lavfi -i "color=black:s=1920x1080:r=24,format=gray" -f lavfi -i "color=white:s=230x560:r=24,format=gray" -filter_complex "
[1][2]overlay=x='1150-33.75*(t-0.5)-115':y=215:shortest=0,format=gray,gblur=sigma=22,format=gray16le,format=gbrp16le[m];
[0:v]fps=24,scale=in_color_matrix=bt709:in_range=tv,format=gbrp16le,split[a][b];[b]lut3d='$t/robe.cube':interp=tetrahedral[c];
[a][c][m]maskedmerge,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[o]" \
 -map "[o]" -frames:v 121 -r 24 -an -c:v libx264 -preset fast -crf 8 "$v/edit_test/clean/GRANDPA_walkaway_seedance2.6flash_t2_indigo.mp4"
