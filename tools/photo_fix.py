"""Straighten and brighten store photos: vertical (keystone) correction from the shelf edges, white balance, exposure."""
import cv2, numpy as np

def vertical_vp(gray):
    h, w = gray.shape
    e = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 50, 140)
    L = cv2.HoughLinesP(e, 1, np.pi / 360, 80, minLineLength=h // 7, maxLineGap=10)
    if L is None: return None
    segs = []
    for x1, y1, x2, y2 in L.reshape(-1, 4):
        a = np.degrees(np.arctan2(x2 - x1, y2 - y1)); a = (a + 90) % 180 - 90
        if abs(a) < 25: segs.append((x1, y1, x2, y2))
    if len(segs) < 6: return None
    ls = [np.cross([x1, y1, 1.0], [x2, y2, 1.0]) for x1, y1, x2, y2 in segs]
    ls = [l / np.linalg.norm(l[:2]) for l in ls]
    rng = np.random.default_rng(1); best, bn = None, 0
    for _ in range(400):
        i, j = rng.choice(len(ls), 2, replace=False); v = np.cross(ls[i], ls[j])
        if abs(v[2]) < 1e-9: continue
        vx, vy = v[0] / v[2], v[1] / v[2]
        n = 0
        for (x1, y1, x2, y2), l in zip(segs, ls):
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            d1 = np.array([x2 - x1, y2 - y1], float); d2 = np.array([vx - mx, vy - my], float)
            c = abs(d1 @ d2) / (np.linalg.norm(d1) * np.linalg.norm(d2) + 1e-9)
            if c > np.cos(np.radians(1.2)): n += 1
        if n > bn: bn, best = n, (vx, vy)
    return (best, bn, len(segs)) if best else None

def keystone(im):
    h, w = im.shape[:2]
    r = vertical_vp(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
    if not r or r[1] < 6: return im, None
    (vx, vy), n, tot = r
    if abs(vy) < 2.5 * h or abs(vx) > 4 * w or n < 0.5 * tot: return im, None   # only trust a clear, far-away vertical vanishing point
    cx, cy = w / 2, h / 2; px, py = vx - cx, vy - cy
    if abs(py) < 1.2 * h and abs(px) < 6 * w: pass
    d2 = px * px + py * py
    a, b = -px / d2, -py / d2
    H0 = np.array([[1, 0, 0], [0, 1, 0], [a, b, 1.0]])
    t = np.arctan2(px, py) if py > 0 else np.arctan2(-px, -py)   # rotate so the vanishing direction is vertical
    c, s = np.cos(t), np.sin(t); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    T = np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1.0]]); Ti = np.linalg.inv(T)
    H = Ti @ R @ H0 @ T
    corners = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32).reshape(-1, 1, 2)
    wc = cv2.perspectiveTransform(corners, H).reshape(-1, 2)
    # scale/translate so the warped quad's central area fills the frame: map the inscribed box to full frame
    xs, ys = wc[:, 0], wc[:, 1]
    x0 = max(xs[0], xs[3]); x1 = min(xs[1], xs[2]); y0 = max(ys[0], ys[1]); y1 = min(ys[2], ys[3])
    sc = min(w / max(x1 - x0, 1), h / max(y1 - y0, 1)); sc = min(sc, 1.6)
    ccx, ccy = (x0 + x1) / 2, (y0 + y1) / 2
    S = np.array([[sc, 0, w / 2 - sc * ccx], [0, sc, h / 2 - sc * ccy], [0, 0, 1.0]])
    out = cv2.warpPerspective(im, S @ H, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return out, (round(vx), round(vy), n, tot, round(sc, 2))

def brighten(im, target=0.64):
    f = im.astype(np.float32)
    lum = f.mean(2); thr = np.percentile(lum, 97); m = f[lum >= thr].reshape(-1, 3).mean(0)   # white patch (ceiling/walls)
    g = np.clip(m.mean() / m, 0.9, 1.12); f = np.clip(f * g, 0, 255).astype(np.uint8)
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB); l = lab[..., 0].astype(np.float32) / 255
    lo, hi = np.percentile(l, 0.5), np.percentile(l, 99.5); l = np.clip((l - lo) / (hi - lo), 0, 1)
    gam = np.clip(np.log(target) / np.log(max(l.mean(), 0.05)), 0.55, 1.0); l = l ** gam
    lab[..., 0] = (l * 255).astype(np.uint8)
    lab[..., 0] = cv2.createCLAHE(1.1, (6, 6)).apply(lab[..., 0])
    o = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    hsv = cv2.cvtColor(o, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.1, 0, 255)
    o = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    return cv2.addWeighted(o, 1.35, cv2.GaussianBlur(o, (0, 0), 1.3), -0.35, 0)

def fix(im):
    k, info = keystone(im)
    return brighten(k), info
