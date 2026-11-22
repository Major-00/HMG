# Run from the repo root. Part of the side-button pipeline (assets/ui): the UI stud tiles, shaded from our map's stud normal maps.
import numpy as np
from PIL import Image
U='MaP/export/textures/'
def tile(name, out, gain=1.0):
    n = np.asarray(Image.open(U+name).convert('RGB')).astype(float)/255*2-1
    # one stud: the maps are 4x4 studs per 512 px
    n = n[:128,:128]
    L = np.array([-0.55, 0.55, 0.63]); L /= np.linalg.norm(L)   # light from the top-left (OpenGL: +G is up)
    s = (n*L).sum(-1) - L[2]          # 0 on the flat surface
    s = s*gain
    rgba = np.zeros((128,128,4))
    pos = np.clip(s,0,None); neg = np.clip(-s,0,None)
    rgba[...,:3] = np.where(s[...,None]>0, 1.0, 0.0)
    rgba[...,3] = np.clip(pos/pos.max()*0.85 + neg/neg.max()*0.6, 0, 1)
    Image.fromarray((rgba*255).astype(np.uint8),'RGBA').save(out)
    print(out, s.min(), s.max())
tile('lob_studs_raised_normal_v2.png','assets/ui/StudTile_Raised.png')
tile('lob_studs_sunk_normal.png','assets/ui/StudTile_Sunk.png')
