<script>
  // Closing section: answers the question the page opens with, using the same data as the house.
  import { ROOMS, films, watchlist, poolPicks, GAP, insight, sceneInsight, robustness, robustSay, exampleFilm, ROOM_GENRES } from './rooms.js'
  // 95% ranges: a seeded bootstrap (lib/stats.js), so the page shows the same numbers on every load
  import { mean, sd as sdOf, ci } from './stats.js'
  import DataTable from './DataTable.svelte'
  const f2 = x => x.toFixed(2)
  const robust = robustness(films), held = robust.filter(x => x.holds === 'yes').length
  // the example film for the check: its genres, every room they could put it in, and the room it hangs in
  const GENRE = { Cri: 'crime', Rom: 'romance', Act: 'action', Hor: 'horror', Thr: 'thriller', Dra: 'drama', Com: 'comedy', SF: 'sci-fi', Mys: 'mystery', Adv: 'adventure', Fan: 'fantasy', Ani: 'animation', War: 'war', His: 'history', Doc: 'documentary', Mus: 'music', Wes: 'western', Fam: 'family', TV: 'TV' }
  const ex = exampleFilm(films)
  const exRooms = Object.keys(ROOM_GENRES).filter(r => ex.gs.some(g => ROOM_GENRES[r].includes(g))).map(r => ROOMS.find(x => x.id === r).name.toLowerCase())
  const exIn = ROOMS.find(r => r.id === ex.g).name.toLowerCase()
  const listWords = l => l.length < 2 ? l.join('') : `${l.slice(0, -1).join(', ')} and ${l.at(-1)}`
  const offList = robust.filter(x => x.holds !== 'yes')
  // the recap: every room's finding again, in the order the walk passed them
  const recap = [...ROOMS.map(r => ({ r, f: insight(r.id, films, false) })),
    ...[['workshop', 'Workshop'], ['cinema', 'Screening room'], ['balcony', 'Balcony'], ['tree', 'Tree']].map(([id, name]) => ({ r: { name }, f: sceneInsight(id, films, false) }))].filter(x => x.f)

  const genreRooms = ROOMS.filter(r => r.id !== 'mirror')
  const years = [...new Set(films.map(f => f.d.slice(0, 4)))].sort()
  const byYear = years.map(y => {
    const list = films.filter(f => f.d.startsWith(y))
    return { y, n: list.length, parts: genreRooms.map(r => ({ r, n: list.filter(f => f.g === r.id).length })).filter(x => x.n) }
  })

  // finding 4: the watchlist outgrows the watching. Pace = diary entries per year since the first one.
  const first = films.reduce((m, f) => f.d < m ? f.d : m, films[0].d)
  const perYear = films.length / ((new Date('2026-11-30') - new Date(first)) / (365.25 * 864e5))
  const clearYears = watchlist.length / perYear
  const addRatio = watchlist.length / films.length

  // finding 1: who you watch with (any tag other than "cinema" names a person or group)
  const social = y => films.filter(f => f.d.startsWith(y) && f.tags.some(t => t !== 'cinema')).length
  const total = y => films.filter(f => f.d.startsWith(y)).length
  const cinema = y => films.filter(f => f.d.startsWith(y) && f.tags.includes('cinema')).length
  const early = social('2022') + social('2023'), peakYear = years.reduce((a, b) => social(b) / total(b) > social(a) / total(a) ? b : a)

  // finding 2: disagreements with the crowd
  const picks = poolPicks()
  const harsher = picks.filter(f => f.diff < 0).length

  // finding 3: new releases against old films. Age = year watched minus release year.
  const age = f => +f.d.slice(0, 4) - f.y
  const dated = films.filter(f => f.y)
  const fresh = dated.filter(f => age(f) <= 0), old = dated.filter(f => age(f) >= 20)
  const avg = l => { const r = l.filter(f => f.r != null); return r.reduce((s, f) => s + f.r, 0) / r.length }
  const ages = dated.map(age).sort((a, b) => a - b), medAge = ages[Math.floor(ages.length / 2)]

  // the new analysis works on rated entries only
  const rated = films.filter(f => f.r != null)

  // finding 5: your rating over the years. The average barely moves; the spread is what changes
  const yearly = years.map(y => {
    const r = rated.filter(f => f.d.startsWith(y)).map(f => f.r)
    const vsCrowd = rated.filter(f => f.d.startsWith(y) && f.avg).map(f => f.r - f.avg)
    return { y, n: r.length, m: mean(r), sd: sdOf(r), five: r.filter(x => x === 5).length, low: r.filter(x => x <= 2).length, crowd: mean(vsCrowd) }
  })
  const wildest = yearly.reduce((a, b) => b.sd > a.sd ? b : a)
  const mLo = Math.min(...yearly.map(d => d.m)), mHi = Math.max(...yearly.map(d => d.m))
  const SX = r => (r - 0.5) / 4.5 * 100               // 0.5-5 stars across the track, in %

  // finding 6: the rooms you fill most are the ones you rate lowest
  const roomStats = genreRooms.map(r => ({ r, n: films.filter(f => f.g === r.id).length, m: mean(rated.filter(f => f.g === r.id).map(f => f.r)) }))
  const nMax = Math.max(...roomStats.map(d => d.n)), nTop = Math.ceil(nMax / 20) * 20
  const biggest = roomStats.reduce((a, b) => b.n > a.n ? b : a), bestRoom = roomStats.reduce((a, b) => b.m > a.m ? b : a)
  const PW = 520, PH = 240, PAD = { l: 44, r: 18, t: 14, b: 34 }
  const yLo = 2.8, yHi = 4.4
  const px = n => PAD.l + n / nTop * (PW - PAD.l - PAD.r)
  const py = m => PAD.t + (yHi - m) / (yHi - yLo) * (PH - PAD.t - PAD.b)
  // a label goes right of its dot, or left near the right edge; if it would run into another dot, it moves above
  const labelAt = d => {
    const right = px(d.n) > PW - 160, w = d.r.genre.length * 7.4
    const x0 = right ? px(d.n) - 11 - w : px(d.n) + 11, x1 = x0 + w
    const hit = roomStats.some(o => o !== d && px(o.n) > x0 - 8 && px(o.n) < x1 + 8 && Math.abs(py(o.m) - py(d.m)) < 14)
    return hit ? { x: px(d.n), y: py(d.m) - 12, a: 'middle' } : { x: right ? px(d.n) - 11 : px(d.n) + 11, y: py(d.m) + 4, a: right ? 'end' : 'start' }
  }

  // finding 7: harsher than everyone else, every single year
  const crowdMin = Math.min(...yearly.map(d => -d.crowd)), crowdMax = Math.max(...yearly.map(d => -d.crowd))
  const harshest = yearly.reduce((a, b) => b.crowd < a.crowd ? b : a)

  // finding 3, extended: average rating by the decade a film came out
  const decades = [...new Set(rated.filter(f => f.y).map(f => Math.floor(f.y / 10) * 10))].sort()
    .map(d => { const l = rated.filter(f => f.y && Math.floor(f.y / 10) * 10 === d); return { d, n: l.length, m: mean(l.map(f => f.r)) } })

  // one-liners: company and rewatches
  const others = f => f.tags.some(t => t !== 'cinema')
  const alone = mean(rated.filter(f => !others(f)).map(f => f.r)), withO = mean(rated.filter(others).map(f => f.r))
  const atCin = rated.filter(f => f.tags.includes('cinema')), atHome = rated.filter(f => !f.tags.includes('cinema'))
  const rw = rated.filter(f => f.rw), firstW = rated.filter(f => !f.rw)
  // how long before going back: only rewatches whose first watch is also in the diary (the rest were first seen before it began)
  const firstSeen = {}
  for (const f of [...films].sort((a, b) => a.d.localeCompare(b.d))) firstSeen[f.t + '|' + f.y] ??= f.d
  const allRw = films.filter(f => f.rw)
  const waits = allRw.filter(f => firstSeen[f.t + '|' + f.y] < f.d).map(f => (new Date(f.d) - new Date(firstSeen[f.t + '|' + f.y])) / 864e5).sort((a, b) => a - b)
  const waitMed = waits.length ? waits[waits.length >> 1] : 0

  // 95% ranges: a bootstrap with a fixed seed, so the page shows the same numbers on every load. Each group is
  // resampled with replacement 4,000 times; the range holds the middle 95% of the resampled differences.
  // A range that crosses zero means the difference could be chance.
  const sign = x => (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(x).toFixed(2)
  const range = c => `${sign(c.lo)} to ${sign(c.hi)}`
  const rs = l => l.map(f => f.r)
  const ciCompany = ci(rs(rated.filter(others)), rs(rated.filter(f => !others(f))))
  const ciCinema = ci(rs(atCin), rs(atHome))
  const ciRewatch = ci(rs(rw), rs(firstW))
  const ciAge = ci(rs(rated.filter(f => f.y && age(f) >= 20)), rs(rated.filter(f => f.y && age(f) <= 0)))

  // you against everyone else, film by film
  const withAvg = rated.filter(f => f.avg)
  const ciGap = ci(withAvg.map(f => f.r - f.avg))
  // where the gap comes from: how new a film was when you saw it, and which room it is in
  const gapOf = l => mean(l.map(f => f.r - f.avg))
  const gapNew = gapOf(withAvg.filter(f => f.y && age(f) <= 1)), gapOld = gapOf(withAvg.filter(f => f.y && age(f) >= 20))
  const gapRoom = id => gapOf(withAvg.filter(f => f.g === id))
  // a straight line through (everyone else's average, your rating): how closely you follow the crowd, and how hard
  const ax = withAvg.map(f => f.avg), ay = withAvg.map(f => f.r), axm = mean(ax), aym = mean(ay)
  const sxy = ax.reduce((t, x, i) => t + (x - axm) * (ay[i] - aym), 0), sxx = ax.reduce((t, x) => t + (x - axm) ** 2, 0), syy = ay.reduce((t, y) => t + (y - aym) ** 2, 0)
  const slope = sxy / sxx, icept = aym - slope * axm, corr = sxy / Math.sqrt(sxx * syy)
  const predict = a => Math.min(5, Math.max(0.5, icept + slope * a))
  const within = withAvg.filter(f => Math.abs(f.r - predict(f.avg)) <= 1).length / withAvg.length
  const CW = 520, CH = 280, CP = { l: 44, r: 16, t: 12, b: 36 }
  const AX0 = 1.4, AX1 = 4.8
  const cx = a => CP.l + (a - AX0) / (AX1 - AX0) * (CW - CP.l - CP.r)          // everyone else: 1.4 to 4.8
  const cy = r => CP.t + (5.25 - r) / 5 * (CH - CP.t - CP.b)                     // you: 0.25 to 5.25
  const jit = (f, k) => ((f.t.length * 37 + k * 13) % 11 - 5) / 5                // fixed jitter so equal ratings don't stack

  let hover = $state(null)
  let seen = $state(false), el = $state()
  $effect(() => {
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) seen = true }, { threshold: 0.25 })
    io.observe(el)
    return () => io.disconnect()
  })
</script>

<section class="findings" class:seen id="findings">
  <p class="role">What the house says</p>
  <p class="lede">Horror is the biggest room every single year. But the house keeps growing upstairs, and lately they rarely watch alone.</p>

  <figure bind:this={el}>
    <figcaption>How the house filled up: share of each year's diary entries by room</figcaption>
    <div class="chart" role="img" aria-label="Stacked bars per year showing the share of diary entries in each room. Horror is the largest share every year.">
      {#each byYear as row}
        <div class="row">
          <span class="yr">{row.y}</span>
          <div class="bar">
            {#each row.parts as part}
              <span class="seg" style:--w="{part.n / row.n * 100}%" style:--c={part.r.chart}
                    onmouseenter={() => hover = `${row.y} · ${part.r.genre}: ${part.n} of ${row.n} entries (${Math.round(part.n / row.n * 100)}%)`}
                    onmouseleave={() => hover = null} role="presentation"></span>
            {/each}
          </div>
          <span class="n">{row.n}{row.y === '2026' ? ' so far' : ''}</span>
        </div>
      {/each}
    </div>
    <p class="hoverline">{hover ?? 'Hover a segment for the exact numbers.'}</p>
    <ul class="legend">
      {#each genreRooms as r}<li><i style:background={r.chart}></i>{r.genre}</li>{/each}
    </ul>
    <DataTable caption="Diary entries per year, by room" cols={['Year', 'Entries', ...genreRooms.map(r => r.genre)]}
      rows={byYear.map(row => [row.y, row.n, ...genreRooms.map(r => { const n = row.parts.find(p => p.r === r)?.n ?? 0; return `${n} (${Math.round(n / row.n * 100)}%)` })])} />
  </figure>

  <!-- room by room: the findings from the intertitles, credited like a cast list -->
  <div class="recap">
    <p class="role">Room by room</p>
    {#each recap as x}
      <div class="cast"><span class="part">{x.r.name}</span><span class="who">{x.f.text}</span></div>
    {/each}
  </div>

  <!-- the check: would the rooms say the same if a film could be in more than one? Explained with one film, then a
       plain sentence per room; the exact numbers sit behind the toggle -->
  <div class="recap check">
    <p class="role">Checked another way</p>
    <p class="say">Most films have more than one genre. <em>{ex.t}</em> is {listWords(ex.gs.map(g => GENRE[g] ?? g))}, so it could hang in the {listWords(exRooms)}. But each film hangs in one room only: the first that matches, in a fixed order (animation, horror, action, sci-fi, mystery, romance, thriller, comedy). So it hangs in the {exIn}.</p>
    <p class="say">Would the rooms say the same if every film counted in every room its genres belong to? {held === robust.length ? 'Yes: every finding holds.' : `Mostly: ${held} of ${robust.length} findings hold.`}{#each offList as x}{' '}The {x.r.name.toLowerCase()} is the exception: {x.holds === 'weaker' ? 'its finding mostly comes from the sorting' : 'its finding does not hold'}.{/each}</p>
    {#each robust as x}
      <div class="cast"><span class="part">{x.r.name}</span><span class="who"><b class:no={x.holds !== 'yes'}>{x.holds === 'yes' ? '✓' : x.holds === 'weaker' ? '≈' : '✗'}</b> {robustSay(x)}</span></div>
    {/each}
    <DataTable caption="Each finding, sorted one room per film and counted in every genre (films in the room each way)" cols={['Room', 'One room per film', 'Films', 'Every genre', 'Films', 'Holds']}
      rows={robust.map(x => [x.r.name, x.one, x.n1, x.every, x.n2, x.holds])} />
  </div>

  <div class="cards">
    <article>
      <p class="role">Who they watch with</p>
      <p class="where">seen in the screening room</p>
      <strong>{early} → {social(peakYear)}</strong>
      <p>None of their 2022–23 entries are tagged with another person. In {peakYear}, {social(peakYear)} of {total(peakYear)} are. Cinema visits went from {cinema('2023')} in 2023 to {cinema('2026')} so far in 2026.</p>
      <p class="one">Company doesn't change their stars, though: {alone.toFixed(2)} on average alone, {withO.toFixed(2)} with others, a difference of {sign(ciCompany.d)} (95% range {range(ciCompany)}). The cinema comes out a little higher ({mean(atCin.map(f => f.r)).toFixed(2)} against {mean(atHome.map(f => f.r)).toFixed(2)} at home), but with only {atCin.length} films the range runs from {range(ciCinema)}: too few to tell.</p>
    </article>
    <article>
      <p class="role">Them against everyone else</p>
      <p class="where">seen in the pool</p>
      <strong>{harsher} of {picks.length}</strong>
      <p>When their rating and everyone else's are {GAP} stars or more apart, they are the harsher one {harsher} times out of {picks.length}. It isn't just the big gaps: across all {withAvg.length} rated films they score {sign(ciGap.d)} stars against the Letterboxd average (95% range {range(ciGap)}), and they are below it in every single year, by {crowdMin.toFixed(2)} to {crowdMax.toFixed(2)}. {harshest.y} is their harshest year so far.</p>
      <p class="one">Most of the gap comes from new releases ({sign(gapNew)} for films seen within a year of release, {sign(gapOld)} for films 20 years or older) and from horror and action ({sign(gapRoom('basement'))} and {sign(gapRoom('garage'))}). With mystery &amp; drama and romance they are kinder than everyone else ({sign(gapRoom('attic'))}, {sign(gapRoom('bedroom'))}).</p>
      <div class="mini" role="img" aria-label="Their average rating minus the Letterboxd average, per year: below zero in every year.">
        {#each yearly as d}
          <div class="crow" onmouseenter={() => hover = `${d.y}: ${(-d.crowd).toFixed(2)} stars below everyone else on average (${d.n} rated films)`} onmouseleave={() => hover = null} role="presentation">
            <span class="yr">{d.y}</span>
            <span class="ctrack"><i style:width="{-d.crowd / 0.5 * 100}%"></i><b></b></span>
            <span class="v">−{(-d.crowd).toFixed(2)}★</span>
          </div>
        {/each}
        <p class="axisnote">the white line is everyone else's rating; bars run left by how much lower they rated the same films</p>
        <DataTable caption="Their average rating minus the Letterboxd average, per year" cols={['Year', 'Rated films', 'Difference']} rows={yearly.map(d => [d.y, d.n, f2(d.crowd)])} />
      </div>
    </article>
    <article>
      <p class="role">They follow the crowd, louder</p>
      <p class="where">seen in the pool</p>
      <strong>×{slope.toFixed(1)}</strong>
      <p>Their stars track everyone else's closely (correlation {corr.toFixed(2)}), but they push them further: for every star the Letterboxd average goes up, their rating goes up about {slope.toFixed(1)}. Loved films they love more, weak ones they sink harder.</p>
      <p class="one">So the crowd predicts them. A film they haven't seen at {(4).toFixed(1)} on Letterboxd: expect to give it about {predict(4).toFixed(1)}. At {(3).toFixed(1)}: about {predict(3).toFixed(1)}. {Math.round(within * 100)}% of their ratings so far land within a star of that guess.</p>
      <svg class="scatter" viewBox="0 0 {CW} {CH}" role="img" aria-label="One dot per rated film: everyone else's average across, their rating up. The dots rise steeply along a line: they follow the crowd but more extremely.">
        {#each [1, 2, 3, 4, 5] as t}
          <line x1={CP.l} x2={CW - CP.r} y1={cy(t)} y2={cy(t)} class="grid" />
          <text x={CP.l - 8} y={cy(t) + 4} text-anchor="end" class="tick">{t}★</text>
        {/each}
        {#each [1.5, 2, 2.5, 3, 3.5, 4, 4.5] as t}<text x={cx(t)} y={CH - CP.b + 18} text-anchor="middle" class="tick">{t.toFixed(1)}</text>{/each}
        <text x={CW - CP.r} y={CH - 2} text-anchor="end" class="tick">everyone else's average →</text>
        <!-- the dashed line is "you agree exactly"; the pink line is how you actually rate -->
        <line x1={cx(AX0)} y1={cy(AX0)} x2={cx(AX1)} y2={cy(AX1)} class="same" />
        {#each withAvg as f, k}
          <circle cx={cx(f.avg)} cy={cy(f.r) + jit(f, k) * 4} r="3.2" fill={ROOMS.find(r => r.id === f.g)?.chart ?? '#ece6da'} opacity="0.75"
            onmouseenter={() => hover = `${f.t} (${f.y}) · they ${f.r}★ · everyone else ${f.avg.toFixed(2)}`} onmouseleave={() => hover = null} role="presentation" />
        {/each}
        <line x1={cx((0.5 - icept) / slope)} y1={cy(0.5)} x2={cx(AX1)} y2={cy(predict(AX1))} class="fit" />
      </svg>
      <p class="axisnote">one dot per rated film, in its room's colour · pink line: how they rate (the straight line that fits best) · dashed: exact agreement with everyone else</p>
      <DataTable caption="Every rated film with a Letterboxd average (fit: their rating = {f2(icept)} + {f2(slope)} × average)" cols={['Film', 'Year', 'Their rating', 'Letterboxd average', 'Room']}
        rows={withAvg.map(f => [f.t, f.y, f.r, f2(f.avg), ROOMS.find(r => r.id === f.g)?.genre ?? ''])} />
    </article>
    <article>
      <p class="role">Their rating over the years</p>
      <p class="where">seen in the calendar and the posters on every wall</p>
      <strong>{mLo.toFixed(1)}–{mHi.toFixed(1)}★</strong>
      <p>Their average hardly moves: between {mLo.toFixed(2)} and {mHi.toFixed(2)} stars every year. What changes is how far they swing. {wildest.y} was their most divided year: {wildest.five} five-star films and {wildest.low} at two stars or less.</p>
      <div class="mini" role="img" aria-label="Average rating per year with the usual spread around it. The averages stay around 3.5; the spread is widest in {wildest.y}.">
        {#each yearly as d}
          <div class="srow" onmouseenter={() => hover = `${d.y}: average ${d.m.toFixed(2)}★ over ${d.n} rated films · ${d.five} five-star · ${d.low} at 2★ or less`} onmouseleave={() => hover = null} role="presentation">
            <span class="yr">{d.y}</span>
            <span class="strack">
              <i class="band" style:left="{SX(d.m - d.sd)}%" style:width="{SX(d.m + d.sd) - SX(d.m - d.sd)}%"></i>
              <i class="dot" style:left="{SX(d.m)}%"></i>
            </span>
            <span class="v">{d.five}× 5★ · {d.low}× ≤2★</span>
          </div>
        {/each}
        <div class="srow ticks"><span></span><span class="strack bare">{#each [1, 2, 3, 4, 5] as t}<em style:left="{SX(t)}%">{t}★</em>{/each}</span><span></span></div>
        <p class="axisnote">dot: the year's average · band: where most of that year's ratings fall (one standard deviation either side)</p>
        <DataTable caption="Ratings per year" cols={['Year', 'Rated films', 'Average', 'Standard deviation', 'Five stars', 'Two stars or less']} rows={yearly.map(d => [d.y, d.n, f2(d.m), f2(d.sd), d.five, d.low])} />
      </div>
    </article>
    <article>
      <p class="role">The rooms they fill most</p>
      <p class="where">seen in the lit house, every light on</p>
      <strong>{biggest.n} films · {biggest.m.toFixed(1)}★</strong>
      <p>They watch most of what they like least. {biggest.r.genre} is the biggest room by far, and only action scores lower. {bestRoom.r.genre} gets {bestRoom.m.toFixed(1)} stars from just {bestRoom.n} films.</p>
      <svg class="scatter" viewBox="0 0 {PW} {PH}" role="img" aria-label="Each room as a dot: films in the room across, average rating up. Horror has by far the most films and one of the lowest averages.">
        {#each [3, 3.5, 4] as t}
          <line x1={PAD.l} x2={PW - PAD.r} y1={py(t)} y2={py(t)} class="grid" />
          <text x={PAD.l - 8} y={py(t) + 4} text-anchor="end" class="tick">{t.toFixed(1)}★</text>
        {/each}
        {#each Array.from({ length: nTop / 20 + 1 }, (_, k) => k * 20) as t}
          <text x={px(t)} y={PH - PAD.b + 18} text-anchor="middle" class="tick">{t}</text>
        {/each}
        <text x={PW - PAD.r} y={PH - 2} text-anchor="end" class="tick">films in the room →</text>
        {#each roomStats as d}
          {@const L = labelAt(d)}
          <g onmouseenter={() => hover = `${d.r.genre}: ${d.n} films, average ${d.m.toFixed(2)}★`} onmouseleave={() => hover = null} role="presentation">
            <circle cx={px(d.n)} cy={py(d.m)} r="14" fill="transparent" />
            <circle cx={px(d.n)} cy={py(d.m)} r="6" fill={d.r.chart} stroke="#000" stroke-width="2" />
            <text x={L.x} y={L.y} text-anchor={L.a} class="lbl">{d.r.genre}</text>
          </g>
        {/each}
      </svg>
      <DataTable caption="Films and average rating per room" cols={['Room', 'Films', 'Average rating']} rows={[...roomStats].sort((a, b) => b.n - a.n).map(d => [d.r.genre, d.n, f2(d.m)])} />
    </article>
    <article>
      <p class="role">New releases against old films</p>
      <p class="where">seen in the attic and the garage</p>
      <strong class="vs">new {avg(fresh).toFixed(1)}★ <i>vs</i> old {avg(old).toFixed(1)}★</strong>
      <p>{fresh.length} of {films.length} films were watched the year they came out, and the typical film was {medAge} years old when they saw it. New releases average {avg(fresh).toFixed(1)} stars; films 20 years or older average {avg(old).toFixed(1)}, {sign(ciAge.d)} stars more (95% range {range(ciAge)}). Old films had time to earn their place on the list, new ones are a gamble.</p>
      <div class="decades" role="img" aria-label="Average rating by the decade a film came out: older decades score higher.">
        {#each decades as d}
          <div class="dec" onmouseenter={() => hover = `Films from the ${d.d}s: average ${d.m.toFixed(2)}★ over ${d.n} rated ${d.n === 1 ? 'film' : 'films'}`} onmouseleave={() => hover = null} role="presentation">
            <span class="col"><i style:height="{(d.m - 2.5) / 2.5 * 100}%" class:few={d.n < 10}></i></span>
            <b>{d.m.toFixed(1)}</b><span>{String(d.d).slice(2)}s</span>
          </div>
        {/each}
      </div>
      <p class="axisnote">average rating by the decade a film came out · faded columns have fewer than 10 films</p>
      <DataTable caption="Average rating by the decade a film came out" cols={['Decade', 'Rated films', 'Average']} rows={decades.map(d => [`${d.d}s`, d.n, f2(d.m)])} />
    </article>
    <article>
      <p class="role">The hallway mirror</p>
      <p class="where">seen in the hallway mirror</p>
      <p class="one">They rewatch what they love: the films they came back to average {mean(rw.map(f => f.r)).toFixed(2)} stars, first watches {mean(firstW.map(f => f.r)).toFixed(2)}, {sign(ciRewatch.d)} (95% range {range(ciRewatch)}).</p>
      <p class="foot">Only {waits.length} of the {allRw.length} rewatches have the first watch in the diary too; for those, the typical wait before going back is about {Math.round(waitMed / 30.4)} months. The other {allRw.length - waits.length} were first seen before the diary began.</p>
    </article>
    <article>
      <p class="role">The garden</p>
      <p class="where">seen in the garden</p>
      <strong>{Math.round(clearYears)} years</strong>
      <p>to clear the garden at their pace of about {Math.round(perYear)} films a year, even if they never added another one. They don't stop adding, though: for every film they watch, {addRatio.toFixed(1)} more go on the watchlist ({watchlist.length} against {films.length}).</p>
    </article>
  </div>
  <!-- the exact numbers ride along at the bottom of the screen, only while you point at something -->
  <p class="hoverline sticky" class:on={!!hover} aria-live="polite">{hover ?? ''}</p>

  <div class="method">
    <p class="role">How this was made</p>
    <dl>
      <dt>Ranges</dt><dd>Every "95% range" is a bootstrap: each group of ratings is resampled with replacement 4,000 times and the range holds the middle 95% of the results. If a range crosses zero, the difference could be chance. The "louder" line is an ordinary least-squares fit of their rating on everyone else's average.</dd>
      <dt>Limits</dt><dd>2022 starts in October and 2026 runs to the end of November, so both are partial years. The cinema and some decades rest on few films, so read those differences as hints, not proof. Each film counts in one room only, so the genre averages follow the room order below. And there is no true score to compare their ratings with, only everyone else’s average.</dd>
      <dt>The data</dt><dd>the Letterboxd export (diary, watched, watchlist, reviews). {films.length} diary entries from October 2022 to November 2026.</dd>
      <dt>Genres and averages</dt><dd>read from each film's public Letterboxd page (genres, average rating, poster, director, cast and countries), saved as CSV files in <code>scripts/</code>.</dd>
      <dt>One room per film</dt><dd>films have several genres, so each goes to the first room that matches, in this order: animation, horror, action, sci-fi/fantasy, mystery, romance, thriller/crime, adventure/war, comedy, everything else. Horror comes early in that order, which makes the basement bigger than a multi-genre count would.</dd>
      <dt>Posters</dt><dd>the brighter and more colourful a poster, the higher their rating. Each wall runs from newest (top left) to oldest (bottom right), with a card where each year begins.</dd>
      <dt>The balcony</dt><dd>one landmark per production country; bigger and brighter means more of their films were made there. Co-productions count for every country.</dd>
      <dt>The sky</dt><dd>each constellation is one of the 12 people (directors or first 8 billed actors) who appear in the most of their films, joined to those films.</dd>
      <dt>The pool</dt><dd>only films where they and the average differ by at least {GAP} stars.</dd>
      <dt>Years</dt><dd>the tapes on the doorstep pick one year; rooms, windows, calendar, screening room, pool, workshop, balcony, sky, tree and garden then show only that year. The page always starts on all years. These findings always use every year. 2022 starts in October, 2026 runs to the end of November.</dd>
      <dt>The screening room</dt><dd>one silhouette for them plus one per person tagged on the entry; a "cinema" tag takes the room from Lynch's screening room to Club Silencio. Films are clicked through and can be filtered by where (home or cinema) and who (alone or with others).</dd>
      <dt>Series and documentaries</dt><dd>Letterboxd lists them like films, so they stay in the rooms: a series hangs as a small TV set, a documentary as a taped-up photo. Series are the "TV Movie" entries plus ones marked by hand after checking every runtime on Letterboxd (whole series run 393 to 1,800 minutes): 12 series entries, 2 documentaries.</dd>
      <dt>The workshop</dt><dd>every diary entry without a rating, newest first, except films that got their stars in another entry (usually a rewatch): 30 films.</dd>
      <dt>The calendar</dt><dd>one cell per day, coloured by the room of the film watched that day; days with films from different rooms are striped, days with two or three films show the number.</dd>
      <dt>The tree</dt><dd>each month shows every film logged in that calendar month across all years, framed in its room's colour and bright by rating. The month's "owner" is the genre room with the most films (rewatches excluded). The strip underneath is the same count as stacked bars.</dd>
      <dt>The garden</dt><dd>one plant per watchlist film; position is when they added it, height how long it has waited. Roses are films not out yet; the jasmine stands for the films waiting since day one.</dd>
      <dt>Atmosphere, not data</dt><dd>the furniture and film references in each room, which floor a room is on, the road, the hallways and stairs.</dd>
    </dl>
  </div>
  <p class="fin">A house of genres</p>
</section>

<style>
  /* the findings roll up like end credits: one centred column on black, pink roles over white names */
  .findings { background: #000; max-width: 820px; margin: 0 auto; padding: 30vh max(4vw, 16px) 40vh; text-align: center; }
  .role { font-family: var(--credit); text-transform: uppercase; font-weight: 700;
    letter-spacing: 0.22em; color: var(--pink); font-size: 16px; margin: 0 0 12px; }
  .where { font-family: var(--mono); font-size: 11px !important; letter-spacing: 0.12em; text-transform: uppercase; color: #8d867b !important; margin: -6px 0 14px !important; }
  .recap { max-width: 640px; margin: 0 auto 22vh; }
  .cast { display: grid; grid-template-columns: 11em 1fr; gap: 20px; text-align: left; margin: 0 0 16px; align-items: baseline; }
  .cast .part { text-align: right; font-family: var(--credit); text-transform: uppercase; letter-spacing: 0.18em; font-weight: 700; font-size: 13px; color: var(--pink); }
  .cast .who { font-size: 15px; line-height: 1.5; color: #e9e3d6; }
  @media (max-width: 600px) { .cast { grid-template-columns: 1fr; gap: 4px; text-align: center; } .cast .part { text-align: center; } }
  .check .say { font-size: 15px; line-height: 1.55; color: #d9d3c7; margin: 0 0 18px; text-align: center; }
  .check .say em { font-style: italic; color: #fff; }
  .check .who b { color: #a9c79f; font-weight: 700; margin-right: 4px; }
  .check .who b.no { color: var(--pink); }
  .foot { font-size: 12px !important; color: #8d867b !important; margin-top: 10px !important; }
  .lede { font-family: var(--serif); font-size: clamp(22px, 2.8vw, 30px); line-height: 1.3; max-width: 26em; margin: 0 auto 22vh; color: var(--ink); }
  figure { margin: 0 0 22vh; text-align: left; }
  figcaption { color: #b5ad9f; font-size: 13px; margin-bottom: 14px; text-align: center; }
  .row { display: grid; grid-template-columns: 3.2em minmax(0, 1fr) 5.5em; align-items: center; gap: 12px; margin-bottom: 8px; }
  .yr { font-size: 14px; }
  .n { color: #b5ad9f; font-size: 12px; text-align: right; white-space: nowrap; }
  .bar { display: flex; height: 26px; gap: 2px; }
  .seg { width: 0; background: var(--c); transition: width 0.9s cubic-bezier(.2,.8,.3,1); }
  .seen .seg { width: var(--w); }
  .seg:hover { filter: brightness(1.2); }
  .hoverline { color: #b5ad9f; font-size: 12px; min-height: 1.6em; margin: 8px 0; text-align: center; }
  .legend { list-style: none; display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 18px; padding: 0; margin: 0; font-size: 12px; color: #b5ad9f; }
  .legend i { display: inline-block; width: 10px; height: 10px; margin-right: 6px; vertical-align: -1px; }
  .cards { display: grid; gap: 22vh; margin-bottom: 22vh; }
  .cards article { max-width: 34em; margin: 0 auto; }
  .cards strong { display: block; font-family: var(--serif); font-weight: 400; font-size: clamp(40px, 5vw, 60px); color: #fff; line-height: 1.05; white-space: nowrap; }
  .cards p:not(.role) { margin: 14px 0 0; font-size: 15px; line-height: 1.55; color: #d9d3c7; }
  strong.vs { font-size: clamp(30px, 3.6vw, 44px); }
  strong.vs i { font-style: italic; color: #b5ad9f; font-size: 0.7em; }
  .one { margin: 14px 0 0 !important; font-size: 14px !important; color: #cfc8bb !important; font-style: italic; }
  .role + .one { margin-top: 0 !important; font-size: 16px !important; font-style: normal; color: #d9d3c7 !important; }
  .mini { margin: 26px auto 0; max-width: 520px; text-align: left; }
  .crow, .srow { display: grid; grid-template-columns: 3.2em minmax(0, 1fr) 8.5em; align-items: center; gap: 10px; height: 26px; }
  .crow .v, .srow .v { font-size: 12px; color: #b5ad9f; white-space: nowrap; }
  .ctrack { position: relative; height: 12px; display: flex; justify-content: flex-end; }
  .ctrack i { display: block; height: 100%; background: var(--pink); border-radius: 4px 0 0 4px; }
  .ctrack b { position: absolute; right: -1px; top: -4px; bottom: -4px; width: 2px; background: #ece6da; }
  .strack { position: relative; height: 12px; background: linear-gradient(#3a3433, #3a3433) 0 50% / 100% 1px no-repeat; }
  .strack .band { position: absolute; top: 2px; height: 8px; background: color-mix(in srgb, var(--pink) 45%, transparent); border-radius: 4px; }
  .strack .dot { position: absolute; top: 50%; width: 10px; height: 10px; margin: -5px 0 0 -5px; border-radius: 50%; background: #fff; box-shadow: 0 0 0 2px #000; }
  .ticks { height: 18px; } .strack.bare { background: none; }
  .strack em { position: absolute; transform: translateX(-50%); font-style: normal; font-size: 11px; color: #8d867b; }
  .crow:hover, .srow:not(.ticks):hover { background: #ffffff0a; }
  .axisnote { font-size: 11px !important; color: #8d867b !important; margin: 10px 0 0 !important; text-align: center; }
  .decades { display: flex; justify-content: center; gap: 10px; margin: 24px auto 0; height: 120px; }
  .dec { display: grid; grid-template-rows: 1fr auto auto; justify-items: center; width: 44px; font-size: 12px; color: #b5ad9f; }
  .dec .col { width: 22px; height: 100%; display: flex; align-items: flex-end; }
  .dec .col i { width: 100%; background: var(--pink); border-radius: 4px 4px 0 0; }
  .dec .col i.few { opacity: 0.4; }
  .dec b { color: #ece6da; font-weight: 400; margin-top: 4px; }
  .scatter { display: block; width: 100%; max-width: 560px; margin: 24px auto 0; overflow: visible; }
  .scatter .grid { stroke: #2a2524; stroke-width: 1; }
  .scatter .tick { fill: #8d867b; font: 11px var(--mono); }
  .scatter .lbl { fill: #ece6da; font: 12px var(--mono); }
  .scatter g:hover circle:nth-child(2) { stroke: #fff; }
  .scatter .same { stroke: #8d867b; stroke-width: 1; stroke-dasharray: 4 4; }
  .scatter .fit { stroke: var(--pink); stroke-width: 2.5; }
  .scatter circle:hover { stroke: #fff; stroke-width: 1.5; }
  .hoverline.sticky:not(.on) { visibility: hidden; }
  .hoverline.sticky { position: sticky; bottom: 14px; z-index: 3; width: max-content; max-width: 92%; margin: -14vh auto 14vh; background: #000c; padding: 5px 14px; border: 1px solid #2a2524; }
  .method dl { display: grid; grid-template-columns: minmax(0, 0.38fr) minmax(0, 0.62fr); gap: 18px 28px; margin: 28px 0 0; text-align: left; font-size: 13px; line-height: 1.55; }
  .method dt { text-align: right; color: var(--pink); text-transform: uppercase; letter-spacing: 0.14em; font-size: 11px; font-weight: 600; padding-top: 2px; }
  .method dd { margin: 0; color: #d9d3c7; }
  .method b { color: #fff; font-weight: 500; }
  @media (max-width: 640px) { .method dl { grid-template-columns: 1fr; gap: 4px; } .method dt { text-align: center; margin-top: 16px; } .method dd { text-align: center; } }
  .fin { margin: 30vh 0 0; font-family: var(--script); font-size-adjust: 0.46; font-size: clamp(28px, 4vw, 44px); color: var(--pink); }
  code { font-size: 12px; }
  @media (prefers-reduced-motion: reduce) { .seg { transition: none; } }
</style>
