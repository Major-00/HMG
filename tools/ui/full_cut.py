# Run from the repo root. Part of the side-button pipeline (assets/ui): cuts each button from its source art to a 1024 square (step 1).
import sys, numpy as np
from PIL import Image
from scipy import ndimage
def cut(src, out):
    im = np.asarray(Image.open(src).convert('RGB')).astype(float)
    h, w, _ = im.shape
    bg = im[2, 2]
    d = np.sqrt(((im - bg) ** 2).sum(-1))
    lab, _ = ndimage.label(d < 90)
    corners = {lab[0,0], lab[0,w-1], lab[h-1,0], lab[h-1,w-1]} - {0}
    outside = np.isin(lab, list(corners))
    grown = ndimage.binary_dilation(outside, iterations=3)
    alpha = np.ones((h, w)); alpha[outside] = 0
    edge = grown & ~outside
    alpha[edge] = np.clip((d[edge] - 30) / 120, 0, 1)
    a = alpha[..., None]
    rgb = np.where(a > 0.01, (im - (1 - a) * bg) / np.maximum(a, 0.01), 0)
    img = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA')
    bb = img.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
    img = img.crop(bb); s = 1024 / max(img.size)
    img.resize((1024, 1024), Image.LANCZOS).save(out)
A='assets/ui/source/'
cut(A+'OrbagButton_original.png', '/tmp/orbag_full.png')
cut(A+'CreaturesButton_original.png', '/tmp/feather_full.png')
im = Image.open('assets/ui/source/IndexButton_1024.png'); bb = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
im.crop(bb).resize((1024,1024), Image.LANCZOS).save('/tmp/index_full.png')
