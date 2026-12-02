"""The balcony set as a painting: night sky, the far ground the landmarks stand on, the railing and the deck. Composed
here as flat shapes (no straight lines: the horizon wanders, the posts lean and differ), then painted like the rooms:
dragged strokes first, then strokes that follow the shapes. Same frame as before (1800 x 500 units, horizon at ~300,
railing at ~455), so the live landmarks still stand on the ground.

    python3 scripts/paint/bake_balcony.py   ->  scripts/paint/out/balcony_set.webp (copy it to src/art/)
"""
import numpy as np
from PIL import Image, ImageDraw
import os, painter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'balcony_set.webp')

S = 2                                  # paint at twice the size, then scale down
W, H = 1800 * S, 500 * S
rng = np.random.default_rng(11)
img = Image.new('RGB', (W, H))
d = ImageDraw.Draw(img)

# sky: deep blue at the top to a bruised violet at the horizon, with a few low bands of cloud
y = np.linspace(0, 1, H)[:, None, None]
top, low = np.array([22, 26, 64]), np.array([132, 92, 150])   # brighter than wanted: the painter darkens
sky = top + (low - top) * (y ** 1.6)
band = painter.lowfreq(rng, H, W, 260)[..., None]
sky = sky * (0.85 + 0.3 * band)
arr = np.broadcast_to(sky, (H, W, 3)).copy()
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(img)

# the far ground: a dark band whose top edge wanders a little, never a ruled line
xs = np.arange(0, W + 1, 12)
edge = 300 * S + (np.cumsum(rng.normal(0, 1.2, len(xs))) * S) + np.sin(xs / W * 7) * 5 * S
edge = edge - (edge.mean() - 300 * S)
d.polygon([(0, H)] + list(zip(xs.tolist(), edge.tolist())) + [(W, H)], fill=(40, 32, 52))
# a lighter strip right under the horizon, where the city glow lies
for k in range(3):
    e2 = edge + (8 + k * 9) * S
    d.line(list(zip(xs.tolist(), e2.tolist())), fill=(92 - k * 16, 64 - k * 10, 88 - k * 12), width=7 * S)

# the deck: warm concrete, lit from the open door behind
deck_top = 452 * S
for yy in range(deck_top, H):
    t = (yy - deck_top) / (H - deck_top)
    c = (int(78 + 40 * t), int(72 + 36 * t), int(64 + 30 * t))
    d.line([(0, yy), (W, yy)], fill=c)

src = np.asarray(img)
# long thin horizontal strokes, like the dragged skies in Lynch's paintings (short wide ones lay bricks)
src = painter.drag(src, seed=5, direction='h', length=(240, 700), width=(4, 11), jitter=0.12, detail=0.85, scorch=0, relief=3.0)
bg = painter.paint(src, seed=29, radii=(20, 10, 5), scorch=0.4, detail=0.35)

# the railing: posts that lean and differ, a top rail that sags between posts
post_col, rail_col = (176, 152, 150), (198, 172, 168)
rl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(rl)
x = 14 * S
pts = []
while x < W:
    lean = rng.normal(0, 1.4) * S
    w = (3.2 + rng.random() * 1.6) * S
    top_y = (455 + rng.normal(0, 1.5)) * S
    shade = int(rng.normal(0, 10))
    col = tuple(int(np.clip(c + shade, 0, 255)) for c in post_col)
    d.polygon([(x, H), (x + lean, top_y), (x + lean + w, top_y), (x + w, H)], fill=col + (255,))
    pts.append((x + lean + w / 2, top_y))
    x += (24 + rng.normal(0, 2.2)) * S
rail = []
for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
    for t in np.linspace(0, 1, 6, endpoint=False):
        rail.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + np.sin(t * np.pi) * 1.4 * S - 2 * S))
d.line(rail, fill=rail_col + (255,), width=int(5 * S), joint='curve')

# the railing is painted on its own, with strokes along the posts, so the posts stay posts
rl = painter.drag_rgba(np.asarray(rl), seed=13, direction='v', length=(30, 90), width=(4, 9), jitter=0.25, detail=0.9, scorch=0.2)
out = Image.alpha_composite(Image.fromarray(bg).convert('RGBA'), Image.fromarray(rl)).convert('RGB')
out = np.asarray(out)
Image.fromarray(out).resize((1800, 500), Image.LANCZOS).save(OUT, quality=72, method=6)
print(OUT)
