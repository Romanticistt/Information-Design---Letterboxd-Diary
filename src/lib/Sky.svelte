<script>
  import DataTable from './DataTable.svelte'
  import skyArt from '../art/sky.webp'
  // The night sky over the garden. Each constellation is a person: a bright named star in the middle,
  // joined to the films of theirs in the diary. A film shared by two people sits between their constellations.
  import { sky, films as diary, stars as ratingStars, clamp, fmtDate } from './rooms.js'
  import { sel } from './year.svelte.js'
  let { p = 0, moving = false, onopen } = $props()   // moving: the camera is tilting to or from the sky
  // clicking a star opens the film's diary entry (its latest one) with the poster at full size
  const entryOf = f => diary.filter(d => d.t === f.t && d.y === f.yr).sort((a, b) => b.d.localeCompare(a.d))[0]
  const openFilm = f => { const e = entryOf(f); if (e) onopen?.(e) }

  const W = 1000, H = 600, N = 12
  const people = sky.people.slice(0, N)
  // the women in the sky are labelled actress; everyone else in the cast is an actor
  const ACTRESSES = new Set(['Nicole Kidman', 'Mia Goth', 'Anya Taylor-Joy', 'Florence Pugh'])
  const roleName = c => c.role === 'd' ? 'Director' : ACTRESSES.has(c.name) ? 'Actress' : 'Actor'
  const bySl = Object.fromEntries(sky.nodes.map(n => [n.sl, n]))
  // hand-placed centres so the constellations spread over the sky without overlapping
  // every constellation (centre plus its ring of posters, about 70 units around it) stays inside the frame
  const SLOTS = [[150, 120], [400, 105], [650, 130], [880, 110], [270, 280], [520, 265], [770, 290], [120, 440], [370, 455], [620, 440], [870, 455], [930, 280]]
  const centres = people.map((pp, i) => ({ ...pp, i, X: SLOTS[i][0], Y: SLOTS[i][1] }))
  // place every film that belongs to one of these people
  const films = []
  const filmIndex = {}
  centres.forEach(c => c.films.forEach(sl => {
    if (!bySl[sl]) return
    if (!filmIndex[sl]) { filmIndex[sl] = { ...bySl[sl], owners: [] }; films.push(filmIndex[sl]) }
    filmIndex[sl].owners.push(c.i)
  }))
  films.forEach((f, k) => {
    if (f.owners.length === 1) {
      const c = centres[f.owners[0]]
      const mine = c.films.filter(sl => filmIndex[sl]?.owners.length === 1)
      const j = mine.indexOf(f.sl), a = (2 * Math.PI * j) / mine.length + c.i * 0.7
      f.X = c.X + Math.cos(a) * 74; f.Y = c.Y + Math.sin(a) * 56
    } else {
      f.X = f.owners.reduce((s, i) => s + centres[i].X, 0) / f.owners.length + ((k * 37) % 21 - 10)
      f.Y = f.owners.reduce((s, i) => s + centres[i].Y, 0) / f.owners.length + ((k * 53) % 21 - 10)
    }
  })
  // which years each film was watched in (a rewatch counts for its own year too)
  const watched = {}
  for (const f of films) watched[f.sl] = new Set(diary.filter(d => d.t === f.t && d.y === f.yr).map(d => d.d.slice(0, 4)))
  // the year you picked: every constellation stays in its place; films not watched that year fade out,
  // and a person with no film that year goes dark
  const inSky = f => sel.year === 'all' || watched[f.sl]?.has(sel.year)
  const yearFilms = $derived(films.filter(inSky))
  const countOf = c => c.films.filter(sl => filmIndex[sl] && inSky(filmIndex[sl])).length
  const brightest = $derived([...centres].sort((a, b) => countOf(b) - countOf(a))[0])
  // The hand-drawn wobble, baked into the shapes once instead of a live SVG filter. The filter (#wobble: turbulence
  // at 0.03 x 0.07, displacement 5) was redrawn on every frame while the camera tilted to the sky; here the same kind
  // of smooth noise moves the points of each line and star when the page loads, so it looks the same and costs nothing.
  const hash = (x, y) => { const h = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return h - Math.floor(h) }
  const smooth = t => t * t * (3 - 2 * t)
  const vnoise = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), xf = smooth(x - xi), yf = smooth(y - yi)
    const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1)
    return a + (b - a) * xf + (c - a) * yf + (a - b - c + d) * xf * yf }
  const fbm = (x, y) => vnoise(x, y) * 0.65 + vnoise(x * 2.1 + 5.2, y * 2.1 + 1.3) * 0.35
  const wob = (x, y, amp = 2.6) => [x + (fbm(x * 0.03, y * 0.07) - 0.5) * 2 * amp, y + (fbm(x * 0.03 + 40, y * 0.07 + 17) - 0.5) * 2 * amp]
  const pathOf = pts => 'M' + pts.map(p => p.map(v => v.toFixed(1)).join(' ')).join(' L')
  const wobbleLine = (x1, y1, x2, y2) => { const n = Math.max(4, Math.round(Math.hypot(x2 - x1, y2 - y1) / 5))
    return pathOf(Array.from({ length: n + 1 }, (_, i) => wob(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n))) }
  // a star: a ragged little blot, its rim pushed in and out by the same noise
  const blot = (x, y, r) => pathOf(Array.from({ length: 12 }, (_, i) => { const a = i / 12 * Math.PI * 2, k = 0.7 + fbm(x * 0.4 + Math.cos(a) * 2, y * 0.4 + Math.sin(a) * 2) * 0.6
    return [x + Math.cos(a) * r * k, y + Math.sin(a) * r * k] })) + 'Z'
  const lines = centres.flatMap(c => c.films.filter(sl => filmIndex[sl]).map(sl => ({ c, f: filmIndex[sl], d: wobbleLine(c.X, c.Y, filmIndex[sl].X, filmIndex[sl].Y) })))

  // links between constellations: a film shared by two people joins them
  const shared = films.filter(f => f.owners.length > 1)
  const groups = (() => {
    const up = centres.map((_, i) => i), find = i => up[i] === i ? i : (up[i] = find(up[i]))
    shared.forEach(f => f.owners.slice(1).forEach(o => up[find(o)] = find(f.owners[0])))
    return new Set(centres.map(c => find(c.i))).size
  })()

  // only what is under the mouse lights up. Leaving waits a moment (250 ms) before switching off,
  // so sliding from a name out to one of its films does not flicker in between.
  let hoverPerson = $state(null), hoverFilm = $state(null)
  let timer
  const hold = () => clearTimeout(timer)
  const release = () => { clearTimeout(timer); timer = setTimeout(() => { hoverPerson = null; hoverFilm = null }, 250) }
  const starsIn = $derived(clamp(p / 0.2))
  const linesIn = $derived(clamp((p - 0.15) / 0.3))
  // first the whole sky with every connection, and only at the end the brightest person (index 0) lights up
  // in a single year the finale goes to whoever connects the most films that year
  const finale = $derived(clamp((p - 0.75) / 0.1))
  const focus = $derived(
    picked != null ? picked
    : hoverFilm && !(hoverPerson != null && hoverFilm.owners.includes(hoverPerson)) ? null
    : hoverPerson ?? (finale >= 1 && countOf(brightest) ? brightest.i : null))
  const litFilm = f => inSky(f) && (focus != null ? f.owners.includes(focus) : hoverFilm === f)
  const anyFocus = $derived(focus != null || hoverFilm != null)
  const enterFilm = f => { hold(); hoverFilm = f; if (hoverPerson != null && !f.owners.includes(hoverPerson)) hoverPerson = null }
  const enterPerson = i => { hold(); hoverPerson = i; hoverFilm = null }
  // clicking a person pins them and opens their card: their films in the diary, how they rated them, and every other
  // constellation they are tied to, with the film that ties them and who did what in it
  let picked = $state(null)
  const verb = c => c.role === 'd' ? 'directed it' : 'is in it'
  // who did what in the films that tie two people: "Nolan directed it, Pattinson is in it" / "both are in them"
  const tieWords = (a, b, it) => a.role === b.role ? `${a.name} and ${b.name} ${a.role === 'd' ? 'both directed' : 'are both in'} ${it}`
    : `${a.name} ${a.role === 'd' ? 'directed' : 'is in'} ${it}, ${b.name} ${b.role === 'd' ? 'directed' : 'is in'} ${it}`
  const entries = f => diary.filter(d => d.t === f.t && d.y === f.yr)
  const card = $derived.by(() => {
    if (picked == null) return null
    const c = centres[picked], fs = c.films.map(sl => filmIndex[sl]).filter(Boolean).sort((a, b) => b.yr - a.yr)
    const rated = fs.map(f => f.r).filter(r => r != null)
    const all = diary.filter(d => d.r != null), house = all.reduce((s, d) => s + d.r, 0) / all.length
    const avg = rated.length ? rated.reduce((s, r) => s + r, 0) / rated.length : null
    const rewatched = fs.filter(f => entries(f).some(e => e.rw)).length
    const dates = fs.flatMap(f => entries(f).map(e => e.d)).sort()
    // one line per person they are tied to, with every film that ties them
    const tieMap = new Map()
    for (const f of fs.filter(f => f.owners.length > 1)) for (const o of f.owners.filter(o => o !== picked)) tieMap.set(o, [...(tieMap.get(o) ?? []), f])
    const ties = [...tieMap].map(([o, fl]) => ({ o: centres[o], fl })).sort((a, b) => b.fl.length - a.fl.length)
    return { c, fs, avg, house, rewatched, first: dates[0], last: dates.at(-1), ties }
  })
  const pick = i => { picked = picked === i ? null : i; hoverPerson = picked; hoverFilm = null }
  const leaveSky = () => { clearTimeout(timer); hoverPerson = picked; hoverFilm = null }
  const caption = $derived(
    hoverFilm ? `${hoverFilm.t} (${hoverFilm.yr}) · ${ratingStars(hoverFilm.r)} · ${hoverFilm.owners.map(i => centres[i].name).join(' and ')}`
    : focus != null ? (() => {
        const c = centres[focus], fs = c.films.filter(sl => filmIndex[sl] && inSky(filmIndex[sl])).map(sl => bySl[sl].t)
        return `${hoverPerson == null ? 'The brightest star: ' : ''}${c.name} ${c.role === 'd' ? 'directed' : 'is in'} ${fs.length} of their films${sel.year === 'all' ? '' : ` in ${sel.year}`}${fs.length ? ': ' + fs.join(', ') : ''}`
      })()
    : sel.year === 'all' ? `${N} people, ${films.length} of their films. ${shared.length} films are shared and tie the constellations together.`
    : `${sel.year}: ${yearFilms.length} of these ${films.length} films, from ${centres.filter(c => countOf(c)).length} of the ${N} people.`)
</script>

<div class="sky">
  <div class="text">
    <p class="title">Above the pool</p>
    <p class="sub">Each constellation is a person: the big star is the director or actor/actress, the small stars around it are the films of theirs in the diary. Stars between two constellations are films they share. Hover any name or star. Click a name to see their films and how they are tied to the others; click a star to open the film.</p>
  </div>
  <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" role="img" onmouseleave={leaveSky}
       aria-label="Constellations of their films, one for each of the {N} directors and actors who appear in the most of them.">
    <defs>
      <linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#04050c" /><stop offset="1" stop-color="#1b1431" /></linearGradient>
      <!-- the soft blot of light around a star, as a plain gradient: a per-star SVG filter had to be redrawn on every
           frame while the camera tilts up to the sky, which made the tilt stutter -->
      <radialGradient id="glow"><stop offset="0" stop-color="#eef2ff" stop-opacity="0.55" /><stop offset="0.35" stop-color="#eef2ff" stop-opacity="0.16" /><stop offset="1" stop-color="#eef2ff" stop-opacity="0" /></radialGradient>
      <radialGradient id="glowwarm"><stop offset="0" stop-color="#ffd9a8" stop-opacity="0.6" /><stop offset="0.35" stop-color="#ffd9a8" stop-opacity="0.18" /><stop offset="1" stop-color="#ffd9a8" stop-opacity="0" /></radialGradient>
    </defs>
    <image href={skyArt} x="-400" y="0" width={W + 800} height={H} preserveAspectRatio="none" />

    <!-- the lines are chalked in by hand (the wobble is baked into each path, see wobbleLine) -->
    <g>
      {#each lines as l}
        <path style:--in={clamp(linesIn * (N + 3) - l.c.i) * (inSky(l.f) ? 1 : 0.12)} d={l.d} class="line" class:bridge={l.f.owners.length > 1} class:lit={focus === l.c.i || hoverFilm === l.f} class:faded={anyFocus && !(focus === l.c.i || hoverFilm === l.f)} />
      {/each}
    </g>

    {#each films as f}
      {@const lit = litFilm(f)}
      <g class="film" class:gone={!inSky(f)} role="button" tabindex={inSky(f) ? 0 : -1} aria-label="{f.t}, linked through {f.owners.map(i => centres[i].name).join(' and ')}"
         style:opacity={starsIn * (inSky(f) ? 1 : 0.15)}
         onmouseenter={() => enterFilm(f)} onmouseleave={release} onfocus={() => enterFilm(f)} onblur={release}
         onclick={() => openFilm(f)} onkeydown={e => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), openFilm(f))}>
        {#if lit && f.po}
          <image href={f.po} x={f.X - 12} y={f.Y - 18} width="24" height="36" preserveAspectRatio="xMidYMid slice" class="poster" />
        {:else}
          <circle cx={f.X} cy={f.Y} r={f.owners.length > 1 ? 12 : 9} fill={f.owners.length > 1 ? 'url(#glowwarm)' : 'url(#glow)'} class="halo" class:faded={anyFocus && !lit} />
          <!-- a dab of paint, not a perfect dot -->
          <path d={blot(f.X, f.Y, f.owners.length > 1 ? 3.6 : 2.7)} class="dot" class:shared={f.owners.length > 1} class:lit class:faded={anyFocus && !lit} />
        {/if}
        {#if lit && f.po}<rect x={f.X - 13} y={f.Y - 19} width="26" height="38" fill="transparent" />{:else}<circle cx={f.X} cy={f.Y} r="8" fill="transparent" />{/if}
      </g>
    {/each}

    {#each centres as c}
      <g class="person" role="button" tabindex="0" aria-label="{c.name}, {countOf(c)} films"
         style:opacity={starsIn * (countOf(c) ? 1 : 0.3)}
         onmouseenter={() => enterPerson(c.i)} onmouseleave={release} onfocus={() => enterPerson(c.i)} onblur={release}
         onclick={() => pick(c.i)} onkeydown={e => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), pick(c.i))} aria-pressed={picked === c.i}>
        <circle cx={c.X} cy={c.Y} r="11" fill="transparent" />
        <circle cx={c.X} cy={c.Y} r={focus === c.i ? 26 : 20} fill="url(#glow)" class="halo" class:faded={anyFocus && focus !== c.i} />
        <path d={blot(c.X, c.Y, focus === c.i ? 7.5 : 5.5)} class="core" class:lit={focus === c.i} class:faded={anyFocus && focus !== c.i} />
        <text x={c.X} y={c.Y + 22} text-anchor="middle" class="name" class:still={!moving} class:lit={focus === c.i} class:faded={anyFocus && focus !== c.i}>{c.name}</text>
      </g>
    {/each}

    <!-- the garden hedge and the roof of the house along the bottom edge -->
    <path d="M-400 {H} L-400 {H - 10} Q150 {H - 20} 400 {H - 12} L1400 {H - 8} L1400 {H} Z" fill="#0b0a0c" />
  </svg>
  <p class="hoverline" aria-live="polite">{caption}</p>

  <!-- the person's card, torn paper like the letters, pinned to the side of the sky -->
  {#if card}
    {@const k = card}
    <aside class="personcard" aria-label="{k.c.name}">
      <div class="whohead"><span>{roleName(k.c)}</span><button onclick={() => pick(k.c.i)} aria-label="Close {k.c.name}">close</button></div>
      <h3>{k.c.name}</h3>
      <p class="facts">{k.fs.length} of their films in the diary{k.avg != null ? `, rated ${k.avg.toFixed(1)}★ on average (${(k.avg - k.house >= 0 ? '+' : '−') + Math.abs(k.avg - k.house).toFixed(1)} against the house)` : ''}.{k.rewatched ? ` ${k.rewatched} watched more than once.` : ''} First seen {fmtDate(k.first)}, last {fmtDate(k.last)}.</p>
      <!-- the torn paper is a layer behind the card (app.css), so the card itself does not scroll: the lists do -->
      <div class="whobody">
      <ul class="fl">
        {#each k.fs as f}
          <li><button onclick={() => openFilm(f)}>{#if f.po}<img src={f.po} alt="" loading="lazy" />{/if}<span><b>{f.t}</b> ({f.yr}) · {ratingStars(f.r)}</span></button></li>
        {/each}
      </ul>
      {#if k.ties.length}
        <p class="tiehead">Tied to</p>
        <ul class="ties">
          {#each k.ties as t}
            <li><button class="tname" onclick={() => pick(t.o.i)}>{t.o.name}</button>, through {#each t.fl as f, j}<i>{f.t}</i> ({f.yr}){j < t.fl.length - 2 ? ', ' : j === t.fl.length - 2 ? ' and ' : ''}{/each}: {tieWords(k.c, t.o, t.fl.length > 1 ? 'them' : 'it')}.</li>
          {/each}
        </ul>
      {:else}
        <p class="tiehead">No other constellation shares a film with {k.c.name}.</p>
      {/if}
      </div>
    </aside>
  {/if}
</div>

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="The {N} directors and actors in the most of their films" cols={['Person', 'Role', 'Films']} rows={centres.map(c => [c.name, c.role === 'd' ? 'director' : ACTRESSES.has(c.name) ? 'actress' : 'actor', countOf(c)])} />

<style>
  .sky { position: absolute; inset: 0; background: #04050c; display: flex; flex-direction: column; padding: 56px 0 60px; }
  .text { padding: 8px max(4vw, 16px) 0; display: flex; gap: 18px; align-items: baseline; flex-wrap: wrap; }
  .title { font-family: var(--script); font-size-adjust: 0.46; font-size: 40px; line-height: 1.2; margin: 0; }
  .sub { color: var(--mute); font-size: 12px; margin: 0; max-width: 70ch; }
  svg { flex: 1; width: 100%; min-height: 0; display: block; }
  .hoverline { position: absolute; left: 50%; bottom: 12px; transform: translateX(-50%); z-index: 6; width: max-content; max-width: min(900px, 92vw); text-align: center; color: #e2dccf; font-size: 13px; line-height: 1.45; background: #000; padding: 5px 14px; margin: 0; }
  /* --in draws the constellations in one after another */
  /* the names wobble through the live filter only while the camera stands still; while it tilts, it would be redrawn every frame */
  .name.still { filter: url(#wobble); }
  .personcard { position: absolute; right: max(2vw, 12px); top: 12%; width: min(330px, 86vw); z-index: 7;
    background: var(--paper); color: #26221b; padding: 18px 20px 20px; transform: rotate(0.8deg); box-shadow: 0 30px 60px -20px #000; }
  .whobody { max-height: min(46vh, 380px); overflow: auto; }
  .whohead { display: flex; justify-content: space-between; align-items: center; font: 11px var(--mono); letter-spacing: 0.14em; text-transform: uppercase; color: #6b6354; }
  .whohead button { background: none; border: 1px solid #b9b08f; padding: 4px 10px; cursor: pointer; color: #26221b; font: 12px var(--mono); }
  .personcard h3 { font-size: 30px; margin: 10px 0 6px; line-height: 1.05; }
  .facts { font-size: 13px; line-height: 1.5; margin: 0 0 12px; color: #3d372c; }
  .fl, .ties { list-style: none; margin: 0; padding: 0; }
  .fl button { display: flex; gap: 10px; align-items: center; width: 100%; text-align: left; background: none; border: 0; padding: 4px 0; cursor: pointer; color: #26221b; font: 12px var(--mono); }
  .fl img { width: 30px; height: 45px; object-fit: cover; background: #1a1712; flex: none; }
  .fl button:hover b, .fl button:focus-visible b { color: #8c2f3c; }
  .tiehead { font: 11px var(--mono); letter-spacing: 0.14em; text-transform: uppercase; color: #6b6354; margin: 14px 0 6px; }
  .ties li { font-size: 13px; line-height: 1.5; margin-bottom: 6px; color: #3d372c; }
  .tname { background: none; border: 0; padding: 0; cursor: pointer; font: inherit; font-weight: 700; color: #8c2f3c; text-decoration: underline; text-underline-offset: 2px; }
  @media (max-width: 700px) { .personcard { top: auto; bottom: 8px; right: 50%; transform: translateX(50%); } .whobody { max-height: 30vh; } }
  .halo { pointer-events: none; transition: opacity 0.3s; }
  .halo.faded { opacity: 0.3; }
  .line { fill: none; stroke: #d8dcf0; stroke-width: 1.6; stroke-linecap: round; opacity: calc(var(--in) * 0.38); transition: opacity 0.4s; }
  .line.bridge { stroke: #ffd9a8; opacity: calc(var(--in) * 0.6); stroke-dasharray: 3 3; }
  .line.lit { stroke: #f3e6a8; opacity: calc(var(--in) * 0.9); stroke-width: 1.4; stroke-dasharray: none; }
  .line.faded { opacity: calc(var(--in) * 0.07); }
  .dot { fill: #eef2ff; transition: opacity 0.3s; }
  .dot.shared { fill: #ffd9a8; }
  .dot.lit { fill: #f3e6a8; }
  .dot.faded, .core.faded { opacity: 0.35; }
  .core { fill: #fffbe8; transition: opacity 0.3s; }
  .core.lit { fill: #f3e6a8; }
  .poster { outline: 1px solid #f3e6a8; }
  .name { fill: #dfe4f0; font: 12px var(--mono); paint-order: stroke; stroke: #04050c; stroke-width: 4px; transition: opacity 0.3s; }
  .name.lit { fill: #f3e6a8; font-size: 14px; }
  .name.faded { opacity: 0.45; }
  .film, .person { cursor: pointer; outline: none; transition: opacity 0.4s; }
  .film.gone { pointer-events: none; }

</style>
