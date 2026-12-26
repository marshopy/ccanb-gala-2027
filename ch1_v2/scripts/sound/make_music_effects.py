"""Make the sound of film v4 without the voices, by running the sound part of make_reel_v2.py with the voices muted.
usage: python3 make_music_effects.py <out.wav>      (the film uses audio/film_v4_music_effects.wav)"""
import os, sys
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
out = os.path.abspath(sys.argv[1])
if os.path.exists(out): sys.exit(f"{out} exists; pick a new name")
src = V + "make_reel_v2.py"; s = open(src).read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
sub("pics = [ex.submit(picture, i) for i in range(len(SEG))]", "pics = []")
sub("[voice]asplit=3", "[voice]volume=0,asplit=3")
s = s[:s.index("def film():")] + "import shutil\nsound()\nshutil.copy(f'{tmp}/mix.wav', OUT)\n"
sys.argv = [src, "cuts/_not_written.mp4"]
exec(compile(s, src, "exec"), {"__file__": src, "__name__": "__main__", "OUT": out})
print(out)
