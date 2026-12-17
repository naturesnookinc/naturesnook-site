# Builds "see it with each attachment" pictures for bottles: python3 tools/fit_views.py [BOTTLE_UPC ...]
# data/fits.json {bottleUPC: [attachmentUPC, ...]} ; transparent layers in photo_lib/layers/UPC.webp (owner's renders, no cutting)
# Writes photo_lib/w|t|s/BOTTLE-fit-ATT.webp ; rebuild.py shows them as a row under the picture.
import sys, os, json
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, ROOT + 'tools'); import webp

def widths(im):
    a = np.asarray(im)[..., 3] > 100
    out = []
    for r in a:
        xs = np.where(r)[0]
        out.append((xs.max() - xs.min() + 1) if len(xs) else 0)
    return np.array(out)

def bottle_geom(b):
    w = widths(b); H = len(w)
    neck = np.median(w[int(H * 0.02):int(H * 0.06)])
    finish = next((y for y in range(int(H * 0.02), H) if w[y] > neck * 1.09), int(H * 0.12))  # top of the bead ring under the threads
    bead = np.max(w[finish:finish + H // 25])
    return bead, finish

def att_geom(a):
    al = np.asarray(a)[..., 3] > 100; w = widths(a); H = len(w); m = w.max()
    tube = np.median(w[int(H * 0.85):][w[int(H * 0.85):] > 0]) if (w[int(H * 0.85):] > 0).any() else 0
    if tube > 0.5 * m: skirt = max(y for y in range(H) if w[y] > 0)
    else: skirt = next(y for y in range(H - 1, -1, -1) if w[y] > max(2.5 * tube, 0.25 * m))
    band = range(max(0, skirt - H // 20), skirt + 1)
    capw = m if tube > 0.5 * m else np.median([w[y] for y in band])  # a plain lid: use its full width
    xs = [np.where(al[y])[0] for y in band]; cx = np.median([(x.min() + x.max()) / 2 for x in xs if len(x)])
    return capw, skirt, cx, tube > 0.5 * m

def compose(bu, au):
    b = Image.open(ROOT + f'photo_lib/layers/{bu}.webp').convert('RGBA')
    a = Image.open(ROOT + f'photo_lib/layers/{au}.webp').convert('RGBA')
    neck, finish = bottle_geom(b); capw, skirt, cx, plain = att_geom(a)
    if plain:  # lid renders are seen from above; flatten the top face so it looks eye-level like the bottle
        cut = int(a.height * 0.36); top = a.crop((0, 0, a.width, cut)); top = top.resize((a.width, max(1, int(cut * 0.32))), Image.LANCZOS)
        rest = a.crop((0, cut, a.width, a.height)); n = Image.new('RGBA', (a.width, top.height + rest.height), (0, 0, 0, 0))
        n.alpha_composite(rest, (0, top.height)); n.alpha_composite(top, (0, 0)); skirt = skirt - cut + top.height; a = n
    s = neck * (0.97 if plain else 1.03) / capw
    a = a.resize((max(1, round(a.width * s)), max(1, round(a.height * s))), Image.LANCZOS); skirt = round(skirt * s); cx = cx * s
    if plain: skirt -= round(b.height * 0.012)  # plain lids: seat the skirt down on the bead, no gap
    a = a.crop((0, 0, a.width, min(a.height, skirt + (b.height - finish) - 2)))  # dip tubes stay inside the bottle
    if plain:  # the flattened lid is shorter than the glass threads on some bottles: hide any glass above the lid
        hide = finish - skirt + int(a.height * 0.15)
        if hide > 0: b = b.copy(); b.paste((0, 0, 0, 0), (0, 0, b.width, hide))
    bx = max(0, (a.width - b.width) // 2); bal = np.asarray(b)[..., 3][finish] > 100; bxs = np.where(bal)[0]; bcx = (bxs.min() + bxs.max()) / 2
    bx = int(max(0, cx - bcx)) + 400; ax = int(round(bx + bcx - cx))
    top = max(0, skirt - finish)  # attachment top above bottle top
    W = bx + max(b.width, a.width) + 800
    H = top + b.height + max(0, (a.height - skirt) - (b.height - finish))
    by = top; ay = by + finish - skirt
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c.alpha_composite(b, (bx, by)); c.alpha_composite(a, (ax, ay))
    low = b.crop((0, finish, b.width, b.height)); c.alpha_composite(low, (bx, by + finish))  # hides dip tubes / pipettes inside the bottle
    c = c.crop(c.getbbox()); pad = int(0.06 * max(c.size))
    out = Image.new('RGB', (c.width + 2 * pad, c.height + 2 * pad), 'white'); out.paste(c, (pad, pad), c)
    return out

if __name__ == '__main__':
    fits = json.load(open(ROOT + 'data/fits.json'))
    for bu in (sys.argv[1:] or fits):
        for au in fits[bu]:
            im = compose(bu, au); im.thumbnail((900, 2700))
            out = ROOT + f'photo_lib/w/{bu}-fit-{au}.webp'; im.save(out, 'WEBP', quality=78, method=6); webp.small(out, f'{bu}-fit-{au}')
            print(bu, au, im.size)
