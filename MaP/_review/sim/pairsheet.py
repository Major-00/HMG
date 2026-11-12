"""python3 pairsheet.py out.jpg a:b a:b:c ...   one row per group: colour three-quarter views, then grey outlines, then the outlines laid over each other."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from meta import M
C = 250
BG = (236, 240, 245)
def font(s):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        try: return ImageFont.truetype(p, s)
        except Exception: pass
    return ImageFont.load_default()
F, FS = font(17), font(13)
def fitim(path, n=C - 16):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)[:, :, 3] > 40
    ys, xs = np.where(a)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    k = n / max(im.size)
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
def cell(im):
    c = Image.new("RGBA", (C, C), BG + (255,))
    c.alpha_composite(im, ((C - im.width) // 2, C - 8 - im.height))
    return c
def sil(im, col):
    a = np.array(im)[:, :, 3]
    out = np.zeros((im.height, im.width, 4), np.uint8)
    out[:, :, :3] = col
    out[:, :, 3] = a
    return Image.fromarray(out)
COLS = [(214, 60, 50), (40, 100, 220), (40, 160, 70), (160, 80, 200)]
groups = [g.split(":") for g in sys.argv[2:]]
P = {frozenset((r[4], r[5])): r for r in json.load(open("pairs.json"))}
wmax = max(len(g) for g in groups)
W = C * (2 * wmax + 1)
HD = 50
H = (C + HD) * len(groups)
sheet = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sheet)
for gi, g in enumerate(groups):
    y = gi * (C + HD)
    for i, n in enumerate(g):
        lab, biome, rar, size = M[n]
        sheet.paste(cell(fitim(n + "_34.png")).convert("RGB"), (i * C, y + HD))
        d.text((i * C + 8, y + 6), f"{lab}", font=F, fill=(20, 24, 32))
        d.text((i * C + 8, y + 28), f"{biome} · {rar} · {size}", font=FS, fill=(80, 88, 100))
        s = fitim(n + "_side.png")
        sheet.paste(cell(sil(s, (52, 58, 70))).convert("RGB"), ((wmax + i) * C, y + HD))
    ov = Image.new("RGBA", (C, C), BG + (255,))
    for i, n in enumerate(g):
        s = sil(fitim(n + "_side.png"), COLS[i])
        s.putalpha(Image.fromarray((np.array(s)[:, :, 3] * 0.5).astype(np.uint8)))
        ov.alpha_composite(s, ((C - s.width) // 2, C - 8 - s.height))
    sheet.paste(ov.convert("RGB"), (2 * wmax * C, y + HD))
    import itertools
    v = [int(round(P[frozenset(p)][0] * 100)) for p in itertools.combinations(g, 2)]
    txt = f"outline match {v[0]}%" if len(v) == 1 else f"outline match {min(v)} to {max(v)}%"
    d.text((2 * wmax * C + 8, y + 6), txt, font=F, fill=(20, 24, 32))
    d.text((2 * wmax * C + 8, y + 28), "outlines laid over each other", font=FS, fill=(80, 88, 100))
    d.text((wmax * C + 8, y + 28), "side outline, colour removed", font=FS, fill=(80, 88, 100))
    d.line((0, y, W, y), fill=(200, 206, 214), width=2)
sheet.save(sys.argv[1], quality=88)
print(sys.argv[1], sheet.size)
