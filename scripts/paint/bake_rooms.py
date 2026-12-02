"""Paint every room's set. Each room's backdrop SVG is screenshot in place (so its own styles apply) at 2:1,
with the posters, text and hallway hidden, then repainted with big strokes and saved as WebP."""
import asyncio, sys, numpy as np
from PIL import Image
from playwright.async_api import async_playwright
import painter
ROOMS = ['living', 'kitchen', 'basement', 'garage', 'bedroom', 'study', 'nursery', 'attic']
HIDE = """.walls, header, h2, p, nav, .lift, .display, .home, .stats, .hoverline, .grain::after, figure, .cap, .lipstick { visibility: hidden !important }
 .depth { transform: none !important } .room { clip-path: none !important; visibility: visible !important }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 2400, 'height': 1200})
        await pg.goto('file:///home/claude/house/dist/index.html'); await pg.wait_for_timeout(900)
        await pg.add_style_tag(content=HIDE)
        for r in ROOMS:
            await pg.evaluate(f"(()=>{{const e=document.querySelector('#{r}');window.scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*0.6)}})()")
            await pg.wait_for_timeout(1000)
            el = await pg.query_selector(f'#{r} .depth svg')
            await el.screenshot(path=f'src/room_{r}.png')
        await b.close()
if 'render' in sys.argv: asyncio.run(main())
for r in [a for a in sys.argv[1:] if a in ROOMS] or ROOMS:
    src = np.asarray(Image.open(f'src/room_{r}.png').convert('RGB'))
    # walls first get long dragged strokes of their own colour, then the set is painted over it with strokes that follow its shapes
    src = painter.drag(src, seed=7, direction='v', length=(80, 260), width=(12, 28), jitter=0.2, detail=0.9, scorch=0, relief=3.5)
    out = painter.paint(src, seed=sum(map(ord, r)), radii=(20, 10, 5), scorch=0.45, detail=0.3)
    Image.fromarray(out).resize((1600, 800), Image.LANCZOS).save(f'out/room_{r}.webp', quality=74, method=6)
    print(r)
