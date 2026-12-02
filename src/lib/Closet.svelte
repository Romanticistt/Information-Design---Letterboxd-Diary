<script>
  // The closet, after the closing question: the film is over and the lights come on. Every film the person has on
  // Letterboxd stands in one big closet, A to Z, like a collector's shelves: the logged films, the ones rated before
  // the diary, and the watchlist (still in their shrink-wrap). Picking a shelf (the tabs) or typing a title keeps the
  // films that answer in colour and turns every other box grey; the matches slide out, the list under the field says
  // what each one is, and clicking a box opens its card.
  import { films, pile, watchlist, ROOMS } from './rooms.js'
  let { onopen } = $props()

  const room = id => ROOMS.find(r => r.id === id)
  const hash = s => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h >>> 0) / 4294967296 }
  const key = (t, y) => `${t}|${y}`

  // logged: one box per film (a rewatch is the same box), numbered by first entry
  const firstOf = {}
  for (const f of [...films].sort((a, b) => a.d.localeCompare(b.d))) firstOf[key(f.t, f.y)] ??= f
  const latest = {}
  for (const f of [...films].sort((a, b) => b.d.localeCompare(a.d))) latest[key(f.t, f.y)] ??= f
  const logged = Object.values(firstOf).map((f, i) => ({ shelf: 'logged', t: f.t, y: f.y, n: i + 1, colour: room(f.g)?.chart ?? '#999', entry: latest[key(f.t, f.y)], room: room(f.g)?.name }))
  const before = [...pile].sort((a, b) => a.t.localeCompare(b.t)).map((f, i) => ({ shelf: 'before', t: f.t, y: f.y, n: i + 1 }))
  const wished = [...watchlist].sort((a, b) => a.d.localeCompare(b.d)).map((f, i) => ({ shelf: 'watch', t: f.t, y: f.y, d: f.d, n: i + 1 }))
  const SHELVES = [
    { id: 'logged', name: 'Logged', boxes: logged },
    { id: 'before', name: 'Before the diary', boxes: before },
    { id: 'watch', name: 'Watchlist', boxes: wished },
  ]
  // collector's spines: mostly black and white, with red, orange, mustard, slate and teal between them
  const SPINES = ['#151515', '#1f1f22', '#ece6d8', '#f4f1ea', '#b3261e', '#d4462a', '#e8892c', '#d9a62b', '#6f7a86', '#3d5a6c', '#2f6b66', '#8c8478', '#5a2a27']
  const az = t => t.replace(/^(the|a|an) /i, '').toLowerCase()
  const ALL = SHELVES.flatMap(s => s.boxes).sort((a, b) => az(a.t).localeCompare(az(b.t)))
  for (const b of ALL) { b.w = 16 + Math.round(hash(b.t) * 12); b.h = 128 + Math.round(hash(b.t + 'h') * 34); b.tilt = (hash(b.t + 'r') - 0.5) * 1.4
    b.colour = SPINES[Math.floor(hash(b.t + b.y) * SPINES.length)]; b.ink = ['#ece6d8', '#f4f1ea', '#d9a62b', '#e8892c'].includes(b.colour) ? '#15110c' : '#f4efe4' }

  let q = $state(''), tab = $state('all')
  const norm = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
  const match = b => !q.trim() || norm(`${b.t} ${b.y}`).includes(norm(q.trim()))
  // in colour when it answers both the shelf picked and the search; grey otherwise
  const lit = b => (tab === 'all' || tab === b.shelf) && match(b)
  const filtering = $derived(tab !== 'all' || !!q.trim())
  const hits = $derived(q.trim() ? SHELVES.filter(s => tab === 'all' || tab === s.id).flatMap(s => s.boxes.filter(match).map(b => ({ ...b, shelfName: s.name }))) : [])

  const where = b => b.shelf === 'logged' ? `${b.room} · #${String(b.n).padStart(3, '0')}` : b.shelf === 'before' ? 'Before the diary' : `Watchlist since ${new Date(b.d + 'T12:00').toLocaleDateString('en-GB', { month: 'short', year: 'numeric' })}`
  function open(b) {
    if (b.shelf === 'logged') return onopen?.(b.entry)
    onopen?.(b.shelf === 'before'
      ? { t: b.t, y: b.y, note: 'Before the diary', meta: 'Rated in the first days on Letterboxd, never given a date.' }
      : { t: b.t, y: b.y, note: `On the watchlist since ${new Date(b.d + 'T12:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })}`, meta: 'Not watched yet. Still waiting.' })
  }
  let wall
  function show(b) {
    const el = wall?.querySelector(`[data-k="${CSS.escape(b.shelf + b.n)}"]`)
    el?.scrollIntoView({ behavior: 'smooth', block: 'center' })
    open(b)
  }
</script>

<section class="closet" aria-labelledby="closet-title">
  <header>
    <p class="kicker">The lights come on</p>
    <h2 id="closet-title">The closet</h2>
    <p class="lede">Every film in the house, on three shelves: {logged.length} logged, {before.length} rated before the diary, and {wished.length} still in their wrapping on the watchlist.</p>
    <label class="find">
      <span>Find a film</span>
      <input type="search" bind:value={q} placeholder="a title or a year" autocomplete="off" spellcheck="false" />
    </label>
    <div class="tabs" role="radiogroup" aria-label="Which shelf to search">
      {#each [['all', 'All', logged.length + before.length + wished.length], ...SHELVES.map(s => [s.id, s.name, s.boxes.length])] as [id, name, n]}
        <button role="radio" aria-checked={tab === id} class:on={tab === id} onclick={() => tab = id}>{name} <small>{n}</small></button>
      {/each}
    </div>
    {#if q.trim()}
      <p class="count" aria-live="polite">{hits.length ? `${hits.length} ${hits.length === 1 ? 'film' : 'films'}` : 'Not in the closet.'}</p>
      {#if hits.length}
        <ul class="hits">
          {#each hits.slice(0, 40) as b}
            <li><button onclick={() => show(b)}><b>{b.t}</b> <span>({b.y})</span> <em>{where(b)}</em></button></li>
          {/each}
          {#if hits.length > 40}<li class="more">and {hits.length - 40} more on the shelves below</li>{/if}
        </ul>
      {/if}
    {/if}
  </header>

  <div class="unit" bind:this={wall}>
    <p class="plaque"><b>{filtering ? `${ALL.filter(lit).length} of ${ALL.length}` : `${ALL.length} films`}</b> · A to Z{tab !== 'all' ? ` · ${SHELVES.find(x => x.id === tab).name.toLowerCase()} in colour` : ''}</p>
    <div class="rows">
      {#each ALL as b}
        <button class="box {b.shelf}" class:off={filtering && !lit(b)} class:hit={!!q.trim() && lit(b)} data-k={b.shelf + b.n}
          style:--w="{b.w}px" style:--h="{b.h}px" style:--c={b.colour} style:--ink={b.ink} style:--tilt="{b.tilt}deg"
          onclick={() => open(b)} title="{b.t} ({b.y})" aria-label="{b.t}, {b.y}, {where(b)}">
          <span class="t">{b.t}</span>
          <span class="no">{b.y}</span>
        </button>
      {/each}
    </div>
  </div>
</section>

<style>
  /* lights on: a real room, warm and plain. No paint here: the film is over */
  /* a real closet: dark wood, one warm light from above */
  .closet { position: relative; padding: 24vh max(4vw, 14px) 12vh; color: #efe4cf;
    background: radial-gradient(ellipse 70% 40% at 50% 0%, #6b4a2c 0%, #2a1d13 45%, #120d09 100%); }
  /* the lights come up out of the black of the closing question */
  .closet::before { content: ''; position: absolute; inset: 0 0 auto 0; height: 22vh; background: linear-gradient(#000, #0000); pointer-events: none; }
  header { max-width: 760px; margin: 0 auto 8vh; text-align: center; }
  .kicker { font-family: var(--credit); text-transform: uppercase; font-weight: 700; letter-spacing: 0.22em; color: #a8566a; font-size: 13px; margin: 0 0 34px; }
  h2 { font-size: clamp(44px, 7vw, 88px); margin: 0; line-height: 1; color: #f6ecd6; }
  .lede { font-size: 15px; line-height: 1.6; margin: 18px auto 30px; max-width: 54ch; color: #cdbfa6; }
  .find { display: flex; flex-direction: column; align-items: center; gap: 8px; }
  .find span { font: 11px var(--mono); letter-spacing: 0.16em; text-transform: uppercase; color: #a8977c; }
  .find input { width: min(560px, 100%); font: 28px/1.2 var(--serif); color: #f6ecd6; background: transparent; border: 0; border-bottom: 2px solid #f6ecd6;
    padding: 6px 4px; text-align: center; outline: none; }
  .find input::-webkit-search-cancel-button { -webkit-appearance: none; appearance: none; width: 18px; height: 18px; cursor: pointer;
    background: linear-gradient(45deg, #0000 45%, #f6ecd6 45% 55%, #0000 55%), linear-gradient(-45deg, #0000 45%, #f6ecd6 45% 55%, #0000 55%); }
  .find input::placeholder { color: #7d6d58; }
  .find input:focus { border-bottom-color: #f2a0b8; }
  .tabs { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; margin: 22px 0 0; }
  .tabs button { font: 12px var(--mono); letter-spacing: 0.06em; text-transform: uppercase; padding: 7px 12px; border: 1px solid #f6ecd640; background: #0003; color: #e4d8c2; cursor: pointer; }
  .tabs button.on { background: #f6ecd6; color: #1e1812; border-color: #f6ecd6; }
  .tabs small { opacity: 0.6; margin-left: 4px; }
  .count { font: 12px var(--mono); color: #a8977c; margin: 20px 0 8px; }
  .hits { list-style: none; padding: 0; margin: 0 auto; max-width: 620px; text-align: left; max-height: 40vh; overflow: auto; border-top: 1px solid #f6ecd626; }
  .hits button { display: flex; gap: 8px; align-items: baseline; width: 100%; background: none; border: 0; border-bottom: 1px solid #f6ecd626; padding: 9px 4px; cursor: pointer; text-align: left; color: #f6ecd6; font-size: 15px; }
  .hits button:hover, .hits button:focus-visible { background: #ffffff12; outline: none; }
  .hits b { font-family: var(--serif); font-weight: 400; font-size: 18px; }
  .hits span { color: #a8977c; }
  .hits em { margin-left: auto; font: 11px var(--mono); font-style: normal; color: #f2a0b8; letter-spacing: 0.04em; white-space: nowrap; }
  .more { font: 12px var(--mono); color: #a8977c; padding: 8px 4px; }

  .unit { max-width: 1280px; margin: 0 auto 10vh; }
  .plaque { display: inline-block; font: 11px var(--mono); letter-spacing: 0.08em; color: #4b3f31; margin: 0 0 10px; padding: 5px 10px;
    background: linear-gradient(#e7cf92, #c9a85e); border: 1px solid #9c7f3c; box-shadow: 0 1px 0 #fff8 inset, 0 2px 4px #0003; }
  .plaque b { text-transform: uppercase; letter-spacing: 0.14em; }
  /* the shelves: rows of boxes standing on wooden planks (each row's bottom edge is a plank) */
  .rows { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 0 2px; padding: 0 14px;
    background: repeating-linear-gradient(to bottom, transparent 0 170px, #6b4a2b 170px, #8a6239 176px, #5a3d22 184px);
    background-color: #2b2119; box-shadow: inset 0 0 40px #000a, 0 20px 40px -20px #0008; border: 10px solid #5a3d22; border-top-width: 14px; }
  .box { position: relative; width: var(--w); height: var(--h); margin: calc(170px - var(--h)) 0 14px; padding: 6px 0; border: 0; cursor: pointer;
    background: linear-gradient(90deg, #0003, #fff2 35%, #0000 60%, #0004), var(--c, #3a3a3a);
    display: flex; flex-direction: column; align-items: center; justify-content: space-between; color: var(--ink); transform: rotate(var(--tilt));
    transform-origin: bottom center; transition: transform 0.25s, opacity 0.25s, box-shadow 0.25s; box-shadow: 1px 0 0 #0005; }
  .box .t { writing-mode: vertical-rl; transform: rotate(180deg); font: 600 10px/1 var(--mono); letter-spacing: 0.02em; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-height: calc(var(--h) - 34px); }
  .box .no { font: 9px var(--mono); opacity: 0.75; }
  /* the watchlist is still shrink-wrapped: a sheen of plastic over the spine */
  .box.watch { background: linear-gradient(100deg, #fff0 20%, #ffffff40 32%, #fff0 44%), linear-gradient(90deg, #0003, #fff2 35%, #0000 60%, #0004), var(--c); }
  /* not what you are looking for: grey, as if the light passed it by */
  .box.off { background: linear-gradient(90deg, #0003, #fff1 35%, #0000 60%, #0003), #4a4643; color: #2c2926; }
  .box:hover, .box:focus-visible { transform: translateY(-10px) rotate(0deg); outline: none; box-shadow: 0 0 0 2px #f2a0b8, 0 10px 18px #0008; z-index: 2; }
  .box.hit { transform: translateY(-14px) rotate(0deg); box-shadow: 0 0 0 2px #f2a0b8, 0 0 18px #f2a0b8aa; z-index: 2; }
  @media (prefers-reduced-motion: reduce) { .box { transition: none; } }
  @media (max-width: 600px) { .rows { padding: 0 6px; border-width: 6px; } .find input { font-size: 22px; } .hits button { flex-wrap: wrap; } .hits em { margin-left: 0; width: 100%; } }
</style>
