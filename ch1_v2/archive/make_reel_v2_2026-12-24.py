"""Build the Chapter 1 cut from clips/, locations/ and glyphs/.

usage: python3 make_reel_v2.py cuts/ch1_v2_full_v3.mp4
Each segment: (name, video source, video in-point, length, options). Times are seconds.
options: slow = picture and its own sound slowed together, speed = picture only, fx = extra video filter,
         a = [(clip, from, to), ...] dialogue taken from other places (played at Grandpa's pace GP, starts at a_at, may run on
         under the next segments), quiet = no clip sound here (an earlier segment's sound is still running), vol = volume curve,
         ain / aout = sound fade-in / fade-out length, gain = clip audio gain in dB, sub = [(text, from, to), ...], fin / fout = fade from / to black,
         under = (clip, in-point, slow, length): previous picture dissolving away on top of this one,
         narr = narration file in narration/ (mixed in at narr_at, clip audio lowered under it).
Every segment's sound runs on for TAIL seconds and fades, so cuts are never chopped.
Older cuts: archive/make_reel_v2_2026-12-23.py built rough_v1 and rough_v2.
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

R = os.path.dirname(os.path.abspath(__file__)) + "/"
W, H, FPS = 1280, 720, 24  # Dreamina clips are 24 fps
GP = 0.87    # Grandpa's speaking pace: 1 = as recorded, lower = slower
TAIL = 0.6
C = lambda s, t=1: f"{R}clips/{s}_seedance2.5_t{t}.mp4"
NAVY = "selectivecolor=blacks=0.09 0 -0.05 0"
S14, S16, S19 = C("S14"), C("S16"), C("S19")

S20, S21 = C("S20", 2), C("S21", 2)
BELL = (S21, 1.9, 6.0)

SEG = [
    # Scene 1
    ("S01", C("S01"), 0, 3.8, dict(fx="drawbox=c=black:t=fill:enable='gte(t,1.95)'")),
    ("S02", C("S02"), 0, 9.2, dict(slow=1.15, fx="huesaturation=colors=c+g:hue=25:saturation=-0.55:intensity=-0.35:strength=4", narr="S02", narr_at=0.8,
        sub=[("万物之中，水最先醒来。", 0.8, 3.9), ("一滴水从九天之上落下，坠向干涸的荒原。", 4.1, 9.0)])),
    ("S03", C("S03"), 0, 7.0, dict(narr="S03", narr_at=0.9, sub=[("那一声回响，便是山河的第一次心跳。", 1.0, 6.6)])),
    ("S04", C("S04"), 0, 4.0, dict()),
    ("S05", C("S05", 2), 0.4, 5.5, dict(gain=6, sub=[("爷爷，是山河在说话吗？", 0.95, 5.05)])),
    ("S06", C("S06"), 0, 8.3, dict(slow=1.2, fx="huesaturation=colors=r+y:saturation=0.6:intensity=0.8:strength=6", fout=0.4, narr="S06", narr_at=0.6,
        sub=[("不，孩子。", 0.65, 2.2), ("那是大地敲响的鼓声，正在唤醒沉睡已久的古老力量。", 2.4, 7.6)])),
    # Scene 2
    ("S07", C("S07"), 0, 6.0, dict(fin=0.3, narr="S07", narr_at=1.0, sub=[("鼓声唤醒了山川。", 1.1, 4.5)])),
    ("S08", C("S08", 2), 0, 8.0, dict(narr="S08", narr_at=0.5, sub=[("冰雪消融，涓涓细流汇聚成奔腾的大河，", 0.6, 3.7), ("千百年来流淌在华夏文明的血脉之中。", 3.85, 7.7)])),
    ("S09", C("S09", 2), 0, 4.0, dict()),
    ("S10", C("S10"), 0, 8.0, dict(narr="S10", narr_at=0.9, sub=[("它温柔时，如春风拂面；", 1.0, 3.5), ("奔腾时，滋养万物。", 3.65, 7.4)])),
    ("S11", C("S11"), 0, 4.0, dict(fout=0.4)),
    # Scene 3
    ("S12", C("S12", 3), 0, 6.0, dict(slow=1.2, fin=0.3, glyphs="appear")),
    ("S13", C("S13"), 0, 7.0, dict(gain=4.7, fx=NAVY, sub=[("爷爷，这些字好像一幅幅画！", 3.8, 6.75)])),
    ("S14a", S14, 1.7, 4.0 / GP, dict(slow=1 / GP, gain=1, a=[(S14, 1.7, 12.0)], aout=0.15, sub=[("这是汉字。", 1.65, 3.85)])),
    ("S14b", "plate", 0, 3.8 / GP, dict(glyphs="hold", quiet=1, sub=[("我们的祖先把山川日月、天地万物写进文字里。", 0.45, 3.95)])),
    ("S14c", S14, 9.5, 2.5 / GP, dict(slow=1 / GP, quiet=1, sub=[("一笔一画，记录着千年的故事。", 0.25, 2.75)])),
    ("S15", C("S15"), 0.3, 5.7, dict(gain=6.5, sub=[("那我学会汉字，就能读懂这些故事吗？", 1.05, 5.1)])),
    ("S16", S16, 0.4, 3.1 / GP, dict(slow=1 / GP, gain=1, fx=NAVY, a=[(S16, 0.4, 10.0)], sub=[("当然！", 0.95, 2.4)])),
    ("S17", "plate", 0, 6.5 / GP, dict(glyphs="modern", fout=0.4, quiet=1, sub=[("读懂汉字，就能走近我们的历史，", 0.6, 5.5), ("找到我们的根。", 5.8, 7.1)])),
    # Scene 4. S18b: Alice hears her name and turns, which leads the picture to Grandpa
    ("S18", C("S18"), 0, 4.3 * 1.15, dict(slow=1.15, fin=0.3, vol="if(lt(t,3),1,0.2+0.3*min(t-3,1))*(1-0.5*clip((t-4.2)/1.4,0,1))")),
    ("S18b", S20, 0, 0.7 + 1.3 / GP, dict(speed=2.2, under=(C("S18"), 4.3, 1.15, 0.85), a=[(S19, 1.5, 2.4), (S19, 0, 13.0)], a_at=0.7 - 0.9 / GP, ain=0.8, aout=0.15, gain=5.3, sub=[("Alice，", 1.5, 2.15)])),
    ("S19a", S19, 1.3, 3.4 / GP, dict(slow=1 / GP, quiet=1, sub=[("循着江河奔流的方向，", 1.3, 3.6)])),
    ("S19b", S20, 1.0, 3.4 / GP, dict(speed=2.4, quiet=1, sub=[("聆听古老的鼓声与悠远的旋律。", 0.15, 3.75)])),
    ("S19c", S19, 8.1, 4.9 / GP, dict(slow=1 / GP, quiet=1, sub=[("它们诉说着我们的来处，承载着祖先的记忆。", 1.45, 5.35)])),
    ("S20", S20, 2.65, 3.4, dict(gain=3.7, sub=[("爷爷，那是什么地方？", 0.25, 2.2), ("我们可以去看看吗？", 2.35, 3.3)])),
    ("S21", S21, 0, 5.9, dict(slow=1.15, narr="S21", narr_at=0.5, sub=[("那是天山南麓的克孜尔石窟。", 0.6, 5.2)])),
    ("S21B", "murals", 0, 8.6, dict(under=(S21, 5.13, 1.15, 0.9), narr="S21B", narr_at=0.7, a=[BELL, BELL], sub=[("听！千年丝路的古老乐音，", 0.8, 4.2), ("正穿越悠悠岁月，向我们传来。", 4.35, 7.95)])),
    ("S22", C("S22"), 0, 5.7, dict(slow=1.15, fout=0.5)),
    # Transition
    ("S23", C("S23", 3), 1.3, 6.7, dict(fin=0.2, fout=0.35)),
    ("S24", "title", 0, 5.6, dict(a=[(C("S23", 3), 5.0, 8.05)], vol="1-clip((t-0.4)/2.6,0,1)", gain=-3)),
]

tmp = tempfile.mkdtemp()
ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
GOLD, GLOW = [1, 0.84, 0.48, 1], [1, 0.55, 0.12, 0.9]
XS, GY = [230, 503, 777, 1050], 370

# --- text and character images
jobs = []
for n, *_, o in SEG:
    for k, (t, _, _) in enumerate(o.get("sub", [])):
        jobs.append(dict(out=f"{tmp}/{n}_s{k}.png", w=W, h=H, items=[dict(text=t, font="PingFangSC-Semibold", size=34, color=[1, 1, 1, 1], x=W / 2, y=655, stroke=14)]))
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


def clip(k):  # at 24 fps; slowed shots get real in-between frames instead of repeated ones
    slow = f"setpts={k}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1," if k != 1 else ""
    return f"setpts=PTS-STARTPTS,scale={W}:{H},fps={FPS},{slow}tpad=stop_mode=clone:stop_duration=1,setsar=1"


def build(seg):
    n, src, start, dur, o = seg
    frames = round(dur * FPS); dur = frames / FPS
    inp, vf = [], []
    add = lambda *a: (inp.extend(map(str, a)), sum(x == "-i" for x in inp) - 1)[1]
    push = lambda k, z, f=frames: f"[{k}]scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,zoompan=z='1+{z}*on/{f}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={f}:s={W}x{H}:fps={FPS},setsar=1"
    if src == "plate":
        vf.append(push(add("-i", f"{tmp}/plate.png"), 0.05) + ",gblur=sigma=5,lutrgb=r=val*0.38:g=val*0.38:b=val*0.5[v0]")
    elif src == "title":
        add("-f", "lavfi", "-t", dur, "-i", f"color=black:s={W}x{H}:r={FPS}"); t = add("-loop", 1, "-r", FPS, "-t", dur, "-i", f"{tmp}/title.png")
        vf.append(f"[{t}]format=rgba,fade=in:st=0.2:d=1:alpha=1,fade=out:st={dur - 1.4}:d=1.1:alpha=1[t];[0][t]overlay[v0]")
    elif src == "murals":
        a, b = add("-i", R + "locations/cave38_main_hall.jpg"), add("-i", R + "locations/cave38_musicians.jpg")
        vf.append(push(a, 0.35, round((dur - 4.7) * FPS)).replace("increase,crop=2560:1440,", "increase,crop=2560:1440:0:0,").replace("y='ih/2-ih/zoom/2'", "y='0'") + "[m0];" + push(b, 0.12, round(5.6 * FPS)) + f"[m1];[m0][m1]xfade=duration=0.8:offset={dur - 5.5},eq=brightness=-0.03:saturation=0.95,vignette=PI/4.5[v0]")
    else:
        k = o.get("slow", o.get("speed", 1))
        i = add("-ss", start, "-t", dur / k + 0.2, "-i", src)
        vf.append(f"[{i}]{clip(k)}{',' + o['fx'] if 'fx' in o else ''}[v0]")
    last = "v0"
    if "under" in o:
        f, t0, k, d = o["under"]; i = add("-ss", t0, "-t", d / k + 0.1, "-i", f)
        vf.append(f"[{i}]{clip(k)},format=yuva420p,fade=out:st=0:d={d}:alpha=1[un];[v0][un]overlay=eof_action=pass[vu]"); last = "vu"
    def over(png, chain):
        nonlocal last
        k = add("-loop", 1, "-r", FPS, "-t", dur, "-i", png); m = f"x{k}"
        vf.append(f"[{k}]format=rgba,{chain}[{m}];[{last}][{m}]overlay[v{k}]"); last = f"v{k}"
    if o.get("glyphs") == "appear":  # dim the river lines so the characters read clearly
        k = add("-f", "lavfi", "-t", dur, "-i", f"color=0x000510:s={W}x{H}:r={FPS}")
        vf.append(f"[{k}]format=rgba,colorchannelmixer=aa=0.68,fade=in:st=1.1:d=1.4:alpha=1[dim];[{last}][dim]overlay[vd]"); last = "vd"
    if g := o.get("glyphs"):
        for k in range(4):
            if g == "appear": over(f"{tmp}/old{k}.png", f"fade=in:st={1.5 + 0.65 * k}:d=0.7:alpha=1")
            if g == "hold": over(f"{tmp}/old{k}.png", "null")
            if g == "modern":
                t = 0.8 + 1.2 * k
                over(f"{tmp}/old{k}.png", f"fade=out:st={t}:d=0.7:alpha=1"); over(f"{tmp}/new{k}.png", f"fade=in:st={t + 0.15}:d=0.7:alpha=1")
    fades = [f"fade=in:st=0:d={o['fin']}"] if "fin" in o else []
    if "fout" in o: fades.append(f"fade=out:st={dur - o['fout']}:d={o['fout']}")
    if fades: vf.append(f"[{last}]{','.join(fades)}[vf]"); last = "vf"
    for k, (_, t0, t1) in enumerate(o.get("sub", [])):
        over(f"{tmp}/{n}_s{k}.png", f"fade=in:st={t0}:d=0.12:alpha=1,fade=out:st={t1 - 0.12}:d=0.12:alpha=1")
    vf.append(f"[{last}]format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[vout]"); last = "vout"  # same tags on every part, or the join shifts the blacks
    out = f"{tmp}/{n}.mov"
    ff(*inp, "-filter_complex", ";".join(vf), "-map", f"[{last}]", "-frames:v", frames, "-c:v", "libx264", "-preset", "veryfast", "-crf", 14, "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out)
    # audio: clip sound and narration as separate files, placed on the timeline in the final mix
    snd, st = [], "aresample=48000,aformat=channel_layouts=stereo"
    k = o.get("slow", 1)
    parts = [] if o.get("quiet") else o.get("a") or [(src, start, start + (dur + TAIL) / k)]
    if parts:
        tempo = GP if "a" in o else 1 / k
        i2, af, length = [], [], 0
        for q, (f, t0, t1) in enumerate(parts):
            t1 = min(t1, float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f])))
            i2 += ["-ss", t0, "-t", t1 - t0, "-vn", "-i", f]; length += (t1 - t0) / tempo
            af.append(f"[{q}:a]{st},afade=in:d=0.03,afade=out:st={t1 - t0 - 0.03}:d=0.03[p{q}]")
        fd = o.get("aout", max(0.15, min(TAIL, length - dur)))  # fade only what lies past the cut
        duck = -8 if "narr" in o else 0
        curve = f",volume='{o['vol']}':eval=frame" if "vol" in o else ""
        af.append("".join(f"[p{q}]" for q in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1,atempo={tempo},volume={o.get('gain', 0) + duck}dB{curve},afade=in:d={o.get('ain', 0.12)},afade=out:st={length - fd}:d={fd}[a]")
        ff(*i2, "-filter_complex", ";".join(af), "-map", "[a]", f"{tmp}/{n}_clip.wav"); snd.append((f"{tmp}/{n}_clip.wav", o.get("a_at", 0)))
    if "narr" in o:
        ff("-i", f"{R}narration/{o['narr']}.wav", "-af", f"{st},atempo={GP}", f"{tmp}/{n}_narr.wav"); snd.append((f"{tmp}/{n}_narr.wav", o["narr_at"]))
    return out, snd


out = os.path.join(R, sys.argv[1]); os.makedirs(os.path.dirname(out), exist_ok=True)
if os.path.exists(out): sys.exit(f"{out} exists; pick a new version name")
with ThreadPoolExecutor(6) as ex:
    built = list(ex.map(build, SEG))
open(f"{tmp}/list.txt", "w").write("".join(f"file '{p}'\n" for p, _ in built))
t, snd = 0, []
for (n, _, _, d, _), (_, ss) in zip(SEG, built):
    print(f"{int(t // 60)}:{t % 60:04.1f} {n} {d:.1f}s", end="  ")
    snd += [(f, t + at) for f, at in ss]; t += round(d * FPS) / FPS
mix = "".join(f"[{i}:a]adelay={round(at * 1000)}:all=1[d{i}];" for i, (_, at) in enumerate(snd, 1))
mix += "".join(f"[d{i}]" for i in range(1, len(snd) + 1)) + f"amix=inputs={len(snd)}:normalize=0:dropout_transition=0,apad,atrim=0:{t},alimiter=limit=0.8:level=0[aout]"
ff("-f", "concat", "-safe", 0, "-i", f"{tmp}/list.txt", *[x for f, _ in snd for x in ("-i", f)], "-filter_complex", mix, "-map", "0:v", "-map", "[aout]", "-r", FPS, "-c:v", "libx264", "-preset", "medium", "-crf", 18, "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
print(f"\n{out}  {t:.1f} s")
