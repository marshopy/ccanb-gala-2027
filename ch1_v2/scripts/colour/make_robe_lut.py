"""Colour table that turns the plum tone Grandpa's robe takes in warm light (walkaway t2) back to dark indigo.
Only dark, reddish colours change (hue -60 to about 12 degrees); the rocks and ground (hue 20 and up) and the cave lights stay as they are.
usage: python3 make_robe_lut.py robe_indigo.cube      used by make_film_1080p.py"""
import colorsys, sys
S = 65; ramp = lambda x, a, b: min(1, max(0, (x - a) / (b - a)))
with open(sys.argv[1], "w") as f:
    f.write(f"LUT_3D_SIZE {S}\n")
    for b in range(S):
        for g in range(S):
            for r in range(S):
                c = R, G, B = r / (S - 1), g / (S - 1), b / (S - 1); h, s, v = colorsys.rgb_to_hsv(*c); h = (h * 360 + 180) % 360 - 180
                w = ramp(h, -75, -55) * ramp(-h, -18, -10) * ramp(s, .04, .12) * ramp(-v, -.5, -.36)
                y = .2126 * R + .7152 * G + .0722 * B; n = colorsys.hsv_to_rgb(266 / 360, .21, 1); k = y / (.2126 * n[0] + .7152 * n[1] + .0722 * n[2])  # same brightness, indigo
                f.write(" ".join(f"{(1 - w) * o + w * min(1, q * k):.6f}" for o, q in zip(c, n)) + "\n")
