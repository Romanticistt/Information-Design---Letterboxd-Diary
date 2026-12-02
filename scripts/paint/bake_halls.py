"""Paint the corridor (or stairwell) before every room as it looks at the first step, the same way the rooms are
painted. On the page the walk becomes a slow push into this painting, centred on the door."""
import asyncio, sys, re, numpy as np
from PIL import Image, ImageFilter
from playwright.async_api import async_playwright
import painter
SECTIONS = {'living': 'living', 'kitchen': 'kitchen', 'basement': 'basement', 'garage': 'garage', 'bedroom': 'bedroom', 'study': 'study',
            'nursery': 'nursery', 'mirror': 'mirror', 'attic': 'attic', 'workshop': 'workshop', 'cinema': 'screening-room'}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1600, 'height': 960})
        await pg.goto('file:///home/claude/house/dist/index.html'); await pg.wait_for_timeout(900)
        only = [k for k in sys.argv[1:] if k in SECTIONS.values()]
        for (sec, key), (tag, walk) in [(it, w) for it in SECTIONS.items() if not only or it[1] in only for w in (('', 0), ('_near', 0.6))]:
            await pg.evaluate(f"(()=>{{const e=document.querySelector('#{sec}');window.scrollTo(0, e.offsetTop + (e.offsetHeight - innerHeight) * 0.12 * {walk} + 1)}})()"); await pg.wait_for_timeout(700)
            svg = await pg.evaluate(f"""(() => {{ const s = [...document.querySelectorAll('#{sec} svg')].find(s => s.getAttribute('viewBox') === '0 0 1000 600' && s.querySelector('polygon'));
                const c = s.cloneNode(true); c.querySelectorAll('[filter]').forEach(n => n.removeAttribute('filter')); return c.outerHTML }})()""")
            q = await b.new_page(viewport={'width': 2000, 'height': 1200})
            await q.set_content(f'<style>html,body{{margin:0;background:#000}} svg{{display:block;width:2000px;height:1200px}}</style>{svg}')
            await q.wait_for_timeout(200); await q.screenshot(path=f'src/hall_{key}{tag}.png'); await q.close()
            print(key, tag)
        await b.close()
if 'render' in sys.argv: asyncio.run(main())
BRIGHT = {'basement': 1.45}
for key in [k + t for k in ([k for k in sys.argv[1:] if k in SECTIONS.values()] or SECTIONS.values()) for t in ('', '_near')]:
    src = np.asarray(Image.open(f'src/hall_{key}.png').convert('RGB'))
    b = BRIGHT.get(key.replace('_near', ''), 1)
    if b != 1: src = np.clip(src.astype(np.float32) * b, 0, 255).astype(np.uint8)
    src = painter.drag(src, seed=11, direction='h' if key.startswith('basement') else 'v', length=(70, 240), width=(12, 26), jitter=0.22, detail=0.9, scorch=0, relief=3.5)
    stairs = key.startswith(('basement', 'attic'))   # steps need their edges kept, or the stairs dissolve
    out = painter.paint(src, seed=sum(map(ord, key)), radii=(14, 7, 4) if stairs else (20, 10, 5), scorch=0.45, detail=0.85 if stairs else 0.35)
    if key.startswith('basement'):   # draw the step edges back in, dark below each nosing and pale on it, like a brush line
        g = np.asarray(Image.open(f'src/hall_{key}.png').convert('L'), np.float32) / 255
        dy = np.zeros_like(g); dy[1:] = g[1:] - g[:-1]
        e = np.asarray(Image.fromarray((np.clip(np.abs(dy) * 6, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
        out = np.clip(out.astype(np.float32) * (1 - e * 0.65), 0, 255).astype(np.uint8)
    Image.fromarray(out).resize((1500, 900), Image.LANCZOS).save(f'out/hall_{key}.webp', quality=62, method=6)
