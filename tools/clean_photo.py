"""Turn an uploaded studio photo (one or more product panels on a plain light background)
into clean product pictures on white WITHOUT cutting anything out of the product.
The background is brightened to white (levels) only when it is already near-white; a gray backdrop is kept as photographed (cropped only), never made transparent, so glass, clear
plastic, white caps and labels can't get holes or bites taken out of them.
Usage: python3 tools/clean_photo.py SRC OUTPREFIX [rows]   -> OUTPREFIX-0.png, -1.png ...
"""
import sys, numpy as np, cv2
from PIL import Image

def load_white(src):
    im = Image.open(src)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    return np.asarray(im.convert('RGB')).astype(np.float32)

GRAY = 235   # backdrop darker than this: do NOT brighten (it washes white caps, sprayers and labels into the background, Dec 11 2026)

def backdrop(a):
    b = 6
    border = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3), a[:, :b].reshape(-1, 3), a[:, -b:].reshape(-1, 3)])
    return np.percentile(border, 90, axis=0)                     # brightest part of the edge, so a product touching the edge does not count

def whiten(a):
    h, w = a.shape[:2]
    bg = backdrop(a)
    out = np.clip(a * (255.0 / np.maximum(bg, 1)), 0, 255)      # levels: backdrop -> white, product kept whole
    near = (out.min(axis=2) >= 232).astype(np.uint8)            # leftover vignette, only where connected to the edge
    mask = np.zeros((h + 2, w + 2), np.uint8); reach = np.zeros((h, w), np.uint8)
    for x in range(0, w, 10):
        for y in (0, h - 1):
            if near[y, x] and not reach[y, x]:
                t = near.copy(); m = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(t, m, (x, y), 2); reach |= (t == 2)
    for y in range(0, h, 10):
        for x in (0, w - 1):
            if near[y, x] and not reach[y, x]:
                t = near.copy(); m = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(t, m, (x, y), 2); reach |= (t == 2)
    soft = cv2.GaussianBlur(reach.astype(np.float32), (0, 0), 1.5)[..., None]
    return out * (1 - soft) + 255 * soft

def gray_to_white(o, tol=10, strict=False):
    """Gray-backdrop pictures: turn only the backdrop white. Fixed-range fill from the picture edge that takes
    pixels within +/-tol of the backdrop colour where it starts, and that can NOT cross any visible edge in the
    photo (Canny edges are walls), so it stops at the product outline and never reaches shaded label or glass
    inside the product. Nothing in the product is brightened. Soft 1px blend at the boundary."""
    a = o.round().astype(np.uint8); h, w = a.shape[:2]; src = cv2.GaussianBlur(a, (5, 5), 0)
    edges = cv2.Canny(cv2.cvtColor(src, cv2.COLOR_RGB2GRAY), *((3, 9) if strict else (12, 36)))
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8))
    if strict: tol = 4   # strict=True for containers almost the colour of the backdrop (e.g. translucent gallon jugs)
    mask = np.zeros((h + 2, w + 2), np.uint8); mask[1:-1, 1:-1][edges > 0] = 1      # walls
    flags = 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE
    for x, y in [(x, y) for x in range(0, w, 5) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 5) for x in (0, w - 1)]:
        if mask[y + 1, x + 1] == 0: cv2.floodFill(src, mask, (x, y), 0, (tol,) * 3, (tol,) * 3, flags)
    # second pass: follow gradual backdrop shading (step-by-step range) from the filled backdrop; walls still block
    fl2 = 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY; step = 2 if strict else 3
    done = mask[1:-1, 1:-1] == 255
    first = mask.copy()
    nb = cv2.dilate(done.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (mask[1:-1, 1:-1] == 0)
    ys, xs = np.where(nb)
    for y, x in zip(ys[::3], xs[::3]):
        if mask[y + 1, x + 1] == 0: cv2.floodFill(src, mask, (int(x), int(y)), 0, (step,) * 3, (step,) * 3, fl2)
    # backdrop is never brighter than its own gray: if the second pass reached clearly brighter pixels
    # (white label paper, caps), it leaked into the product, so drop the whole second pass for this picture
    f2 = (mask[1:-1, 1:-1] == 255); new2 = f2 & ~done
    if new2.any():
        lum = src.astype(np.float32).mean(axis=2); ref = np.percentile(lum[done], 90) if done.any() else 210
        if (lum[new2] > ref + 15).sum() > 30: mask = first
    fill = (mask[1:-1, 1:-1] == 255).astype(np.uint8)
    # walls that sit only on backdrop (vignette/noise edges) are thin; close them so the backdrop is solid
    fill = cv2.morphologyEx(fill, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m = cv2.GaussianBlur(cv2.erode(fill.astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0)[..., None]
    return a * (1 - m) + 255 * m

def clear_shadow(img, chroma=18):
    """Clear the gray shadow under a product: in each column, only pixels BELOW the lowest sharp edge
    (the base of the container) that are colourless gray get turned white."""
    a = img.round().astype(np.uint8) if img.dtype != np.uint8 else img
    h, w = a.shape[:2]; g = cv2.GaussianBlur(a, (3, 3), 0).astype(np.int16)
    ch = g.max(axis=2) - g.min(axis=2); lum = g.mean(axis=2)
    edges = cv2.Canny(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), 40, 110) > 0
    white = g.min(axis=2) >= 248
    m = np.zeros((h, w), np.float32)
    for x in range(w):
        col = edges[:, x]
        ys = np.where(col)[0]
        base = ys.max() + 3 if len(ys) else -1
        if base >= h: continue
        seg = (ch[base + 1:, x] <= chroma) & (lum[base + 1:, x] >= 110)
        m[base + 1:, x] = seg
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
    return a * (1 - m) + 255 * m


def segments(prof, n, minfrac=.05):
    segs = []; i = 0
    while i < n:
        if prof[i]:
            s = i
            while i < n and prof[i]: i += 1
            if i - s > n * minfrac: segs.append((s, i))
        i += 1
    return segs

def panels(src, prefix, rows=False, single=False, halves=None, strict=False):
    raw = load_white(src); bg = backdrop(raw)
    gray = bg.min() < GRAY
    if gray:      # gray backdrop: keep every pixel as photographed, only crop; pad with the backdrop colour
        a = raw; fill = np.median(np.concatenate([raw[:6].reshape(-1, 3), raw[-6:].reshape(-1, 3)]), axis=0)
        ink = cv2.medianBlur((np.abs(raw - fill).max(axis=2) > 28).astype(np.uint8), 5) > 0
    else:
        a = whiten(raw); fill = np.array([255, 255, 255], np.float32)
        ink = a.min(axis=2) < 238
    h, w = a.shape[:2]
    if single:
        segs = [(0, h, 0, w)]
    elif halves == 'v':   # two panels stacked top/bottom: split at the emptiest row near the middle
        prof = ink.sum(axis=1); m = int(h * .3) + int(np.argmin(prof[int(h * .3):int(h * .7)])); segs = [(0, m, 0, w), (m, h, 0, w)]
    elif halves == 'h':   # two panels side by side that touch
        prof = ink.sum(axis=0); m = int(w * .3) + int(np.argmin(prof[int(w * .3):int(w * .7)])); segs = [(0, h, 0, m), (0, h, m, w)]
    elif rows:
        prof = ink[:, int(w * .3):int(w * .7)].sum(axis=1) > 3; segs = [(s, e, 0, w) for s, e in segments(prof, h)]
    else:
        prof = ink[int(h * .3):int(h * .7)].sum(axis=0) > 3; segs = [(0, h, s, e) for s, e in segments(prof, w)]
    outs = []
    for k, (y0, y1, x0, x1) in enumerate(segs):
        sub = ink[y0:y1, x0:x1]; ys = np.where(sub.any(axis=1))[0]; xs = np.where(sub.any(axis=0))[0]
        Y0, Y1, X0, X1 = y0 + ys[0], y0 + ys[-1] + 1, x0 + xs[0], x0 + xs[-1] + 1
        c = a[Y0:Y1, X0:X1]; ch, cw = c.shape[:2]; p = int(max(ch, cw) * .03)
        o = np.empty((ch + 2 * p, cw + 2 * p, 3), np.float32); o[:] = fill; o[p:p + ch, p:p + cw] = c
        if gray: o = clear_shadow(gray_to_white(o, strict=strict))
        d = f'{prefix}-{k}.png'; Image.fromarray(o.round().astype(np.uint8)).save(d); outs.append(d)
    return outs

if __name__ == '__main__':
    print(panels(sys.argv[1], sys.argv[2], len(sys.argv) > 3))
