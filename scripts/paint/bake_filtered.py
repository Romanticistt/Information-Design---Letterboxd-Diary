"""Rasterise parts of scenes that use the live #paint filter into images, so the filter isn't recomputed while
scrolling: the balcony's sky, hills, deck and railing, and the two screening-room sets."""
import asyncio
from playwright.async_api import async_playwright
def S(sel,f): return f"(()=>{{const e=document.querySelector('{sel}');window.scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*{f})}})()"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1600, 'height': 1000})
        await pg.goto('file:///home/claude/house/dist/index.html'); await pg.wait_for_timeout(900)
        defs = await pg.evaluate("document.querySelector('svg.defs').outerHTML")
        await pg.evaluate(S('#balcony', 0.5)); await pg.wait_for_timeout(900)
        bal = await pg.evaluate("""(() => { const s = document.querySelector('.view svg').cloneNode(true);
           [...s.children].forEach(n => { if (n.tagName === 'g' && n.getAttribute('filter') === 'url(#paint)' && !n.classList.contains('shape')) return; if (n.tagName === 'defs') return; n.remove() });
           s.setAttribute('viewBox', '-400 0 1800 500'); s.removeAttribute('preserveAspectRatio'); return s.outerHTML })()""")
        await pg.evaluate(S('#cinema', 0.5)); await pg.wait_for_timeout(1500)
        def grab(): return pg.evaluate("""(() => { const g = document.querySelector('#cinema svg g[transform] > g[filter]'); const s = g.closest('svg').cloneNode(false);
           s.innerHTML = g.closest('svg').querySelector('defs').outerHTML + g.outerHTML; s.setAttribute('viewBox', '0 -200 1000 1000'); s.removeAttribute('preserveAspectRatio'); return s.outerHTML })()""")
        home = await grab()
        await pg.evaluate("[...document.querySelectorAll('#cinema button')].find(b => /At the cinema/.test(b.textContent)).click()"); await pg.wait_for_timeout(4000)
        cin = await grab()
        for name, svg, w, h in [('balcony_set', bal, 3600, 1000), ('screening_home', home, 2000, 2000), ('screening_cinema', cin, 2000, 2000)]:
            q = await b.new_page(viewport={'width': w, 'height': h})
            await q.set_content(f'<style>[filter]{{filter:none!important}} html,body{{margin:0;background:transparent}} svg{{display:block;width:{w}px;height:{h}px}} svg.defs{{position:absolute;width:0;height:0}}</style>{svg.replace('filter="url(#paint)"','')}')
            await q.wait_for_timeout(600)
            await q.screenshot(path=f'out/{name}.png', omit_background=True); await q.close()
        await b.close()
asyncio.run(main())
from PIL import Image
import numpy as np, painter
for n, size in [('balcony_set', (1800, 500)), ('screening_home', (1000, 1000)), ('screening_cinema', (1000, 1000))]:
    src = np.asarray(Image.open(f'out/{n}.png').convert('RGBA'))
    out = painter.drag_rgba(src, seed=len(n), direction='v', length=(60, 220), width=(10, 22), jitter=0.2, detail=0.8, scorch=0.3)
    Image.fromarray(out).resize(size, Image.LANCZOS).save(f'out/{n}.webp', quality=72, method=6)
