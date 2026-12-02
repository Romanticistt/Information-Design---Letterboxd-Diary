<script>
  import DataTable from './DataTable.svelte'
  import homeArt from '../art/screening_home.webp'
  import cinemaArt from '../art/screening_cinema.webp'
  // The screening room, next to the attic: who you watched with, and where.
  // At home it is David Lynch's own screening room: grey walls, slatted wood panels, a big screen and stepped rows
  // of orange wooden box seats with black cushions. A film tagged "cinema" takes you to Club Silencio from
  // Mulholland Drive: red curtains, red velvet seats, blue light. The way between them is the film's blue box:
  // it appears on an empty seat, the camera goes into its dark, and comes out in the other room.
  // The seats are seen from behind, rows getting smaller toward the screen. The people sit in the middle row,
  // behind the seat backs: you, plus one per person tagged on the entry (never more than two). Shapes, never names.
  import { Tween } from 'svelte/motion'
  import { linear } from 'svelte/easing'
  import { clamp, stars, fmtDate } from './rooms.js'
  import { yFilms, sel, yearNote } from './year.svelte.js'
  let { active = false, onopen } = $props()

  const calm = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches
  const people = f => f.tags.filter(t => t !== 'cinema').length
  const atCinema = f => f.tags.includes('cinema')

  // filters: where and who, combined with the year from the tapes
  let where = $state('any'), who = $state('any')
  const okWhere = (f, w = where) => w === 'any' || (w === 'cinema') === atCinema(f)
  const okWho = (f, w = who) => w === 'any' || (w === 'alone') === (people(f) === 0)
  const all = $derived(yFilms())                                       // in watch order
  const list = $derived(all.filter(f => okWhere(f) && okWho(f)))
  const countWhere = w => all.filter(f => okWhere(f, w) && okWho(f)).length
  const countWho = w => all.filter(f => okWhere(f) && okWho(f, w)).length

  // which film is on the screen: you click through, or press play
  let pos = $state(0)
  $effect(() => { sel.year; where; who; pos = 0; playing = false })
  const film = $derived(list[Math.min(pos, list.length - 1)])
  const step = d => { if (list.length) pos = (pos + d + list.length) % list.length }
  let playing = $state(false)
  $effect(() => {
    if (!playing || !active) return
    const id = setInterval(() => { if (pos >= list.length - 1) playing = false; else pos++ }, 1400)
    return () => clearInterval(id)
  })
  function key(e) {
    if (!active || e.target.closest?.('input, textarea')) return
    if (e.key === 'ArrowRight') { step(1); e.preventDefault() }
    if (e.key === 'ArrowLeft') { step(-1); e.preventDefault() }
  }

  // the blue box: phase runs 0 -> 1. Into the box until 0.5 (the room swaps in the dark), out of it after.
  let goal = $state(0), shown = $state(0)
  const phase = new Tween(1, { duration: 1800, easing: linear })
  $effect(() => {
    const t = film && atCinema(film) ? 1 : 0
    if (t === goal) return
    goal = t
    if (calm) { shown = t; return }
    phase.set(0, { duration: 0 }).then(() => phase.set(1, { duration: 1800 }))
  })
  $effect(() => { if (phase.current >= 0.5) shown = goal })
  const p = $derived(phase.current)
  const deep = $derived(p < 0.5 ? (p / 0.5) ** 3 : ((1 - p) / 0.5) ** 3)   // 0 = in the room, 1 = inside the box
  const dark = $derived(clamp(1 - Math.abs(p - 0.5) / 0.16))
  const boxOn = $derived(p > 0 && p < 1)
  const BX = 712, BY = 548                                              // the box sits on the empty seat right of the people
  const cin = $derived(shown === 1)
  const scr = $derived(cin ? { x: 150, y: 60, w: 700, h: 300 } : { x: 200, y: 66, w: 600, h: 272 })

  // three rows seen from behind, smaller toward the screen; the people sit in the middle row
  const ROWS = [{ top: 404, s: 0.62, n: 9 }, { top: 452, s: 0.8, n: 7 }, { top: 528, s: 1, n: 6 }]
  const seatX = (r, i) => 500 + (i - (r.n - 1) / 2) * 104 * r.s
  const MID = ROWS[1]
  const seatOf = [3, 2, 4]                                               // you in the middle, then left, then right
  const seated = $derived(film ? 1 + Math.min(2, people(film)) : 0)

  const kind = f => atCinema(f) ? 'cin' : people(f) ? 'with' : 'alone'
  const whoText = f => people(f) === 0 ? 'alone' : people(f) === 1 ? 'with one person' : `with ${people(f)} people`
  let hover = $state(null)
  // the controls take the bottom of the screen, so the room is lifted to keep the people above them
  let rw = $state(1200)
  const lift = $derived(rw < 700 ? 110 : 40)
  const pick = f => { const i = list.indexOf(f); if (i >= 0) { pos = i; playing = false } }
</script>

<svelte:window onkeydown={key} />

{#snippet seat(r, i)}
  {@const x = seatX(r, i)} {@const s = r.s} {@const t = r.top}
  {#if cin}
    <!-- red velvet seat from behind -->
    <path d="M{x - 40 * s} {t + 86 * s} L{x - 40 * s} {t + 14 * s} Q{x - 40 * s} {t} {x - 26 * s} {t} L{x + 26 * s} {t} Q{x + 40 * s} {t} {x + 40 * s} {t + 14 * s} L{x + 40 * s} {t + 86 * s} Z" fill="#7a0f18" />
    <path d="M{x - 30 * s} {t + 10 * s} L{x + 30 * s} {t + 10 * s}" stroke="#5a0a12" stroke-width={3 * s} />
    <rect x={x + 41 * s} y={t + 34 * s} width={10 * s} height={52 * s} fill="#3a070b" />
  {:else}
    <!-- Lynch's orange box seat from behind: a wooden back panel, the black cushion just showing above it -->
    <rect x={x - 42 * s} y={t - 5 * s} width={84 * s} height={9 * s} rx={3 * s} fill="#161616" />
    <rect x={x - 44 * s} y={t + 2 * s} width={88 * s} height={84 * s} fill="#c8641f" />
    <rect x={x - 44 * s} y={t + 2 * s} width={88 * s} height={5 * s} fill="#e07a30" />
    <rect x={x + 44 * s} y={t + 26 * s} width={8 * s} height={60 * s} fill="#9c4c17" />
  {/if}
{/snippet}

{#snippet person(k)}
  {@const x = seatX(MID, seatOf[k])} {@const s = MID.s} {@const t = MID.top}
  <g class="person" transform="translate({x} {t}) scale({s})">
    {#if k === 2}
      <path d="M-25 -30 Q-25 -74 0 -77 Q25 -74 25 -30 Q22 -14 0 -12 Q-22 -14 -25 -30 Z" class="sil" />
    {:else}
      <ellipse cx="0" cy="-40" rx="19" ry="23" class="sil" />
      {#if k === 1}<circle cx="0" cy="-68" r="9" class="sil" />{/if}
      {#if k === 0}<path d="M-19 -46 Q-14 -66 1 -64 Q17 -63 19 -44" class="sil" />{/if}
    {/if}
    <path d="M-38 30 Q-36 -2 -12 -12 L12 -12 Q36 -2 38 30 Z" class="sil" />
  </g>
{/snippet}

<div class="room" bind:clientWidth={rw}>
  <svg viewBox="0 {lift} 1000 600" preserveAspectRatio="xMidYMid slice" role="img"
       aria-label="The screening room. {film ? `Now showing ${film.t}, watched ${whoText(film)}${atCinema(film) ? ' at the cinema' : ' at home'}.` : ''}">
    <defs>
      <linearGradient id="fold" x1="0" x2="1"><stop offset="0" stop-color="#4a0b10" /><stop offset="0.5" stop-color="#a3141d" /><stop offset="1" stop-color="#4a0b10" /></linearGradient>
      <radialGradient id="scrglow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#cfe0ff" stop-opacity="0.16" /><stop offset="1" stop-color="#cfe0ff" stop-opacity="0" /></radialGradient>
    </defs>
    <!-- the whole room zooms into the blue box and back out of it -->
    <g transform="translate({BX} {BY}) scale({1 + deep * 60}) translate({-BX} {-BY})">
      <!-- the two rooms are paintings (scripts/paint/bake_filtered.py) -->
      <image href={cin ? cinemaArt : homeArt} x="0" y="-200" width="1000" height="1000" preserveAspectRatio="none" />

      <!-- the screen, and the projector beam from the booth behind you -->
      <ellipse cx={scr.x + scr.w / 2} cy={scr.y + scr.h / 2} rx={scr.w * 0.8} ry={scr.h} fill="url(#scrglow)" />
      <polygon points="470,700 530,700 {scr.x + scr.w},{scr.y + scr.h} {scr.x},{scr.y}" fill="#bcd2ff" opacity="0.05" class="beam" />
      <rect x={scr.x - 8} y={scr.y - 8} width={scr.w + 16} height={scr.h + 16} fill="#101012" />
      <rect x={scr.x} y={scr.y} width={scr.w} height={scr.h} fill="#05060a" />
      {#if film}
        {#key film.d + film.t}
          <g class="now" role="button" tabindex="0" aria-label="Open the entry for {film.t}" onclick={() => onopen?.(film)} onkeydown={e => e.key === 'Enter' && onopen?.(film)}>
            {#if film.po}
              <image href={film.po} x={scr.x + scr.w / 2 - scr.h * 0.31} y={scr.y + scr.h * 0.04} width={scr.h * 0.62} height={scr.h * 0.92} preserveAspectRatio="xMidYMid slice" />
            {:else}
              <text x={scr.x + scr.w / 2} y={scr.y + scr.h / 2} text-anchor="middle" class="card-title" font-size={scr.h * 0.09}>{film.t}</text>
            {/if}
          </g>
        {/key}
      {/if}

      <!-- seats from behind: the far row, then the people, then the middle row in front of their bodies, then the near row -->
      <g filter="url(#paint)">
      {#each Array(ROWS[0].n) as _, i}{@render seat(ROWS[0], i)}{/each}
      {#each Array(seated) as _, k}{@render person(k)}{/each}
      {#each Array(MID.n) as _, i}{@render seat(MID, i)}{/each}
      {#each Array(ROWS[2].n) as _, i}{@render seat(ROWS[2], i)}{/each}
      </g>

      <!-- Mulholland Drive's blue box on the empty seat beside you -->
      {#if boxOn}
        <g style:opacity={clamp(Math.min(p, 1 - p) / 0.08)}>
          <rect x={BX - 15} y={BY - 22} width="30" height="22" fill="#1d3fbf" />
          <rect x={BX - 15} y={BY - 22} width="30" height="4" fill="#2f57e0" />
          <rect x={BX - 4} y={BY - 13} width="8" height="6" fill="#0a1a5a" />
        </g>
      {/if}
    </g>
    <!-- inside the box: dark, a little blue -->
    <rect y="-200" width="1000" height="1000" fill="#020310" opacity={dark} />
    <rect y="-200" width="1000" height="1000" fill="#1d3fbf" opacity={deep * 0.25} />
  </svg>

  <header>
    <h2>The screening room</h2>
    <p>Who they watched with, and where{sel.year === 'all' ? '' : ` in ${sel.year}${yearNote() ? ` (${yearNote()})` : ''}`}. Each silhouette is a person on the entry: them, and anyone they tagged. A film seen at the cinema goes through the blue box to Club Silencio.</p>
  </header>

  {#if film}
    <div class="ticket" class:cin={atCinema(film)}>
      <small>Now showing · {pos + 1} of {list.length}</small>
      <strong>{film.t}</strong>
      <span>{fmtDate(film.d)} · {whoText(film)} · {atCinema(film) ? 'at the cinema' : 'at home'} · {stars(film.r)}</span>
    </div>
  {/if}

  <div class="deck">
    <div class="strip" role="group" aria-label="Every film in order; click one to show it">
      {#each all as f}
        {@const on = list.includes(f)}
        <button class={kind(f)} class:off={!on} class:now={f === film} tabindex="-1" aria-label={f.t}
          onmouseenter={() => hover = f} onmouseleave={() => hover = null} onclick={() => on && pick(f)}></button>
      {/each}
    </div>
    <div class="bar">
      <div class="transport">
        <button onclick={() => { playing = false; step(-1) }} aria-label="Previous film">◀</button>
        <button class="play" onclick={() => playing = !playing} aria-label={playing ? 'Pause' : 'Play'}>{playing ? '❚❚' : '⏵'}</button>
        <button onclick={() => { playing = false; step(1) }} aria-label="Next film">▶</button>
      </div>
      <div class="chips" role="radiogroup" aria-label="Where">
        <span>Where</span>
        {#each [['any', 'Anywhere'], ['home', 'At home'], ['cinema', 'At the cinema']] as [id, label]}
          <button role="radio" aria-checked={where === id} class:on={where === id} onclick={() => where = id}>{label} <em>{countWhere(id)}</em></button>
        {/each}
      </div>
      <div class="chips" role="radiogroup" aria-label="Who">
        <span>Who</span>
        {#each [['any', 'Anyone'], ['alone', 'Alone'], ['others', 'With others']] as [id, label]}
          <button role="radio" aria-checked={who === id} class:on={who === id} onclick={() => who = id}>{label} <em>{countWho(id)}</em></button>
        {/each}
      </div>
    </div>
    <p class="cap" aria-live="polite">{hover ? `${hover.t} · ${fmtDate(hover.d)} · ${whoText(hover)} · ${atCinema(hover) ? 'at the cinema' : 'at home'}` : list.length ? 'Grey: alone at home · pink: at home with others · gold: at the cinema. Click a mark to jump to it.' : 'No film matches these filters.'}</p>
  </div>
</div>

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="Where and with whom, per year" cols={['Year', 'Films', 'With others', 'At the cinema']}
  rows={[...new Set(all.map(f => f.d.slice(0, 4)))].sort().map(y => { const l = all.filter(f => f.d.startsWith(y)); return [y, l.length, l.filter(f => people(f) > 0).length, l.filter(f => f.tags.includes('cinema')).length] })} />

<style>
  .room { position: absolute; inset: 0; background: #2e2f33; overflow: hidden; }
  svg { position: absolute; inset: 0; width: 100%; height: 100%; }
  .sil { fill: #050505; stroke: #cfe0ff; stroke-opacity: 0.45; stroke-width: 1.4; }
  .now { cursor: pointer; animation: reel 0.3s steps(3); }
  @keyframes reel { 0% { opacity: 0.2 } 50% { opacity: 0.8 } 100% { opacity: 1 } }
  .card-title { fill: #e9e4d6; font-family: var(--serif); }
  @media (prefers-reduced-motion: no-preference) { .beam { animation: flick 0.18s steps(2) infinite; } }
  @keyframes flick { 50% { opacity: 0.03; } }
  header { position: absolute; top: 72px; left: max(4vw, 16px); max-width: 27em; background: #0d0b0bdd; padding: 12px 16px 14px; border-radius: 4px; }
  /* a room's name: upright serif, like the other rooms */
  h2 { font-family: var(--script) !important; font-size-adjust: 0.46; line-height: 1.2 !important; font-weight: 400; font-size: clamp(26px, 3.2vw, 40px); margin: 0; color: var(--ink); }
  header p { color: #cfc8bb; font-size: 13px; line-height: 1.5; margin: 6px 0 0; }
  .ticket { position: absolute; top: 72px; right: max(4vw, 16px); width: min(300px, 44vw); background: var(--paper); color: #26221b; padding: 10px 14px;
    display: grid; gap: 2px; rotate: 1.5deg; box-shadow: 0 16px 30px -12px #000; border-left: 4px dashed #b9b08f; }
  .ticket.cin { background: #f3dc9c; }
  .ticket small { font: 11px var(--mono); color: #5a5245; }
  .ticket strong { font-family: var(--serif); font-weight: 400; font-size: 22px; line-height: 1.1; }
  .ticket span { font-size: 13px; color: #3a3328; }
  .deck { position: absolute; left: 50%; bottom: 10px; translate: -50% 0; width: min(920px, 94vw); display: grid; gap: 6px; }
  .strip { height: 18px; display: flex; gap: 1px; padding: 4px; background: #000b; border-radius: 3px; }
  .strip button { flex: 1; min-width: 0; border: 0; padding: 0; cursor: pointer; }
  .strip .alone { background: #8c8579; } .strip .with { background: #f2a0b8; } .strip .cin { background: #f3c46b; }
  .strip .off { opacity: 0.12; cursor: default; }
  .strip .now { outline: 2px solid #fff; outline-offset: 1px; position: relative; z-index: 1; }
  .bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 18px; padding: 8px 12px; background: #0d0b0bee; border-radius: 4px; }
  .transport { display: flex; gap: 4px; }
  .transport button { background: #1d1716; border: 1px solid #3a3230; color: var(--ink); width: 34px; height: 30px; cursor: pointer; font-size: 12px; border-radius: 3px; }
  .transport .play { width: 42px; }
  .transport button:hover { border-color: #f2a0b8; }
  .chips { display: flex; flex-wrap: wrap; align-items: center; gap: 4px; font-size: 13px; }
  .chips span { color: #b5ad9f; margin-right: 2px; font-size: 12px; }
  .chips button { background: none; border: 1px solid #3a3230; color: var(--ink); padding: 4px 9px; cursor: pointer; font-size: 13px; border-radius: 3px; }
  .chips button.on { border-color: #f2a0b8; background: #2a1c1f; color: #f6e7c8; }
  .chips em { font-style: normal; color: #b5ad9f; font-size: 12px; }
  .cap { margin: 0; text-align: center; font-size: 13px; color: var(--ink); background: #000c; padding: 5px 12px; border-radius: 3px; justify-self: center; }
  @media (max-width: 700px) { header p { display: none; } header { padding: 8px 12px; } .ticket { top: 116px; left: 4vw; right: 4vw; width: auto; } .bar { gap: 6px 10px; padding: 6px 8px; } .chips button { padding: 3px 6px; } }
</style>
