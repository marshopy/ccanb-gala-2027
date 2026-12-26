"""Build the Chapter 1 film as one continuous piece from clips/, narration/, locations/ and glyphs/.

usage: python3 make_reel_v2.py cuts/ch1_v2_film_v4.mp4 [--no-score]
Everything sits on one timeline in seconds: pictures dissolve into each other, voices run across the picture changes,
and one quiet bed (score_bed.c: wind, low pad, plucked notes, soft drum) runs under the whole film.
Older builders: archive/make_reel_v2_2026-12-23.py (rough v1, v2), archive/make_reel_v2_2026-12-24.py (full v3).
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

R = os.path.dirname(os.path.abspath(__file__)) + "/"
out = os.path.join(R, sys.argv[1])
if os.path.exists(out): sys.exit(f"{out} exists; pick a new version name")
os.makedirs(os.path.dirname(out), exist_ok=True)
W, H, FPS = 1280, 720, 24  # Dreamina clips are 24 fps
GP = 0.87                  # Grandpa's speaking pace: 1 = as recorded, lower = slower
SG = 1 / GP                # picture slow-down that keeps his lips in sync
C = lambda s, t=1: f"{R}clips/{s}_seedance2.5_t{t}.mp4"
S05, S13, S14, S15, S16, S19, S20, S21 = C("S05", 2), C("S13"), C("S14"), C("S15"), C("S16"), C("S19"), C("S20", 2), C("S21", 2)
NAVY = "selectivecolor=blacks=0.09 0 -0.05 0"
DAY = "curves=all='0/0 0.5/0.44 1/0.86'"

# --- voices: name -> (file, from, to, starts at, pace, gain dB)
A19 = 97.75  # where the S19 recording sits on the timeline
VOICE = {
    "N02": ("S02", 2.9), "N03": ("S03", 11.5), "N06": ("S06", 24.85), "N07": ("S07", 32.5), "N08": ("S08", 36.6),
    "N10": ("S10", 44.4), "N21": ("S21", 116.05), "N21B": ("S21B", 121.25),
}
VOICE = {k: (f"{R}narration/{f}.wav", 0, 99, t, GP, -1.5) for k, (f, t) in VOICE.items()}
VOICE |= {
    "D05": (S05, 0.4, 6.0, 19.5, 1, 6), "D13": (S13, 1.0, 7.0, 60.9, 1, 4.7), "D14": (S14, 2.2, 12.02, 66.65, GP, 1.5),
    "D15": (S15, 0.8, 6.05, 77.8, 1, 6.5), "D16": (S16, 0.7, 10.02, 82.6, GP, 1.5), "D19": (S19, 0, 13.02, A19, GP, 5.3),
    "D20": (S20, 2.6, 6.05, 112.35, 1, 3.7),
}
at = lambda v, w: VOICE[v][3] + (w - VOICE[v][1]) / VOICE[v][4]  # recording time -> film time

# --- pictures: (name, source, in-point, starts at, dissolve-in, options)
SEG = [
    ("S01", C("S01"), 0, 0, 0, dict(fx="drawbox=c=black:t=fill:enable='gte(t,1.95)'", amb=0)),
    ("S02", C("S02"), 0, 3.2, 0.8, dict(slow=1.15, fx="huesaturation=colors=c+g:hue=25:saturation=-0.55:intensity=-0.35:strength=4", amb=-10)),
    ("S03", C("S03"), 0, 9.9, 1.4, dict(amb=-10)),
    ("S04", C("S04"), 0, 16.2, 0, dict(amb=-3)),
    ("S05", S05, 0.4, 19.5, 0, {}),
    ("S06", C("S06"), 0, 24.45, 0.7, dict(slow=1.2, fx="huesaturation=colors=r+y:saturation=0.6:intensity=0.8:strength=6", amb=-5)),
    ("S07a", C("S07"), 0, 31.2, 1.6, dict(slow=2, amb=-10)),
    ("S07b", C("S07"), 2.05, 34.1, 0.8, dict(slow=1.25, amb=-7)),
    ("S08", C("S08", 2), 0, 37.2, 1.2, dict(fx=DAY, amb=-9)),
    ("S09", C("S09", 2), 0, 43.0, 1.2, dict(slow=1.25, fx=DAY, amb=-9)),
    ("S10", C("S10"), 0, 46.2, 1.4, dict(amb=-9)),
    ("S11", C("S11"), 0, 53.1, 0, dict(amb=-9)),
    ("S12", C("S12", 3), 0, 55.4, 1.5, dict(slow=1.3, glyphs="appear", amb=-7)),
    ("S13", S13, 1.0, 60.9, 1.0, dict(fx=NAVY)),
    ("S14a", S14, 2.2, 66.65, 0, dict(slow=SG, fx=NAVY)),
    ("S14b", "plate", 0, 66.65 + 3.15 * SG, 0.6, dict(glyphs="hold")),
    ("S14c", S14, 9.3, 66.65 + 7.1 * SG, 0.5, dict(slow=SG, fx=NAVY)),
    ("S15", S15, 0.8, 77.8, 0, {}),
    ("S16", S16, 0.7, 82.6, 0, dict(slow=SG, fx=NAVY + ",colorbalance=rm=0.04:bm=-0.03")),
    ("S17", "plate", 0, 82.6 + 2.6 * SG, 0.7, dict(glyphs="modern")),
    ("S18", C("S18"), 0, 92.9, 1.6, dict(slow=1.15, amb=-9)),
    ("S18b", S20, 0, 97.3, 1.0, dict(slow=2.2)),
    ("S19a", S19, 1.3, A19 + 1.3 * SG, 0, dict(slow=SG)),
    ("S19b", S20, 1.02, A19 + 4.55 * SG, 0, dict(slow=2.85)),
    ("S19c", S19, 8.2, A19 + 8.2 * SG, 0, dict(slow=SG)),
    ("S20", S20, 2.6, 112.35, 0, {}),
    ("S21", S21, 0, 115.2, 0.6, dict(slow=1.2, amb=-8)),
    ("S21B", "murals", 0, 120.95, 1.3, {}),
    ("S22", C("S22"), 0, 127.35, 1.4, dict(slow=1.25, amb=-8)),
    ("S23", C("S23", 3), 1.3, 132.25, 1.2, dict(amb=-4)),
    ("S24", "title", 0, 137.75, 1.2, {}),
]
END = 144.0
T = {n: t for n, _, _, t, _, _ in SEG}

# --- subtitles: (text, voice, first word, last word) in recording time
SUB = json.load(open(R + "subtitles.json"))

tmp = tempfile.mkdtemp()
ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
length = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
TAGS = ["-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
GOLD, GLOW = [1, 0.84, 0.48, 1], [1, 0.55, 0.12, 0.9]
XS, GY = [230, 503, 777, 1050], 370

# --- text and character images
jobs = [dict(out=f"{tmp}/sub{k}.png", w=W, h=H, items=[dict(text=s[0], font="PingFangSC-Semibold", size=34, color=[1, 1, 1, 1], x=W / 2, y=655, stroke=14)]) for k, s in enumerate(SUB)]
for i, ch in enumerate("山水日月"):
    jobs.append(dict(out=f"{tmp}/new{i}.png", w=W, h=H, items=[dict(text=ch, font="STKaitiSC-Regular", size=210, color=GOLD, x=XS[i], y=GY, glow=GLOW, blur=22)]))
jobs.append(dict(out=f"{tmp}/title.png", w=W, h=H, items=[
    dict(text="第一章：溯源", font="STSongti-SC-Bold", size=96, color=[0.97, 0.85, 0.56, 1], x=W / 2, y=310, spacing=10, blur=20, glow=[0.9, 0.5, 0.1, 0.8]),
    dict(text="Chapter One: Roots of Our Heritage", font="Baskerville", size=46, color=[0.97, 0.89, 0.72, 1], x=W / 2, y=425, blur=10)]))
json.dump(jobs, open(f"{tmp}/jobs.json", "w"), ensure_ascii=False)
subprocess.run(["osascript", "-l", "JavaScript", R + "render_text.js", f"{tmp}/jobs.json"], check=True, stdout=subprocess.DEVNULL)
for i, g in enumerate(("shan", "shui", "ri", "yue")):  # oracle-bone forms, tinted gold with a glow
    ff("-f", "lavfi", "-i", f"color=black@0:s={W}x{H},format=rgba", "-i", f"{R}glyphs/{g}_oracle.png", "-filter_complex",
       f"[1]format=rgba,scale=190:190:force_original_aspect_ratio=decrease,lutrgb=r=255:g=214:b=122[g];[0][g]overlay={XS[i]}-w/2:{GY}-h/2:format=auto,split[a][b];"
       f"[b]lutrgb=r=255:g=140:b=30,gblur=sigma=12[c];[c][a]overlay=format=auto", "-frames:v", 1, f"{tmp}/old{i}.png")
ff("-ss", 4.9, "-i", C("S12", 3), "-frames:v", 1, f"{tmp}/plate.png")

F = lambda t: round(t * FPS)
START = [F(s[3]) for s in SEG] + [F(END)]
DIS = [F(s[4]) for s in SEG] + [0]
GLYPH_IN = [2.0 + 0.65 * k for k in range(4)]   # the early forms appear (S12)
GLYPH_NEW = [0.9 + 1.2 * k for k in range(4)]   # they turn into modern characters (S17)


def picture(i):
    n, src, start, _, _, o = SEG[i]
    frames = START[i + 1] - START[i] + DIS[i + 1]; dur = frames / FPS
    inp, vf = [], []
    add = lambda *a: (inp.extend(map(str, a)), sum(x == "-i" for x in inp) - 1)[1]
    push = lambda k, z, f=frames: f"[{k}]scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,zoompan=z='1+{z}*on/{f}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={f}:s={W}x{H}:fps={FPS},setsar=1"
    if src == "plate":
        vf.append(push(add("-i", f"{tmp}/plate.png"), 0.05) + ",gblur=sigma=5,lutrgb=r=val*0.38:g=val*0.38:b=val*0.5[v0]")
    elif src == "title":
        add("-f", "lavfi", "-t", dur, "-i", f"color=black:s={W}x{H}:r={FPS}"); t = add("-loop", 1, "-r", FPS, "-t", dur, "-i", f"{tmp}/title.png")
        vf.append(f"[{t}]format=rgba,fade=in:st=0.9:d=1.2:alpha=1,fade=out:st={dur - 1.5}:d=1.2:alpha=1[t];[0][t]overlay[v0]")
    elif src == "murals":
        a, b = add("-i", R + "locations/cave38_main_hall.jpg"), add("-i", R + "locations/cave38_musicians.jpg")
        vf.append(push(a, 0.35, F(3.8)).replace("increase,crop=2560:1440,", "increase,crop=2560:1440:0:0,").replace("y='ih/2-ih/zoom/2'", "y='0'") + "[m0];" + push(b, 0.12, F(dur - 2.4)) + "[m1];[m0][m1]xfade=duration=1.2:offset=2.5,eq=brightness=-0.03:saturation=0.95[v0]")
    else:
        k = o.get("slow", 1); need = start + dur / k
        if need > length(src) + 0.05: sys.exit(f"{n}: needs {need:.2f} s of a {length(src):.2f} s clip")
        slow = f"setpts={k}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1," if k != 1 else ""  # real in-between frames
        add("-ss", start, "-t", dur / k + 0.2, "-i", src)
        vf.append(f"[0]setpts=PTS-STARTPTS,scale={W}:{H},fps={FPS},{slow}tpad=stop_mode=clone:stop_duration=1,setsar=1{',' + o['fx'] if 'fx' in o else ''}[v0]")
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
    f = f"{tmp}/{n}.mov"
    vf.append(f"[{last}]format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[vout]")
    ff(*inp, "-filter_complex", ";".join(vf), "-map", "[vout]", "-frames:v", frames, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, *TAGS, f)
    return f


ST = "aresample=48000,aformat=channel_layouts=stereo"


def voice(k):  # every line gets the same clean-up; narration is brightened to match his on-camera voice
    f, a, b, t, pace, g = VOICE[k]; b = min(b, length(f)); d = (b - a) / pace
    nar = "afftdn=nr=10:nf=-40,agate=threshold=0.012:ratio=1.6:attack=5:release=350,treble=g=4:f=3800,bass=g=1.5:f=130," if k[0] == "N" else "afftdn=nr=8:nf=-50,"
    ff("-ss", a, "-t", b - a, "-i", f, "-vn", "-af", f"{ST},highpass=f=70,{nar}atempo={pace},volume={g}dB,afade=in:d=0.12,afade=out:st={d - 0.25}:d=0.25", f"{tmp}/{k}.wav")
    return f"{tmp}/{k}.wav", t


def ambience(i):  # the clip's own sound, low, swelling in and out over the dissolves
    n, src, start, _, _, o = SEG[i]
    if "amb" not in o: return None
    k = o.get("slow", 1); d = (START[i + 1] - START[i] + DIS[i + 1]) / FPS; fi, fo = max(0.1 if i == 0 else 0.8, DIS[i] / FPS), max(0.8, DIS[i + 1] / FPS)
    curve = ",volume='if(lt(t,3),1,0.2+0.3*min(t-3,1))':eval=frame" if n == "S18" else ""  # soften the sudden gust
    ff("-ss", start, "-t", d / k, "-i", src, "-vn", "-af", f"{ST},atempo={1 / k},volume={o['amb']}dB{curve},afade=in:d={fi},afade=out:st={d - fo}:d={fo}", f"{tmp}/{n}_amb.wav")
    return f"{tmp}/{n}_amb.wav", START[i] / FPS


def score(_):  # one bed for the whole film; the same four notes return with the characters, the mist, the walk and the title
    cue = []
    for x in [(0, .25, 0, .3), (3, .5, .6, .4), (12, .5, .75, .5), (24, .45, .7, .5), (32, .5, .85, .7), (44, .5, 1, .9), (55, .4, .8, .7), (62, .3, .65, .6), (78, .3, .6, .6), (88, .3, .85, .9),
              (95, .5, .9, .8), (104, .4, .65, .6), (113, .45, .8, .7), (122, .3, 1, .9), (129, .5, 1.15, 1), (136, .5, 1.7, 1.3), (138.5, .3, 1.1, .8), (END - .3, 0, 0, .3), (END + 1, 0, 0, .3)]:
        cue.append("level %g %g %g %g" % x)
    chords = [(1.5, 24, "38 45 50"), (24, 37, "38 45 50 57"), (37, 46, "43 50 55 59"), (46, 55, "40 47 55 59"), (55, 66, "38 45 54 57"), (66, 78, "43 50 57 59"), (78, 85, "40 47 55"),
              (85, 97, "43 50 55 62"), (97, 112, "38 45 50 57"), (112, 121, "40 47 55 59"), (121, 130, "43 50 59 62"), (130, 137.6, "45 52 57 64"), (137.6, END - 2, "38 45 50 57 62")]
    cue += [f"chord {a} {b} {len(m.split())} {m}" for a, b, m in chords]
    motif = [62, 67, 69, 74]
    notes = [(9.6, 62, .30), (10.4, 57, .22), (18.6, 64, .2), (31.6, 62, .3), (32.0, 69, .22), (40.0, 67, .2), (43.3, 62, .3), (43.8, 67, .28), (44.2, 71, .24), (51.2, 69, .28), (51.9, 67, .24), (52.7, 62, .28), (54.4, 57, .24)]
    notes += [(T["S12"] + GLYPH_IN[k] + .15, motif[k], .42) for k in range(4)] + [(T["S17"] + GLYPH_NEW[k] + .2, motif[k], .3) for k in range(4)] + [(T["S17"] + GLYPH_NEW[k] + .2, motif[k] - 12, .22) for k in range(4)]
    notes += [(94.6, 62, .3), (95.2, 67, .3), (95.8, 69, .3), (96.6, 74, .32), (101.6, 57, .2), (106.2, 62, .2), (114.9, 67, .22)]
    lute = [74, 71, 69, 67, 69, 71, 74, 76, 74, 71, 69, 67, 64, 67, 69, 71, 74, 79, 76, 74]  # the painted musicians start to play
    notes += [(121.9 + .36 * k, m, .26 + .06 * (k % 4 == 0)) for k, m in enumerate(lute)] + [(129.6, 62, .32), (130.3, 67, .32), (131.0, 69, .32), (131.8, 74, .34)]
    notes += [(138.4, 50, .4), (138.45, 62, .4), (138.9, 67, .34), (139.4, 69, .34), (140.0, 74, .38)]
    cue += [f"note {t:.3f} {m} {v} {(-.3, .15, .3, -.1)[k % 4]}" for k, (t, m, v) in enumerate(notes)]
    beats = [(x, v) for x, v in [(13.2, .2), (15.1, .24), (30.4, .2), (32.3, .3), (34.2, .26), (36.1, .22), (38.2, .18), (40.3, .16), (42.4, .14), (127.6, .16), (129.4, .2), (131.0, .26), (132.4, .3)]]
    cue += [f"drum {t + d:.3f} {v * m:.3f}" for t, v in beats for d, m in ((0, 1), (.34, .6))]  # a heartbeat: two soft hits
    cue += [f"drum {133.4 + .62 * k:.3f} {.26 + .03 * k:.3f}" for k in range(7)] + ["drum 138.3 0.75"]
    open(f"{tmp}/cues.txt", "w").write("\n".join(cue) + "\n")
    ff_c = subprocess.run(["clang", "-O3", "-ffast-math", "-w", "-o", f"{tmp}/bed", R + "score_bed.c", "-lm"], check=True)
    subprocess.run([f"{tmp}/bed", f"{tmp}/cues.txt", f"{tmp}/bed", str(END)], check=True)


with ThreadPoolExecutor(7) as ex:
    pics = [ex.submit(picture, i) for i in range(len(SEG))]; vs = [ex.submit(voice, k) for k in VOICE]
    am = [ex.submit(ambience, i) for i in range(len(SEG))]; sc = ex.submit(score, 0)
    pics, vs, am = [p.result() for p in pics], [v.result() for v in vs], [a.result() for a in am if a.result()]; sc.result()


def sound():
    inp, fc = [], []
    def bus(items, name):
        labs = ""
        for f, t in items:
            i = len(inp) // 2; inp.extend(["-i", f]); fc.append(f"[{i}:a]{ST},adelay={round(t * 1000)}:all=1[b{i}]"); labs += f"[b{i}]"
        fc.append(f"{labs}amix=inputs={len(items)}:normalize=0:dropout_transition=0,apad,atrim=0:{END}[{name}]")
    bus(vs, "voice"); bus(am, "amb")
    n = len(inp) // 2
    for x in ("wind", "pad", "pluck", "drum", "hall"): inp.extend(["-i", f"{tmp}/bed_{x}.wav"])
    mute = "volume=0," if "--no-score" in sys.argv else ""
    fc.append(f"[{n}:a]volume=-13dB[wi];[{n + 1}:a]{mute}volume=2.5dB[pa];[{n + 2}:a]{mute}volume=-3dB,lowpass=f=5200[pl];[{n + 3}:a]{mute}volume=-7dB[dr]")
    # one shared hall for voices, plucked notes, drum and ambience, so everything sounds like the same place
    fc.append(f"[{n + 4}:a]asplit=2[h1][h2]")
    fc.append("[voice]asplit=3[v1][v2][key];[v2]highpass=f=250,lowpass=f=5000[v3];[v3][h1]afir=dry=1:wet=1:irnorm=1,volume=-13dB[vr]")
    fc.append("[pl][dr]amix=inputs=2:normalize=0[pd];[pd]asplit=2[p1][p2];[p2][h2]afir=dry=1:wet=1:irnorm=1,volume=-5dB[pr]")
    fc.append("[amb][wi][pa][p1][pr]amix=inputs=5:normalize=0:dropout_transition=0[bed];[bed][key]sidechaincompress=threshold=0.03:ratio=2.2:attack=120:release=900[bd]")
    fc.append(f"[bd][v1][vr]amix=inputs=3:normalize=0:dropout_transition=0,volume=2dB,alimiter=limit=0.85:level=0,apad,atrim=0:{END}[a]")
    ff(*inp, "-filter_complex", ";".join(fc), "-map", "[a]", f"{tmp}/mix.wav")


def film():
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
    fc.append(f"[{last}]eq=contrast=1.03:saturation=0.95,colorbalance=bs=0.025:rh=0.02:bh=-0.02,vignette=PI/6[g]"); last = "g"
    n = len(pics)
    for k, (_, v, a, b) in enumerate(SUB):
        t0, t1 = at(v, a) - 0.1, at(v, b) + 0.35
        if k + 1 < len(SUB): t1 = min(t1, at(SUB[k + 1][1], SUB[k + 1][2]) - 0.15)
        for i in range(1, len(SEG)):  # don't let a finished line hang over a clean cut
            if not DIS[i] and at(v, b) - 0.2 <= START[i] / FPS < t1: t1 = START[i] / FPS
        d = t1 - t0; inp += ["-loop", 1, "-r", FPS, "-t", d, "-i", f"{tmp}/sub{k}.png"]
        fc.append(f"[{n + k}]format=rgba,fade=in:d=0.25:alpha=1,fade=out:st={d - 0.25}:d=0.25:alpha=1,setpts=PTS+{t0}/TB[t{k}];[{last}][t{k}]overlay=eof_action=pass[o{k}]"); last = f"o{k}"
    fc.append(f"[{last}]format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]")
    ff(*inp, "-filter_complex", ";".join(fc), "-map", "[v]", "-frames:v", START[-1], "-r", FPS, "-c:v", "libx264", "-preset", "fast", "-crf", 16, *TAGS, f"{tmp}/film.mp4")


with ThreadPoolExecutor(2) as ex: [x.result() for x in (ex.submit(sound), ex.submit(film))]
ff("-i", f"{tmp}/film.mp4", "-i", f"{tmp}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", out)
json.dump({"cuts": [[SEG[i][0], START[i], DIS[i]] for i in range(len(SEG))], "tmp": tmp}, open(f"{tmp}/info.json", "w"))
print(tmp); print("  ".join(f"{int(s[3] // 60)}:{s[3] % 60:04.1f} {s[0]}" for s in SEG)); print(f"{out}  {END} s")
