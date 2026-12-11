"""Walk the whole built page in a headless browser: jump to every chapter from the tape index, check the counter lands
on it, check every room's intertitle comes up after its door, and fail on any page error.

    npm run build && python3 tests/walk_e2e.py
"""
import os, sys
from playwright.sync_api import sync_playwright

PAGE = 'file://' + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dist', 'index.html')
errors, fails = [], []


def clear_quiz(pg):
    # a scene's quiz holds the walk until it is answered: the test answers "skip" and goes on, as a visitor could
    for _ in range(3):
        if not pg.locator('.quiz').count(): return
        pg.locator('.quiz .choices button', has_text='skip').click(); pg.wait_for_timeout(150)
        # a scene's question shows a reveal with Go in; a room's answer goes straight to its info card
        if pg.locator('.quiz .choices button', has_text='Go in').count():
            pg.locator('.quiz .choices button', has_text='Go in').click()
        pg.wait_for_timeout(1500)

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
            clear_quiz(pg)
            got = pg.locator('.display .ch').text_content().strip()
            if got != f'CH {want}': fails.append(f'{w}px: chapter {want} landed on {got}')
        # a quiz is asked once: the chapter pass above answered them all, so the quiz check runs in a fresh browser
        pg.close(); pg = b.new_page(viewport={'width': w, 'height': h})
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(PAGE); pg.wait_for_timeout(800)
        # every scene's quiz: it comes up before the scene (never before a room's door), and answering it lets the walk on.
        # A room's black card (its finding) shows as the walk moves past the quiz.
        ROOM_IDS = ['living', 'kitchen', 'basement', 'garage', 'bedroom', 'study', 'nursery', 'mirror', 'attic']
        for rid in ROOM_IDS + ['workshop', 'cinema', 'balcony']:
            top = pg.evaluate(f'document.getElementById("{rid}").offsetTop')
            h = pg.evaluate(f'document.getElementById("{rid}").offsetHeight')
            pg.evaluate(f'window.scrollTo(0, {top} + 20)'); pg.wait_for_timeout(300)
            if rid in ROOM_IDS and pg.locator('.quiz').count():
                fails.append(f'{w}px: {rid} quiz shows before the door')
            # a doorway scene's question waits for its door (a fifth of the way in), a room's a half way
            frac = 0.2 if rid in ['workshop', 'cinema', 'balcony'] else 0.5
            pg.evaluate(f'window.scrollTo(0, {top} + {frac} * ({h} - window.innerHeight))'); pg.wait_for_timeout(500)
            if not pg.locator('.quiz').count():
                fails.append(f'{w}px: {rid} quiz never shows'); continue
            pg.locator('.quiz .choices button', has_text='skip').click(); pg.wait_for_timeout(150)
            if rid in ROOM_IDS + ['workshop', 'cinema', 'balcony']:
                # a room's or doorway scene's answer goes straight to its info card: the verdict and the reveal, then the finding
                hit = False
                for _ in range(80):
                    el = pg.locator(f'#{rid} .intertitle')
                    if el.count() and float(el.first.evaluate('e => getComputedStyle(e).opacity')) > 0.9 and el.first.locator('.reveal').count():
                        hit = True; break
                    pg.wait_for_timeout(40)
                if not hit: fails.append(f'{w}px: {rid} info card with the reveal never shows after the question')
            else:
                pg.locator('.quiz .choices button', has_text='Go in').click()
            pg.wait_for_timeout(1500)
            clear_quiz(pg)
        pg.close()
    b.close()

for e in errors: print('page error:', e)
for f in fails: print('FAIL:', f)
print('walk ok' if not errors and not fails else f'{len(errors)} errors, {len(fails)} failures')
sys.exit(1 if errors or fails else 0)
