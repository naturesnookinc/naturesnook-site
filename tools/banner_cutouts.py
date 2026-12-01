# Transparent cutouts of the monthly specials' bottles for the "This month" banner: photo_lib/b/UPC.webp
# (white photo background removed so bottles sit cleanly on the banner). Run by tools/specials.py.
import sys, os, json
import numpy as np, cv2
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
H = 96  # 2x the 48px banner height

def cut(src, dst):
    im = Image.open(src).convert('RGB'); a = np.array(im)
    h, w = a.shape[:2]
    near = (a.min(axis=2) > 238).astype(np.uint8)          # near-white pixels
    ff = near.copy(); m = np.zeros((h + 2, w + 2), np.uint8)
    bg = np.zeros((h, w), np.uint8)
    for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if near[y, x] and not bg[y, x]:
            t = near.copy(); mm = np.zeros((h + 2, w + 2), np.uint8)
            cv2.floodFill(t, mm, (x, y), 2); bg |= (t == 2).astype(np.uint8)
    fg = (1 - bg).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)        # keep the biggest piece only
    if n > 1: fg = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    cnt, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)  # fill holes
    fg = np.zeros_like(fg); cv2.drawContours(fg, cnt, -1, 1, -1)
    fg = cv2.erode(fg, np.ones((3, 3), np.uint8))
    al = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.2)
    al = (np.clip((al - .35) / .5, 0, 1) * 255).astype(np.uint8)
    out = np.dstack([a, al]); o = Image.fromarray(out, 'RGBA')
    o = o.crop(o.split()[3].getbbox())
    o = o.resize((max(1, round(o.width * H / o.height)), H), Image.LANCZOS)
    o.save(dst, 'WEBP', quality=82, method=6)

def build(upcs):
    os.makedirs(ROOT + 'photo_lib/b', exist_ok=True)
    for u in upcs:
        s = ROOT + f'photo_lib/w/{u}-front.webp'
        if os.path.exists(s): cut(s, ROOT + f'photo_lib/b/{u}.webp')

if __name__ == '__main__':
    if sys.argv[1:]: build(sys.argv[1:])
    else:
        P = json.load(open(ROOT + 'data/products.json'))
        build([x['upc'] for x in P if x.get('store_off')])
