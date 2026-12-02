<script>
  import DataTable from './DataTable.svelte'
  import poolArt from '../art/pool.webp'
  // The pool: the waterline is everyone else's average rating on Letterboxd.
  // Films you rated much higher float above it, films you rated much lower sink below it.
  import { stars, clamp, poolPicks, GAP, fmtDate } from './rooms.js'
  import { yPool, sel, yearLabel } from './year.svelte.js'
  let { p = 0, onopen } = $props()

  const picks = $derived(yPool().sort((a, b) => a.d.localeCompare(b.d)))   // left to right: when you watched it
  const up = $derived(picks.filter(f => f.diff > 0).length), down = $derived(picks.length - up)

  let gw = $state(1000)
  const W = $derived(gw < 700 ? 560 : 1000)
  const H = 470, SURF = 120                   // waterline y
  // poster size in the drawing: bigger on a wide screen, where the films are spread further apart
  const PW = $derived(gw < 700 ? 34 : 46), PH = $derived(PW * 1.5)
  // the depth scale is fixed by the deepest film of all years, so the gauge reads the same in every year
  const maxDown = Math.max(...poolPicks().map(f => -f.diff), GAP + 0.01)
  const depth = g => SURF + 46 + (g - GAP) / (maxDown - GAP) * (H - SURF - 100)
  // a tick every quarter star, labelled on the whole and half stars and at the deepest film
  const ticks = Array.from({ length: Math.floor((maxDown - GAP) / 0.25 + 1e-6) + 1 }, (_, k) => GAP + k * 0.25)
  const marks = [...ticks.filter(g => g % 0.5 === 0), +maxDown.toFixed(1)].filter((g, i, a) => a.indexOf(g) === i)
    // depth below (or height above) the waterline grows with the gap; the bottom of the pool is the biggest gap
  const yFor = f => f.diff < 0 ? depth(-f.diff) : SURF - 6   // floaters rest on the surface
  const items = $derived(picks.map((f, i) => ({
    ...f, i,
    x: 130 + (W - 180) * (picks.length > 1 ? i / (picks.length - 1) : 0.5),   // the left wall holds the depth gauge
    ty: yFor(f),
    tilt: ((i * 37) % 11) - 5,
  })))
  // order of appearance: biggest gaps first
  const rank = $derived.by(() => {
    const order = picks.map((f, i) => ({ f, i })).sort((a, b) => Math.abs(b.f.diff) - Math.abs(a.f.diff)).map(it => it.i)
    return Object.fromEntries(order.map((idx, k) => [idx, k]))
  })
  const labelled = $derived.by(() => {
    const indexed = picks.map((f, i) => ({ ...f, i }))
    return new Set([...indexed.filter(it => it.diff < 0).sort((a, b) => a.diff - b.diff).slice(0, 3).map(it => it.i), ...indexed.filter(it => it.diff > 0).map(it => it.i)])
  })
  // the details card for the film you clicked
  let picked = $state(null)
  $effect(() => { sel.year; picked = null })

  const shown = $derived(clamp((p - 0.12) / 0.6) * items.length)
  // each item drifts from the waterline to its place once it appears
  const pos = it => { const t = clamp(shown - rank[it.i]); return SURF + (it.ty - SURF) * (1 - (1 - t) ** 3) }
  let hover = $state(null)
  const info = f => `${f.t} (${f.y}) · they ${stars(f.r)} · everyone ${f.avg.toFixed(1)} · ${Math.abs(f.diff).toFixed(1)} stars ${f.diff > 0 ? 'above' : 'below'}`
</script>

<div class="pool" bind:clientWidth={gw}>
  <div class="text" style:opacity={clamp((p - 0.02) / 0.08)}>
    <p>Behind the house, the pool.</p>
    <span>The waterline is everyone else's rating. Films they rated much higher float, films they rated much lower sink: the bigger the gap, the deeper. {#if picks.length}{up === 0 ? 'None float' : `${up} ${up === 1 ? 'floats' : 'float'}`}, {down} sank{sel.year === 'all' ? '' : ` in ${sel.year}`}.{:else}No film in {yearLabel()} is {GAP} stars apart from everyone else.{/if} Click a film to compare.</span>
  </div>
  <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax meet" role="img"
       aria-label="{picks.length} films where their rating and the Letterboxd average differ by at least {GAP} stars, shown above or below a waterline.">
    <!-- deck and tiles -->
    <image href={poolArt} x="0" y="0" width={W} height={H} preserveAspectRatio="none" />
    <!-- light ripples on the water, the way pool light wobbles -->
    {#each Array(9) as _, r}
      <path class="ripple" style:animation-delay="{r * 0.4}s" fill="none" stroke="#7fd0e6" stroke-width="2" opacity="0.25"
        d="M{40 + (r * 113) % 900} {SURF + 60 + (r * 47) % 260} q15 -8 30 0 t30 0 t30 0" />
    {/each}
    <text x={W - 26} y={SURF - 12} text-anchor="end" class="lbl">everyone else (Letterboxd average)</text>
    <!-- depth markings on the pool wall, like the tiles in a real pool: how many stars below everyone else -->
    <g class="gauge">
      <line x1="34" y1={SURF + 4} x2="34" y2={depth(maxDown)} stroke="#bfeaf5" stroke-width="1" opacity="0.35" />
      {#each ticks as g}<rect x="30" y={depth(g) - 0.5} width="8" height="1" fill="#bfeaf5" opacity="0.5" />{/each}
      {#each marks as g}
        <rect x="27" y={depth(g) - 1} width="14" height="2" fill="#bfeaf5" opacity="0.8" />
        <text x="46" y={depth(g) + 4} class="mark">−{g}★</text>
      {/each}
      <text x="28" y={SURF - 12} class="mark">+{GAP}★ or more: floats · deeper = they rated it lower ↓</text>
    </g>

    {#each items as it (it.i)}
      {@const y = pos(it)} {@const on = rank[it.i] < shown}
      <g class="it" class:on class:picked={picked?.i === it.i} role="button" tabindex={on ? 0 : -1} aria-label={info(it)}
         onmouseenter={() => hover = it} onmouseleave={() => hover = null} onfocus={() => hover = it} onblur={() => hover = null}
         onclick={() => picked = on ? it : null} onkeydown={e => e.key === 'Enter' && on && (picked = it)}>
        {#if it.diff > 0}
          <ellipse cx={it.x} cy={y + 8} rx={PW * 0.85} ry={PW * 0.28} fill="none" stroke="#f29ab0" stroke-width="7" />
          {#if it.po}
            <image href={it.po} x={it.x - PW / 2} y={y - PH + 2} width={PW} height={PH} preserveAspectRatio="xMidYMid slice" transform="rotate({it.tilt} {it.x} {y})" />
          {:else}
            <rect x={it.x - PW / 2} y={y - PH + 2} width={PW} height={PH} fill="#f3dc9c" transform="rotate({it.tilt} {it.x} {y})" />
          {/if}
        {:else}
          <g transform="rotate({it.tilt * 3} {it.x} {y})">
            {#if it.po}
              <image href={it.po} x={it.x - PW / 2} y={y - PH / 2} width={PW} height={PH} preserveAspectRatio="xMidYMid slice" opacity="0.85" />
              <rect x={it.x - PW / 2} y={y - PH / 2} width={PW} height={PH} fill="#0f4a63" opacity="0.35" />
            {:else}
              <rect x={it.x - PW / 2} y={y - PH / 2} width={PW} height={PH} fill="#8fb2c0" opacity="0.85" />
            {/if}
          </g>
          <circle cx={it.x + 6} cy={y - PH / 2 - 2} r="2.5" fill="none" stroke="#bfeaf5" opacity="0.6" />
          <circle cx={it.x - 3} cy={y - PH / 2 - 14} r="1.8" fill="none" stroke="#bfeaf5" opacity="0.5" />
        {/if}
        {#if labelled.has(it.i) || hover === it}
          <text x={it.x} y={it.diff > 0 ? y - PH - 8 : y + PH / 2 + 16} text-anchor="middle" class="name">{it.t}</text>
        {/if}
        <rect x={it.x - PW * 0.8} y={y - PH - 4} width={PW * 1.6} height={PH * 1.7} fill="transparent" />
      </g>
    {/each}
  </svg>
  <p class="hoverline" aria-live="polite">{hover ? info(hover) : 'Click a film to compare their rating with everyone else’s.'}</p>

  {#if picked}
    <!-- a poolside index card, same paper as the review letters -->
    <div class="card" role="dialog" aria-label="{picked.t}: their rating against everyone else's">
      <button class="x" onclick={() => picked = null} aria-label="Close">close</button>
      <div class="top">
        {#if picked.po}<img src={picked.po} alt="" />{/if}
        <div>
          <h3>{picked.t} <span>({picked.y})</span></h3>
          <p class="when">Watched {fmtDate(picked.d)}</p>
        </div>
      </div>
      <dl>
        <dt>They</dt><dd><span class="st"><span class="bg">★★★★★</span><span class="fg you" style:width="{picked.r / 5 * 100}%">★★★★★</span></span> {picked.r.toFixed(1)}</dd>
        <dt>Everyone else</dt><dd><span class="st"><span class="bg">★★★★★</span><span class="fg all" style:width="{picked.avg / 5 * 100}%">★★★★★</span></span> {picked.avg.toFixed(1)}</dd>
      </dl>
      <p class="gap">{Math.abs(picked.diff).toFixed(1)} stars {picked.diff > 0 ? 'above' : 'below'} everyone else{picked.diff > 0 ? ', so it floats.' : ', so it sank.'}</p>
      {#if picked.rev}<button class="read" onclick={() => onopen?.(picked)}>Read their review →</button>{/if}
    </div>
  {/if}
</div>

<svelte:window onkeydown={e => e.key === 'Escape' && (picked = null)} />

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="Films rated at least {GAP} stars away from the Letterboxd average" cols={['Film', 'Watched', 'Their rating', 'Letterboxd average', 'Gap']} rows={picks.map(f => [f.t, f.d, f.r, f.avg.toFixed(2), f.diff.toFixed(1)])} />

<style>
  .pool { position: absolute; left: 0; right: 0; bottom: 0; top: 22vh; display: flex; flex-direction: column; padding-bottom: 60px; }
  .text { text-align: center; padding: 0 16px; }
  .text p { font-family: var(--script); font-size-adjust: 0.46; font-size: clamp(26px, 3.6vw, 40px); margin: 0 0 6px; }
  .text span { color: var(--mute); font-size: 13px; display: block; max-width: 62ch; margin: 0 auto; }
  svg { flex: 1; width: 100%; min-height: 0; display: block; }
  .lbl { fill: #bfeaf5; font: 12px var(--mono); opacity: 0.8; }
  .name { fill: var(--ink); font: 12px var(--mono); paint-order: stroke; stroke: #0a0909; stroke-width: 4px; }
  .it { opacity: 0; transition: opacity 0.4s; cursor: pointer; outline: none; }
  .it.on { opacity: 1; }
  .it:hover, .it:focus-visible, .it.picked { filter: brightness(1.3) drop-shadow(0 0 6px #bfeaf5); }
  .mark { fill: #bfeaf5; font: 11px var(--mono); opacity: 0.85; }
  .card { position: absolute; right: max(4vw, 16px); bottom: 64px; z-index: 8; width: min(360px, 92vw); padding: 18px 20px 16px;
    background: var(--paper); color: #26221b; transform: rotate(1.2deg); box-shadow: 0 30px 60px -18px #000; }
  .top { display: flex; gap: 12px; align-items: flex-start; }
  .card img { width: 56px; aspect-ratio: 2 / 3; object-fit: cover; flex: none; box-shadow: 0 2px 6px #0005; }
  .card h3 { font-family: var(--serif); font-weight: 400; font-size: 24px; line-height: 1.1; margin: 0 48px 4px 0; }
  .card h3 span { color: #8b8270; font-size: 16px; }
  .when { margin: 0; color: #6b6354; font-size: 12px; }
  dl { display: grid; grid-template-columns: auto 1fr; gap: 6px 12px; margin: 14px 0 0; font-size: 13px; align-items: center; }
  dt { color: #6b6354; }
  dd { margin: 0; font-family: var(--mono); font-size: 12px; }
  .st { position: relative; display: inline-block; font-size: 16px; letter-spacing: 1px; vertical-align: -2px; margin-right: 6px; }
  .st .bg { color: #d6ccb6; }
  .st .fg { position: absolute; left: 0; top: 0; overflow: hidden; white-space: nowrap; }
  .st .fg.you { color: #b23a4e; } .st .fg.all { color: #2f6f80; }
  .gap { margin: 12px 0 0; font-size: 13px; border-top: 1px solid #d6ccb6; padding-top: 10px; }
  .read { margin-top: 8px; background: none; border: 0; padding: 0; color: #26221b; cursor: pointer; font-size: 13px; text-decoration: underline; text-underline-offset: 3px; }
  .x { position: absolute; top: 12px; right: 12px; background: none; border: 1px solid #b9b08f; color: #26221b; font-size: 11px; padding: 3px 8px; cursor: pointer; }
  @media (max-width: 700px) { .card { right: 4vw; left: 4vw; width: auto; } }
  .hoverline { position: absolute; left: 50%; bottom: 12px; transform: translateX(-50%); z-index: 6; width: max-content; max-width: min(900px, 92vw); text-align: center; color: #e2dccf; font-size: 13px; line-height: 1.45; background: #000c; padding: 5px 14px; margin: 0; }
  @media (prefers-reduced-motion: no-preference) { .ripple { animation: ripple 3s ease-in-out infinite alternate; } }
  @keyframes ripple { from { transform: translateX(-8px); opacity: 0.15; } to { transform: translateX(8px); opacity: 0.35; } }
</style>
