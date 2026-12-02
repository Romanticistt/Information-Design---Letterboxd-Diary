"""Standalone renders of the house SVG (front and back), each with all windows dark and with all windows fully lit,
on a transparent background, at 2x."""
import asyncio, re
from playwright.async_api import async_playwright
def G(v): return f"(()=>{{const e=document.querySelector('#garden');window.scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*{v}/1580)}})()"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1600, 'height': 1000})
        await pg.goto('file:///home/claude/house/dist/index.html'); await pg.wait_for_timeout(800)
        await pg.evaluate(G(75)); await pg.wait_for_timeout(800)
        svgs = await pg.evaluate("[...document.querySelectorAll('.turner svg')].map(s => s.outerHTML)")
        print(len(svgs))
        front, back = svgs[0], svgs[1]
        css = ":root{--pink:#d9939f;--pink-deep:#9e5663} html,body{margin:0;background:transparent} svg{width:2000px;height:1040px;display:block}"
        for name, svg in [('front', front), ('back', back)]:
            for state, extra in [('dark', '.win rect:nth-child(2){opacity:0!important}'), ('lit', '.win rect:nth-child(2){opacity:1!important;filter:none!important}')]:
                page = await b.new_page(viewport={'width': 2000, 'height': 1040})
                await page.set_content(f'<style>{css}{extra} .win rect{{transition:none!important}} .porch{{display:none}}</style>{svg}')
                await page.wait_for_timeout(200)
                await page.screenshot(path=f'/home/claude/paint/src/facade_{name}_{state}.png', omit_background=True)
                await page.close()
        await b.close()
asyncio.run(main())
