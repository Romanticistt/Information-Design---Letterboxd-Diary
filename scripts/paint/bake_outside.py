"""Painted backgrounds for the outside scenes. Sources are SVG pieces taken from the live page (so geometry matches
exactly) or composed here, rendered at 2x, then repainted with painter.py."""
import asyncio, re, numpy as np
from PIL import Image
from playwright.async_api import async_playwright
import painter
def G(v): return f"(()=>{{const e=document.querySelector('#garden');window.scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*{v}/1580)}})()"

async def render(b, svg, w, h, path, transparent=False):
    pg = await b.new_page(viewport={'width': w, 'height': h})
    await pg.set_content(f'<style>html,body{{margin:0;background:{"transparent" if transparent else "#000"}}} svg{{width:{w}px;height:{h}px;display:block}}</style>{svg}')
    await pg.wait_for_timeout(150)
    await pg.screenshot(path=path, omit_background=transparent); await pg.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1600, 'height': 1000})
        await pg.goto('file:///home/claude/house/dist/index.html'); await pg.wait_for_timeout(800)
        # ---- road: the static set only (no dashes, no streaks), recoloured so the paint has something to hold
        road = await pg.evaluate("document.querySelector('.road svg').outerHTML")
        road = re.sub(r'<g[^>]*class="streaks"[\s\S]*?</g>', '', road)
        road = re.sub(r'<polygon[^>]*fill="#f2c230"[^>]*>', '', road)
        road = re.sub(r'style="transform:[^"]*"', '', road)
        road = road.replace('fill="#07070b"', 'fill="url(#rsky)"').replace('fill="#0b0a09"', 'fill="#3a2614"').replace('fill="#0f0d14"', 'fill="#0d1a1c"').replace('fill="#191716"', 'fill="#2b2824"')
        road = road.replace('<rect ', '<defs><linearGradient id="rsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050506"/><stop offset="0.8" stop-color="#0f3036"/><stop offset="1" stop-color="#1d4c52"/></linearGradient></defs><rect ', 1)
        await render(b, road, 2000, 1200, 'src/road_set.png')
        # ---- tree: trunk and branches only, as a cut-out
        await pg.evaluate(G(850)); await pg.wait_for_timeout(900)
        tree = await pg.evaluate("""(() => { const s = document.querySelector('svg[aria-label^="A tree"]'); const c = s.cloneNode(true);
            [...c.children].forEach(n => { const keep = (n.tagName === 'path' && n.getAttribute('fill') === '#1b1310') || (n.tagName === 'g' && n.getAttribute('stroke') === '#1b1310'); if (!keep && n.tagName !== 'defs') n.remove() });
            c.setAttribute('viewBox', '0 0 1000 600'); return c.outerHTML })()""")
        tree = tree.replace('#1b1310', '#3b2a20')
        await render(b, tree, 2000, 1200, 'src/tree_set.png', transparent=True)
        await b.close()

import sys
if 'render' in sys.argv: asyncio.run(main())

def save(arr, name, q=74):
    Image.fromarray(arr).save(f'out/{name}.webp', quality=q, method=6)

# road
src = np.asarray(Image.open('src/road_set.png').convert('RGB'))
save(np.asarray(Image.fromarray(painter.drag(src, seed=41, direction='h', length=(40, 140), width=(6, 14), jitter=0.16, detail=0.6)).resize((1400, 840), Image.LANCZOS)), 'road')
# tree trunk cut-out
src = np.asarray(Image.open('src/tree_set.png').convert('RGBA'))
save(np.asarray(Image.fromarray(painter.paint_rgba(src, seed=42, radii=(10, 5, 3), detail=0.2)).resize((1200, 720), Image.LANCZOS)), 'tree', 80)
# pool basin: pale deck edge, deep water lighter near the surface, as a cut-out (sky above stays transparent)
H, W, SURF = 940, 2000, 240
pool = np.zeros((H, W, 4), np.uint8)
pool[SURF - 12:SURF + 8, :, :3] = (205, 196, 180); pool[SURF - 12:SURF + 8, :, 3] = 255
y = np.arange(SURF, H)[:, None]
t = np.clip((y - SURF) / 260, 0, 1)
water = (np.array([30, 120, 150]) * (1 - t) + np.array([12, 58, 78]) * t)[..., None, :].repeat(W - 80, 1)[:, :, 0, :] if False else None
for yy in range(SURF + 8, H):
    k = min(1, (yy - SURF) / 260)
    pool[yy, 40:W - 40, :3] = (np.array([34, 124, 152]) * (1 - k) + np.array([10, 52, 72]) * k).astype(np.uint8); pool[yy, 40:W - 40, 3] = 255
save(np.asarray(Image.fromarray(painter.drag_rgba(pool, seed=43, direction='h', length=(60, 200), width=(8, 18), jitter=0.14, detail=0.3, scorch=0)).resize((1000, 470), Image.LANCZOS)), 'pool')
# sky: very dark navy dragged into violet at the bottom, a few painted stars
rng = np.random.default_rng(44)
h, w = 600, 1800
sky = np.zeros((h * 2, w * 2, 3), np.uint8)
for yy in range(h * 2):
    k = yy / (h * 2)
    sky[yy] = (np.array([6, 8, 18]) * (1 - k) + np.array([34, 26, 62]) * k).astype(np.uint8)
for _ in range(260):
    x, yy = rng.integers(0, w * 2), rng.integers(0, h * 2); r = rng.choice([2, 2, 3, 4])
    sky[max(0, yy - r):yy + r, max(0, x - r):x + r] = (235, 230, 210)
save(np.asarray(Image.fromarray(painter.drag(sky, seed=45, direction='v', length=(80, 280), width=(10, 24), jitter=0.3, detail=0.8)).resize((w, h), Image.LANCZOS)), 'sky')
# Blue Velvet sky behind the garden: deep saturated blue, dragged strokes
bv = np.zeros((1000, 1800, 3), np.uint8)
for yy in range(1000):
    k = yy / 1000
    bv[yy] = (np.array([8, 30, 92]) * (1 - k) + np.array([30, 70, 150]) * k).astype(np.uint8)
save(np.asarray(Image.fromarray(painter.drag(bv, seed=46, direction='v', length=(100, 320), width=(14, 30), jitter=0.13, detail=0, scorch=0.25)).resize((1440, 800), Image.LANCZOS)), 'bluesky')
# garden lawn: dark green bands, cut-out of the same height as the lawn (y 180..410 of a 410-high view)
lawn = np.zeros((820, 2000, 4), np.uint8)
for yy in range(360, 820):
    band = ((yy - 360) // 72) % 2
    lawn[yy, :, :3] = (40, 80, 34) if band else (52, 98, 42); lawn[yy, :, 3] = 255
save(np.asarray(Image.fromarray(painter.drag_rgba(lawn, seed=47, direction='h', length=(30, 110), width=(6, 14), jitter=0.18, detail=0, scorch=0)).resize((1000, 410), Image.LANCZOS)), 'lawn')
print('done')
