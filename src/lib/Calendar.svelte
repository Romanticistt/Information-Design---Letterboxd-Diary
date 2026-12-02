<script>
  import DataTable from './DataTable.svelte'
  // a fixed little irregularity per day (rotation in degrees, scale), from its date, so it never changes between visits
  const hash = k => { let h = 7; for (const ch of k) h = (h * 31 + ch.charCodeAt(0)) | 0; return Math.abs(h) }
  const jr = k => (hash(k) % 13 - 6) * 1.6
  const js = k => 0.8 + ((hash(k) >> 5) % 9) * 0.03
  // The wall calendar in the entrance hall: every day you logged a film, coloured by the film's room (its genre).
  // A day with two genres is split, a day with two or three films carries the number. One year = twelve small months;
  // all years = one row of weeks per year, like a contribution graph.
  import { ROOMS, films, clamp, stars } from './rooms.js'
  import { sel, YEARS, yFilms, yearNote } from './year.svelte.js'
  let { p = 0, vw = 1200, vh = 800, onopen } = $props()

  const roomOf = Object.fromEntries(ROOMS.map(r => [r.id, r]))
  const genres = ROOMS.filter(r => r.id !== 'mirror')
  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
  const WD = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
  const iso = (y, m, d) => `${y}-${String(m + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`
  const dim = (y, m) => new Date(Date.UTC(y, m + 1, 0)).getUTCDate()
  const wday = (y, m, d) => (new Date(Date.UTC(y, m, d)).getUTCDay() + 6) % 7   // Monday = 0

  const byDay = $derived.by(() => {
    const out = {}
    for (const f of yFilms()) (out[f.d] ??= []).push(f)
    return out
  })
  // the fill of a day: one colour, or stripes when the films come from different rooms
  const fill = list => {
    const cs = [...new Set(list.map(f => roomOf[f.g]?.chart))]
    if (cs.length === 1) return cs[0]
    return `linear-gradient(135deg, ${cs.map((c, i) => `${c} ${i / cs.length * 100}% ${(i + 1) / cs.length * 100}%`).join(', ')})`
  }
  const top = list => {
    const c = {}
    for (const f of list) c[f.g] = (c[f.g] ?? 0) + 1
    const best = Object.entries(c).sort((a, b) => b[1] - a[1])
    return best.length ? roomOf[best[0][0]] : null
  }

  // one year: twelve months of day cells
  const months = $derived(sel.year === 'all' ? [] : MONTHS.map((name, m) => {
    const y = +sel.year, days = []
    for (let d = 1; d <= dim(y, m); d++) days.push({ d, key: iso(y, m, d), col: wday(y, m, d) })
    const list = yFilms().filter(f => +f.d.slice(5, 7) === m + 1)
    return { name, m, offset: wday(y, m, 1), days, n: list.length, top: top(list) }
  }))
  // all years: weeks as columns, weekdays as rows
  const rows = $derived(sel.year !== 'all' ? [] : YEARS.map(Y => {
    const y = +Y, off = wday(y, 0, 1), cells = []
    for (let m = 0; m < 12; m++) for (let d = 1; d <= dim(y, m); d++) {
      const doy = (Date.UTC(y, m, d) - Date.UTC(y, 0, 1)) / 864e5
      cells.push({ key: iso(y, m, d), wk: Math.floor((doy + off) / 7), row: wday(y, m, d), m, d })
    }
    return { y: Y, cells, n: films.filter(f => f.d.startsWith(Y)).length }
  }))

  // the cells appear in date order as you scroll in
  const reveal = $derived(clamp((p - 0.08) / 0.32))
  const firstDay = films.reduce((a, f) => f.d < a ? f.d : a, films[0].d), lastDay = '2026-11-30'
  const shownUntil = $derived.by(() => {
    const a = Date.parse(firstDay), b = Date.parse(lastDay)
    return new Date(a + (b - a) * reveal).toISOString().slice(0, 10)
  })
  const visible = key => reveal >= 1 || key <= shownUntil

  let hover = $state(null)
  const say = key => {
    const list = byDay[key] ?? []
    const [y, m, d] = key.split('-').map(Number)
    const day = `${WD.at(wday(y, m - 1, d))} ${d} ${MONTHS.at(m - 1).slice(0, 3)} ${y}`
    return list.length
      ? `${day} · ${list.length} ${list.length === 1 ? 'film' : 'films'}: ${list.map(f => `${f.t} (${roomOf[f.g]?.genre}, ${stars(f.r)})`).join(' · ')}`
      : `${day} · no film`
  }
  const total = $derived(yFilms().length)
  const daysWith = $derived(Object.keys(byDay).length)
  const busy = $derived(Object.values(byDay).filter(l => l.length > 1).length)
  // the whole sheet always fits the screen, no scrolling: the cell size is the biggest that fits both ways.
  // All years on a narrow screen turns on its side: years side by side, weeks running down.
  const vertical = $derived(sel.year === 'all' && vw < 760)
  const cols = $derived(vw < 700 ? 3 : vw < 1100 ? 4 : 6)
  const chrome = $derived(vw < 700 ? 300 : 290)            // header, legend, caption and margins
  const fit = (a, b) => Math.max(5, Math.min(17, Math.floor(Math.min(a, b))))
  const cell = $derived(
    vertical ? fit((vw - 32 - 24 - 4 * 10) / (YEARS.length * 7) - 1, (vh - chrome - 24) / 54 - 1)
    : sel.year === 'all' ? fit((Math.min(vw, 1240) - 32 - 40 - 96) / 54 - 2, ((vh - chrome - 4 * 10) / YEARS.length) / 7 - 2)
    : fit((Math.min(vw, 1240) - 32 - 40 - (cols - 1) * 20) / (cols * 7) - 2, ((vh - chrome - (12 / cols - 1) * 14) / (12 / cols) - 30) / 6 - 2))
</script>

<div class="cal grain">
  <header>
    <h2>The calendar in the hall</h2>
    <p>{total} films on {daysWith} days{sel.year === 'all' ? '' : ` in ${sel.year}${yearNote() ? ` (${yearNote()})` : ''}`}; {busy} days with two or three. Each day is coloured by the room its film belongs to.</p>
  </header>

  <div class="sheet" style:--c="{cell}px" onpointerleave={() => hover = null}>
    {#if sel.year === 'all'}
      <div class="years" class:vertical>
        {#each rows as r}
          <div class="yrow">
            <span class="ylab">{r.y}</span>
            <div class="weeks">
              {#each r.cells as c (c.key)}
                {@const list = byDay[c.key]}
                <button class="day" class:has={!!list} class:off={!visible(c.key)} style:--r={jr(c.key)} style:--s={js(c.key)}
                  style:grid-column={vertical ? c.row + 1 : c.wk + 1} style:grid-row={vertical ? c.wk + 1 : c.row + 1}
                  style:background={list && visible(c.key) ? fill(list) : null} aria-label={say(c.key)}
                  onmouseenter={() => hover = c.key} onfocus={() => hover = c.key} onclick={() => list && onopen?.(list[0])}></button>
              {/each}
            </div>
            <span class="ytot">{r.n}</span>
          </div>
        {/each}
      </div>
    {:else}
      <div class="months" style:grid-template-columns="repeat({cols}, auto)">
        {#each months as mo}
          <div class="month">
            <p class="mh"><span>{mo.name}</span>{#if mo.top}<i style:background={mo.top.chart} title="most: {mo.top.genre}"></i>{/if}<b>{mo.n || ''}</b></p>
            <div class="grid">
              {#each WD as w}<span class="wd">{w.slice(0, 1)}</span>{/each}
              {#each mo.days as c (c.key)}
                {@const list = byDay[c.key]}
                <button class="day" class:has={!!list} class:off={!visible(c.key)} style:grid-column={c.col + 1} style:--r={jr(c.key)} style:--s={js(c.key)}
                  style:background={list && visible(c.key) ? fill(list) : null} aria-label={say(c.key)}
                  onmouseenter={() => hover = c.key} onfocus={() => hover = c.key} onclick={() => list && onopen?.(list[0])}>
                  {#if list && list.length > 1}<em>{list.length}</em>{/if}
                </button>
              {/each}
            </div>
          </div>
        {/each}
      </div>
    {/if}
  </div>

  <div class="legend" aria-hidden="true">
    {#each genres as r}<span><i style:background={r.chart}></i>{r.genre}</span>{/each}
  </div>
  <p class="cap" aria-live="polite">{hover ? say(hover) : 'Hover a day to see its films; click it to open the review.'}</p>
</div>

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="Films logged per month" cols={['Month', 'Films']} rows={[...new Set(yFilms().map(f => f.d.slice(0, 7)))].sort().map(m => [m, yFilms().filter(f => f.d.startsWith(m)).length])} />

<style>
  .cal { position: absolute; inset: 0; background: var(--tex) center / cover, #1a1414; background-blend-mode: overlay; display: flex; flex-direction: column; align-items: center; padding: 76px 16px 60px; overflow: hidden; }
  header { text-align: center; margin-bottom: 18px; max-width: 60ch; }
  h2 { font-family: var(--serif); font-weight: 400; font-size: clamp(26px, 3.4vw, 42px); margin: 0; color: var(--ink); }
  header p { color: var(--mute); font-size: 13px; margin: 6px 0 0; }
  .sheet { transform: rotate(-0.7deg); filter: url(#wobble); background: var(--tex) center / cover, #f1ebe0; background-blend-mode: overlay; color: #2b2620; padding: 18px 20px; border-radius: 3px; box-shadow: 0 30px 60px -24px #000; max-width: 100%; }
  /* every day is a dab of paint: a little turned, a little bigger or smaller, never square */
  .day { width: var(--c); height: var(--c); border: 0; padding: 0; background: #d6cdbb; border-radius: 42% 30% 46% 26% / 30% 44% 28% 40%; transform: rotate(calc(var(--r) * 1deg)) scale(var(--s)); cursor: default; position: relative; transition: background 0.3s; }
  .day.has { cursor: pointer; }
  .day.has:hover, .day:focus-visible { outline: 2px solid #2b2620; outline-offset: 1px; z-index: 1; }
  .day em { position: absolute; inset: 0; display: grid; place-items: center; font: 600 calc(var(--c) * 0.62) var(--mono); color: #1a1412; font-style: normal; }
  .years { display: grid; gap: 10px; }
  .yrow { display: flex; align-items: center; gap: 10px; }
  .ylab, .ytot { font: 12px var(--mono); width: 36px; }
  .ytot { text-align: right; color: #7a6f60; }
  .weeks { display: grid; grid-template-rows: repeat(7, var(--c)); grid-template-columns: repeat(54, var(--c)); gap: 2px; }
  .years.vertical { grid-template-columns: repeat(5, auto); gap: 10px; }
  .vertical .yrow { flex-direction: column; gap: 4px; }
  .vertical .ylab, .vertical .ytot { width: auto; text-align: center; font-size: 10px; }
  .vertical .weeks { grid-template-columns: repeat(7, var(--c)); grid-template-rows: repeat(54, var(--c)); gap: 1px; }
  .months { display: grid; gap: 14px 20px; }
  .mh { display: flex; align-items: center; gap: 6px; margin: 0 0 6px; font: 12px var(--mono); }
  .mh i { width: 10px; height: 10px; border-radius: 2px; }
  .mh b { margin-left: auto; font-weight: 400; color: #7a6f60; }
  .grid { display: grid; grid-template-columns: repeat(7, var(--c)); gap: 2px; }
  .wd { font: 9px var(--mono); color: #8a7f70; text-align: center; }
  .legend { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 14px; margin-top: 14px; max-width: 760px; font-size: 11px; color: var(--mute); }
  .legend i { display: inline-block; width: 9px; height: 9px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }
  .cap { position: absolute; left: 50%; bottom: 12px; translate: -50% 0; width: max-content; max-width: min(900px, 92vw); margin: 0; text-align: center;
    font-size: 12px; color: var(--ink); background: #000c; padding: 6px 12px; border-radius: 3px; }
  @media (max-width: 700px) { .months { gap: 10px 12px; } .sheet { padding: 12px; } .legend { display: none; } .cal { padding-top: 70px; } header p { font-size: 12px; } }
</style>
