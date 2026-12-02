<script>
  import DataTable from './DataTable.svelte'
  import lawnArt from '../art/lawn.webp'
  import { watchlist, fmtDate, rand, clamp } from './rooms.js'
  import { inYear, sel } from './year.svelte.js'
  let { p = 0, ending = 0, drop = false } = $props()

  const DAY = 864e5
  const end = new Date('2026-11-30T12:00:00')
  const t0 = new Date(watchlist[0].d + 'T12:00:00')
  const span = end - t0
  const maxWait = (end - t0) / DAY

  // one plant per watchlist film: x = when it was added, height = how long it has waited
  const plants = watchlist.map((w, i) => {
    const t = new Date(w.d + 'T12:00:00')
    const row = Math.floor(rand(i + 7) * 6)
    const s = 0.55 + row * 0.09
    const wait = Math.round((end - t) / DAY)
    const soon = !w.y || +w.y >= 2027
    return { ...w, year: w.y, soon, i, row, s, wait,
      fx: (t - t0) / span, jit: (rand(i + 3) - 0.5) * 10,
      y: 200 + row * 36,
      h: (22 + 170 * Math.sqrt(wait / maxWait)) * s,
      lean: (rand(i + 11) - 0.5) * 10 * s }
  })
  const JAS = { jas: true, fx: 0, jit: 8, y: 388, h: 150, lean: 6, s: 1.3, i: -1 }
  // a stem is a bent brush stroke in one of a few dull greens, not a ruled line (leaves and a dark under-stroke were tried: too slow with 480 plants)
  const GREENS = ['#6f8f62', '#7f9f78', '#5f7d55', '#8aa27a', '#6b8a6b']
  const stemD = pl => { const x = X(pl), b = (rand(pl.i + 21) - 0.5) * 9 * pl.s
    return `M${x} ${pl.y} Q${x + b} ${pl.y - pl.h * 0.55} ${x + pl.lean} ${pl.y - pl.h}` }
  // one fence picket: uneven width, height and tilt
  const picket = k => ({ x: k * 26 + 4 + (rand(k + 5) - 0.5) * 4, top: 346 + rand(k + 9) * 12, tilt: (rand(k + 13) - 0.5) * 4, w: 13 + rand(k + 17) * 3 })
  const drawOrder = [...plants].sort((a, b) => a.row - b.row)
  const firstDay = plants.filter(pl => pl.d === watchlist[0].d)
  const years = [2023, 2024, 2025, 2026].map(y => ({ y, fx: (new Date(`${y}-01-01`) - t0) / span, jit: 0 }))

  const shown = $derived(Math.round(plants.length * clamp((p - 0.32) / 0.5)))
  const revealX = $derived(shown <= 0 ? 0 : X(plants[Math.min(shown, plants.length) - 1]) + 14)
  const finale = $derived(clamp((p - 0.86) / 0.08))
  let hover = $state(null), pinned = $state(null)
  let svgEl = $state()
  const active = $derived(hover ?? pinned)

  // distance from a point to a plant's stem, in garden units
  function dist(pl, x, y) {
    const x0 = X(pl), dx = pl.lean, dy = -pl.h
    const t = clamp(((x - x0) * dx + (y - pl.y) * dy) / (dx * dx + dy * dy))
    return Math.hypot(x - (x0 + t * dx), y - (pl.y + t * dy))
  }
  function nearest(e) {
    const m = svgEl.getScreenCTM()
    if (!m) return null
    const pt = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse())
    const jx = X(JAS) + JAS.lean, jy = JAS.y - JAS.h
    if (shown > 0 && Math.hypot(pt.x - jx, pt.y - jy) < 26) return JAS
    let best = null, bd = 16
    for (const pl of plants) {
      if (pl.i >= shown) break
      const d = dist(pl, pt.x, pt.y)
      if (d < bd) { bd = d; best = pl }
    }
    return best
  }
  function key(e) {
    if (!['ArrowLeft', 'ArrowRight', 'Escape'].includes(e.key)) return
    e.preventDefault()
    if (e.key === 'Escape') { pinned = null; return }
    const cur = pinned ? pinned.i : -1
    const next = clamp(cur + (e.key === 'ArrowRight' ? 1 : -1), 0, Math.max(0, shown - 1))
    pinned = plants[next]
  }
  let gw = $state(1000), gh = $state(400)
  // widen the garden instead of cropping it, so plants are never cut off
  const W = $derived(Math.max(gw < 700 ? 560 : 1000, 410 * gw / Math.max(1, gh - 64)))
  const X = pl => 30 + (W - 60) * pl.fx + pl.jit

  const waited = d => d < 60 ? `${d} days` : d < 730 ? `${Math.round(d / 30.4)} months` : `${(d / 365).toFixed(1)} years`
  const info = pl => pl.jas ? `Night-blooming jasmine: the ${firstDay.length} films waiting since day one, ${fmtDate(watchlist[0].d)}. ${firstDay.map(f => f.t).join(', ')}.` : `${pl.t}${pl.year ? ` (${pl.year})` : ''} · planted ${fmtDate(pl.d)} · ` + (pl.soon ? 'not out yet' : `waiting ${waited(pl.wait)}`)
</script>

<div class="garden" bind:clientWidth={gw} bind:clientHeight={gh}>
  <svg bind:this={svgEl} tabindex="0" onpointermove={e => hover = nearest(e)} onpointerleave={() => hover = null}
       onclick={e => pinned = nearest(e)} onkeydown={key} viewBox="0 0 {W} 410" preserveAspectRatio="xMidYMax meet" role="img"
       aria-label="A garden with one plant per watchlist film. Plants further right were added more recently; taller plants have waited longer. Use the left and right arrow keys to step through them.">
    <defs>
      <linearGradient id="houselight" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#f3dc9c" stop-opacity="0.13" /><stop offset="1" stop-color="#f3dc9c" stop-opacity="0" />
      </linearGradient>
    </defs>
    <image href={lawnArt} x="0" y="0" width={W} height="410" preserveAspectRatio="none" />
    <rect x="0" y="180" width={W} height="140" fill="url(#houselight)" />

    <clipPath id="grow"><rect x="0" y="0" width={revealX} height="410" /></clipPath>
    <g clip-path="url(#grow)" class="plants" style:opacity={finale > 0 ? 0.3 : 1} filter="url(#wobble)">
    {#each drawOrder as pl (pl.i)}
      {@const lit = false}
      <!-- a single year keeps the whole garden in place and fades the plants added in other years -->
      <g class="plant" style:opacity={sel.year === 'all' || inYear(pl.d) ? 1 : 0.12}>
        <path d={stemD(pl)} class="stem" class:lit stroke={GREENS[pl.i % GREENS.length]} stroke-width={1.8 * pl.s} />
        {#if pl.soon}
          {#each [0, 72, 144, 216, 288] as a}
            <circle cx={X(pl) + pl.lean + Math.cos(a * Math.PI / 180) * 5.5 * pl.s} cy={pl.y - pl.h + Math.sin(a * Math.PI / 180) * 5.5 * pl.s} r={4.6 * pl.s} class="petal" />
          {/each}
          <circle cx={X(pl) + pl.lean} cy={pl.y - pl.h} r={3 * pl.s} class="petal-in" />
        {:else}
          <ellipse cx={X(pl) + pl.lean} cy={pl.y - pl.h} rx={3.2 * pl.s} ry={4.2 * pl.s} transform="rotate({(rand(pl.i + 71) - 0.5) * 50} {X(pl) + pl.lean} {pl.y - pl.h})" class="bud" class:lit />
        {/if}
      </g>
    {/each}
    </g>
    {#if finale > 0}
      {#each firstDay as pl}
        <line x1={X(pl)} y1={pl.y} x2={X(pl) + pl.lean} y2={pl.y - pl.h} class="stem lit" stroke-width={2.4 * pl.s} />
        <circle cx={X(pl) + pl.lean} cy={pl.y - pl.h} r={3.6 * pl.s} class="bud lit" />
      {/each}
    {/if}

    <g class="jasmine-plant" style:opacity={shown > 0 ? 1 : 0}>
      <path d="M{X(JAS)} {JAS.y} Q{X(JAS) - 6} {JAS.y - 70} {X(JAS) + JAS.lean} {JAS.y - JAS.h}" stroke="#6f9a6a" stroke-width="3" fill="none" />
      {#each [[-14, 60, -30], [10, 95, 30], [-10, 120, -40]] as [dx, dy, r]}
        <ellipse cx={X(JAS) + dx} cy={JAS.y - dy} rx="10" ry="4" transform="rotate({r} {X(JAS) + dx} {JAS.y - dy})" fill="#5d8a58" />
      {/each}
      <g class="bloom" id="jasmine-bloom" style:transform-origin="{X(JAS) + JAS.lean}px {JAS.y - JAS.h}px">
        {#each [18, 90, 162, 234, 306] as a, k}
          <ellipse opacity={drop && k === 1 ? 0 : 1} cx={X(JAS) + JAS.lean + Math.cos(a * Math.PI / 180) * 10} cy={JAS.y - JAS.h + Math.sin(a * Math.PI / 180) * 10}
            rx="9" ry="4.2" transform="rotate({a} {X(JAS) + JAS.lean + Math.cos(a * Math.PI / 180) * 10} {JAS.y - JAS.h + Math.sin(a * Math.PI / 180) * 10})" fill="#fbf8ee" />
        {/each}
        <circle cx={X(JAS) + JAS.lean} cy={JAS.y - JAS.h} r="3.5" fill="#f3e6a8" />
      </g>
    </g>

    {#if active}
      <circle cx={X(active) + active.lean} cy={active.y - active.h} r="9" class="ring" />
      <line x1={X(active)} y1={active.y} x2={X(active) + active.lean} y2={active.y - active.h} class="hi" stroke-width={2.4 * active.s} />
    {/if}

    <g opacity={clamp((p - 0.3) / 0.1) * (1 - ending * 0.85)}>
      <!-- the fence is brushed, not ruled (the #paint filter is in App.svelte) -->
      <g filter="url(#paint)">
      <path d="M0 373 L{W} 371 L{W} 380 L0 381 Z" fill="#a99f86" />
      <path d="M0 393 L{W} 391 L{W} 400 L0 401 Z" fill="#a99f86" />
      {#each Array(Math.ceil(W / 26)) as _, k}
        {@const f = picket(k)}
        <polygon points="{f.x},410 {f.x + f.tilt},{f.top + 10} {f.x + f.w / 2 + f.tilt},{f.top} {f.x + f.w + f.tilt},{f.top + 9} {f.x + f.w},410" fill={rand(k + 23) > 0.85 ? '#b5ab92' : '#cfc5ab'} />
        <polygon points="{f.x + f.w * 0.68},410 {f.x + f.w * 0.68 + f.tilt},{f.top + 8} {f.x + f.w + f.tilt},{f.top + 9} {f.x + f.w},410" fill="#7d745f" opacity="0.75" />
      {/each}
      </g>
      {#each years as yr}
        <!-- the year signs are scraps of card tacked on crooked -->
        <g transform="rotate({(rand(+yr.y) - 0.5) * 7} {X(yr)} 385)">
          <rect x={X(yr) - 20} y="378" width="40" height="15" fill="#e8dfc8" filter="url(#paint)" />
          <text x={X(yr)} y="389" class="year" text-anchor="middle">{yr.y}</text>
        </g>
      {/each}
    </g>
  </svg>
  <p class="hoverline" aria-live="polite" style:opacity={1 - ending}>
    {#if active}{info(active)}{#if pinned && !hover} · arrow keys for the next one{/if}
    {:else if finale > 0.5}{firstDay.length} films have waited since the very first day: {firstDay.map(f => f.t).join(', ')}.
    {:else}Left to right: when they added it. Height: how long it has waited. Red roses: not out yet. The white jasmine by the gate: the oldest wait. Point anywhere near a plant.{/if}
  </p>
</div>

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="Watchlist films per year added, and how long they have waited" cols={['Year added', 'Films', 'Not out yet', 'Longest wait (days)']}
  rows={[...new Set(plants.map(p => p.d.slice(0, 4)))].sort().map(y => { const l = plants.filter(p => p.d.startsWith(y)); return [y, l.length, l.filter(p => p.soon).length, Math.max(...l.map(p => p.wait))] })} />

<style>
  .garden { position: absolute; left: 0; right: 0; bottom: 0; height: 54%; display: flex; flex-direction: column; padding-bottom: 58px;
    background: linear-gradient(to top, #1d3d1a 58px, transparent 58px); }
  svg { flex: 1; width: 100%; min-height: 0; display: block; }
  .plant { pointer-events: none; }
  .plants { transition: opacity 0.6s; }
  .stem { stroke: #7f9f78; stroke-linecap: round; fill: none; }
  .bud { fill: #a9c79f; }
  .lit { stroke: #f3dc9c; fill: #f3dc9c; }
  .petal { fill: #c8102e; }
  .petal-in { fill: #7a0a1c; }
  .jasmine { fill: #fbf8ee; filter: drop-shadow(0 0 3px #fffbe8aa); }
  svg { cursor: crosshair; outline: none; }
  svg:focus-visible { outline: 1px dashed #6f7a6c; outline-offset: -4px; }
  .ring { fill: none; stroke: #f3dc9c; stroke-width: 1.5; pointer-events: none; }
  .hi { stroke: #f3dc9c; stroke-linecap: round; pointer-events: none; }
  .jasmine-plant { transition: opacity 0.8s; }
  .bloom { filter: drop-shadow(0 0 9px #fffbe8); }
  /* the jasmine breathes by opacity, not by animating its glow: an animated filter is redrawn every frame */
  @media (prefers-reduced-motion: no-preference) { .bloom { animation: breathe 3.5s ease-in-out infinite alternate; } }
  @keyframes breathe { from { opacity: 0.8; } to { opacity: 1; } }
  .year { fill: #3b3a33; font: 11px var(--mono); }
  .hoverline { position: absolute; left: 50%; bottom: 12px; transform: translateX(-50%); z-index: 6; width: max-content; max-width: min(900px, 92vw); text-align: center; color: #e2dccf; font-size: 13px; line-height: 1.45; background: #000c; padding: 5px 14px; margin: 0; }
</style>
