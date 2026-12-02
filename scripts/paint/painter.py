"""Repaint a clean scene render as a thick mixed-media painting in the spirit of David Lynch's paintings:
layered brush strokes that follow the shapes (so every edge of the original stays where it was), paint relief
lit from the top left, muddy dark palette, scorched patches, scratches in the paint, a little grain.

    painted = paint(source_rgb_array, seed=1, backdrop='night')
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def _blur(a, r):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255

def lowfreq(rng, h, w, scale):
    s = rng.random((h // scale + 2, w // scale + 2))
    return np.asarray(Image.fromarray((s * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255

def backdrop(rng, h, w, kind, horizon=0.545):
    """a painted ground behind the drawn set: long dragged strokes in the sky (black into teal), short horizontal
    knife strokes on the earth (ochre and rust, with dark smears), the way Lynch builds his grounds"""
    col = Image.new('RGB', (w, h), (14, 14, 16)); hgt = Image.new('L', (w, h), 0)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hgt)
    n1, n2 = lowfreq(rng, h, w, 120), lowfreq(rng, h, w, 35)
    hy = horizon * h
    def skyc(x, y):
        t = np.clip((y / h - 0.04) / max(0.2, horizon - 0.08) + (n1[int(y), int(x)] - 0.5) * 0.8, 0, 1)
        teal = np.array([26, 92, 104]) if n2[int(y), int(x)] < 0.62 else np.array([58, 132, 140])
        return np.array([12, 12, 15]) * (1 - t) + teal * t
    def earthc(x, y):
        c = np.array([160, 98, 42]) * (0.62 + 0.5 * n2[int(y), int(x)])
        if n1[int(y), int(x)] > 0.66: c = c * 0.35 + np.array([28, 20, 14]) * 0.65
        return c
    for _ in range(int(w * h / 260)):
        x, y = rng.uniform(0, w - 1), rng.uniform(0, hy)
        c = np.clip(skyc(x, y) + rng.normal(0, 5, 3) + rng.normal(0, 4), 0, 255).astype(int)
        L = min(rng.uniform(60, 240), hy + 4 - y); pts = [(x, y)]
        for k in range(5): pts.append((pts[-1][0] + rng.normal(0, 1.5), pts[-1][1] + L / 5))
        wd = int(rng.uniform(10, 24)); dc.line(pts, fill=tuple(c), width=wd); dh.line(pts, fill=int(rng.integers(60, 255)), width=max(1, wd // 2))
    dc.rectangle([0, hy, w, h], fill=(96, 60, 28))
    for _ in range(int(w * (h - hy) / 90)):
        x, y = rng.uniform(-30, w), rng.uniform(hy - 3, h - 1)
        c = np.clip(earthc(min(w - 1, max(0, x)), y) + rng.normal(0, 6, 3), 0, 255).astype(int)
        L = rng.uniform(25, 90); pts = [(x, y)]
        for k in range(4): pts.append((pts[-1][0] + L / 4, pts[-1][1] + rng.normal(0, 1)))
        wd = int(rng.uniform(4, 10)); dc.line(pts, fill=tuple(c), width=wd); dh.line(pts, fill=int(rng.integers(60, 255)), width=max(1, wd // 2))
    a = np.asarray(col, np.float32) / 255
    hm = np.asarray(hgt.filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255
    gy, gx = np.gradient(hm)
    return a * np.clip(1 + (-gx - gy) * 3, 0.8, 1.2)[..., None]

def paint(src, seed=1, radii=(26, 13, 6), threshold=0.06, backdrop_kind=None, mask_dark=0.09, grade=True, scorch=0.5, horizon=0.545, detail=0.75, vary=0.0):
    rng = np.random.default_rng(seed)
    src = src.astype(np.float32) / 255 if src.dtype == np.uint8 else src
    h, w, _ = src.shape
    orig = src.copy()
    if vary:   # flat colour gives flat paint: mottle it first, the way a ground is never one colour
        n = np.stack([lowfreq(rng, h, w, s_) for s_ in (140, 140, 140)], 2) - 0.5
        n2 = lowfreq(rng, h, w, 45)[..., None] - 0.5
        src = np.clip(src * (1 + n2 * vary * 2.2) + n * vary * 0.5, 0, 1)
    subject = None
    if backdrop_kind:          # plain near-black parts of the render become the painted backdrop
        lum = src.mean(2, keepdims=True)
        bd = backdrop(rng, h, w, backdrop_kind, horizon)
        subject = np.clip((lum - mask_dark) / 0.05, 0, 1)
        subject = _blur(subject.repeat(3, 2), 1.5)[..., :1]
        src = src * subject + bd * (1 - subject)
    canvas = Image.new('RGB', (w, h), (18, 16, 16)); hgt = Image.new('L', (w, h), 0)
    dc, dh = ImageDraw.Draw(canvas), ImageDraw.Draw(hgt)
    for r in radii:
        ref = _blur(src, r * 0.6)
        g = ref.mean(2)
        gy, gx = np.gradient(_blur(g[..., None].repeat(3, 2), 2).mean(2))
        cur = np.asarray(canvas, np.float32) / 255
        err = np.abs(cur - ref).sum(2)
        step = r
        H2, W2 = (h // step) * step, (w // step) * step
        cells = err[:H2, :W2].reshape(H2 // step, step, W2 // step, step).transpose(0, 2, 1, 3).reshape(H2 // step, W2 // step, -1)
        mean = cells.mean(2); arg = cells.argmax(2)
        th = -1 if r == radii[0] else threshold if r == radii[1] else threshold * 2.2
        ys, xs = np.nonzero(mean > th)
        order = rng.permutation(len(ys))
        for i in order:
            cy, cx = ys[i], xs[i]; a = arg[cy, cx]
            y0 = cy * step + a // step; x0 = cx * step + a % step
            col = ref[y0, x0]
            pts = [(x0, y0)]; x, y = float(x0), float(y0); lastdx, lastdy = 0, 0
            for k in range(int(rng.integers(2, 6))):
                yy, xx = int(min(h - 1, max(0, y))), int(min(w - 1, max(0, x)))
                if np.abs(ref[yy, xx] - col).sum() > 0.18 and k > 0: break
                ddx, ddy = -gy[yy, xx], gx[yy, xx]                     # along the edge, not across it
                n = np.hypot(ddx, ddy)
                if n < 1e-4: ddx, ddy = (0.15, 1.0) if r > 8 else (1.0, 0.1)   # flat areas: dragged strokes
                else: ddx, ddy = ddx / n, ddy / n
                if lastdx * ddx + lastdy * ddy < 0: ddx, ddy = -ddx, -ddy
                x += ddx * r * 0.9; y += ddy * r * 0.9; lastdx, lastdy = ddx, ddy
                pts.append((x, y))
            c = np.clip(col + rng.normal(0, 0.025, 3), 0, 1)
            width = max(2, int(r * rng.uniform(0.8, 1.25)))
            if len(pts) == 1: pts.append((x0 + 1, y0 + 1))
            dc.line(pts, fill=tuple((c * 255).astype(int)), width=width)
            dh.line(pts, fill=int(rng.integers(60, 255)), width=max(1, int(width * 0.5)))
    img = np.asarray(canvas, np.float32) / 255
    painted_subject_only = subject is not None
    # paint relief, lit from the top left
    hm = np.asarray(hgt.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    gy, gx = np.gradient(hm)
    img = img * np.clip(1 + (-gx - gy) * 2.4, 0.84, 1.16)[..., None]
    if subject is not None:   # the backdrop keeps its own long strokes; the stroke painter only shows on the set
        m = np.clip(_blur(subject.repeat(3, 2), 3)[..., :1] * 1.6, 0, 1)
        img = img * m + bd * (1 - m)
    if detail:   # thin lines of the original (a railing, window bars) are drawn back into the paint, like a pencil under the oil
        d = np.abs(orig - _blur(orig, 2.5)).sum(2)
        e = np.clip((d - 0.12) * 3, 0, 1)[..., None] * detail
        img = img * (1 - e) + orig * e
    if grade:   # muddy the digital colours: warm blacks, a little teal in the shadows, ochre in the mid tones
        lum = img.mean(2, keepdims=True)
        sat = 0.82
        img = lum + (img - lum) * sat
        img = img * 0.94 + np.array([0.035, 0.03, 0.02]) * (1 - lum) + np.array([0.02, 0.0, -0.02]) * lum
    # scorched patches along an edge or two
    if scorch:
        yy, xx = np.mgrid[0:h, 0:w]
        burn = np.zeros((h, w), np.float32)
        for _ in range(2):
            cx, cy = rng.choice([rng.uniform(-0.08, 0.06), rng.uniform(0.94, 1.08)]) * w, rng.uniform(-0.15, 0.25) * h
            r0 = rng.uniform(0.12, 0.2) * w
            burn = np.maximum(burn, np.clip(1 - np.hypot(xx - cx, (yy - cy) * 1.3) / r0 + (lowfreq(rng, h, w, 24) - 0.5) * 0.7, 0, 1))
        img = img * (1 - np.clip(burn * 1.5, 0, 0.92) * scorch * 1.6)[..., None]
    # scratches: thin pale lines dragged through the wet paint
    sc = Image.new('L', (w, h), 0); ds = ImageDraw.Draw(sc)
    for _ in range(40):
        x0, y0 = rng.uniform(0, w), rng.uniform(0, h); L = rng.uniform(20, 120); ang = rng.normal(np.pi / 2, 0.5)
        ds.line([(x0, y0), (x0 + np.cos(ang) * L, y0 + np.sin(ang) * L)], fill=int(rng.integers(60, 160)), width=1)
    s = np.asarray(sc, np.float32)[..., None] / 255
    img = img * (1 - s * 0.6) + np.array([0.8, 0.72, 0.58]) * s * 0.6
    img = np.clip(img + rng.normal(0, 0.018, img.shape), 0, 1)
    return (img * 255).astype(np.uint8)

if __name__ == '__main__':
    import sys
    src = np.asarray(Image.open(sys.argv[1]).convert('RGB'))
    out = paint(src, backdrop_kind=sys.argv[3] if len(sys.argv) > 3 else None)
    Image.fromarray(out).save(sys.argv[2], quality=88)


def paint_rgba(rgba, seed=1, radii=(18, 9, 4), ground_from=None, scorch=0, **kw):
    """paint a cut-out (RGBA) and give it a ragged painted edge; transparent parts stay transparent.
    ground_from: y (px) below which the alpha fades out towards the left and right edges, so a strip of ground
    melts into whatever painted backdrop sits behind it"""
    rng = np.random.default_rng(seed + 100)
    a = rgba[..., 3:4].astype(np.float32) / 255
    rgb = rgba[..., :3].astype(np.float32) / 255
    fill = np.array([0.08, 0.06, 0.055])
    src = rgb * a + fill * (1 - a)
    out = paint((src * 255).astype(np.uint8), seed=seed, radii=radii, scorch=scorch, **kw).astype(np.float32) / 255
    h, w = a.shape[:2]
    # ragged edge: blur the alpha, add stroke-sized noise, re-threshold
    ab = _blur(a.repeat(3, 2), 3)[..., :1]
    n = lowfreq(rng, h, w, 6)[..., None]
    alpha = np.clip((ab - 0.5 + (n - 0.5) * 0.45) * 6 + 0.5, 0, 1)
    if ground_from is not None:
        x = np.linspace(0, 1, w)[None, :, None]
        ramp = np.clip(np.minimum(x, 1 - x) / 0.22, 0, 1) ** 1.5
        y = np.arange(h)[:, None, None]
        deep = np.clip((y - ground_from) / (h - ground_from), 0, 1)
        alpha = np.where(y >= ground_from, alpha * ramp * (1 - deep * 0.55), alpha)
    return (np.concatenate([out, alpha], 2) * 255).astype(np.uint8)


def drag(src, seed=1, direction='v', length=(60, 220), width=(8, 20), density=1.0, jitter=0.09, detail=0.5, scorch=0.3, relief=3.0):
    """paint by dragging long strokes of the source's own colour across it (vertical for skies and water,
    horizontal for ground), with only the brightness jittered, so a flat colour becomes worked paint without
    picking up new hues; a final pass keeps the source's edges"""
    rng = np.random.default_rng(seed)
    src = src.astype(np.float32) / 255 if src.dtype == np.uint8 else src
    h, w, _ = src.shape
    col = Image.new('RGB', (w, h)); hgt = Image.new('L', (w, h), 0)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hgt)
    base = _blur(src, 2)
    dc.rectangle([0, 0, w, h], fill=tuple((base.mean((0, 1)) * 255).astype(int)))
    col.paste(Image.fromarray((base * 255).astype(np.uint8)))
    blot = lowfreq(rng, h, w, 60)
    n = int(w * h / (np.mean(length) * np.mean(width)) * 2.6 * density)
    for _ in range(n):
        x, y = rng.uniform(0, w - 1), rng.uniform(0, h - 1)
        c = src[int(y), int(x)] * (1 + rng.normal(0, jitter) + (blot[int(y), int(x)] - 0.5) * jitter * 2.5)
        L = rng.uniform(*length); wd = rng.uniform(*width)
        pts = [(x, y)]
        for k in range(5):
            if direction == 'v': pts.append((pts[-1][0] + rng.normal(0, 1.4), pts[-1][1] + L / 5))
            else: pts.append((pts[-1][0] + L / 5, pts[-1][1] + rng.normal(0, 1.0)))
        # stop the stroke where the source changes colour, so shapes keep their edges
        cut = len(pts)
        for k, (px, py) in enumerate(pts):
            if not (0 <= px < w and 0 <= py < h) or np.abs(src[int(py), int(px)] - src[int(y), int(x)]).sum() > 0.12: cut = k; break
        if cut < 2: continue
        dc.line(pts[:cut], fill=tuple((np.clip(c, 0, 1) * 255).astype(int)), width=int(wd))
        dh.line(pts[:cut], fill=int(rng.integers(50, 255)), width=max(1, int(wd * 0.5)))
    img = np.asarray(col, np.float32) / 255
    hm = np.asarray(hgt.filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255
    gy, gx = np.gradient(hm)
    img = img * np.clip(1 + (-gx - gy) * relief, 0.8, 1.2)[..., None]
    if detail:
        d = np.abs(src - _blur(src, 2.5)).sum(2)
        e = np.clip((d - 0.1) * 3, 0, 1)[..., None] * detail
        img = img * (1 - e) + src * e
    if scorch:
        yy, xx = np.mgrid[0:h, 0:w]
        burn = np.zeros((h, w), np.float32)
        for cx in (rng.uniform(-0.08, 0.05) * w, rng.uniform(0.95, 1.08) * w):
            cy = rng.uniform(-0.15, 0.2) * h; r0 = rng.uniform(0.12, 0.2) * w
            burn = np.maximum(burn, np.clip(1 - np.hypot(xx - cx, (yy - cy) * 1.3) / r0 + (lowfreq(rng, h, w, 24) - 0.5) * 0.7, 0, 1))
        img = img * (1 - np.clip(burn * 1.5, 0, 0.92) * scorch * 1.6)[..., None]
    img = np.clip(img + rng.normal(0, 0.016, img.shape), 0, 1)
    return (img * 255).astype(np.uint8)


def drag_rgba(rgba, seed=1, **kw):
    rng = np.random.default_rng(seed + 100)
    a = rgba[..., 3:4].astype(np.float32) / 255
    rgb = rgba[..., :3].astype(np.float32) / 255
    out = drag((rgb * a * 255).astype(np.uint8), seed=seed, **kw).astype(np.float32) / 255
    h, w = a.shape[:2]
    ab = _blur(a.repeat(3, 2), 3)[..., :1]
    n = lowfreq(rng, h, w, 6)[..., None]
    alpha = np.clip((ab - 0.5 + (n - 0.5) * 0.45) * 6 + 0.5, 0, 1)
    return (np.concatenate([out, alpha], 2) * 255).astype(np.uint8)
