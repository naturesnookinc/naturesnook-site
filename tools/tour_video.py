#!/usr/bin/env python3
"""Store tour video (1920x1080, 30 fps, under 30 s so it also fits Google Business Profile).
Usage: python3 tools/tour_video.py OUT.mp4
Edit SCENES to add rooms/photos. Camera = (center_x, center_y, window_width) in photo pixels, start -> end."""
import sys, subprocess, math
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, XF = 1920, 1080, 30, 0.6
F = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
PINE = (29, 117, 66); INK = (34, 34, 34); BG = (251, 249, 243); HONEY = (201, 150, 46)
font = lambda w, s: ImageFont.truetype(F % w, s)
SCENES = [  # (photo, seconds, start camera, end camera, caption)
    ("img/storefront.jpg", 5.5, (450, 330, 760), (450, 640, 900), "Welcome to Nature's Nook"),
    ("img/inside.jpg", 6.0, (724, 560, 1448), (1000, 560, 900), "Aisles of vitamins, herbs and more"),
    ("img/inside.jpg", 5.0, (700, 560, 900), (330, 700, 820), "Natural snacks and groceries"),
    ("img/inside2.jpg", 6.0, (520, 540, 880), (1000, 560, 880), "Ask our team for a hand at the front counter"),
]
def ease(t): return t * t * (3 - 2 * t)
def logo(size_w):
    g = Image.open("img/logo.png").convert("RGBA"); return g.resize((size_w, int(g.height * size_w / g.width)), Image.LANCZOS)
def card(lines, big=None):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=PINE)
    lg = logo(760 if big else 560); im.paste(lg, ((W - lg.width) // 2, 110 if big else 80), lg)
    y = 110 + lg.height + 50 if big else 80 + lg.height + 40
    for t, f, c in lines:
        w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=c); y += f.size + 22
    return im
intro = card([("Rexburg, Idaho", font("Medium", 54), INK)], big=True)
outro = card([("Come see us", font("Bold", 74), PINE), ("160 E Valley River Rd #2, Rexburg", font("Medium", 46), INK),
              ("Mon–Fri 9–6  ·  Sat 9–5  ·  Closed Sunday", font("Regular", 42), INK),
              ("(208) 356-5284   ·   naturesnook.co", font("Bold", 46), PINE)])
def shot(img, cam, cap, a):
    cx, cy, w = cam; h = w * 9 / 16
    x0 = min(max(cx - w / 2, 0), img.width - w); y0 = min(max(cy - h / 2, 0), img.height - h)
    fr = img.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC)
    sc = Image.new("RGBA", (W, 330)); px = sc.load()
    for y in range(330):
        al = int(150 * (y / 330) ** 1.6)
        for x in range(W): px[x, y] = (15, 30, 20, al)
    fr = fr.convert("RGBA"); fr.alpha_composite(sc, (0, H - 330))
    d = ImageDraw.Draw(fr); f = font("Bold", 70)
    ca = min(1, a / 0.5)
    d.text((96, H - 170), cap, font=f, fill=(255, 255, 255, int(255 * ca)))
    d.rectangle([96, H - 80, 96 + 90, H - 74], fill=HONEY + (int(255 * ca),))
    return fr.convert("RGB")
imgs = {}
def seg_frame(seg, k, n):
    if seg[0] == "still":
        return seg[1]
    _, p, secs, c0, c1, cap = seg
    img = imgs.setdefault(p, Image.open(p).convert("RGB")); e = ease(k / max(n - 1, 1))
    cam = tuple(c0[j] + (c1[j] - c0[j]) * e for j in range(3))
    return shot(img, cam, cap, k / FPS)
def main(out):
    segs = [("still", intro, 3.0)] + [("shot",) + s for s in SCENES] + [("still", outro, 4.5)]
    xf = int(XF * FPS); ns = [int(round(s[2] * FPS)) for s in segs]
    starts = []; t = 0
    for n in ns: starts.append(t); t += n - xf
    total = starts[-1] + ns[-1]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", "-f", "mp4", out + ".tmp"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for g in range(total):
        act = [i for i in range(len(segs)) if starts[i] <= g < starts[i] + ns[i]]
        fr = seg_frame(segs[act[0]], g - starts[act[0]], ns[act[0]])
        if len(act) == 2:
            j = act[1]; a = (g - starts[j]) / xf
            fr = Image.blend(fr, seg_frame(segs[j], g - starts[j], ns[j]), a)
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0:
        import os; os.replace(out + ".tmp", out); print("ok", total / FPS, "s")
if __name__ == "__main__":
    main(sys.argv[1])
