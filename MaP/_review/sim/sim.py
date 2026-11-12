"""Pairwise likeness of the creatures from their side and three-quarter renders: outline overlap and colour overlap."""
import glob, itertools, json
import numpy as np
from PIL import Image
N = 96
def norm(path):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)[:, :, 3] > 40
    ys, xs = np.where(a)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    crop = im.crop(box)
    w, h = crop.size
    k = (N - 4) / max(w, h)
    crop = crop.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS)
    canvas = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    canvas.paste(crop, ((N - crop.width) // 2, N - 2 - crop.height))      # stood on a common ground line
    arr = np.array(canvas)
    return arr[:, :, 3] > 40, arr, w / h
names = sorted(p.split("/")[-1][:-9] for p in glob.glob("*_side.png"))
D = {}
for n in names:
    ms, _, asp = norm(n + "_side.png")
    m3, arr, _ = norm(n + "_34.png")
    px = arr[m3][:, :3].astype(float) / 255
    q = np.clip((px * 5).astype(int), 0, 4)
    hist = np.bincount(q[:, 0] * 25 + q[:, 1] * 5 + q[:, 2], minlength=125).astype(float)
    hist /= hist.sum()
    D[n] = (ms, m3, hist, asp, px.mean(0))
def iou(a, b):
    return (a & b).sum() / max(1, (a | b).sum())
rows = []
for a, b in itertools.combinations(names, 2):
    A, B = D[a], D[b]
    side = max(iou(A[0], B[0]), iou(A[0], B[0][:, ::-1]))
    tq = iou(A[1], B[1])
    col = float(np.minimum(A[2], B[2]).sum())
    shape = 0.6 * side + 0.4 * tq
    rows.append((round(shape, 3), round(side, 3), round(tq, 3), round(col, 3), a, b))
rows.sort(reverse=True)
json.dump(rows, open("pairs.json", "w"))
print("by shape")
for r in rows[:60]:
    print(*r)
print("by shape and colour")
for r in sorted(rows, key=lambda r: -(r[0] * 0.6 + r[3] * 0.4))[:40]:
    print(round(r[0] * 0.6 + r[3] * 0.4, 3), *r)
