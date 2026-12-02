<script>
  import DataTable from './DataTable.svelte'
  import balconyArt from '../art/balcony_set.webp'
  // The balcony: the view over the world. Each country your films come from is drawn as a landmark on the horizon;
  // the more films, the bigger, closer and brighter it is. Co-productions count for every country involved.
  import { clamp, stars } from './rooms.js'
  import { yFilms, sel } from './year.svelte.js'
  let { p = 0, onopen } = $props()

  // what each silhouette is, for the postcard
  const LANDMARK = { USA: 'Golden Gate Bridge', UK: 'Big Ben', France: 'Eiffel Tower', Japan: 'Mount Fuji', 'South Korea': 'Gyeongbokgung Palace gate',
    Canada: 'CN Tower', Germany: 'Brandenburg Gate', Italy: 'Leaning Tower of Pisa', Australia: 'Sydney Opera House', 'Hong Kong': 'Bank of China Tower',
    Spain: 'Sagrada Família', Denmark: 'Nyhavn', Belgium: 'Atomium', Taiwan: 'Taipei 101', Brazil: 'Christ the Redeemer', Mexico: 'Pyramid of the Sun',
    China: 'Pagoda', Sweden: 'Turning Torso', Indonesia: 'Borobudur', Netherlands: 'Windmill' }

  // [country, films, titles] for the year you picked; each film once (rewatches too), co-productions count for every country
  const countries = $derived.by(() => {
    const uniq = new Map()
    for (const f of yFilms()) if (f.cs?.length) uniq.set(f.t + f.y, f)
    const per = new Map()
    for (const f of uniq.values()) for (const c of f.cs) { if (!per.has(c)) per.set(c, []); per.get(c).push(f) }
    // [country, number of films, the films best rated first]
    const out = [...per].map(([c, fs]) => [c, fs.length, fs.sort((a, b) => (b.r ?? -1) - (a.r ?? -1) || a.t.localeCompare(b.t))])
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    out.total = uniq.size
    return out
  })

  // simple landmark silhouettes, drawn in a 100 x 200 box standing on y = 200
  const SHAPES = {
    // Golden Gate Bridge: two towers, the main cable, the deck
    'USA': `<rect x="-20" y="150" width="140" height="7"/><rect x="18" y="38" width="9" height="162" style="fill:#b5543a"/><rect x="73" y="38" width="9" height="162" style="fill:#b5543a"/><rect x="16" y="60" width="13" height="4"/><rect x="71" y="60" width="13" height="4"/><rect x="16" y="100" width="13" height="4"/><rect x="71" y="100" width="13" height="4"/><path d="M-20 130 L22 40 Q50 128 78 40 L120 130" stroke-width="3" fill="none" class="strut"/>${[32, 40, 50, 60, 68, 2, 10, 90, 98].map(x => `<rect x="${x}" y="${x < 22 ? 100 + (22 - x) * 1.8 : x > 78 ? 100 + (x - 78) * 1.8 : 40 + Math.pow(x - 50, 2) / 9.5 + 22}" width="1" height="40" class="hanger"/>`).join('')}`,
    'UK': `<rect x="38" y="62" width="24" height="138"/><polygon points="36,62 64,62 50,18"/><circle cx="50" cy="82" r="9" class="lit"/>`,
    'France': `<path d="M50 0 L55 68 L66 140 L84 200 L66 200 Q50 150 34 200 L16 200 L34 140 L45 68 Z"/><rect x="38" y="66" width="24" height="5"/><rect x="31" y="136" width="38" height="6"/>`,
    'Japan': `<polygon points="-10,200 36,62 64,62 110,200"/><polygon points="36,62 64,62 72,88 60,80 50,92 40,80 28,88" style="fill:#f4f1ea"/>`,
    'South Korea': `<rect x="8" y="150" width="84" height="50"/><path d="M42 200 L42 174 Q50 162 58 174 L58 200 Z" style="fill:#120e18"/><path d="M-6 154 Q8 142 18 139 L82 139 Q92 142 106 154 Z"/><rect x="24" y="112" width="52" height="28"/><path d="M8 116 Q20 102 30 99 L70 99 Q80 102 92 116 Z"/>`,
    'Canada': `<polygon points="45,200 55,200 52.5,72 47.5,72"/><ellipse cx="50" cy="76" rx="13" ry="8" class="lit"/><rect x="49" y="8" width="2" height="66"/>`,
    'Germany': `<rect x="8" y="118" width="84" height="18"/><rect x="42" y="104" width="16" height="14"/>${[12, 28, 44, 60, 76].map(x => `<rect x="${x}" y="136" width="9" height="64"/>`).join('')}`,
    'Italy': `<g transform="rotate(6 50 200)"><rect x="36" y="40" width="28" height="160"/><rect x="40" y="26" width="20" height="14"/>${[60, 80, 100, 120, 140, 160, 180].map(y => `<rect x="34" y="${y}" width="32" height="3" class="lit"/>`).join('')}</g>`,
    'Australia': `<rect x="0" y="188" width="100" height="12"/><path d="M8 190 Q18 140 40 118 L40 190 Z"/><path d="M34 190 Q48 126 72 104 L72 190 Z"/><path d="M66 190 Q80 150 94 140 L94 190 Z"/>`,
    'Hong Kong': `<rect x="4" y="128" width="16" height="72"/><rect x="22" y="100" width="14" height="100"/><polygon points="40,200 68,200 68,46 54,18 40,64"/><path d="M40 200 L68 150 L40 104 L68 70 M68 200 L40 150 L68 104" stroke-width="2.5" fill="none" style="stroke:#120e18"/><rect x="72" y="84" width="14" height="116"/><rect x="88" y="120" width="12" height="80"/>`,
    'Spain': `${[[22, 70], [38, 30], [54, 20], [70, 60]].map(([x, y]) => `<polygon points="${x},200 ${x + 12},200 ${x + 6},${y}"/>`).join('')}<rect x="16" y="150" width="68" height="50"/>`,
    'Denmark': `<polygon points="2,200 2,150 11,136 20,150 20,200" style="fill:#a8503c"/><rect x="8" y="160" width="6" height="8" class="lit"/><polygon points="21,200 21,138 30,124 39,138 39,200" style="fill:#c9963a"/><rect x="27" y="148" width="6" height="8" class="lit"/><polygon points="40,200 40,146 49,132 58,146 58,200" style="fill:#3f6688"/><rect x="46" y="156" width="6" height="8" class="lit"/><polygon points="59,200 59,136 68,122 77,136 77,200" style="fill:#b07a8e"/><rect x="65" y="146" width="6" height="8" class="lit"/><polygon points="78,200 78,148 87,134 96,148 96,200" style="fill:#7d8f6a"/><rect x="84" y="158" width="6" height="8" class="lit"/>`,
    'Belgium': `${[[50, 40], [20, 100], [80, 100], [50, 100], [20, 160], [80, 160], [50, 160]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="9"/>`).join('')}<path d="M50 40 L20 100 L20 160 M50 40 L80 100 L80 160 M50 40 L50 160 M20 100 L80 160 M80 100 L20 160" stroke-width="4" fill="none" class="strut"/><rect x="46" y="168" width="8" height="32"/>`,
    'Taiwan': `${[0, 1, 2, 3, 4, 5, 6, 7].map(k => `<polygon points="${36 - k * 0.6},${180 - k * 18} ${64 + k * 0.6},${180 - k * 18} ${60},${196 - k * 18} ${40},${196 - k * 18}"/>`).join('')}<rect x="38" y="180" width="24" height="20"/><rect x="48.5" y="20" width="3" height="40"/>`,
    'Brazil': `<path d="M-6 200 Q50 120 106 200 Z"/><rect x="47" y="70" width="6" height="70"/><rect x="26" y="84" width="48" height="6"/><circle cx="50" cy="64" r="5"/>`,
    'Mexico': `${[0, 1, 2, 3, 4].map(k => `<rect x="${10 + k * 9}" y="${180 - k * 20}" width="${80 - k * 18}" height="20"/>`).join('')}<rect x="44" y="70" width="12" height="12"/>`,
    'China': `${[0, 1, 2, 3, 4].map(k => `<rect x="${30 + k * 3}" y="${170 - k * 30}" width="${40 - k * 6}" height="30"/><polygon points="${20 + k * 3},${170 - k * 30} ${80 - k * 3},${170 - k * 30} ${50},${158 - k * 30}"/>`).join('')}`,
    'Sweden': `<rect x="38.0" y="184" width="24" height="16"/><rect x="41.9" y="166" width="24" height="16"/><rect x="43.9" y="148" width="24" height="16"/><rect x="43.2" y="130" width="24" height="16"/><rect x="40.0" y="112" width="24" height="16"/><rect x="35.9" y="94" width="24" height="16"/><rect x="32.8" y="76" width="24" height="16"/><rect x="32.1" y="58" width="24" height="16"/><rect x="34.2" y="40" width="24" height="16"/><rect x="49" y="10" width="2" height="22"/>`,
    'Indonesia': `<path d="M2 200 L2 160 Q50 110 98 160 L98 200 Z"/><rect x="40" y="110" width="20" height="30"/><polygon points="34,112 66,112 50,60"/>`,
    'Netherlands': `<polygon points="36,200 64,200 59,104 41,104"/><polygon points="38,106 62,106 50,90"/><g transform="rotate(20 50 98)"><rect x="47" y="30" width="6" height="68"/><rect x="47" y="98" width="6" height="66"/><rect x="-14" y="95" width="64" height="6"/><rect x="50" y="95" width="64" height="6"/></g><rect x="45" y="170" width="10" height="30" style="fill:#120e18"/>`,
  }
  const generic = n => `${Array.from({ length: 5 }, (_, k) => `<rect x="${8 + k * 18}" y="${200 - (40 + ((k * 37 + n) % 70))}" width="14" height="${40 + ((k * 37 + n) % 70)}"/>`).join('')}`

  const max = $derived(countries[0]?.[1] ?? 1)
  const named = $derived(countries.filter(c => c[0]).slice(0, 14))
  const rest = $derived(countries.filter(c => c[0]).slice(14))
  // three depth rows: the 3 biggest countries in front, the next 5 in the middle, the rest at the back near the horizon.
  // Within a row the biggest stands in the middle; size and brightness grow with the number of films.
  const W = 1000, HORIZON = 300
  // x positions per row, biggest first; each row fills the gaps of the row in front of it
  const ROWS = [
    { from: 8, to: 14, base: HORIZON + 6, smin: 0.22, smax: 0.3, xs: [425, 575, 160, 860, 760, 295] },
    { from: 3, to: 8, base: HORIZON + 50, smin: 0.36, smax: 0.5, xs: [350, 650, 920, 80, 235] },
    { from: 0, to: 3, base: HORIZON + 110, smin: 0.62, smax: 0.9, xs: [500, 800, 200] },
  ]
  const items = $derived(ROWS.flatMap(row => named.slice(row.from, row.to).map((c, k) => {
    const t = Math.sqrt(c[1] / max)
    const s = row.smin + (row.smax - row.smin) * Math.min(1, t / Math.sqrt(named[row.from][1] / max))
    return { name: c[0], n: c[1], films: c[2], s, k: row.from + k, x: row.xs[k] - 50 * s, y: row.base - 200 * s, glow: 0.25 + 0.75 * t }
  })))
  let hover = $state(null)
  // the postcard of the landmark you clicked
  let card = $state(null)
  $effect(() => { sel.year; card = null })
  const avgOf = fs => { const r = fs.filter(f => f.r != null); return r.length ? r.reduce((s, f) => s + f.r, 0) / r.length : null }
  const shown = $derived(clamp((p - 0.04) / 0.22) * named.length)
  const order = $derived(Object.fromEntries([...named].map((c, k) => [c[0], k])))
  const caption = $derived(hover
    ? `${hover.name} · ${hover.n} ${hover.n === 1 ? 'film' : 'films'}. Click for the postcard.`
    : `${countries.filter(c => c[0]).length} countries${sel.year === 'all' ? '' : ` in ${sel.year}`}. ${countries[0]?.[0] === 'USA' ? 'The USA alone' : countries[0]?.[0]} is in ${max} of their ${countries.total} films. ${rest.length ? `Further out, too small to draw: ${rest.map(c => c[0]).join(', ')}.` : ''}`)
</script>

<div class="view">
  <svg viewBox="0 0 {W} 500" preserveAspectRatio="xMidYMax meet" role="img"
       aria-label="A night view with one landmark per country their films come from; bigger and brighter means more films.">
    <defs>
      <linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0b1c" /><stop offset="1" stop-color="#3a2a4a" /></linearGradient>
    </defs>
    <!-- sky, hills, deck and railing are one painting (scripts/paint/bake_filtered.py); the deck strip is laid again over the landmarks -->
    <image href={balconyArt} x="-400" y="0" width="1800" height="500" preserveAspectRatio="none" />

    {#each items as it (it.name)}
      {@const on = order[it.name] < shown}
      <g class="lm" class:on class:dim={on && hover && hover !== it} role="button" tabindex={on ? 0 : -1} aria-label="{it.name}, {it.n} films"
         transform="translate({it.x} {it.y}) scale({it.s})" style:--g={it.glow}
         onmouseenter={() => hover = it} onmouseleave={() => hover = null} onfocus={() => hover = it} onblur={() => hover = null}
         onclick={() => on && (card = it)} onkeydown={e => e.key === 'Enter' && on && (card = it)}>
        <ellipse cx="50" cy="200" rx="70" ry="10" class="halo" />
        <g class="shape" filter="url(#paint)">{@html SHAPES[it.name] ?? generic(it.k)}</g>
        <text x="50" y="226" text-anchor="middle" class="label" font-size={12 / it.s}>{it.name}</text>
        <text x="50" y={226 + 15 / it.s} text-anchor="middle" class="count" font-size={11 / it.s}>{it.n}</text>
        <!-- hit area: a fattened invisible copy of the shape itself, so a landmark in front never steals the mouse from one behind -->
        <g class="hit">{@html SHAPES[it.name] ?? generic(it.k)}</g>
      </g>
    {/each}

    <!-- the balcony deck: concrete, lit warm from the open door behind you -->
    <defs><linearGradient id="deck" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4b4741" /><stop offset="1" stop-color="#6e6961" /></linearGradient>
      <radialGradient id="spill" cx="0.5" cy="1" r="0.8"><stop offset="0" stop-color="#f3dc9c" stop-opacity="0.22" /><stop offset="1" stop-color="#f3dc9c" stop-opacity="0" /></radialGradient></defs>
    <clipPath id="deckclip"><rect x="-400" y="450" width="1800" height="60" /></clipPath>
    <image href={balconyArt} x="-400" y="0" width="1800" height="500" preserveAspectRatio="none" clip-path="url(#deckclip)" />
  </svg>
  <div class="floor" aria-hidden="true"></div>
  <div class="text">
    <p class="title">The view from the balcony</p>
    <p class="sub">Where their films were made. Each landmark is a country: the bigger and brighter, the more of their films come from there. Co-productions count for every country involved.</p>
  </div>
  <p class="hoverline" aria-live="polite">{caption}</p>

  {#if card}
    {@const avg = avgOf(card.films)}
    <!-- a postcard from the country you clicked -->
    <div class="postcard" role="dialog" aria-label="Postcard from {card.name}">
      <button class="x" onclick={() => card = null} aria-label="Close">close</button>
      <div class="front">
        <p class="greet">Greetings from</p>
        <h3>{card.name}</h3>
        <p class="lm-name">{LANDMARK[card.name] ?? ''}</p>
        <p class="sum">{card.n} {card.n === 1 ? 'film' : 'films'}{sel.year === 'all' ? '' : ` in ${sel.year}`}{avg != null ? ` · average ${avg.toFixed(1)}★` : ''}</p>
        <span class="stamp">{card.n}</span>
      </div>
      <ol class="back">
        {#each card.films.slice(0, 12) as f}
          <li><button onclick={() => onopen?.(f)}>{f.t}</button> <span>{stars(f.r)}</span></li>
        {/each}
        {#if card.films.length > 12}<li class="more">and {card.films.length - 12} more</li>{/if}
      </ol>
    </div>
  {/if}
</div>

<svelte:window onkeydown={e => e.key === 'Escape' && (card = null)} />

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="Films per production country" cols={['Country', 'Films']} rows={countries.map(c => [c[0], c[1]])} />

<style>
  .view { position: absolute; inset: 0; background: #0a0b1c; display: flex; flex-direction: column; padding: 56px 0 0; }
  /* the deck keeps going towards you, so the bottom of the screen is floor, not void */
  .floor { flex: none; height: max(70px, 12vh); background:
    radial-gradient(60% 120% at 50% 100%, #f3dc9c33, transparent 70%),
    repeating-linear-gradient(90deg, transparent 0 calc(12.5% - 1px), #00000030 calc(12.5% - 1px) 12.5%),
    linear-gradient(#6e6961, #5d5952 60%, #4a4640); }
  .text { position: absolute; top: 64px; left: max(4vw, 16px); max-width: 320px; pointer-events: none; }
  .title { font-family: var(--script); font-size-adjust: 0.46; font-size: 44px; line-height: 1.2; margin: 0 0 6px; }
  .sub { color: var(--mute); font-size: 12px; margin: 0; }
  svg { flex: 1; width: 100%; min-height: 0; display: block; }
  .lm { opacity: 0; transition: opacity 0.5s; cursor: pointer; outline: none; }
  .shape { transition: filter 0.2s; }
  .lm :global(*) { pointer-events: none; }
  .lm .hit :global(*), .lm text { pointer-events: all; }
  .hit :global(*) { fill: transparent !important; stroke: transparent !important; stroke-width: 10px; }
  .lm.on { opacity: 1; }
  .shape :global(*) { fill: color-mix(in srgb, #f3dc9c calc(var(--g) * 55%), #2a2140); }
  .shape :global(.lit) { fill: #f3dc9c; }
  .shape :global(.hanger) { opacity: 0.6; }
  .shape :global(.strut) { fill: none; stroke: color-mix(in srgb, #f3dc9c calc(var(--g) * 55%), #2a2140); }
  .halo { fill: #f3dc9c; opacity: calc(var(--g) * 0.35); }
  /* hover lifts the whole landmark with a glow instead of repainting it, so painted ones (the coloured Nyhavn houses,
     the red bridge towers) light up the same way and the bridge cable keeps its shape */
  .lm:hover .shape, .lm:focus-visible .shape { filter: brightness(1.6) drop-shadow(0 0 6px #f3dc9c) drop-shadow(0 0 14px #f3dc9caa); }
  .lm:hover .label, .lm:focus-visible .label { fill: #f3dc9c; }
  .lm:hover .halo, .lm:focus-visible .halo { opacity: 0.6; }
  .lm.dim { opacity: 0.45; }
  .postcard { position: absolute; z-index: 8; left: 50%; top: 50%; translate: -50% -55%; rotate: -1.5deg; width: min(640px, 92vw);
    display: grid; grid-template-columns: 1fr 1.2fr; background: var(--paper); color: #26221b; box-shadow: 0 30px 70px -20px #000; }
  .front { padding: 22px 22px 20px; border-right: 1px dashed #b9b08f; position: relative; }
  .greet { margin: 0; font-size: 12px; color: #6b6354; letter-spacing: 0.08em; text-transform: uppercase; }
  .postcard h3 { font-family: var(--serif); font-weight: 400; font-size: 34px; line-height: 1.05; margin: 4px 0 2px; }
  .lm-name { margin: 0; font-style: italic; color: #6b6354; font-size: 13px; }
  .sum { margin: 18px 0 0; font-size: 13px; }
  .stamp { position: absolute; right: 14px; bottom: 14px; width: 44px; height: 52px; display: grid; place-items: center; font: 600 16px var(--mono);
    color: #b23a4e; border: 2px dotted #b23a4e; rotate: 6deg; }
  .back { list-style: none; margin: 0; padding: 40px 20px 18px; font-size: 12px; display: grid; gap: 3px; align-content: start; }
  .back li { display: flex; justify-content: space-between; gap: 10px; border-bottom: 1px solid #e2d9c6; padding-bottom: 2px; }
  .back button { background: none; border: 0; padding: 0; color: #26221b; cursor: pointer; text-align: left; font: inherit; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .back button:hover { text-decoration: underline; }
  .back span { color: #8b6a2b; white-space: nowrap; }
  .back .more { color: #8b8270; border: 0; }
  .postcard .x { position: absolute; top: 10px; right: 10px; z-index: 1; background: none; border: 1px solid #b9b08f; color: #26221b; font-size: 11px; padding: 3px 8px; cursor: pointer; }
  @media (max-width: 640px) { .postcard { grid-template-columns: 1fr; } .front { border-right: 0; border-bottom: 1px dashed #b9b08f; } .back { padding-top: 14px; } }
  .label { fill: var(--ink); font-family: var(--mono); paint-order: stroke; stroke: #0d0b12; stroke-width: 3px; }
  .count { fill: #f3dc9c; font-family: var(--mono); }
  .hoverline { position: absolute; left: 50%; bottom: 12px; transform: translateX(-50%); z-index: 6; width: max-content; max-width: min(900px, 92vw); text-align: center; color: #e2dccf; font-size: 13px; line-height: 1.45; background: #000c; padding: 5px 14px; margin: 0; }
  @media (max-width: 760px) { .text { position: static; order: -1; padding: 8px 16px 0; max-width: none; } .floor { height: 22vh; } }
</style>
