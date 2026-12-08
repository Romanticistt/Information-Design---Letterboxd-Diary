<script>
  import DataTable from './DataTable.svelte'
  import Hallway from './Hallway.svelte'
  import Stairs from './Stairs.svelte'
  import Intertitle from './Intertitle.svelte'
  // each room's set is painted (scripts/paint/bake_rooms.py); the posters hang live in front of it
  const ART = import.meta.glob('../art/room_*.webp', { eager: true, import: 'default' })
  const art = id => ART[`../art/room_${id}.webp`]
  import { ROOMS, stats, stars, fmtDate, rand, clamp, company, insight, guessFor } from './rooms.js'
  import { isSeen } from './seen.svelte.js'
  import { sel, yFilms, yFilmsIn, yearNote } from './year.svelte.js'
  let { room, p = 0, card = 1, vw = 1200, vh = 800, index = 0, mx = 0, my = 0, stairs = 'flat', onopen, exits = [], onexit = null, onplan = null } = $props()

  const list = $derived([...yFilmsIn(room.id)].reverse())  // newest first: top left; only the year you picked
  const s = $derived(stats(list))
  // the room's line: its fixed description for all years; for one year, how this room ranks in that year
  const line = $derived.by(() => {
    if (sel.year === 'all') return room.line
    const note = yearNote() ? ` (${yearNote()})` : ''
    if (!list.length) return `Empty in ${sel.year}${note}.`
    if (room.id === 'mirror') return `${list.length} ${list.length === 1 ? 'rewatch' : 'rewatches'} in ${sel.year}${note}.`
    const counts = ROOMS.filter(r => r.id !== 'mirror').map(r => yFilms().filter(f => f.g === r.id).length).sort((a, b) => b - a)
    const rank = counts.indexOf(list.length) + 1
    const word = ['', '', 'second ', 'third ', 'fourth ', 'fifth ', 'sixth ', 'seventh ', 'eighth '][rank]
    return rank === counts.length ? `The smallest room in ${sel.year}${note}.` : `The ${word}biggest of 8 rooms in ${sel.year}${note}.`
  })
  // what the data says about this room, against the rest of the house
  const finding = $derived(insight(room.id, yFilms(), sel.year !== 'all' && sel.year))
  // the guess before the finding: higher or lower than the rest of the diary (null when the gap is too small to ask)
  const guess = $derived(guessFor(room.id, yFilms()))
  let answer = $state(null)
  const mirror = room.id === 'mirror'
  // "AGAIN" written fast in lipstick: the letters are hand-shaped strokes (uneven size, leaning, the baseline climbing),
  // drawn as a thick waxy pass that skips in places, a second offset pass, and thin bright streaks where the wax
  // catches the light. Every point is nudged by a seeded jitter, so no line is ruled and nothing repeats exactly.
  const LETTERS = [
    [[[20, 150], [40, 92], [58, 34], [63, 26], [70, 40], [86, 96], [104, 152]], [[36, 104], [62, 96], [94, 99]]],                        // A
    [[[214, 50], [200, 26], [168, 22], [140, 44], [128, 84], [136, 128], [164, 150], [198, 146], [218, 122], [220, 102], [188, 100]]],     // G
    [[[250, 146], [270, 88], [290, 30], [297, 22], [304, 36], [320, 92], [338, 140]], [[264, 98], [292, 90], [326, 94]]],                  // A
    [[[372, 28], [370, 70], [369, 110], [368, 142]]],                                                                                       // I
    [[[408, 144], [410, 96], [416, 30], [418, 24], [438, 70], [462, 112], [484, 140], [488, 96], [492, 46], [496, 16]]],                   // N
  ]
  const rnd = (() => { let x = 7; return () => (x = (x * 16807) % 2147483647) / 2147483647 })()
  const smoothPath = pts => { let d = `M${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`
    for (let i = 0; i < pts.length - 1; i++) { const p0 = pts[i - 1] ?? pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] ?? p2
      d += ` C${(p1[0] + (p2[0] - p0[0]) / 6).toFixed(1)} ${(p1[1] + (p2[1] - p0[1]) / 6).toFixed(1)} ${(p2[0] - (p3[0] - p1[0]) / 6).toFixed(1)} ${(p2[1] - (p3[1] - p1[1]) / 6).toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}` }
    return d }
  const jit = (pts, a, dx = 0, dy = 0) => pts.map(([x, y]) => [x + dx + (rnd() - 0.5) * a - (y - 85) * 0.08, y + dy + (rnd() - 0.5) * a - x * 0.035])
  const strokes = (a, dx, dy) => LETTERS.flat().map(pts => smoothPath(jit(pts, a, dx, dy)))
  const LIPSTICK = [
    { c: '#9e0b24', w: 13, o: 0.82, dash: null, paths: strokes(5, 0, 0) },
    { c: '#c8102e', w: 8, o: 0.75, dash: '60 4 22 3 90 6', paths: strokes(6, 1.5, -1) },
    { c: '#e33350', w: 3.5, o: 0.5, dash: '30 9 14 12 40 7', paths: strokes(7, -1.5, -2.5) },
    { c: '#ff8a9c', w: 1.2, o: 0.45, dash: '18 14 6 20', paths: strokes(4, -2.5, -3.5) },
  ]
  let hover = $state(null)
  let wallsH = $state(0)

  const walk = $derived(clamp(p / 0.12))
  const door = $derived(clamp((p - 0.12) / 0.08))
  const shown = $derived(Math.ceil(list.length * clamp((p - 0.22) / 0.24)))
  // the lamp stutters on once the door is open
  const light = $derived.by(() => {
    const t = clamp((p - 0.19) / 0.07)
    return t >= 1 ? 1 : [0.08, 0.6, 0.12, 0.85, 0.4, 1][Math.floor(t * 6)]
  })
  const out = $derived(clamp((p - 0.94) / 0.06))

  // the wall reads like a diary: newest top left, and a small year card wherever a new year begins
  const items = $derived.by(() => {
    const out = []
    list.forEach((f, i) => {
      const y = f.d.slice(0, 4)
      // a year card travels together with the first poster of its year, so it never ends a row on its own
      if (i === 0 || y !== list[i - 1].d.slice(0, 4)) out.push({ year: y, n: list.filter(x => x.d.startsWith(y)).length, f, i })
      else out.push({ f, i })
    })
    return out
  })
  const years = $derived(items.filter(x => x.year).length)

  // smaller rooms keep their walls narrow so the props on the sides stay visible
  const maxW = $derived(mirror ? Math.min(vw * 0.94, 1240) : list.length > 50 || vw < 900 ? Math.min(vw * 0.92, 1240) : Math.min(920, vw * 0.72))
  // biggest frame size that still fits every film (and the year cards, which are 0.4 of a poster wide) on the wall
  const size = $derived.by(() => {
    // in the hallway mirror the posters sit inside the glass, so the gold frame and its padding come off
    const W = maxW - (mirror ? 96 : 0), H = (wallsH || vh - (vw < 700 ? 300 : 250)) * 0.97 - (mirror ? 130 : 0)
    for (let w = 150; w >= 22; w -= 2) {
      const cols = Math.max(1, Math.floor((W + 12) / (w + 12)))
      if (Math.ceil((list.length + years * 0.45) / cols) * (w * 1.5 + 16) + 10 <= H) return w
    }
    return 22
  })
  // brightness is the rating: five stars in full colour, low ratings dim and drained, unrated a dark outline
  const glow = f => f.r == null ? 0 : (f.r / 5) ** 1.3
  const KIND = { tv: ' · series', doc: ' · documentary' }
  const info = f => `${f.t} (${f.y}) · ${stars(f.r)} · ${fmtDate(f.d)}${KIND[f.k] ?? ''}`
</script>

{#snippet frame(f, i, reflect)}
  <button class="frame" class:unrated={f.r == null} class:small={size < 74} class:tv={f.k === 'tv'} class:doc={f.k === 'doc'} class:seen={!reflect && isSeen(f)}
    tabindex={reflect || i >= shown ? -1 : 0}
    aria-label={reflect ? undefined : info(f)}
    style:--g={glow(f)}
    class:poster={!!f.po} style:background-image={f.po ? `url(${f.po})` : null}
    style:transform="rotate({(rand(i + room.id.length * 31) - 0.5) * 5}deg) translateY({i < shown ? 0 : 24}px)"
    style:opacity={i < shown ? 1 : 0}
    onmouseenter={() => hover = f} onmouseleave={() => hover = null}
    onfocus={() => hover = f} onblur={() => hover = null}
    onclick={() => !reflect && onopen?.(f)}>
    {#if size >= 74 && !f.po}<span class="t">{f.t}</span><span class="r">{stars(f.r)}</span>{/if}
  </button>
{/snippet}

{#snippet wall(reflect)}
  <div class="wall" class:reflect style:--w="{size}px" style:max-width="{maxW - (mirror ? 64 : 0)}px" aria-hidden={reflect}>
    {#if !list.length && !reflect}<p class="empty">No films in this room in {sel.year}.</p>{/if}
    {#each items as it (it.f.d + it.f.t + it.i)}
      {#if it.year}
        <span class="yg">
          <span class="year" style:opacity={it.i < shown ? 1 : 0} title="{it.n} films in this room in {it.year}">{it.year}</span>
          {@render frame(it.f, it.i, reflect)}
        </span>
      {:else}
        {@render frame(it.f, it.i, reflect)}
      {/if}
    {/each}
  </div>
{/snippet}

<!-- the intertitle once the door is open: black, like the end credits, the room's finding (lib/Intertitle.svelte) -->
<Intertitle {card} role="{room.name} · {room.genre} · {list.length} {list.length === 1 ? 'film' : 'films'}" {finding} {guess} {answer} onanswer={a => answer = a} />
{#if stairs === 'flat'}<Hallway {room} a={walk} {index} {mirror} />{:else}<Stairs {room} a={walk} dir={stairs} />{/if}
<!-- the mirror has no door: the corridor ends at it and you step up close, so it fades in instead of opening -->
<div class="room grain" class:hall={mirror} style:--tint={room.tint} style:--lamp={room.lamp}
     style:clip-path={mirror ? null : `inset(0 calc(50% - ${door} * 50%))`} style:opacity={mirror ? door : null} style:visibility={door > 0 ? 'visible' : 'hidden'}>
  {#if !mirror}<div class="depth" style:transform="translate({mx * -16}px, {my * -10}px) scale(1.05)"><div class="set" style:background-image="url({art(room.id)})"></div></div>{/if}
  <div class="dim" style:opacity={(1 - light) * 0.9}></div>
  <header>
    <div>
      <h2>{room.name}</h2>
      <p class="genre">{room.genre} · {line}</p>
    </div>
    <dl>
      <div><dt>films</dt><dd>{s.n}</dd></div>
      {#if s.avg}<div><dt>average</dt><dd>{s.avg.toFixed(1)} ★</dd></div>{/if}
      {#if s.best}<div><dt>brightest</dt><dd>{s.best.t}</dd></div>{/if}
      {#if s.worst && s.n > 3}<div><dt>dimmest</dt><dd>{s.worst.t}</dd></div>{/if}
    </dl>
  </header>

  <!-- the other rooms and the garden, one tap away: leaving a room never means scrolling through the next one -->
  <nav class="exits" aria-label="Go to another room">
    {#each exits as e}
      {#if e.id === room.id}<span class="here" style:--lamp={e.lamp} aria-current="true">{e.name}</span>
      {:else}<button style:--lamp={e.lamp} onclick={() => onexit?.(e)}>{e.name}</button>{/if}
    {/each}
    <button class="plan" onclick={() => onplan?.()}>House plan</button>
  </nav>

  <div class="walls" class:glass={mirror} bind:clientHeight={wallsH} style:transform="translate({mx * 7}px, {my * 5}px)">
    {@render wall(false)}
    {#if mirror}
      <!-- written straight on the glass in lipstick, over the films, like the mirror in Black Swan -->
      <svg class="lipstick" viewBox="0 0 520 170" aria-hidden="true">
        <filter id="smear"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4" /><feDisplacementMap in="SourceGraphic" scale="4" /></filter>
        <g filter="url(#smear)" fill="none" stroke-linecap="round" stroke-linejoin="round">
          {#each LIPSTICK as pass}
            {#each pass.paths as d}<path {d} stroke={pass.c} stroke-width={pass.w} opacity={pass.o} stroke-dasharray={pass.dash} />{/each}
          {/each}
        </g>
      </svg>
    {/if}
  </div>

  <p class="hoverline" aria-live="polite">
    {#if hover}{info(hover)}{company(hover) ? ' · ' + company(hover) : ''}
    {:else}The brighter the poster, the higher their rating. Newest top left, oldest bottom right; the cards mark where each year begins.{/if}
  </p>
</div>
<div class="black" style:opacity={out}></div>

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="{room.name}, {room.genre}: {list.length} films, newest first" cols={['Film', 'Year', 'Watched', 'Rating']} rows={list.map(f => [f.t, f.y, f.d, f.r ?? 'unrated'])} />

<style>
  .room { position: absolute; inset: 0; background: var(--tint); display: flex; flex-direction: column; gap: 18px;
    padding: 76px max(4vw, 16px) 64px; transition: clip-path 0.05s linear; }
  .room::before { content: ''; position: absolute; inset: 0; pointer-events: none;
    background: radial-gradient(ellipse 60% 45% at 50% 0%, color-mix(in srgb, var(--lamp) 14%, transparent), transparent 70%); }
  header { position: relative; z-index: 1; display: flex; justify-content: space-between; align-items: end; gap: 24px; flex-wrap: wrap; max-width: 1240px; width: 100%; margin: 0 auto; }
  /* room names stay in the serif; the handwritten script is kept for the scene lines ("Behind the house, the pool.") */
  h2 { font-size: clamp(40px, 6vw, 64px); color: var(--lamp); font-family: var(--script) !important; font-size-adjust: 0.46; line-height: 1.2 !important; }
  header { text-shadow: 0 1px 2px #000, 0 0 12px #000c; }
  .genre { margin: 6px 0 0; color: var(--mute); font-size: 13px; max-width: 46ch; }
  dl { display: flex; gap: 26px; margin: 0; flex-wrap: wrap; }
  dt { color: var(--mute); font-size: 12px; }
  dd { margin: 0; font-size: 15px; max-width: 18ch; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .exits { position: relative; z-index: 2; display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; max-width: 1240px; width: 100%; margin: 0 auto; }
  .exits button, .exits .here { font: 12px var(--mono); letter-spacing: 0.04em; padding: 6px 10px; min-height: 32px; background: #000b; color: #e7e2d6; border: 0; border-left: 3px solid var(--lamp); cursor: pointer; }
  .exits button:hover, .exits button:focus-visible { background: #1b2a7a; color: #fff; outline: none; }
  .exits .here { color: #fff; box-shadow: inset 0 0 0 1px var(--lamp); cursor: default; }
  .exits .plan { border-left-color: #f2a0b8; color: #f2a0b8; }
  .walls { position: relative; z-index: 1; flex: 1; overflow: hidden; display: flex; flex-direction: column; justify-content: center; gap: 0; min-height: 0; }
  .wall { display: flex; flex-wrap: wrap; justify-content: center; align-items: flex-start; gap: 16px 12px; padding-top: 10px; max-width: 1240px; margin: 0 auto; }
  .frame { position: relative; width: var(--w); aspect-ratio: 2 / 3; border: 3px solid #241c17; padding: 6px; cursor: pointer;
    display: flex; flex-direction: column; justify-content: space-between; text-align: left;
    background: color-mix(in srgb, var(--lamp) calc(var(--g) * 85%), #0c0a0a);
    color: color-mix(in srgb, #120e0c calc(var(--g) * 100%), var(--lamp));
    transition: opacity 0.5s, transform 0.5s, filter 0.2s; }
  .frame.small { border-width: 2px; padding: 0; }
  /* a film the visitor has tapped as seen (lib/seen.svelte.js): a pink line around it, drawn outside the frame */
  .frame.seen { outline: 2px solid var(--pink); outline-offset: 3px; }
  /* posters: brightness and colour both follow the rating, so even a dark poster visibly drops when the rating is low */
  .frame.poster { background-size: cover !important; background-position: center !important; background-origin: border-box; padding: 0; color: transparent;
    border-color: #1a1412;
    filter: brightness(calc(0.22 + var(--g) * 0.88)) saturate(calc(0.15 + var(--g) * 0.95)) contrast(calc(0.8 + var(--g) * 0.25)); }
  .frame.poster.unrated { border-style: dashed; border-color: #5a504a; filter: brightness(0.3) grayscale(1); }
  .frame.unrated:not(.poster) { background-color: transparent; border: 1px dashed color-mix(in srgb, var(--lamp) 55%, transparent); color: var(--lamp); }
  .frame:hover, .frame:focus-visible { transform: scale(1.1) !important; z-index: 2; filter: none; }
  .empty { color: var(--mute); font-size: 14px; margin-top: 18vh; }
  /* series hang as a small CRT television with the poster on its screen; documentaries as a photo taped to the wall.
     No labels: the object tells you what it is, and the hover line says it in words */
  .frame.tv, .frame.doc { padding: 0 !important; border-style: solid !important; background-origin: padding-box !important; }
  /* the set's plastic body is the frame's own border, thick at the bottom where the knobs and speaker sit */
  .frame.tv { border-color: #302a25 !important; border-radius: 9px;
    border-width: calc(var(--w) * 0.1) calc(var(--w) * 0.09) calc(var(--w) * 0.3) !important; box-shadow: inset 0 0 6px 2px #000b, 0 3px 6px #0008; }
  .frame.tv::before { content: ''; position: absolute; left: 0; right: 0; bottom: calc(var(--w) * -0.3); height: calc(var(--w) * 0.3); pointer-events: none;
    background: radial-gradient(circle at 70% 50%, #a39888 0 calc(var(--w) * 0.055), transparent calc(var(--w) * 0.06)),
      radial-gradient(circle at 88% 50%, #a39888 0 calc(var(--w) * 0.055), transparent calc(var(--w) * 0.06)),
      repeating-linear-gradient(90deg, #15120f 0 2px, transparent 2px 5px) 4% 50% / 46% 38% no-repeat; }
  .frame.tv::after { content: ''; position: absolute; inset: 0; pointer-events: none; border-radius: 12% / 8%;
    background: repeating-linear-gradient(#0000 0 2px, #0000002a 2px 3px), radial-gradient(ellipse at 38% 30%, #ffffff26, transparent 50%);
    box-shadow: 0 0 0 3px #302a25, inset 0 0 8px 3px #000c; }
  .frame.doc { border-color: #ece6d8 !important; border-width: calc(var(--w) * 0.06) calc(var(--w) * 0.06) calc(var(--w) * 0.2) !important; box-shadow: 0 3px 6px #0008; }
  .frame.doc::after { content: ''; position: absolute; left: 22%; top: calc(var(--w) * -0.11); width: 56%; height: calc(var(--w) * 0.12); rotate: -5deg; pointer-events: none;
    background: #efe6c4c0; box-shadow: 0 1px 2px #0003; }
  .yg { display: flex; gap: 12px; align-items: flex-start; }
  /* the year cards: a small tab in the room's lamp colour, the year written upwards */
  .year { width: calc(var(--w) * 0.4); min-width: 16px; height: calc(var(--w) * 1.5); display: flex; align-items: center; justify-content: center;
    writing-mode: vertical-rl; transform: rotate(180deg); font: calc(min(13px, var(--w) * 0.2)) var(--mono); letter-spacing: 1px;
    color: var(--lamp); border-left: 1px solid color-mix(in srgb, var(--lamp) 50%, transparent); transition: opacity 0.5s; cursor: default; }
  .t { font-size: 11px; line-height: 1.25; overflow: hidden; display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; }
  .r { font-size: 11px; }
  .reflect { transform: scaleY(-1); opacity: 0.3; filter: blur(1px); pointer-events: none;
    mask-image: linear-gradient(to top, #000 0%, transparent 70%); -webkit-mask-image: linear-gradient(to top, #000 0%, transparent 70%); }
  /* the hallway mirror: red Lost Highway wall, a gold frame, and the films inside the silvered glass */
  .room.hall { background: radial-gradient(ellipse 70% 55% at 50% 22%, #7a2219cc, #3d0f0ccc 75%), var(--tex) center / cover, #5a1814; background-blend-mode: normal, overlay; }
  /* the mirror is painted, not machined: the gold frame is a separate layer drawn with the rough brush filter, and the
     glass is a dull silver worked with the same strokes as the walls */
  .walls.glass { position: relative; width: 100%; max-width: min(1240px, 94vw); margin: 0 auto; padding: 40px; justify-content: center; transform: rotate(-0.6deg);
    background: radial-gradient(ellipse 30% 60% at 0% 50%, #7a221955, transparent 70%), radial-gradient(ellipse 30% 60% at 100% 50%, #7a221955, transparent 70%),
      linear-gradient(160deg, #b9c2c8, #6c757b 26%, #9aa3a9 44%, #3c4347 62%, #7d868c 80%, #2f3538);
    box-shadow: 0 24px 50px -10px #000c, inset 0 0 0 2px #e8eef2aa, inset 0 0 0 6px #5a6268, inset 0 0 60px #0008; }
  /* the gold frame is its own brushed layer (rough filter), wide on every side */
  .walls.glass::before { content: ''; position: absolute; inset: -14px; pointer-events: none; z-index: 3; filter: url(#rough);
    border: 30px solid transparent; border-image: linear-gradient(135deg, #e8c46e, #8a5d1e 22%, #d9b464 45%, #6e4a17 70%, #c99a45) 1;
    box-shadow: inset 0 0 0 3px #8a6420; }
  /* glass in front of the films: two long reflection streaks and a soft hot spot catch the light across the posters */
  .walls.glass::after { content: ''; position: absolute; inset: 0; pointer-events: none; z-index: 2; mix-blend-mode: screen;
    background: linear-gradient(118deg, transparent 18%, #ffffff40 26%, #ffffff18 33%, transparent 40%, transparent 60%, #ffffff30 65%, transparent 71%),
      radial-gradient(ellipse 50% 35% at 25% 15%, #ffffff35, transparent 70%); }
  .lipstick { position: absolute; inset: 9% 7%; width: 86%; height: 82%; z-index: 3; pointer-events: none; will-change: transform; }   /* the smear filter is drawn once */
  @media (max-width: 700px) { .room { padding-bottom: 86px !important; } }
  .hoverline { position: absolute; left: 50%; bottom: 12px; transform: translateX(-50%); z-index: 6; width: max-content; max-width: min(900px, 92vw); text-align: center; color: #e2dccf; font-size: 13px; line-height: 1.45; background: #000; padding: 5px 14px; margin: 0; }
  .depth { position: absolute; inset: 0; transition: transform 0.4s ease-out; }
  .set { position: absolute; inset: 0; background: center bottom / cover no-repeat; }
  .dim { position: absolute; inset: 0; background: #000; z-index: 2; pointer-events: none; }
  .walls { transition: transform 0.4s ease-out; }
  .black { position: absolute; inset: 0; background: #000; pointer-events: none; z-index: 6; }
</style>
