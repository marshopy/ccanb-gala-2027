"""Build the 1080p stage film: no girl on screen, no voices, no subtitles; music and sound of film v4.

usage: python3 make_film_1080p.py cuts/ch1_v2_stage_v5.mp4
Same timeline as make_reel_v2.py (film v4), so the v4 sound still fits. Clips named 2.6flash were made in 1080p, the others in 720p and are enlarged here.
Clips in edit_test/clean/ have the girl removed (scripts/remove_girl/). All Grandpa shots and landscapes are new (Seedance 2.6 Flash, 2026-12-25); only S03, S10 and S18 are still enlarged.
Earlier versions: archive/make_film_1080p_2026-12-24.py (old Grandpa), archive/make_film_1080p_2026-12-25_v3.py and _v4.py (films v3, v4).
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

R = os.path.dirname(os.path.abspath(__file__)) + "/"
out = os.path.join(R, sys.argv[1])
if os.path.exists(out): sys.exit(f"{out} exists; pick a new version name")
SOUND = R + "audio/film_v4_music_effects.wav"
W, H, FPS = 1920, 1080, 24
SG = 1 / 0.87
C = lambda s, t=1: f"{R}clips/{s}_seedance2.5_t{t}.mp4"
LAND = lambda s: f"{R}clips/{s}_seedance2.6flash_t1.mp4"  # landscapes made again in 1080p
NEW = lambda s: f"{R}clips/GRANDPA_{s}_seedance2.6flash_t1.mp4"  # new Grandpa, made in 1080p
CLEAN = lambda s: f"{R}edit_test/clean/{s}_clean720.mkv"
STAGE = R + "clips/SET_seedance2.6flash_t1.mp4"
TIANSHAN = R + "locations/stills/STILL_tianshan_seedream5.5_t1.png"
NAVY = "selectivecolor=blacks=0.09 0 -0.05 0"
DAY = "curves=all='0/0 0.5/0.44 1/0.86'"
DUSK = "curves=all='0/0 0.3/0.2 0.6/0.44 1/0.86',eq=saturation=0.92"
MATCH = "lutrgb=r='clip(val*1.04+1.5,0,255)':g='clip(val+3.4,0,255)':b='clip(val*0.975+3.7,0,255)'"  # colour of the stage clip, matched to S03

# --- pictures: (name, source, in-point, starts at, dissolve-in, options)
SEG = [
    ("S01", LAND("S01"), 0.79, 0, 0, dict(fx="fade=out:st=2.6:d=0.55", hold=True)),  # the drop lands at 2.1 s, with its sound
    ("S02", LAND("S02"), 0, 3.2, 0.8, dict(slow=1.15)),
    ("S03", CLEAN("S03"), 0, 9.9, 1.4, dict(slow=1.1, crop="1240:698:10:2")),  # this crop and the next line the two stage clips up
    ("S05", STAGE, 0, 16.2, 1.2, dict(slow=1.8, fx=MATCH, crop="1890:1063:15:17")),
    ("S06", LAND("S06"), 0.08, 24.45, 0.7, dict(slow=1.2)),     # the glows start with the drums at 25.8 and 30.4 s
    ("S07a", LAND("S07"), 0, 31.2, 1.6, dict(slow=1.28)),       # peaks until 3.0 s, then the ice
    ("S07b", LAND("S07"), 3.04, 34.1, 0.8, dict(slow=1.46)),
    ("S08", LAND("S08"), 0, 37.2, 1.2, dict(fx=DAY)),
    ("S09", LAND("S09"), 0, 43.0, 1.2, dict(fx=DAY)),
    ("S10", CLEAN("S10"), 0, 46.2, 1.4, dict(slow=1.7)),
    ("S12", "river", 0, 55.4, 1.5, dict(glyphs="appear")),
    ("S13", NEW("walkin"), 0, 60.9, 1.0, {}),
    ("S14a", "plate", 0, 66.4, 0.8, dict(glyphs="hold")),
    ("S14b", NEW("lookup"), 0, 69.4, 0.8, {}),              # he raises his hand and writes in the air ...
    ("S14c", "plate", 0, 76.0, 0.8, dict(glyphs="hold")),   # ... and the characters light up
    ("S16", NEW("smile"), 2.1, 78.5, 0.7, {}),                # he listens to Cindy's question, then smiles: "Of course!"
    ("S17", "plate", 0, 82.6 + 2.6 * SG, 0.7, dict(glyphs="modern")),
    ("S18", CLEAN("S18"), 0, 92.9, 1.6, dict(slow=1.15)),
    ("S18b", TIANSHAN, 0, 97.3, 1.0, dict(zoom=(1.00, 1.03), fx=DUSK)),
    ("S19", NEW("rivers"), 0, 100.0, 0.9, {}),              # only the first 10.7 s: after that the mountains fade out by mistake
    ("S20", TIANSHAN, 0, 109.8, 0.9, dict(zoom=(1.04, 1.11), fx=DUSK)),
    ("S21", LAND("S21"), 0, 115.2, 0.6, dict(slow=1.18)),
    ("S21B", "murals", 0, 120.95, 1.3, {}),
    ("S22", R + "edit_test/clean/GRANDPA_walkaway_seedance2.6flash_t2_indigo.mp4", 0, 127.35, 1.4, dict(slow=1.23)),  # robe colour fixed by scripts/colour/
    ("S23", LAND("S23"), 1.2, 132.25, 1.2, dict(fx="fade=out:st=5.3:d=0.7")),  # the clip goes dark at once at 7.3 s; the fade makes it softer
    ("S24", "title", 0, 137.75, 1.2, {}),
]
END = 144.0

tmp = tempfile.mkdtemp()
ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
length = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
TAGS = ["-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
GOLD, GLOW = [1, 0.84, 0.48, 1], [1, 0.55, 0.12, 0.9]
XS, GY = [345, 754, 1165, 1575], 555

# --- text and character images
jobs = [dict(out=f"{tmp}/new{i}.png", w=W, h=H, items=[dict(text=ch, font="STKaitiSC-Regular", size=315, color=GOLD, x=XS[i], y=GY, glow=GLOW, blur=33)]) for i, ch in enumerate("山水日月")]
jobs.append(dict(out=f"{tmp}/title.png", w=W, h=H, items=[
    dict(text="第一章：溯源", font="STSongti-SC-Bold", size=144, color=[0.97, 0.85, 0.56, 1], x=W / 2, y=465, spacing=15, blur=30, glow=[0.9, 0.5, 0.1, 0.8]),
    dict(text="Chapter One: Roots of Our Heritage", font="Baskerville", size=69, color=[0.97, 0.89, 0.72, 1], x=W / 2, y=637, blur=15)]))
json.dump(jobs, open(f"{tmp}/jobs.json", "w"), ensure_ascii=False)
subprocess.run(["osascript", "-l", "JavaScript", R + "render_text.js", f"{tmp}/jobs.json"], check=True, stdout=subprocess.DEVNULL)
for i, g in enumerate(("shan", "shui", "ri", "yue")):  # oracle-bone forms, tinted gold with a glow
    ff("-f", "lavfi", "-i", f"color=black@0:s={W}x{H},format=rgba", "-i", f"{R}glyphs/{g}_oracle.png", "-filter_complex",
       f"[1]format=rgba,scale=285:285:force_original_aspect_ratio=decrease:flags=lanczos,lutrgb=r=255:g=214:b=122[g];[0][g]overlay={XS[i]}-w/2:{GY}-h/2:format=auto,split[a][b];"
       f"[b]lutrgb=r=255:g=140:b=30,gblur=sigma=18[c];[c][a]overlay=format=auto", "-frames:v", 1, f"{tmp}/old{i}.png")
# golden river: only the calm last second of the clip (before that, the light on the bank looks like a grass fire), slowed, there and back, with a slow push-in
RIVER = f"{tmp}/river_2.6flash.mp4"
ff("-ss", 4.85, "-t", 1.13, "-i", LAND("S12"), "-an", "-filter_complex", f"[0]fps={FPS},setpts=3.2*(PTS-STARTPTS),minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,split[a][b];[b]reverse[r];"
   f"[a][r]concat=n=2,settb=1/{FPS},setpts=N,scale=3840:2160:flags=lanczos,zoompan=z='1+0.06*on/156':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS},setsar=1[v]", "-map", "[v]", "-c:v", "libx264", "-crf", 8, "-pix_fmt", "yuv420p", RIVER)
# behind the characters: the calm golden river, slowed, playing back and forth, soft and dark
ff("-ss", 4.8, "-t", 1.18, "-i", LAND("S12"), "-an", "-filter_complex", f"[0]fps={FPS},gblur=sigma=5,lutrgb=r=val*0.46:g=val*0.46:b=val*0.56,format=yuv420p,setpts=4*(PTS-STARTPTS),"
   f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,split[a][b];[b]reverse[r];[r][a]concat=n=2,scale={W}:{H}:flags=bicubic,setsar=1[v]", "-map", "[v]", "-c:v", "libx264", "-crf", 8, f"{tmp}/plate.mp4")

F = lambda t: round(t * FPS)
START = [F(s[3]) for s in SEG] + [F(END)]
DIS = [F(s[4]) for s in SEG] + [0]
GLYPH_IN = [2.0 + 0.65 * k for k in range(4)]   # the early forms appear (S12)
GLYPH_NEW = [0.9 + 1.2 * k for k in range(4)]   # they turn into modern characters (S17)
BIG = f"scale={W}:{H}:flags=lanczos+accurate_rnd"
SHARP = ",unsharp=7:7:0.9:3:3:0"


def picture(i):
    n, src, start, _, _, o = SEG[i]
    frames = START[i + 1] - START[i] + DIS[i + 1]; dur = frames / FPS
    if src == "river": src = RIVER
    inp, vf = [], []
    add = lambda *a: (inp.extend(map(str, a)), sum(x == "-i" for x in inp) - 1)[1]
    def push(k, z0, z1, f=frames):  # slow zoom into a still picture, worked out at double size so it glides
        return (f"[{k}]scale=3840:2160:force_original_aspect_ratio=increase:flags=lanczos,crop=3840:2160,"
                f"zoompan=z='{z0}+{z1 - z0}*on/{f}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={f}:s={W}x{H}:fps={FPS},setsar=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p")
    if src == "plate":
        vf.append(f"[{add('-stream_loop', -1, '-t', dur, '-i', f'{tmp}/plate.mp4')}]fps={FPS},setsar=1[v0]")
    elif src == "title":
        add("-f", "lavfi", "-t", dur, "-i", f"color=black:s={W}x{H}:r={FPS}"); t = add("-loop", 1, "-r", FPS, "-t", dur, "-i", f"{tmp}/title.png")
        vf.append(f"[{t}]format=rgba,fade=in:st=0.9:d=1.2:alpha=1,fade=out:st={dur - 1.5}:d=1.2:alpha=1[t];[0][t]overlay[v0]")
    elif src == "murals":
        vf.append(push(add("-i", R + "locations/cave38_musicians.jpg"), 1.28, 1.0) + ",eq=brightness=-0.03:saturation=0.95[v0]")  # from the lute out to both musicians
    elif "zoom" in o:
        vf.append(push(add("-i", src), *o["zoom"]) + f",{o['fx']}[v0]")
    else:
        k = o.get("slow", 1); need = start + dur / k
        if need > length(src) + 0.05 and "hold" not in o: sys.exit(f"{n}: needs {need:.2f} s of a {length(src):.2f} s clip")
        yuv = "scale=out_color_matrix=bt601:out_range=tv,format=yuv420p," if src.endswith(".mkv") else ""  # the cleaned clips are stored as RGB
        slow = f"setpts={k}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1," if k != 1 else ""  # real in-between frames
        fx = o["fx"] + "," if "fx" in o else ""; crop = f"crop={o['crop']}," if "crop" in o else ""
        add("-ss", start, "-t", dur / k + 0.2, "-i", src)
        vf.append(f"[0]setpts=PTS-STARTPTS,{yuv}format=yuv420p,fps={FPS},{slow}tpad=stop_mode=clone:stop_duration=1,setsar=1,{fx}{crop}{BIG}{'' if '2.6flash' in src else SHARP},setsar=1[v0]")
    last = "v0"
    def over(png, chain):
        nonlocal last
        k = add("-loop", 1, "-r", FPS, "-t", dur, "-i", png)
        vf.append(f"[{k}]format=rgba,{chain}[x{k}];[{last}][x{k}]overlay[v{k}]"); last = f"v{k}"
    g = o.get("glyphs")
    if g == "appear":  # dim the river lines so the characters read clearly
        k = add("-f", "lavfi", "-t", dur, "-i", f"color=0x000510:s={W}x{H}:r={FPS}")
        vf.append(f"[{k}]format=rgba,colorchannelmixer=aa=0.68,fade=in:st=1.5:d=1.5:alpha=1[dim];[{last}][dim]overlay[vd]"); last = "vd"
    for k in range(4 if g else 0):
        if g == "appear": over(f"{tmp}/old{k}.png", f"fade=in:st={GLYPH_IN[k]}:d=0.8:alpha=1")
        if g == "hold": over(f"{tmp}/old{k}.png", "null")
        if g == "modern": over(f"{tmp}/old{k}.png", f"fade=out:st={GLYPH_NEW[k]}:d=0.8:alpha=1"); over(f"{tmp}/new{k}.png", f"fade=in:st={GLYPH_NEW[k] + 0.15}:d=0.8:alpha=1")
    if g in ("hold", "modern"): vf.append(f"[{last}]eq=gamma='1+0.13*sin(2*PI*t/3.4)':eval=frame[vb]"); last = "vb"  # the gold breathes
    f = f"{tmp}/{n}.mov"
    vf.append(f"[{last}]format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[vout]")
    ff(*inp, "-filter_complex", ";".join(vf), "-map", "[vout]", "-frames:v", frames, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", 10, *TAGS, f)
    return f


def film(pics):
    inp, fc, last = [], [], "p0"
    for i, p in enumerate(pics): inp += ["-i", p]; fc.append(f"[{i}:v]settb=1/{FPS},setpts=N,fps={FPS}[p{i}]")
    runs = [[0]]  # clean cuts are joined first, then the runs dissolve into each other at their place on the timeline
    for i in range(1, len(pics)): runs.append([i]) if DIS[i] else runs[-1].append(i)
    for g in runs:
        a = f"p{g[0]}"
        if len(g) > 1: a = f"r{g[0]}"; fc.append("".join(f"[p{i}]" for i in g) + f"concat=n={len(g)}:v=1,settb=1/{FPS},setpts=N,fps={FPS}[{a}]")
        if g[0]: fc.append(f"[{last}][{a}]xfade=duration={DIS[g[0]] / FPS}:offset={START[g[0]] / FPS}[j{g[0]}]"); a = f"j{g[0]}"
        last = a
    # one finishing look over everything
    fc.append(f"[{last}]eq=contrast=1.03:saturation=0.95,colorbalance=bs=0.025:rh=0.02:bh=-0.02,vignette=PI/6,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]")
    ff(*inp, "-i", SOUND, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{len(pics)}:a", "-frames:v", START[-1], "-r", FPS,
       "-c:v", "libx264", "-preset", "medium", "-crf", 16, *TAGS, "-c:a", "aac", "-b:a", "256k", "-t", END, "-movflags", "+faststart", out)


with ThreadPoolExecutor(5) as ex: pics = list(ex.map(picture, range(len(SEG))))
film(pics)
print(tmp); print("  ".join(f"{int(s[3] // 60)}:{s[3] % 60:04.1f} {s[0]}" for s in SEG)); print(f"{out}  {END} s")
