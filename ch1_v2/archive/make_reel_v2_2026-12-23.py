"""Build the Chapter 1 rough cut from clips/, locations/ and glyphs/.

usage: python3 make_reel_v2.py cuts/ch1_v2_rough_v1.mp4
Each segment: (name, video source, video in-point, length, options). Times are seconds.
options: fx = extra video filter, speed = slow-down factor, a = [(clip, from, to), ...] dialogue taken from other places,
         gain = clip audio gain in dB, sub = [(text, from, to), ...], fin / fout = fade from / to black,
         narr = narration file in narration/ (mixed in at narr_at if it exists, clip audio lowered under it).
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

R = os.path.dirname(os.path.abspath(__file__)) + "/"
W, H, FPS = 1280, 720, 30
C = lambda s, t=1: f"{R}clips/{s}_seedance2.5_t{t}.mp4"
NAVY = "selectivecolor=blacks=0.09 0 -0.05 0"
S14, S16, S19 = C("S14"), C("S16"), C("S19")

SEG = [
    # Scene 1
    ("S01", C("S01"), 0, 3.4, dict(fx="drawbox=c=black:t=fill:enable='gte(t,1.95)'")),
    ("S02", C("S02"), 0, 8.0, dict(fx="huesaturation=colors=c+g:hue=25:saturation=-0.55:intensity=-0.35:strength=4", narr="S02", narr_at=0.5,
        sub=[("万物之中，水最先醒来。", 0.5, 3.2), ("一滴水从九天之上落下，坠向干涸的荒原。", 3.4, 7.7)])),
    ("S03", C("S03"), 0.3, 5.6, dict(narr="S03", narr_at=0.4, sub=[("那一声回响，便是山河的第一次心跳。", 0.5, 5.3)])),
    ("S04", C("S04"), 1.3, 2.5, dict()),
    ("S05", C("S05", 2), 1.05, 4.6, dict(gain=6, sub=[("爷爷，是山河在说话吗？", 0.35, 4.4)])),
    ("S06", C("S06"), 0.3, 6.7, dict(fx="huesaturation=colors=r+y:saturation=0.6:intensity=0.8:strength=6", fout=0.3, narr="S06", narr_at=0.3,
        sub=[("不，孩子。", 0.35, 1.7), ("那是大地敲响的鼓声，正在唤醒沉睡已久的古老力量。", 1.9, 6.4)])),
    # Scene 2
    ("S07", C("S07"), 0, 3.7, dict(fin=0.3, narr="S07", narr_at=0.4, sub=[("鼓声唤醒了山川。", 0.5, 3.4)])),
    ("S08", C("S08", 2), 0, 6.6, dict(narr="S08", narr_at=0.2, sub=[("冰雪消融，涓涓细流汇聚成奔腾的大河，", 0.3, 3.0), ("千百年来流淌在华夏文明的血脉之中。", 3.1, 6.4)])),
    ("S09", C("S09", 2), 0.6, 2.9, dict()),
    ("S10", C("S10"), 1.2, 6.2, dict(narr="S10", narr_at=0.2, sub=[("它温柔时，如春风拂面；", 0.3, 2.45), ("奔腾时，滋养万物。", 2.6, 5.8)])),
    ("S11", C("S11"), 0.5, 2.6, dict(fout=0.3)),
    # Scene 3
    ("S12", C("S12", 3), 0, 4.6, dict(fin=0.3, glyphs="appear")),
    ("S13", C("S13"), 2.8, 4.1, dict(gain=4.7, fx=NAVY, sub=[("爷爷，这些字好像一幅幅画！", 1.0, 3.9)])),
    ("S14a", S14, 2.7, 2.3, dict(gain=1, sub=[("这是汉字。", 0.4, 2.1)])),
    ("S14b", "plate", 0, 3.2, dict(glyphs="hold", gain=1, a=[(S14, 5.95, 9.15)], sub=[("我们的祖先把山川日月、天地万物写进文字里。", 0.1, 3.1)])),
    ("S14c", S14, 9.6, 2.45, dict(gain=1, sub=[("一笔一画，记录着千年的故事。", 0.1, 2.35)])),
    ("S15", C("S15"), 1.05, 4.5, dict(gain=6.5, sub=[("那我学会汉字，就能读懂这些故事吗？", 0.3, 4.3)])),
    ("S16", S16, 0.95, 1.65, dict(gain=1, fx=NAVY, sub=[("当然！", 0.2, 1.55)])),
    ("S17", "plate", 0, 5.3, dict(glyphs="modern", fout=0.3, gain=1, a=[(S16, 3.95, 5.65), (S16, 6.15, 8.2), (S16, 8.55, 9.75)],
        sub=[("读懂汉字，就能走近我们的历史，", 0.1, 3.6), ("找到我们的根。", 3.7, 5.0)])),
    # Scene 4
    ("S18", C("S18"), 0.9, 3.6, dict(fin=0.3)),
    ("S19a", S19, 0.5, 3.3, dict(gain=5.3, sub=[("Alice，循着江河奔流的方向，", 0.2, 3.2)])),
    ("S19b", C("S20", 2), 0, 3.45, dict(speed=1.9, a=[(S19, 4.6, 8.05)], gain=5.3, sub=[("聆听古老的鼓声与悠远的旋律。", 0.1, 3.35)])),
    ("S19c", S19, 9.25, 3.65, dict(gain=5.3, sub=[("它们诉说着我们的来处，承载着祖先的记忆。", 0.1, 3.5)])),
    ("S20", C("S20", 2), 2.65, 3.4, dict(gain=3.7, sub=[("爷爷，那是什么地方？", 0.25, 2.2), ("我们可以去看看吗？", 2.35, 3.3)])),
    ("S21", C("S21", 2), 0, 4.5, dict(narr="S21", narr_at=0.25, sub=[("那是天山南麓的克孜尔石窟。", 0.35, 4.3)])),
    ("S21B", "murals", 0, 6.6, dict(narr="S21B", narr_at=0.1, a=[(C("S21", 2), 0, 6.0)], sub=[("听！千年丝路的古老乐音，", 0.2, 3.15), ("正穿越悠悠岁月，向我们传来。", 3.25, 6.35)])),
    ("S22", C("S22"), 0.75, 4.3, dict(fout=0.4)),
    # Transition
    ("S23", C("S23", 3), 2.0, 6.0, dict(fin=0.2, fout=0.35)),
    ("S24", "title", 0, 4.6, dict(a=[(C("S23", 3), 5.0, 8.05)], tail=2.6, gain=-3)),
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
        vf.append(push(a, 0.35, round(3.2 * FPS)).replace("increase,crop=2560:1440,", "increase,crop=2560:1440:0:0,").replace("y='ih/2-ih/zoom/2'", "y='0'") + "[m0];" + push(b, 0.12, round(4.4 * FPS)) + f"[m1];[m0][m1]xfade=duration=0.8:offset=2.4,eq=brightness=-0.03:saturation=0.95,vignette=PI/4.5[v0]")
    else:
        i = add("-ss", start, "-t", dur / o.get("speed", 1) + 0.2, "-i", src)
        vf.append(f"[{i}]setpts={o.get('speed', 1)}*(PTS-STARTPTS),scale={W}:{H},fps={FPS},setsar=1{',' + o['fx'] if 'fx' in o else ''}[v0]")
    last = "v0"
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
                t = 0.7 + 0.85 * k
                over(f"{tmp}/old{k}.png", f"fade=out:st={t}:d=0.7:alpha=1"); over(f"{tmp}/new{k}.png", f"fade=in:st={t + 0.15}:d=0.7:alpha=1")
    fades = [f"fade=in:st=0:d={o['fin']}"] if "fin" in o else []
    if "fout" in o: fades.append(f"fade=out:st={dur - o['fout']}:d={o['fout']}")
    if fades: vf.append(f"[{last}]{','.join(fades)}[vf]"); last = "vf"
    for k, (_, t0, t1) in enumerate(o.get("sub", [])):
        over(f"{tmp}/{n}_s{k}.png", f"fade=in:st={t0}:d=0.12:alpha=1,fade=out:st={t1 - 0.12}:d=0.12:alpha=1")
    vf.append(f"[{last}]format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[vout]"); last = "vout"  # same tags on every part, or the join shifts the blacks
    # audio
    parts = o.get("a") or ([(src, start, start + dur)] if src.endswith(".mp4") else [])
    if parts:
        labs = ""
        for q, (f, t0, t1) in enumerate(parts):
            k = add("-ss", t0, "-t", t1 - t0, "-vn", "-i", f)
            vf.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,afade=in:d=0.05,afade=out:st={t1 - t0 - 0.05}:d=0.05[p{q}]"); labs += f"[p{q}]"
        vf.append(f"{labs}concat=n={len(parts)}:v=0:a=1,volume={o.get('gain', 0)}dB{',afade=out:st=0.4:d=%s' % o['tail'] if 'tail' in o else ''}[amb]")
    else:
        vf.append("anullsrc=r=48000:cl=stereo[amb]")
    nar = f"{R}narration/{o.get('narr')}.wav"
    if "narr" in o and os.path.exists(nar):
        k = add("-i", nar); d = int(o.get("narr_at", 0.4) * 1000)
        vf.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={d}:all=1[nr];[amb]volume=-8dB[am];[am][nr]amix=inputs=2:normalize=0:duration=longest[mix]")
    else:
        vf.append("[amb]anull[mix]")
    vf.append(f"[mix]apad,atrim=0:{dur},afade=in:d=0.06,afade=out:st={dur - 0.06}:d=0.06[aout]")
    out = f"{tmp}/{n}.mov"
    ff(*inp, "-filter_complex", ";".join(vf), "-map", f"[{last}]", "-map", "[aout]", "-frames:v", frames, "-t", dur, "-c:v", "libx264", "-preset", "veryfast", "-crf", 16, "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "pcm_s16le", out)
    return out


with ThreadPoolExecutor(5) as ex:
    parts = list(ex.map(build, SEG))
open(f"{tmp}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
out = os.path.join(R, sys.argv[1]); os.makedirs(os.path.dirname(out), exist_ok=True)
if os.path.exists(out): sys.exit(f"{out} exists; pick a new version name")
ff("-f", "concat", "-safe", 0, "-i", f"{tmp}/list.txt", "-c:v", "libx264", "-preset", "medium", "-crf", 18, "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-af", "alimiter=limit=0.9", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
t = 0
for n, _, _, d, _ in SEG:
    print(f"{int(t // 60)}:{t % 60:04.1f} {n}", end="  "); t += round(d * FPS) / FPS
print(f"\n{out}  {t:.1f} s")
