#!/usr/bin/env python3
"""Clean vertical (1080x1920) walk-through reel: every photo is shown whole (3:4) in a bright frame, straightened and brightened,
with a slow steady push-in and long soft dissolves from one photo to the next (no whooshes, no bounce).
Usage: PHOTOS=dir python3 tools/tour_reel2.py OUT.mp4 [full|short]"""
import sys, os, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import photo_fix
W, H, FPS = 1080, 1920, 30
PY, PH_ = 200, 1440                         # photo window
F = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
font = lambda w, s: ImageFont.truetype(F % w, s)
PINE = (29, 117, 66); HONEY = (201, 150, 46); BG = (251, 249, 243); INK = (34, 34, 34)
PH = os.environ.get("PHOTOS", ".")
LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", "logo.png")).convert("RGBA")
SCENES = [
 ("IMG_7299", "Welcome in"), ("IMG_7300", "Hydration"), ("IMG_7301", "Protein & snacks"), ("IMG_7302", "Sports nutrition"),
 ("IMG_7303", "Candy & treats"), ("IMG_7304", "Grocery aisle"), ("IMG_7305", "Home & personal care"), ("IMG_7306", "Pantry & baking"),
 ("IMG_7307", "Chips, pasta & sauces"), ("IMG_7308", "Frozen foods"), ("IMG_7309", "Coolers"), ("IMG_7310", "Bulk herbs"),
 ("IMG_7311", "Herbs & tinctures"), ("IMG_7312", "Dairy, eggs & nuts"), ("IMG_7313", "Lozenges"), ("IMG_7314", "Natural remedies"),
 ("IMG_7315", "Vitamins & supplements"), ("IMG_7316", "Fiber & aloe"), ("IMG_7317", "Say hi to our fish"), ("IMG_7318", "Minerals & more"),
 ("IMG_7319", "Calcium & magnesium"), ("IMG_7320", "Teas & coffee"), ("IMG_7321", "Essential oils & diffusers"),
 ("IMG_7322", "Check out"), ("IMG_7323", "Thanks for stopping by"),
]
SHORT = ["IMG_7299", "IMG_7302", "IMG_7305", "IMG_7308", "IMG_7311", "IMG_7315", "IMG_7318", "IMG_7320", "IMG_7321", "IMG_7322"]

def frame_base(label):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    lw = 330; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
    im.paste(lg, ((W - lw) // 2, (PY - lg.height) // 2), lg)
    y = PY + PH_
    t = label; f = font("Bold", 62); w = d.textlength(t, font=f); d.text(((W - w) / 2, y + 62), t, font=f, fill=PINE)
    d.rectangle([W / 2 - 55, y + 160, W / 2 + 55, y + 166], fill=HONEY)
    s = "Nature's Nook  ·  Rexburg, Idaho"; f2 = font("Medium", 34); w = d.textlength(s, font=f2); d.text(((W - w) / 2, y + 190), s, font=f2, fill=INK)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

def load(name):
    im = cv2.imread(os.path.join(PH, name + ".jpg")); s = 1900 / im.shape[0]
    im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    if im.shape[1] / im.shape[0] > 0.8:
        pass
    o, _ = photo_fix.fix(im)
    h, w = o.shape[:2]; tw = h * 3 / 4                      # show the whole picture at 3:4 (trim only if wider)
    if w > tw: x0 = int((w - tw) / 2); o = o[:, x0:x0 + int(tw)]
    return o

def shot(img, t):
    h, w = img.shape[:2]; z = 1.0 + 0.06 * t                 # steady push-in, nothing else moves
    ww = w / z; hh = ww * PH_ / W; x0 = (w - ww) / 2; y0 = (h - hh) / 2 - h * 0.004 * t; s = W / ww
    return cv2.warpAffine(img, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, PH_), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def card(lines, logo_w, y0):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 16], fill=PINE)
    lg = LOGO.resize((logo_w, int(LOGO.height * logo_w / LOGO.width)), Image.LANCZOS); im.paste(lg, ((W - logo_w) // 2, y0), lg); y = y0 + lg.height + 60
    for t, f, c in lines:
        w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=c); y += f.size + 26
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

def main(out, mode="full"):
    scenes = SCENES if mode == "full" else [s for s in SCENES if s[0] in SHORT]
    per, xf_s = (2.9, 0.9) if mode == "full" else (2.3, 0.7)
    XF = int(xf_s * FPS)
    intro = card([("Health & Nutrition", font("Medium", 56), INK), ("Rexburg, Idaho", font("Medium", 56), PINE)], 820, 520)
    outro = card([("Come see us", font("Bold", 84), PINE), ("160 E Valley River Rd #2", font("Medium", 52), INK), ("Rexburg, Idaho", font("Medium", 52), INK),
                  ("Mon–Fri 9–6  ·  Sat 9–5", font("Regular", 46), INK), ("Closed Sunday", font("Regular", 46), INK),
                  ("(208) 356-5284", font("Bold", 58), PINE), ("naturesnook.co", font("Bold", 58), PINE)], 820, 330)
    segs = [("card", intro, 1.8)] + [("photo", load(f), per, frame_base(lab)) for f, lab in scenes] + [("card", outro, 3.6)]
    ns = [int(round(s[2] * FPS)) for s in segs]; starts = []; t = 0
    for n in ns: starts.append(t); t += n - XF
    total = starts[-1] + ns[-1]
    def frame(si, k):
        s = segs[si]; n = ns[si]
        if s[0] == "card": return s[1].astype(np.float32)
        fr = s[3].copy(); fr[PY:PY + PH_] = shot(s[1], k / max(n - 1, 1)); return fr.astype(np.float32)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", "-f", "mp4", out + ".tmp"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for g in range(total):
        act = [i for i in range(len(segs)) if starts[i] <= g < starts[i] + ns[i]]
        fr = frame(act[0], g - starts[act[0]])
        if len(act) == 2:
            j = act[1]; a = (g - starts[j]) / XF; a = a * a * (3 - 2 * a)
            fr = fr * (1 - a) + frame(j, g - starts[j]) * a
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(out + ".tmp", out); print("ok", round(total / FPS, 1), "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "full")
