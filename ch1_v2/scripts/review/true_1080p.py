"""Is a 1080p clip really 1080p, or a 720p picture made bigger?
A 720p picture holds no detail finer than 2/3 of what 1080p can hold. This shrinks each frame to 720p and back,
and measures how much fine detail is lost. Measured 2026-12-25: enlarged 720p clips lose 30-33%, clips made in 1080p lose 42-45%.
usage: uv run --no-project --python 3.12 --with 'opencv-python-headless>=4.10,<5' --with 'numpy<3' python -I true_1080p.py <clip> ..."""
import sys
import cv2, numpy as np
y, x = np.mgrid[-540:540, -960:960]; r = np.hypot(x / 960, y / 540)          # 1 = finest detail 1080p can hold
fine, mid = (r > .72) & (r < .95), (r > .45) & (r < .62)
win = np.outer(np.hanning(1080), np.hanning(1920))
for f in sys.argv[1:]:
    v = cv2.VideoCapture(f); n = int(v.get(cv2.CAP_PROP_FRAME_COUNT)); loss, ratio, size = [], [], None
    for i in np.linspace(n * .1, n * .9, 9).astype(int):
        v.set(cv2.CAP_PROP_POS_FRAMES, int(i)); ok, a = v.read()
        if not ok: continue
        size = a.shape[1::-1]; g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if size != (1920, 1080): g = cv2.resize(g, (1920, 1080), interpolation=cv2.INTER_CUBIC)
        b = cv2.resize(cv2.resize(g, (1280, 720), interpolation=cv2.INTER_AREA), (1920, 1080), interpolation=cv2.INTER_CUBIC)
        hp = g - cv2.GaussianBlur(g, (0, 0), 1.5); loss.append(np.sqrt(((g - b) ** 2).mean()) / (hp.std() + 1e-6))
        p = np.abs(np.fft.fftshift(np.fft.fft2((g - g.mean()) * win))) ** 2; ratio.append(p[fine].mean() / p[mid].mean())
    print(f"{f.split('/')[-1]:45s} {size[0]}x{size[1]}  detail lost through 720p: {100 * np.mean(loss):.0f}%   finest/medium detail: {100 * np.mean(ratio):.2f}%")
