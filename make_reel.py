"""Build a 1280x720 reel from stills or clips, each cut to cut_s from shots.csv, with bilingual subtitles.

usage: python3 make_reel.py out.mp4 S01=path S02=path@1.2 S03=path@1.2:3.6 ...
Stills (.png/.jpg) get a slow push-in; clips (.mp4) are trimmed from the start, or from @seconds if given; @start:length overrides cut_s.
"""
import csv, subprocess, sys, tempfile, os
from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc"
W, H, FPS = 1280, 720, 30
here = os.path.dirname(os.path.abspath(__file__))
shots = {r["shot"]: r for r in csv.DictReader(open(os.path.join(here, "shots.csv"), encoding="utf-8"))}


def subtitle_png(en, zh, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    en_f = ImageFont.truetype(FONT, 30, index=7)
    zh_f = ImageFont.truetype(FONT, 30, index=7)
    for text, font, y in ((en, en_f, H - 100), (zh, zh_f, H - 58)):
        if text:
            d.text((W / 2, y), text, font=font, fill="white", anchor="mm", stroke_width=3, stroke_fill="black")
    img.save(path)


out, items = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
tmp = tempfile.mkdtemp()
parts = []
for i, (shot, src) in enumerate(items):
    src, _, start = src.partition("@")
    start, _, length = start.partition(":")
    r = shots[shot]
    dur = float(length or r["cut_s"])
    sub = os.path.join(tmp, f"sub{i}.png")
    subtitle_png(r["en"], r["zh"], sub)
    part = os.path.join(tmp, f"p{i}.mp4")
    frames = round(dur * FPS)
    if src.lower().endswith((".png", ".jpg", ".jpeg")):
        src_args, audio = ["-loop", "1", "-i", src], "2:a"  # still: silent track
        v = (f"[0]scale=2560:1440,zoompan=z='1+0.06*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"
             f":d={frames}:s={W}x{H}:fps={FPS}[v]")
    else:
        src_args, audio = ["-ss", start or "0", "-i", src], "0:a"
        v = f"[0]scale={W}:{H},fps={FPS}[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src_args, "-i", sub,
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-filter_complex", f"{v};[v][1]overlay,format=yuv420p[o]",
                    "-map", "[o]", "-map", audio, "-t", str(dur),
                    "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-ar", "48000", "-ac", "2", part],
                   check=True)
    parts.append(part)

lst = os.path.join(tmp, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy", "-c:a", "aac", out], check=True)
print(out)
