<script>
  import DataTable from './DataTable.svelte'
  import skyArt from '../art/sky.webp'
  // The night sky over the garden. Each constellation is a person: a bright named star in the middle,
  // joined to the films of theirs in the diary. A film shared by two people sits between their constellations.
  import { sky, films as diary, stars as ratingStars, clamp } from './rooms.js'
  import { sel } from './year.svelte.js'
  let { p = 0 } = $props()

  const W = 1000, H = 600, N = 12
  const people = sky.people.slice(0, N)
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
  // a line from a person to a film that bows slightly, like a chalk stroke: the bend is fixed per line
  const bow = (l, k) => { const mx = (l.c.X + l.f.X) / 2, my = (l.c.Y + l.f.Y) / 2, dx = l.f.X - l.c.X, dy = l.f.Y - l.c.Y, len = Math.hypot(dx, dy) || 1
    const b = (((k * 37) % 11) - 5) / 5 * Math.min(6, len * 0.06)
    return `M${l.c.X} ${l.c.Y} Q${mx - dy / len * b} ${my + dx / len * b} ${l.f.X} ${l.f.Y}` }
  const lines = centres.flatMap(c => c.films.filter(sl => filmIndex[sl]).map(sl => ({ c, f: filmIndex[sl] })))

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
    hoverFilm && !(hoverPerson != null && hoverFilm.owners.includes(hoverPerson)) ? null
    : hoverPerson ?? (finale >= 1 && countOf(brightest) ? brightest.i : null))
  const litFilm = f => inSky(f) && (focus != null ? f.owners.includes(focus) : hoverFilm === f)
  const anyFocus = $derived(focus != null || hoverFilm != null)
  const enterFilm = f => { hold(); hoverFilm = f; if (hoverPerson != null && !f.owners.includes(hoverPerson)) hoverPerson = null }
  const enterPerson = i => { hold(); hoverPerson = i; hoverFilm = null }
  const leaveSky = () => { clearTimeout(timer); hoverPerson = null; hoverFilm = null }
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
    <p class="sub">Each constellation is a person: the big star is the director or actor, the small stars around it are the films of theirs in the diary. Stars between two constellations are films they share. Hover any name or star.</p>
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

    <!-- the lines are chalked in by hand: each one bows a little to one side, by its own amount. Drawn as bent paths,
         not through a live wobble filter: the filter was redrawn on every frame of the tilt up to the sky (half the
         frame time) -->
    <g>
      {#each lines as l, k}
        <path style:--in={clamp(linesIn * (N + 3) - l.c.i) * (inSky(l.f) ? 1 : 0.12)} d={bow(l, k)} class="line" class:bridge={l.f.owners.length > 1} class:lit={focus === l.c.i || hoverFilm === l.f} class:faded={anyFocus && !(focus === l.c.i || hoverFilm === l.f)} />
      {/each}
    </g>

    {#each films as f}
      {@const lit = litFilm(f)}
      <g class="film" class:gone={!inSky(f)} role="button" tabindex={inSky(f) ? 0 : -1} aria-label="{f.t}, linked through {f.owners.map(i => centres[i].name).join(' and ')}"
         style:opacity={starsIn * (inSky(f) ? 1 : 0.15)}
         onmouseenter={() => enterFilm(f)} onmouseleave={release} onfocus={() => enterFilm(f)} onblur={release}>
        {#if lit && f.po}
          <image href={f.po} x={f.X - 12} y={f.Y - 18} width="24" height="36" preserveAspectRatio="xMidYMid slice" class="poster" />
        {:else}
          <circle cx={f.X} cy={f.Y} r={f.owners.length > 1 ? 12 : 9} fill={f.owners.length > 1 ? 'url(#glowwarm)' : 'url(#glow)'} class="halo" class:faded={anyFocus && !lit} />
          <!-- a dab of paint, not a perfect dot: a slightly squashed, turned ellipse -->
          <ellipse cx={f.X} cy={f.Y} rx={(f.owners.length > 1 ? 3.4 : 2.4) * (1 + (f.X % 7) / 30)} ry={(f.owners.length > 1 ? 3.4 : 2.4) * (1 - (f.Y % 5) / 25)} transform="rotate({(f.X * 7 + f.Y) % 180} {f.X} {f.Y})" class="dot" class:shared={f.owners.length > 1} class:lit class:faded={anyFocus && !lit} />
        {/if}
        {#if lit && f.po}<rect x={f.X - 13} y={f.Y - 19} width="26" height="38" fill="transparent" />{:else}<circle cx={f.X} cy={f.Y} r="8" fill="transparent" />{/if}
      </g>
    {/each}

    {#each centres as c}
      <g class="person" role="button" tabindex="0" aria-label="{c.name}, {countOf(c)} films"
         style:opacity={starsIn * (countOf(c) ? 1 : 0.3)}
         onmouseenter={() => enterPerson(c.i)} onmouseleave={release} onfocus={() => enterPerson(c.i)} onblur={release}>
        <circle cx={c.X} cy={c.Y} r="11" fill="transparent" />
        <circle cx={c.X} cy={c.Y} r={focus === c.i ? 26 : 20} fill="url(#glow)" class="halo" class:faded={anyFocus && focus !== c.i} />
        <circle cx={c.X} cy={c.Y} r={focus === c.i ? 7 : 5} class="core" class:lit={focus === c.i} class:faded={anyFocus && focus !== c.i} />
        <text x={c.X} y={c.Y + 22} text-anchor="middle" class="name" class:lit={focus === c.i} class:faded={anyFocus && focus !== c.i}>{c.name}</text>
      </g>
    {/each}

    <!-- the garden hedge and the roof of the house along the bottom edge -->
    <path d="M-400 {H} L-400 {H - 10} Q150 {H - 20} 400 {H - 12} L1400 {H - 8} L1400 {H} Z" fill="#0b0a0c" />
  </svg>
  <p class="hoverline" aria-live="polite">{caption}</p>
</div>

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="The {N} directors and actors in the most of their films" cols={['Person', 'Role', 'Films']} rows={centres.map(c => [c.name, c.role === 'd' ? 'director' : 'actor', countOf(c)])} />

<style>
  .sky { position: absolute; inset: 0; background: #04050c; display: flex; flex-direction: column; padding: 56px 0 60px; }
  .text { padding: 8px max(4vw, 16px) 0; display: flex; gap: 18px; align-items: baseline; flex-wrap: wrap; }
  .title { font-family: var(--serif); font-size: 28px; margin: 0; }
  .sub { color: var(--mute); font-size: 12px; margin: 0; max-width: 70ch; }
  svg { flex: 1; width: 100%; min-height: 0; display: block; }
  .hoverline { position: absolute; left: 50%; bottom: 12px; transform: translateX(-50%); z-index: 6; width: max-content; max-width: min(900px, 92vw); text-align: center; color: #e2dccf; font-size: 13px; line-height: 1.45; background: #000c; padding: 5px 14px; margin: 0; }
  /* --in draws the constellations in one after another */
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
