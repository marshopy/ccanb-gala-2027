"""Small repairs to four Chapter 2-4 stills, done on the Mac for free. Writes <name>_fixed.png, never changes the original.
usage: uv run --no-project --python 3.12 --with 'opencv-python-headless>=4.10,<5' --with 'numpy<3' --with pillow python -I fix_stills.py"""
import glob, os
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + "/"
KAITI = glob.glob("/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*.asset/AssetData/Kaiti.ttc")[0]
def load(n): return cv2.imread(f"{R}{n[:3].lower()}/stills/{n}.png").astype(np.float32)
def store(n, im):
    p = f"{R}{n[:3].lower()}/stills/{n}_fixed.png"; cv2.imwrite(p, np.clip(im, 0, 255).astype(np.uint8)); print(p.replace(R, ""))
soft = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)[..., None]
yy, xx = np.mgrid[0:1080, 0:1920]

# Chapter 3 classroom: real characters on the blank sheets, no invented titles on the book covers
n = "CH3_classroom_seedream5.5_t3"; im = load(n)
for x0, y0, x1, y1 in [(464, 744, 564, 780), (620, 736, 680, 774), (940, 724, 1012, 758)]:
    m = np.zeros((1080, 1920)); m[y0:y1, x0:x1] = 1; m = soft(m, 3); im = im * (1 - m) + cv2.GaussianBlur(im, (0, 0), 14) * m
SHEETS = [[(262, 302), (475, 316), (472, 541), (260, 535)], [(508, 318), (695, 333), (694, 543), (506, 540)], [(726, 336), (889, 347), (890, 546), (726, 544)],
          [(916, 350), (1063, 360), (1061, 549), (916, 547)], [(1085, 363), (1218, 373), (1219, 552), (1085, 548)]]
rng = np.random.default_rng(1)
for ch, q in zip("人山水日月", SHEETS):
    s = Image.new("L", (600, 640), 0); ImageDraw.Draw(s).text((300, 320), ch, font=ImageFont.truetype(KAITI, 470, index=0), fill=255, anchor="mm", stroke_width=6, stroke_fill=255)
    ink = np.asarray(s, np.float32) / 255; dry = cv2.GaussianBlur(rng.random((640, 600)).astype(np.float32), (0, 0), 1.6); dry = (dry - dry.min()) / (dry.max() - dry.min())
    ink = np.clip(cv2.GaussianBlur(ink, (0, 0), 2) * 1.5 - .25 - .25 * dry, 0, 1)  # slightly uneven brush edge
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (600, 0), (600, 640), (0, 640)]), np.float32(q))
    im *= 1 - .86 * cv2.warpPerspective(ink, M, (1920, 1080), flags=cv2.INTER_AREA)[..., None]
store(n, im)

# Chapter 3 final: a plain painted moon instead of a photographed one
n = "CH3_scroll_seedream5.5_t4"; im = load(n); d = np.hypot(xx - 1395, yy - 323); disc = (d < 104).astype(np.float32)
smooth = cv2.GaussianBlur(im * disc[..., None], (0, 0), 45) / (cv2.GaussianBlur(disc, (0, 0), 45)[..., None] + 1e-3)
m = soft(d < 101, 2.5); store(n, im * (1 - m) + (.93 * smooth + .07 * im) * m)

# Chapter 4 red envelopes: the blue tint on the plum blossoms becomes soft pink
n = "CH4_envelope_seedream5.5_t2"; im = load(n); hsv = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
m = soft((hsv[..., 0] > 105) & (hsv[..., 0] < 171) & (hsv[..., 1] > 18), 1.5); h2 = hsv.copy(); h2[..., 0] = 176; h2[..., 1] *= .9
store(n, im * (1 - m) + cv2.cvtColor(np.clip(h2, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) * m)

# Chapter 4 lanterns: swap the badly cut goat for a mirrored copy of a good one, and take out the stray lights at the bottom
n = "CH4_audience_seedream5.5_t3"; im = load(n); u8 = im.astype(np.uint8)
def gold(a): h = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); return ((h[..., 0] > 9) & (h[..., 0] < 32) & (h[..., 1] > 90) & (h[..., 2] > 75)).astype(np.uint8)
x0, y0, x1, y1 = 598, 274, 696, 386; good = u8[y0:y1, x0:x1]; k = cv2.connectedComponentsWithStats(gold(good), connectivity=8); big = 1 + int(np.argmax(k[2][1:, 4]))
gm = cv2.morphologyEx((k[1] == big).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5)))
hole = np.zeros((1080, 1920), np.uint8); hole[254:386, 1470:1594] = gold(u8)[254:386, 1470:1594]; hole = cv2.dilate(hole, np.ones((9, 9)))
for x, y, r in [(1410, 935, 12), (1425, 960, 16), (884, 1074, 16), (1192, 1073, 20), (1650, 862, 14), (1650, 868, 14), (170, 721, 12)]: cv2.circle(hole, (x, y), r, 1, -1)
im = cv2.inpaint(u8, hole, 7, cv2.INPAINT_TELEA).astype(np.float32)
S = 1.12; g = cv2.resize(good[:, ::-1], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC).astype(np.float32); a = cv2.GaussianBlur(cv2.resize(gm[:, ::-1].astype(np.float32), (g.shape[1], g.shape[0])), (0, 0), .8)[..., None]
Y, X = 320 - g.shape[0] // 2, 1532 - g.shape[1] // 2; im[Y:Y + g.shape[0], X:X + g.shape[1]] = im[Y:Y + g.shape[0], X:X + g.shape[1]] * (1 - a) + g * .85 * a
store(n, im)
