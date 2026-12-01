#!/usr/bin/env python3
"""Vertical (1080x1920) walk-through reel from store photos, entrance to checkout to exit.
Usage: python3 tools/tour_reel.py OUT.mp4 [full|short]   (photos: dir via PHOTOS env, ordered list in SCENES)
Each photo is brightened/color-corrected, then slowly pushed in and panned; a short whoosh push blends to the next."""
import sys, os, subprocess, json
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
font = lambda w, s: ImageFont.truetype(F % w, s)
PINE = (29, 117, 66); HONEY = (201, 150, 46); BG = (251, 249, 243); INK = (34, 34, 34)
PH = os.environ.get("PHOTOS", ".")
# (file, label)  -- in walking order
SCENES = [
 ("IMG_7299", "Welcome in"), ("IMG_7300", "Hydration"), ("IMG_7301", "Protein & snacks"), ("IMG_7302", "Sports nutrition"),
 ("IMG_7303", "Candy & treats"), ("IMG_7304", "Grocery aisle"), ("IMG_7305", "Home & personal care"), ("IMG_7306", "Pantry & baking"),
 ("IMG_7307", "Chips, pasta & sauces"), ("IMG_7308", "Frozen foods"), ("IMG_7309", "Coolers"), ("IMG_7310", "Bulk herbs"),
 ("IMG_7311", "Herbs & tinctures"), ("IMG_7312", "Dairy, eggs & nuts"), ("IMG_7313", "Lozenges"), ("IMG_7314", "Natural remedies"),
 ("IMG_7315", "Vitamins & supplements"), ("IMG_7316", "Fiber & aloe"), ("IMG_7317", "Say hi to our fish"), ("IMG_7318", "Minerals & more"),
 ("IMG_7319", "Calcium & magnesium"), ("IMG_7320", "Teas & coffee"), ("IMG_7321", "Essential oils & diffusers"),
 ("IMG_7322", "Check out"), ("IMG_7323", "Thanks for stopping by"),
]
SHORT = ["IMG_7299", "IMG_7302", "IMG_7305", "IMG_7308", "IMG_7311", "IMG_7313", "IMG_7315", "IMG_7318", "IMG_7320", "IMG_7321", "IMG_7322"]

def enhance(im):
    im = im.astype(np.float32); m = im.reshape(-1, 3).mean(0)
    k = np.clip(m.mean() / m, 0.94, 1.06) * np.array([0.97, 1.0, 1.04]); im = np.clip(im * k, 0, 255).astype(np.uint8)
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB); l = lab[..., 0].astype(np.float32) / 255
    lo, hi = np.percentile(l, 0.3), np.percentile(l, 99.7); l = np.clip((l - lo) / (hi - lo), 0, 1) ** 0.78
    l = l + 0.05 * (1 - l) * (l < 0.5); l = (np.clip(l, 0, 1) * 255).astype(np.uint8)
    lab[..., 0] = cv2.createCLAHE(1.2, (8, 8)).apply(l); im = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.15, 0, 255)
    im = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    return cv2.addWeighted(im, 1.4, cv2.GaussianBlur(im, (0, 0), 1.4), -0.4, 0)

def load(name):
    p = os.path.join(PH, name + ".jpg"); im = cv2.imread(p)
    s = 2300 / im.shape[0]; im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    return enhance(im)

def overlay(label):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for y in range(520):  # bottom shade
        a = int(150 * (y / 520) ** 1.7); d.line([(0, H - 520 + y), (W, H - 520 + y)], fill=(12, 28, 18, a))
    d.text((64, H - 300), label, font=font("Bold", 64), fill=(255, 255, 255, 255))
    d.rectangle([64, H - 205, 64 + 110, H - 198], fill=HONEY + (255,))
    d.text((64, H - 170), "Inside Nature's Nook", font=font("Medium", 40), fill=(255, 255, 255, 235))
    return np.array(o)

def card(big, lines):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 16], fill=PINE)
    lg = Image.open(os.path.join(os.path.dirname(__file__), "..", "img", "logo.png")).convert("RGBA")
    lw = 820; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    y = 520 if big else 330; im.paste(lg, ((W - lw) // 2, y), lg); y += lg.height + 60
    for t, f, c in lines:
        w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=c); y += f.size + 26
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

def cam(img, i, t, secs):
    h, w = img.shape[:2]; base = h * 9 / 16
    z0, z1 = 0.98, 0.84; ww = base * (z0 + (z1 - base * 0 - z0) * t) if False else base * (z0 + (z1 - z0) * t)
    hh = ww * 16 / 9; slack = max(w - ww, 0)
    f0, f1 = (0.25, 0.75) if i % 2 == 0 else (0.75, 0.25)
    cx = ww / 2 + slack * (f0 + (f1 - f0) * t); cy = h * (0.54 - 0.04 * t)
    x0 = min(max(cx - ww / 2, 0), w - ww); y0 = min(max(cy - hh / 2, 0), h - hh); s = W / ww
    return cv2.warpAffine(img, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def ease(t): return t * t * (3 - 2 * t)

def main(out, mode="full"):
    scenes = SCENES if mode == "full" else [s for s in SCENES if s[0] in SHORT]
    per = 2.3 if mode == "full" else 1.9
    XF = int(0.3 * FPS)
    intro = card(True, [("Health & Nutrition", font("Medium", 56), INK), ("Rexburg, Idaho", font("Medium", 56), PINE)])
    outro = card(False, [("Come see us", font("Bold", 84), PINE), ("160 E Valley River Rd #2", font("Medium", 52), INK), ("Rexburg, Idaho", font("Medium", 52), INK),
                         ("Mon–Fri 9–6  ·  Sat 9–5", font("Regular", 46), INK), ("Closed Sunday", font("Regular", 46), INK),
                         ("(208) 356-5284", font("Bold", 58), PINE), ("naturesnook.co", font("Bold", 58), PINE)])
    segs = [("card", intro, 1.8)] + [("photo", load(f), per, lab, i) for i, (f, lab) in enumerate(scenes)] + [("card", outro, 3.5)]
    ov = {s[3]: overlay(s[3]) for s in segs if s[0] == "photo"}
    ns = [int(round(s[2] * FPS)) for s in segs]; starts = []; t = 0
    for n in ns: starts.append(t); t += n - XF
    total = starts[-1] + ns[-1]
    def frame(si, k):
        s = segs[si]; n = ns[si]; t = k / max(n - 1, 1)
        if s[0] == "card": return s[1].copy()
        fr = cam(s[1], s[4], ease(t) * 0.9 + t * 0.1, s[2]).astype(np.float32)
        o = ov[s[3]]; a = (o[..., 3:4].astype(np.float32) / 255) * min(1, k / 8)
        return (fr * (1 - a) + o[..., :3][..., ::-1].astype(np.float32) * a)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", "-f", "mp4", out + ".tmp"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for g in range(total):
        act = [i for i in range(len(segs)) if starts[i] <= g < starts[i] + ns[i]]
        fr = frame(act[0], g - starts[act[0]])
        if len(act) == 2:
            j = act[1]; a = ease((g - starts[j]) / XF)
            nx = frame(j, g - starts[j])
            kx = max(3, int(40 * np.sin(np.pi * a)) | 1)          # whoosh: horizontal motion blur peaking mid-transition
            fr = cv2.blur(fr, (kx, 1)); nx = cv2.blur(nx, (kx, 1))
            fr = fr * (1 - a) + nx * a
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(out + ".tmp", out); print("ok", round(total / FPS, 1), "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "full")
