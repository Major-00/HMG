# Run from the repo root. Part of the side-button pipeline (assets/ui): bakes our raised studs into each button's box, behind the icon (step 2). Usage: python3 tools/ui/bake.py [opacity]
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
INSET, RADIUS, PITCH, OPACITY = 106, 92, 160, float(sys.argv[1]) if len(sys.argv) > 1 else 0.6
def bake(name, out, stripes_off=False):
    img = Image.open(f'/tmp/{name}_full.png').convert('RGBA')
    im = np.asarray(img).astype(float)
    # the inner panel: a rounded square INSET in from the edge (the same on all three boxes)
    pm = Image.new('L', (1024, 1024), 0)
    ImageDraw.Draw(pm).rounded_rectangle((INSET, INSET, 1023 - INSET, 1023 - INSET), RADIUS, fill=255)
    panel = np.asarray(pm) > 128
    # the icon: whatever its dark outline encloses, inside the panel
    lum = im[..., :3] @ [0.299, 0.587, 0.114]
    dark = (lum < 60) & panel
    lab, n = ndimage.label(dark)
    sizes = ndimage.sum(dark, lab, range(1, n + 1))
    keep = [i + 1 for i, s in enumerate(sizes) if s > 2000]
    icon = ndimage.binary_fill_holes(ndimage.binary_closing(np.isin(lab, keep), iterations=3))
    icon = ndimage.binary_dilation(icon, iterations=4)
    mask = panel & ~icon
    m = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    m = np.asarray(m).astype(float) / 255
    # the stud overlay, tiled from the panel's corner so every box starts the same way
    t = Image.open('assets/ui/StudTile_Raised.png').resize((PITCH, PITCH), Image.LANCZOS)
    tile = np.asarray(t).astype(float) / 255
    reps = 1024 // PITCH + 2
    big = np.tile(tile, (reps, reps, 1))
    off = INSET + ((1024 - 2 * INSET) % PITCH) // 2
    big = np.roll(big, (off, off), axis=(0, 1))[:1024, :1024]
    a = big[..., 3] * OPACITY * m
    light = big[..., :3].mean(-1, keepdims=True)  # 1 where the tile is a highlight, 0 where it's a shadow
    base = im[..., :3]
    lit = base + (255 - base) * 0.9 * a[..., None]     # highlights lift toward white
    shade = base * (1 - 0.75 * a[..., None])           # shadows darken in the panel's own colour
    rgb = np.where(light > 0.5, lit, shade)
    out_im = np.dstack([rgb, im[..., 3]]).clip(0, 255).astype(np.uint8)
    Image.fromarray(out_im, 'RGBA').save(out)
for n, out in (('orbag', 'OrbagButton'), ('feather', 'CreaturesButton'), ('index', 'IndexButton')):
    bake(n, f'/tmp/{n}_studs.png')
    Image.open(f'/tmp/{n}_studs.png').resize((256, 256), Image.LANCZOS).save(f'assets/ui/{out}.png')
