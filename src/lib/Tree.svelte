<script>
  import DataTable from './DataTable.svelte'
  import treeArt from '../art/tree.webp'
  import tex from '../art/texture.webp'
  // The tree in the garden keeps the calendar. It opens on January; a click on a month (or the arrow keys)
  // changes the season, and the sky, ground and leaves run through the months in between.
  // Each month, the films you logged in that month (across all four years) hang from its branches, framed in their
  // room's colour, bright by rating. The sky, the ground, the leaves and what falls from the tree follow the season.
  import { ROOMS, clamp, rand, stars, fmtDate } from './rooms.js'
  import { yFilms, sel } from './year.svelte.js'
  import { Tween } from 'svelte/motion'
  import { cubicInOut } from 'svelte/easing'
  // active = the scene is on screen (arrow keys only work then)
  let { active = false, vw = 1200, onopen } = $props()


  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
  const roomOf = Object.fromEntries(ROOMS.map(r => [r.id, r]))
  const genreRooms = ROOMS.filter(r => r.id !== 'mirror')     // rewatches hang on the tree but do not "own" a month
  // all counts follow the year you picked ('all' = every year together)
  const byMonth = $derived(MONTHS.map((_, i) => yFilms().filter(f => +f.d.slice(5, 7) === i + 1).sort((a, b) => b.d.localeCompare(a.d))))
  const counts = $derived(byMonth.map(list => genreRooms.map(r => ({ r, n: list.filter(f => f.g === r.id).length }))))
  // a month's owner = the room with the most films; when rooms tie, the month is shared and said so
  const owners = $derived(counts.map(c => { const top = Math.max(...c.map(x => x.n)); return top ? c.filter(x => x.n === top).map(x => x.r) : [] }))
  const owner = $derived(owners.map(o => o[0]))
  const most = $derived(Math.max(1, ...byMonth.map(l => l.length)))
  const horror = $derived(owners.filter(o => o.length === 1 && o[0].id === 'basement').length)
  const others = $derived(owners.map((o, i) => [o, i]).filter(([o]) => o.length && !(o.length === 1 && o[0].id === 'basement')))
  const empty = $derived(owners.filter(o => !o.length).length)
  const names = o => o.map(r => r.genre.toLowerCase()).join(o.length > 2 ? ', ' : ' and ').replace(/, ([^,]*)$/, ' and $1')

  // ---- the tree: branches as quadratic curves [x0, y0, cx, cy, x1, y1, width] ----
  const B = [
    [500, 372, 420, 300, 250, 252, 15], [500, 372, 580, 300, 750, 252, 15],
    [500, 345, 455, 240, 360, 150, 12], [500, 345, 545, 240, 640, 150, 12],
    [500, 335, 502, 220, 498, 92, 10],
    [250, 252, 190, 236, 140, 282, 7], [750, 252, 810, 236, 860, 282, 7],
    [360, 150, 318, 118, 268, 112, 6], [640, 150, 682, 118, 732, 112, 6],
    [430, 296, 364, 318, 300, 352, 7], [570, 296, 636, 318, 700, 352, 7],
    [498, 160, 450, 120, 420, 70, 5], [498, 170, 550, 125, 585, 72, 5]
  ]
  const q = (b, t) => [(1 - t) ** 2 * b[0] + 2 * (1 - t) * t * b[2] + t * t * b[4], (1 - t) ** 2 * b[1] + 2 * (1 - t) * t * b[3] + t * t * b[5]]
  // hanging points along the branches, at least 36 units apart, middle of the crown first
  const hooks = (() => {
    const all = []
    B.forEach((b, i) => { for (let t = 0.3; t <= 1.001; t += 0.12) all.push(q(b, t)) })
    const out = []
    for (const pt of all.sort((a, b) => Math.hypot(a[0] - 500, a[1] - 215) - Math.hypot(b[0] - 500, b[1] - 215)))
      if (out.every(o => Math.hypot(o[0] - pt[0], o[1] - pt[1]) > 36)) out.push(pt)
    return out.map(([x, y], i) => ({ x, y, len: 10 + rand(i * 7 + 3) * 26 }))
  })()
  // the crown: a cloud of leaf clusters
  const leaves = Array.from({ length: 220 }, (_, i) => {
    const a = rand(i) * Math.PI * 2, r = Math.sqrt(rand(i + 300))
    return { x: 500 + Math.cos(a) * r * 380, y: 210 + Math.sin(a) * r * 155, r: 9 + rand(i + 600) * 16, k: rand(i + 900) }
  })

  // ---- the year: one palette per month, blended while you scroll between them ----
  //            sky top    sky low    ground     leaves     leaf density
  const PAL = [
    ['#0a111e', '#1d2a3d', '#8a95a3', '#000000', 0],     // Jan  snow
    ['#0b121f', '#22293d', '#7d8896', '#000000', 0],     // Feb
    ['#0d1420', '#2f2b3d', '#3d4a33', '#f2b3c8', 0.3],   // Mar  first blossom
    ['#0e1521', '#3a2d42', '#33502c', '#f4a9c4', 0.55],  // Apr
    ['#0d1622', '#2f3a3a', '#2f5a2a', '#9fd07a', 0.75],  // May
    ['#0c1824', '#29402f', '#2c5a26', '#4f9a45', 0.95],  // Jun  full green
    ['#0c1923', '#2f4630', '#2f5c26', '#478f3d', 1],     // Jul
    ['#0d1820', '#3a4330', '#3c5a28', '#5d8f3a', 0.95],  // Aug
    ['#10141c', '#45402a', '#51522a', '#b9a33d', 0.85],  // Sep  turning
    ['#120f16', '#4a2b1c', '#5a3f22', '#e07a2e', 0.75],  // Oct
    ['#110e14', '#3a2219', '#4a3322', '#b4472a', 0.4],   // Nov  bare again
    ['#0a101c', '#1f2638', '#6f7a88', '#000000', 0]      // Dec  snow
  ]
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16))
  const mix = (a, b, t) => '#' + hex(a).map((v, i) => Math.round(v + (hex(b)[i] - v) * t).toString(16).padStart(2, '0')).join('')

  // month = the one picked; the season (palette) tweens there, so a jump from January to October passes through the year
  let month = $state(0)
  const calm = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches
  const season_t = new Tween(0, { duration: 1100, easing: cubicInOut })
  const pick = i => { month = (i + 12) % 12; season_t.set(month, { duration: calm ? 0 : 400 + 90 * Math.abs(month - season_t.current) }) }
  const mt = $derived(clamp(season_t.current, 0, 11))
  const m = $derived(month)
  const base = $derived(Math.min(10, Math.floor(mt)))
  const blend = $derived(mt - base)
  const pal = $derived.by(() => {
    const a = PAL[base], b = PAL[base + 1]
    const leafA = a[4] ? a[3] : b[3], leafB = b[4] ? b[3] : a[3]
    return { top: mix(a[0], b[0], blend), low: mix(a[1], b[1], blend), ground: mix(a[2], b[2], blend),
      leaf: mix(leafA, leafB, blend), dense: a[4] + (b[4] - a[4]) * blend }
  })
  // what falls: snow in winter, petals in spring, fireflies in summer, leaves in autumn (crossfaded by month)
  const season = i => [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0][i]
  const fall = $derived([0, 1, 2, 3].map(s => (season(base) === s ? 1 - blend : 0) + (season(base + 1) === s ? blend : 0)))
  const snowCap = $derived(fall[0])
  const flakes = Array.from({ length: 26 }, (_, i) => ({ x: rand(i + 40) * 100, d: 7 + rand(i + 80) * 8, delay: -rand(i + 120) * 14, s: 0.6 + rand(i + 160) * 0.8 }))

  const hanging = $derived(byMonth[m].map((f, i) => ({ f, ...hooks[i % hooks.length] })))
  const glow = f => f.r == null ? 0 : (f.r / 5) ** 1.3
  let hover = $state(null)
  // the text plate can be closed so it doesn't cover the films on the branches
  let textOpen = $state(true)
  const caption = $derived(
    hover ? `${hover.t} (${hover.y}) · ${stars(hover.r)} · ${fmtDate(hover.d)} · ${roomOf[hover.g]?.name}`
    : narrow ? 'Tap a month to change the season, a poster for the film.' : `Click a month to change the season. The frame colour is the film's room, the brightness their rating.`)
  function key(e) {
    if (!active || e.target.closest?.('input, textarea')) return
    if (e.key === 'ArrowRight') { pick(month + 1); e.preventDefault() }
    if (e.key === 'ArrowLeft') { pick(month - 1); e.preventDefault() }
  }
  const narrow = $derived(vw < 700)
</script>

<svelte:window onkeydown={key} />

<div class="tree" style:--top={pal.top} style:--low={pal.low} style:--tex="url({tex})">
  <div class="fall" aria-hidden="true">
    {#each ['snow', 'petal', 'firefly', 'leaf'] as kind, s}
      <div class="layer {kind}" style:opacity={fall[s]}>
        {#if fall[s] > 0.01}
          {#each flakes as fl}<span style:left="{fl.x}%" style:animation-duration="{fl.d}s" style:animation-delay="{fl.delay}s" style:--s={fl.s}></span>{/each}
        {/if}
      </div>
    {/each}
  </div>

  <svg viewBox={narrow ? '170 50 660 530' : '0 0 1000 600'} preserveAspectRatio="xMidYMax meet" role="img"
    aria-label="A tree with the films they logged in {MONTHS[m]} hanging from it, {byMonth[m].length} films">
    <defs><linearGradient id="treeground" gradientUnits="userSpaceOnUse" x1="0" y1="560" x2="0" y2="900">
      <stop offset="0" stop-color={pal.ground} /><stop offset="1" stop-color="#050505" /></linearGradient></defs>
    <rect x="-3000" y="560" width="7000" height="3000" fill="url(#treeground)" />
    <ellipse cx="500" cy="566" rx="1400" ry="18" fill={pal.ground} />
    <ellipse cx="500" cy="574" rx="240" ry="16" fill="#000" opacity="0.25" />
    <!-- crown behind the branches -->
    <g opacity={pal.dense * 0.85}>
      {#each leaves as l}{#if l.k < 0.8}<ellipse cx={l.x} cy={l.y} rx={l.r} ry={l.r * 0.72} transform="rotate({l.k * 180 - 90} {l.x} {l.y})" fill={pal.leaf} opacity={0.3 + l.k * 0.55} />{/if}{/each}
    </g>
    <!-- trunk and branches -->
    <image href={treeArt} x="0" y="0" width="1000" height="600" preserveAspectRatio="none" />
    <!-- snow on the branches in winter -->
    <g stroke="#e8eef6" stroke-linecap="round" fill="none" opacity={snowCap * 0.7}>
      {#each B as b}<path d="M{q(b, 0.15)[0]} {q(b, 0.15)[1] - b[6] / 2} Q{b[2]} {b[3] - b[6] / 2} {q(b, 0.9)[0]} {q(b, 0.9)[1] - b[6] / 2}" stroke-width={Math.max(1.5, b[6] * 0.22)} />{/each}
    </g>
    <!-- the month's films, hung on strings -->
    {#key m}
      <g class="month">
        {#each hanging as h, i}
          {@const room = roomOf[h.f.g]}
          <g class="swing" style:transform-origin="{h.x}px {h.y}px" style:animation-delay="{-rand(i + m * 50) * 4}s, {i * 0.025}s"
            role="button" tabindex="0" aria-label="{h.f.t}, {stars(h.f.r)}, {room?.name}"
            onmouseenter={() => hover = h.f} onmouseleave={() => hover = null} onfocus={() => hover = h.f} onblur={() => hover = null}
            onclick={() => onopen?.(h.f)} onkeydown={e => e.key === 'Enter' && onopen?.(h.f)}>
            <line x1={h.x} y1={h.y} x2={h.x} y2={h.y + h.len} stroke="#d8cfc0" stroke-width="0.8" opacity="0.6" />
            <rect x={h.x - 13} y={h.y + h.len} width="26" height="38" fill={room?.chart} class:unrated={h.f.r == null} />
            {#if h.f.po}
              <image href={h.f.po} x={h.x - 11} y={h.y + h.len + 2} width="22" height="34" preserveAspectRatio="xMidYMid slice"
                style:filter="brightness({0.22 + glow(h.f) * 0.88}) saturate({0.15 + glow(h.f) * 0.95})" />
            {:else}
              <rect x={h.x - 11} y={h.y + h.len + 2} width="22" height="34" fill="#120e0c" opacity={1 - glow(h.f) * 0.6} />
            {/if}
          </g>
        {/each}
      </g>
    {/key}
    <!-- a few leaves in front of the films, so they hang inside the crown -->
    <g opacity={pal.dense * 0.9} pointer-events="none">
      {#each leaves as l}{#if l.k > 0.9}<circle cx={l.x} cy={l.y} r={l.r * 0.6} fill={pal.leaf} opacity="0.55" />{/if}{/each}
    </g>
  </svg>

  {#if textOpen}
  <header>
    <button class="close" onclick={() => textOpen = false} aria-label="Close the text">×</button>
    <h2>The tree in the garden</h2>
    <p>It keeps their calendar. Each month, the films they logged in it {sel.year === 'all' ? 'across all four years' : `in ${sel.year}`} hang from its branches.</p>
    <p class="finding">{sel.year === 'all' ? '' : `${sel.year}: `}Horror owns {horror} of {12 - empty} months{empty ? ` (${empty} without films)` : ''}.{others.length ? ' ' + others.map(([o, i]) => o.length > 1 ? `${MONTHS[i]} is a tie between ${names(o)}` : `${MONTHS[i]} goes to ${names(o)}`).join('; ') + '.' : ''}</p>
  </header>
  {:else}
  <button class="reopen" onclick={() => textOpen = true}>About the tree ▸</button>
  {/if}

  <div class="month-label" aria-live="polite">
    <strong>{MONTHS[m]}</strong>
    <span>{#if byMonth[m].length}{byMonth[m].length} {byMonth[m].length === 1 ? 'film' : 'films'} · {owners[m].length > 1 ? 'a tie: ' : 'mostly '}{#each owners[m] as r, k}{k ? ' / ' : ''}<b style:color={r.chart}>{r.genre}</b>{/each}{:else}no films{sel.year === 'all' ? '' : ` in ${sel.year}`}{/if}</span>
  </div>

  <div class="year" role="group" aria-label="Which room owns each month">
    {#each MONTHS as name, i}
      <button class:on={i === m} onclick={() => pick(i)} aria-pressed={i === m} aria-label="{name}: {byMonth[i].length} films{owners[i].length > 1 ? ', a tie between ' + names(owners[i]) : owners[i].length ? ', mostly ' + owner[i].genre : ''}">
        <span class="stack" style:opacity={byMonth[i].length ? 1 : 0.25}>
          {#each counts[i].filter(c => c.n) as c}<i style:height="{c.n / most * 100}%" style:background={c.r.chart}></i>{/each}
        </span>
        <span class="m">{name.slice(0, 1)}</span>
      </button>
    {/each}
  </div>
  <p class="cap">{caption}</p>
</div>

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="Films logged per calendar month" cols={['Month', 'Films']} rows={MONTHS.map((m, i) => [m, byMonth[i].length])} />

<style>
  .tree { position: absolute; inset: 0; overflow: hidden; background: linear-gradient(var(--top), var(--low) 78%); transition: background 0.4s; }
  /* the season's sky is the colour; the brush strokes come from a grey painted texture laid over it */
  .tree::before { content: ''; position: absolute; inset: 0; background: var(--tex) center / cover; mix-blend-mode: overlay; opacity: 0.9; pointer-events: none; }
  svg { position: absolute; left: 0; right: 0; bottom: 0; width: 100%; height: 100%; overflow: visible; }
  .swing { cursor: pointer; outline: none; transform-box: view-box; }
  .swing:hover rect, .swing:focus-visible rect { stroke: #fff; stroke-width: 1.5; }
  .swing rect.unrated { stroke-dasharray: 3 2; stroke: #5a504a; fill-opacity: 0.4; }
  @media (prefers-reduced-motion: no-preference) {
    .swing { animation: sway 4s ease-in-out infinite alternate, hang 0.6s ease-out both; }
  }
  @keyframes sway { from { transform: rotate(-3deg) } to { transform: rotate(3deg) } }
  @keyframes hang { from { opacity: 0; translate: 0 -14px } to { opacity: 1; translate: 0 0 } }

  /* the text sits on a dark plate so the branches and hanging films behind it don't run through the words */
  header { position: absolute; top: 76px; left: max(4vw, 16px); max-width: 26em; z-index: 2; background: #0b1226e0; padding: 14px 18px 16px; border-radius: 4px; box-shadow: 0 10px 30px -10px #000c; }
  h2 { font-family: var(--script) !important; font-size-adjust: 0.46; line-height: 1.2 !important; font-weight: 400; font-size: clamp(28px, 3.4vw, 44px); margin: 0; color: var(--ink); }
  header p { margin: 8px 0 0; color: var(--mute); font-size: 13px; line-height: 1.5; }
  header p.finding { color: var(--ink); }
  header .close { position: absolute; top: 4px; right: 8px; background: none; border: 0; color: var(--mute); font-size: 20px; line-height: 1; cursor: pointer; padding: 4px; }
  header .close:hover, header .close:focus-visible { color: var(--ink); }
  .reopen { position: absolute; top: 76px; left: max(4vw, 16px); z-index: 2; background: #0b1226e0; color: var(--ink); border: 0; border-radius: 4px; padding: 6px 12px; font: 12px var(--mono); cursor: pointer; }
  .month-label { position: absolute; top: 76px; right: max(4vw, 16px); text-align: right; text-shadow: 0 1px 8px #000; }
  .month-label strong { display: block; font-family: var(--serif); font-weight: 400; font-size: clamp(36px, 5vw, 64px); color: var(--ink); line-height: 1; }
  .month-label span { color: var(--mute); font-size: 13px; }
  .month-label b { font-weight: 400; }

  .year { position: absolute; left: 50%; bottom: 58px; z-index: 2; translate: -50% 0; display: grid; grid-template-columns: repeat(12, 1fr); gap: 6px;
    width: min(520px, 92vw); padding: 8px 10px; background: #0009; border-radius: 4px; }
  .year button { background: none; border: 0; padding: 0; cursor: pointer; display: flex; flex-direction: column; align-items: center; gap: 3px; opacity: 0.45; transition: opacity 0.2s; }
  .year button.on, .year button:hover, .year button:focus-visible { opacity: 1; }
  .stack { height: 40px; width: 100%; max-width: 22px; display: flex; flex-direction: column-reverse; }
  .stack i { display: block; width: 100%; }
  .m { font: 11px var(--mono); color: var(--ink); }
  .year button.on .m { color: #f3c46b; }
  /* the caption reads like a film subtitle: a solid black bar with plain sans-serif text */
  .cap { position: absolute; left: 50%; bottom: 12px; translate: -50% 0; width: max-content; max-width: min(760px, 92vw); margin: 0; text-align: center;
    font: 15px/1.3 'Helvetica Neue', Helvetica, Arial, sans-serif; color: #fff; background: #000; padding: 4px 12px; }

  /* what falls from the sky / the tree */
  .fall { position: absolute; inset: 0; pointer-events: none; }
  .layer { position: absolute; inset: 0; transition: opacity 0.6s; }
  .layer span { position: absolute; top: -20px; display: block; animation: drop linear infinite; scale: var(--s); }
  .snow span { width: 5px; height: 5px; border-radius: 50%; background: #eef3fa; opacity: 0.8; }
  .petal span { width: 8px; height: 5px; border-radius: 60% 0; background: #f4b6cb; }
  .leaf span { width: 10px; height: 7px; border-radius: 0 70%; background: #d4682a; }
  .firefly span { width: 4px; height: 4px; border-radius: 50%; background: #f6f2a0; box-shadow: 0 0 8px 2px #f6f2a088; top: auto; bottom: 10%; animation-name: float; }
  @keyframes drop { from { transform: translate(0, 0) rotate(0) } to { transform: translate(40px, 110vh) rotate(540deg) } }
  @keyframes float { 0%, 100% { transform: translate(0, 0); opacity: 0.2 } 50% { transform: translate(20px, -30vh); opacity: 1 } }
  @media (prefers-reduced-motion: reduce) { .fall { display: none; } }
  @media (max-width: 700px) {
    header p:not(.finding) { display: none; } header { top: 70px; } header p.finding { font-size: 11px; }
    .month-label { top: auto; bottom: 156px; left: 16px; right: auto; text-align: left; }
    svg { top: 200px; bottom: 150px; height: auto; }
    .year { bottom: 64px; }
  }
</style>
