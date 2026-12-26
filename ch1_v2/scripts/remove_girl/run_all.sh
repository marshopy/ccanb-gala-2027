# Rebuild the four clips without the girl (S03, S10, S18, S22) from clips/. Free, runs on this computer, about 2 minutes.
# usage: bash run_all.sh <new output folder>      (the film reads edit_test/clean/)
HERE="$(cd "$(dirname "$0")" && pwd)"
CLIPS="$HERE/../../clips"
OUT="$1"
if [ -z "$OUT" ] || [ -e "$OUT" ]; then echo "give a new folder name"; exit 1; fi
mkdir -p "$OUT/s18"
PY="uv run --no-project --python 3.12 --with opencv-python-headless==4.14.0.* --with numpy==2.5.* python -I"
$PY "$HERE/s18_align.py" "$CLIPS" "$OUT/s18" && $PY "$HERE/s18_fill.py" "$CLIPS" "$OUT/s18" && mv "$OUT/s18/clean720.mkv" "$OUT/S18_clean720.mkv" &
$PY "$HERE/remove_girl.py" "$CLIPS" "$OUT" S03 &
wait
$PY "$HERE/remove_girl.py" "$CLIPS" "$OUT" S10 &
$PY "$HERE/remove_girl.py" "$CLIPS" "$OUT" S22 &
wait
ls -la "$OUT"/*.mkv
