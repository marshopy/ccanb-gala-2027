# Check a finished film: picture sheets, black or frozen parts, loudness, and the biggest jumps between frames.
# usage: bash review_film.sh <film.mp4> [output folder]
F="$1"
O="${2:-$(mktemp -d)}"
mkdir -p "$O"
# one frame every 1.5 s, in three sheets
ffmpeg -v error -i "$F" -vf "fps=1/1.5,scale=480:270,tile=6x6:padding=3" "$O"/sheet%d.png &
# technical checks
ffmpeg -hide_banner -i "$F" -vf "blackdetect=d=0.3:pix_th=0.06,freezedetect=n=-62dB:d=0.4" -an -f null - 2>&1 | grep -E "black_start|freeze_(start|duration)" | sed 's/.*\] //' > "$O"/tech.txt &
ffmpeg -hide_banner -i "$F" -vn -af "ebur128,silencedetect=n=-55dB:d=0.6" -f null - 2>&1 | grep -E "silence_|I:  |LRA:  " | tail -8 > "$O"/audio.txt &
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,color_space:format=duration,size -of csv=p=0 "$F" > "$O"/info.txt &
# frame-to-frame change, to find jumps
ffmpeg -v error -i "$F" -vf "scale=320:180,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=$O/diff.txt" -an -f null - &
wait
cat "$O"/info.txt
echo "--- black / frozen"
cat "$O"/tech.txt
echo "--- sound"
cat "$O"/audio.txt
echo "--- biggest jumps (time, change)"
paste -d' ' - - < "$O"/diff.txt | sed -E 's/.*pts_time:([0-9.]+).*YAVG=([0-9.]+)/\1 \2/' | sort -k2 -n -r | head -22 | sort -n | tr '\n' ';'
echo
echo "sheets: $O"
