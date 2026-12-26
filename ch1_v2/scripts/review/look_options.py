"""One labelled sheet per chapter: the recommended picture, how it looks on stage (actor outlines and writing), and the best alternative. Free, runs on the Mac.
The outlines assume actors cover the lower 40% of the screen; the real stage may differ.
usage: uv run --no-project --with pillow python look_options.py   ->  chN/CHN_look_options.jpg"""
import glob, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + "/"
KAITI = glob.glob("/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*.asset/AssetData/Kaiti.ttc")[0]
SONG = "/System/Library/Fonts/Supplemental/Songti.ttc"
GOLD, IVORY, RED = (255, 214, 120), (250, 240, 215), (150, 12, 12)
# name, label, recommended take, alternative take, actors (x centre, height as a share of the picture), writing (text, x, y, size, font, colour)
ROWS = {
 "ch2": [("street", "Quiet Evening", "t1", None, [(500, .30), (1100, .42), (1270, .32)], []),
         ("river", "Childhood River", "t1", "t2", [(500, .42), (1100, .42), (1270, .32)], []),
         ("trees", "Trees of Home", "t3", "t2", [(500, .42), (1100, .42), (1270, .32)], []),
         ("home", "Warmth of Home", "t3", "t2", [(700, .30), (860, .30), (1330, .42)], [("第二章：遥遥故乡", 960, 95, 92, SONG, IVORY), ("Chapter Two: Memories of Our Homeland", 960, 185, 46, SONG, IVORY)])],
 "ch3": [("classroom", "Classroom", "t3_fixed", None, [(420, .42), (800, .28), (960, .27), (1120, .28), (1450, .42)], []),
         ("scroll", "Final: moon, mountains, scroll", "t4_fixed", "t2", [(620, .30), (790, .31), (960, .29), (1130, .31), (1300, .30)], [("第三章：传承", 640, 250, 130, SONG, IVORY), ("Chapter Three: Heritage Across Generations", 640, 370, 50, SONG, IVORY)])],
 "ch4": [("goat", "Year of the Goat", "t3", "t1", [(420, .42), (600, .32), (780, .42), (1450, .42)], []),
         ("envelope", "Red Envelope Blessings", "t2_fixed", None, [(780, .42), (960, .32), (1300, .42)], [("福", 960, 270, 330, KAITI, RED)]),
         ("gift", "Cindy's Gift", "t3", None, [(840, .32), (1040, .42)], [("福", 960, 300, 440, KAITI, GOLD)]),
         ("audience", "Audience Celebration", "t3_fixed", "t2", [(600, .42), (800, .42), (960, .32), (1130, .42), (1320, .28)], []),
         ("final", "Final", "t3", "t1", [(700, .42), (880, .42), (1010, .32), (1180, .42)], [("福", 960, 365, 330, KAITI, GOLD), ("第四章：夜宴", 960, 580, 72, SONG, IVORY)])]}
W, H, BAR, GAP = 960, 540, 48, 16
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
def still(ch, key, take): t, *f = take.split("_"); return Image.open(f"{ROOT}{ch}/stills/{ch.upper()}_{key}_seedream5.5_{take}.png").convert("RGB")
def staged(im, actors, writing):
    im = im.copy(); glow = Image.new("RGB", im.size); g = ImageDraw.Draw(glow)
    for t, x, y, s, f, c in writing:
        if c != RED: g.text((x, y), t, font=ImageFont.truetype(f, s), fill=(60, 15, 0), anchor="mm", stroke_width=10, stroke_fill=(60, 15, 0))
    im = Image.composite(Image.new("RGB", im.size, (40, 8, 0)), im, glow.convert("L").point(lambda v: min(150, v * 7)).filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
    for t, x, y, s, f, c in writing: d.text((x, y), t, font=ImageFont.truetype(f, s), fill=c, anchor="mm")
    for x, share in actors:
        h = share * 1080; r = h * .085; top = 1080 - h; black = (12, 10, 12)
        d.ellipse((x - r, top, x + r, top + 2.3 * r), fill=black)
        d.rounded_rectangle((x - r * 2.1, top + 2.5 * r, x + r * 2.1, 1120), radius=int(r * 1.5), fill=black)
    return im
for ch, rows in ROWS.items():
    sheet = Image.new("RGB", (3 * W + 4 * GAP, len(rows) * (H + BAR + GAP) + GAP), "white"); d = ImageDraw.Draw(sheet)
    for r, (key, name, best, other, actors, writing) in enumerate(rows):
        im = still(ch, key, best); cells = [(f"{name}: recommended", im), ("on stage (outlines show where actors may stand)", staged(im, actors, writing)), ("alternative", still(ch, key, other)) if other else None]
        for c, cell in enumerate(cells):
            x, y = GAP + c * (W + GAP), GAP + r * (H + BAR + GAP)
            if not cell: d.text((x, y + 8), "no alternative recommended", fill="gray", font=font); continue
            d.text((x, y + 8), cell[0], fill="black", font=font); sheet.paste(cell[1].resize((W, H), Image.LANCZOS), (x, y + BAR))
    sheet.save(f"{ROOT}{ch}/{ch.upper()}_look_options.jpg", quality=90); print(ch, sheet.size)
