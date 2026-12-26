"""Put two takes of the same shot side by side, to compare the man's face, movement and sharpness.
usage: uv run --no-project --python 3.12 --with 'opencv-python-headless>=4.10,<5' --with 'numpy<3' python -I compare_faces.py <portrait.png> <clip A> <clip B> <output folder> "t,x,y t,x,y ..." "t,x,y ..."
(t = second, x,y = middle of the face in the 1080p picture; four of each. Automatic face finding took a stone pillar for a face, so point to it.)
makes: frames.png (6 moments of each), faces.png (the portrait next to real-size faces from each clip)"""
import os, sys
import cv2, numpy as np
portrait, A, B, O, WHERE_A, WHERE_B = sys.argv[1:7]; os.makedirs(O, exist_ok=True)
def load(p):
    v = cv2.VideoCapture(p); f = []
    while True:
        ok, x = v.read()
        if not ok: return f
        f.append(x)
def label(x, t): cv2.putText(x, t, (12, 34), 0, 1, (0, 0, 0), 5); cv2.putText(x, t, (12, 34), 0, 1, (255, 255, 255), 2); return x
rows, crops = [], []
for name, p in (("A", A), ("B", B)):
    f = load(p); n = len(f); print(name, os.path.basename(p), f[0].shape[1::-1], n, "frames")
    rows.append(np.hstack([label(cv2.resize(f[int(i)], (640, 360), interpolation=cv2.INTER_AREA), f"{name} {i / 24:.1f}s") for i in np.linspace(0, n - 1, 6)]))
    r = []
    for t, x, y in ([float(v) for v in q.split(",")] for q in (WHERE_A if name == "A" else WHERE_B).split()):
        i = min(n - 1, round(t * 24)); x0, y0 = int(max(0, min(1440, x - 240))), int(max(0, min(600, y - 220)))
        r.append(label(f[i][y0:y0 + 480, x0:x0 + 480].copy(), f"{name} {t:.1f}s"))      # real size, not enlarged
    while len(r) < 4: r.append(np.zeros((480, 480, 3), np.uint8))
    crops.append(np.hstack(r))
half = len(rows[0][0]) // 2
cv2.imwrite(O + "/frames.png", np.vstack([q for r in rows for q in (r[:, :half], r[:, half:])]))
P = cv2.imread(portrait); h, w = P.shape[:2]; P = P[:int(w * .9 * 960 / 960), int(w * .05):int(w * .95)]; P = cv2.resize(P, (960, 960), interpolation=cv2.INTER_AREA)
cv2.imwrite(O + "/faces.png", np.hstack([label(P, "portrait"), np.vstack(crops)]))
