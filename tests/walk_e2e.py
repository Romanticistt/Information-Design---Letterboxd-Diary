"""Walk the whole built page in a headless browser: jump to every chapter from the tape index, check the counter lands
on it, check every room's intertitle comes up after its door, and fail on any page error.

    npm run build && python3 tests/walk_e2e.py
"""
import os, sys
from playwright.sync_api import sync_playwright

PAGE = 'file://' + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dist', 'index.html')
errors, fails = [], []

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(1280, 800), (390, 844)]:
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.on('pageerror', lambda e: errors.append(str(e)))
        # posters come from Letterboxd; a missing poster is not a page error
        pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errors.append(m.text))
        pg.goto(PAGE); pg.wait_for_timeout(800)
        pg.click('.display'); pg.wait_for_timeout(200)
        n = pg.locator('.floors li').count()
        if n != 21: fails.append(f'{w}px: {n} chapters, expected 21')
        pg.keyboard.press('Escape')
        for i in range(n):
            pg.click('.display'); pg.wait_for_timeout(150)
            item = pg.locator('.floors li button').nth(i)
            want = item.locator('.n').text_content()
            item.click()
            # the deck leaves PAUSE once the jump starts (a jump to where it already is never starts)
            try: pg.wait_for_function('() => !document.querySelector(".vhs .mode").textContent.includes("PAUSE")', timeout=1500)
            except Exception: pass
            pg.wait_for_function('() => document.querySelector(".vhs .mode").textContent.includes("PAUSE")', timeout=15000)
            pg.wait_for_timeout(200)
            got = pg.locator('.display .ch').text_content().strip()
            if got != f'CH {want}': fails.append(f'{w}px: chapter {want} landed on {got}')
        # every room's intertitle: black, with its finding, only after the door
        for rid in ['living', 'kitchen', 'basement', 'garage', 'bedroom', 'study', 'nursery', 'mirror', 'attic', 'workshop', 'cinema', 'balcony']:
            top = pg.evaluate(f'document.getElementById("{rid}").offsetTop')
            pg.evaluate(f'window.scrollTo(0, {top} + 20)'); pg.wait_for_timeout(250)
            # the balcony has no door: its intertitle comes first
            if rid not in ('balcony', 'garden') and pg.locator(f'#{rid} .intertitle').count() and float(pg.locator(f'#{rid} .intertitle').evaluate('e => getComputedStyle(e).opacity')) > 0.05:
                fails.append(f'{w}px: {rid} intertitle shows before the door')
            H = pg.evaluate(f'document.getElementById("{rid}").offsetHeight')
            hit = False
            # '#garden' is the whole outside walk: the tree's intertitle sits in its middle, so look there closely
            for k in (range(40) if rid != 'garden' else [x / 10 for x in range(185, 216)]):
                pg.evaluate(f'window.scrollTo(0, {top} + {k} / 40 * ({H} - {h}))'); pg.wait_for_timeout(40)
                el = pg.locator(f'#{rid} .intertitle')
                if el.count() and float(el.first.evaluate('e => getComputedStyle(e).opacity')) > 0.95 and el.first.locator('.say').count():
                    hit = True; break
            if not hit: fails.append(f'{w}px: {rid} intertitle never shows')
        pg.close()
    b.close()

for e in errors: print('page error:', e)
for f in fails: print('FAIL:', f)
print('walk ok' if not errors and not fails else f'{len(errors)} errors, {len(fails)} failures')
sys.exit(1 if errors or fails else 0)
