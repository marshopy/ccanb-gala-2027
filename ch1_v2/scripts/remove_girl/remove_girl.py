"""Take the girl out of a stone-pillar shot, using the empty start of S03 as the clean stage.
usage: remove_girl.py <clips folder> <work folder> S03|S10|S22   ->  <work folder>/<shot>_clean720.mkv   (S18 has its own scripts: s18_align.py, then s18_fill.py)"""
import cv2, numpy as np, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
C, O, SHOT = sys.argv[1:4]; W, H, w8, h8 = 1280, 720, 160, 90
cv2.setNumThreads(2); ex = ThreadPoolExecutor(5)
def load(p):
    v = cv2.VideoCapture(p); f = []
    while True:
        ok, x = v.read()
        if not ok: return f
        f.append(x)
# where she (and her lantern) can be: frame -> left, right, top, bottom
BOX = {
    "S03": [(0, 1262, 1280, 150, 560), (13, 1225, 1280, 150, 560), (38, 1095, 1280, 130, 560), (60, 1020, 1280, 130, 560), (86, 890, 1185, 125, 560), (120, 780, 1060, 120, 560), (168, 645, 925, 120, 560)],
    "S10": [(0, 525, 730, 200, 505), (60, 530, 805, 222, 525), (130, 510, 855, 190, 530), (192, 490, 890, 140, 535)],
    "S22": [(0, 630, 775, 250, 490), (30, 625, 748, 250, 482), (60, 625, 748, 255, 478), (90, 610, 728, 262, 466), (105, 610, 722, 262, 466), (120, 612, 728, 265, 464)],
}[SHOT]
HEAD = [(0, 580, 705, 330), (60, 575, 735, 345), (130, 585, 760, 360), (192, 570, 775, 345)]  # S10: left, right, down to
# S22: Grandpa stays. EDGE is the line between them
EDGE = [(0, 638, 328), (30, 631, 336), (60, 631, 341), (90, 616, 342), (105, 616, 342), (120, 619, 342)]  # x below his cuff, y of the cuff
POSE = [(0, 687, 290, 742, 407, 470), (30, 670, 292, 715, 407, 468), (60, 669, 297, 713, 396, 465), (95, 654, 304, 694, 391, 458), (120, 656, 306, 698, 390, 456)]  # S22: her head, lantern, feet
B = load(f"{C}/{SHOT}_seedance2.5_t1.mp4"); N = len(B)
ref = np.median(np.stack(load(f"{C}/S03_seedance2.5_t1.mp4")[:4]), 0).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
bl = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
track = lambda T, i: [np.interp(i, [t[0] for t in T], [t[k] for t in T]) for k in range(1, len(T[0]))]
al = lambda fn: list(ex.map(fn, range(N)))
def box(i):
    a, b, c, d = map(int, track(BOX, i)); m = np.zeros((H, W), np.uint8); m[c:d, a:b] = 1
    if SHOT == "S10":  # above her shoulders she is narrow; keep off the pillars on both sides
        l, r, y = map(int, track(HEAD, i)); m[:y, :l] = 0; m[:y, r:] = 0
    return m
def outline(i):  # S22: just her shape, so the caves behind stay as they are
    x, y, lx, ly, f = track(POSE, i); e, _ = track(EDGE, i); m = np.zeros((H, W), np.uint8); P = lambda *a: tuple(int(v) for v in a)
    cv2.ellipse(m, P(x, y + 2), (30, 36), 0, 0, 360, 1, -1)
    cv2.fillPoly(m, [np.int32([(x - 30, y + 18), (x + 26, y + 18), (x + 40, f - 25), (x + 30, f + 10), (x - 32, f + 10), (x - 40, f - 25)])], 1)
    cv2.line(m, P(x + 10, y + 38), P(lx + 3, ly - 32), 1, 30); cv2.line(m, P(lx, ly - 40), P(lx, ly), 1, 14); cv2.circle(m, P(lx, ly), 25, 1, -1)
    cv2.line(m, P(x - 10, y + 36), P(e, y + 58), 1, 30); return m
def him(i):
    m = np.zeros((H, W), np.uint8)
    if SHOT == "S22": m[205:500, 495:int(track(EDGE, i)[0]) + 14] = 1
    return m
small = lambda a: cv2.resize(a.astype(np.float32), (w8, h8), interpolation=cv2.INTER_AREA).reshape(h8, w8, -1)
big = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
def norm(x):  # local contrast, so brightness changes do not matter
    g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32); a = bl(g, 12); s = np.sqrt(bl((g - a) ** 2, 12)) + 2
    return np.clip(128 + 45 * (g - a) / s, 0, 255).astype(np.uint8)
def spread(v, w):  # known values, carried smoothly into the hole from its rim
    w = np.maximum(w, 0)[..., None]; n = bl((v * w).astype(np.float32), 2).reshape(v.shape); d = bl(w.astype(np.float32), 2).reshape(w.shape)
    known = d > .12; x = np.where(known, n / np.maximum(d, 1e-3), 0); c = known.astype(np.float32); y = x.copy(); done = known.copy()
    for s in (3, 6, 12, 25, 50):
        nn = bl(x.astype(np.float32), s).reshape(v.shape); dd = bl(c, s).reshape(w.shape); use = ~done & (dd > .02)
        y = np.where(use, nn / np.maximum(dd, 1e-3), y); done |= use
    ker = np.float32([[0, 1, 0], [1, 0, 1], [0, 1, 0]]) / 4
    for _ in range(400): y = np.where(known, x, cv2.filter2D(y.astype(np.float32), -1, ker, borderType=cv2.BORDER_REPLICATE).reshape(v.shape))
    return y.astype(np.float32)
def smooth(A, s):
    k = cv2.getGaussianKernel(4 * s + 1, s).ravel(); P = np.concatenate([A[:1]] * (2 * s) + [A] + [A[-1:]] * (2 * s))
    return sum(k[j] * P[j:j + len(A)] for j in range(4 * s + 1)).astype(np.float32)

# 1. line the empty stage up with every frame
sift = lambda: cv2.SIFT_create(6000, contrastThreshold=0.01)
eq = lambda x: cv2.createCLAHE(4, (8, 8)).apply(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY))
def feats(i):
    m = np.zeros((H, W), np.uint8); m[230:] = 255; m[cv2.dilate(box(i) | him(i), el(12)) > 0] = 0
    return sift().detectAndCompute(eq(B[i]), m)
F = al(feats); m0 = np.zeros((H, W), np.uint8); m0[230:] = 255; R0 = sift().detectAndCompute(eq(ref), m0)
def sim(p, q):
    M = [a for a, b in cv2.BFMatcher().knnMatch(p[1], q[1], k=2) if a.distance < .75 * b.distance]
    h, ok = cv2.estimateAffinePartial2D(np.float32([p[0][x.queryIdx].pt for x in M]), np.float32([q[0][x.trainIdx].pt for x in M]),
                                        method=cv2.RANSAC, ransacReprojThreshold=2, maxIters=5000)
    return np.vstack([h, [0, 0, 1]]), int(ok.sum())
rel = al(lambda i: sim(F[i], F[(i - 1) // 10 * 10]) if i else sim(F[0], R0)); G = [rel[0][0]]
for i in range(1, N): G.append(G[(i - 1) // 10 * 10] @ rel[i][0])
G = smooth(np.stack(G).astype(np.float32), 2).astype(np.float64)
print(SHOT, "fewest matched points:", min(r[1] for r in rel), " zoom %.3f to %.3f" % (1 / G[0, 0, 0], 1 / G[-1, 0, 0]), flush=True)
warp0 = lambda i: cv2.warpAffine(ref, np.linalg.inv(G[i])[:2], (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def flow(i, hole, start):
    a = norm(B[i]); h = hole > 0; src = warp0(i); tot = np.zeros((h8, w8, 2), np.float32) if start is None else start.copy()
    g = cv2.cvtColor(B[i], cv2.COLOR_BGR2GRAY).astype(np.float32); t = np.sqrt(bl((g - bl(g, 6)) ** 2, 6))
    for lim, sg in (((45, 5), (25, 2), (12, 1)) if start is None else ((14, 3), (8, 1))):
        u = big(tot); b = norm(cv2.remap(src, xx + u[..., 0], yy + u[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)); aa = a.copy(); aa[h] = b[h]
        f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(aa, b, None); k = ~h & (np.hypot(f[..., 0], f[..., 1]) < lim); k[:200] = False
        w = k * np.clip((t / 8) ** 2, .003, 1); s = small(w); v = bl(small(f * w[..., None]), sg).reshape(h8, w8, 2) / np.maximum(bl(s[..., 0], sg)[..., None], 1e-3)
        q = small(k)[..., 0]; tot = tot + spread(v, np.where(q > .4, q, 0))
    return tot
def gain(i, src, hole):
    k = (hole == 0).astype(np.float32); s = small(k); a = small(B[i] * k[..., None]); b = small(src * k[..., None])
    r = np.log((a + 1.5 * s + 1e-3) / (b + 1.5 * s + 1e-3))
    if SHOT == "S22": r = np.clip(r.mean(2, keepdims=True), -.3, .3) + np.clip(r - r.mean(2, keepdims=True), -.04, .04)  # keep the glow of the caves off the pillar
    if SHOT == "S10": r = np.clip(r, -.5, .35)
    return spread(r, np.where(s[..., 0] > .3, s[..., 0], 0))
def girl(i, F_):
    if SHOT == "S03" and i < 45: return box(i)  # she is only just coming in
    d = np.abs(bl(B[i].astype(np.float32), 1.5) - bl(F_, 1.5)).max(2); m = ((d > 9 + .10 * bl(F_, 1.5).max(2)) & (box(i) > 0)).astype(np.uint8)
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, el(2)), cv2.MORPH_CLOSE, el(14)); n, l, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.isin(l, [k for k in range(1, n) if st[k, 4] > 350]).astype(np.uint8)
    c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m[:] = 0; cv2.drawContours(m, c, -1, 1, -1)
    return m

# 2. fill: first with a rough box, then again with her real outline
ms = al(box)
for ps in range(2):
    hole = [cv2.dilate(ms[i], el(12)) | him(i) if ps else ms[i] | him(i) for i in range(N)]
    fl = [flow(0, hole[0], None)]
    for a in range(1, N, 6): fl += list(ex.map(lambda i: flow(i, hole[i], fl[a - 1]), range(a, min(a + 6, N))))
    fl = smooth(np.stack(fl), 2)
    def lay(i):
        u = big(fl[i]); return cv2.remap(warp0(i), xx + u[..., 0], yy + u[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    L = al(lay); gn = smooth(np.stack(al(lambda i: gain(i, L[i], hole[i]))), 2)
    L = al(lambda i: np.clip((L[i] + 1.5) * np.exp(big(gn[i])) - 1.5, 0, 255))
    if ps == 0 and SHOT == "S22": ms = al(outline)
    elif ps == 0: ms = al(lambda i: girl(i, L[i])); ms = [np.max(ms[max(0, i - 2):i + 3], 0) for i in range(N)]
def rock(i):  # S22: behind her head is cliff, not mist, so grow it in from around her
    m = ms[i] | him(i); m[345:] = 1; b = cv2.inpaint(B[i][180:380, 480:800], m[180:380, 480:800], 5, cv2.INPAINT_TELEA).astype(np.float32); f = L[i].copy()
    a = np.clip((352 - yy[180:380, 480:800]) / 30, 0, 1)[..., None]; f[180:380, 480:800] = f[180:380, 480:800] * (1 - a) + b * a; return f
if SHOT == "S22": L = al(rock)
def out(i):
    a = np.clip(bl(cv2.dilate(ms[i], el(13)).astype(np.float32), 6) * 1.5 - .25, 0, 1)
    if SHOT == "S22":
        e, c = track(EDGE, i); a = bl(ms[i].astype(np.float32), 2.5) * np.clip((xx - (e + 2 + 13 * np.clip((c - yy) / 20, 0, 1))) / 2.5 + .5, 0, 1)
    a = a[..., None]; return np.clip(B[i] * (1 - a) + L[i] * a + np.random.default_rng(i).uniform(0, 1, (H, W, 1)), 0, 255).astype(np.uint8)
R = al(out)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1280x720", "-r", "24", "-i", "-", "-c:v", "ffv1", f"{O}/{SHOT}_clean720.mkv"], stdin=subprocess.PIPE)
for o in R: p.stdin.write(o.tobytes())
p.stdin.close(); print(SHOT, "saved" if p.wait() == 0 else "FAILED", len(R), "frames")
# contact sheet: before and after, brightened
pick = [int(x) for x in np.linspace(0, N - 1, 4)]
g = lambda x: cv2.resize(np.clip(255 * (x / 255.) ** (1 / 1.4), 0, 255).astype(np.uint8), (640, 360), interpolation=cv2.INTER_AREA)
cv2.imwrite(f"{O}/{SHOT}_sheet.png", np.vstack([np.hstack([g(B[i]) for i in pick]), np.hstack([g(R[i]) for i in pick])]))
