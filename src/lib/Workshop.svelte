<script>
  import DataTable from './DataTable.svelte'
  import peg from '../art/pegboard.webp'   // painted pegboard, scripts/paint/
  // The workshop beside the pool: unfinished business. Every film you logged but never gave stars to hangs on the
  // pegboard like a job not done yet: drained of colour, one corner still missing, an empty star tag on its clip.
  // It follows the year you picked. Click a film to open its entry.
  import { rand, fmtDate, films } from './rooms.js'
  import { yFilms, sel, yearNote } from './year.svelte.js'
  let { onopen } = $props()

  // a film logged twice, once with stars and once without (usually a rewatch), is not unfinished: it got its rating
  const rated = new Set(films.filter(f => f.r != null).map(f => f.t + '|' + f.y))
  const jobs = $derived(yFilms().filter(f => f.r == null && !rated.has(f.t + '|' + f.y)).slice().reverse())   // newest first
  const total = $derived(yFilms().length)
  let hover = $state(null)
  // which corner is still missing, and how much
  const cut = i => {
    const c = Math.floor(rand(i + 7) * 4), d = 14 + rand(i + 31) * 16
    return ['', `polygon(${d}% 0, 100% 0, 100% 100%, 0 100%, 0 ${d}%)`, `polygon(0 0, ${100 - d}% 0, 100% ${d}%, 100% 100%, 0 100%)`,
      `polygon(0 0, 100% 0, 100% ${100 - d}%, ${100 - d}% 100%, 0 100%)`][c] || `polygon(0 0, 100% 0, 100% 100%, ${d}% 100%, 0 ${100 - d}%)`
  }
  // the biggest poster size at which every unfinished film fits on the board
  let bw = $state(900), bh = $state(400)
  const size = $derived.by(() => {
    for (let w = 100; w > 22; w -= 2) {
      const cols = Math.max(1, Math.floor((bw - 44 + 14) / (w + 14)))
      if (Math.ceil(jobs.length / cols) * (w * 1.5 + 24) <= bh - 40) return w
    }
    return 22
  })
</script>

<div class="shop">
  <header>
    <h2>The workshop</h2>
    <p>Under the roof, next to the attic, the light still on. Every film they logged but never rated hangs on the board: unfinished business.</p>
  </header>

  <div class="shed">
    <div class="board" style:--peg="url({peg})" style:--s="{size}px" bind:clientWidth={bw} bind:clientHeight={bh}>
      {#each jobs as f, i (f.d + f.t)}
        <button class="job" style:--tilt="{(rand(i + 3) - 0.5) * 7}deg" onclick={() => onopen?.(f)}
          onmouseenter={() => hover = f} onmouseleave={() => hover = null} onfocus={() => hover = f} onblur={() => hover = null}
          aria-label="{f.t}, logged {fmtDate(f.d)}, no rating yet">
          <i class="clip"></i>
          <span class="poster" style:background-image={f.po ? `url(${f.po})` : null} style:clip-path={cut(i)}>{#if !f.po}{f.t}{/if}</span>
          <span class="outline"></span>
          <span class="tag">☆☆☆☆☆</span>
        </button>
      {:else}
        <p class="none">Nothing unfinished in {sel.year}. Every film got its stars.</p>
      {/each}
    </div>
    <div class="bench" aria-hidden="true">
      <svg viewBox="0 0 800 60" preserveAspectRatio="none">
        <rect x="70" y="14" width="120" height="10" fill="#3a2a1e" /><rect x="70" y="10" width="20" height="18" fill="#2a1d15" />
        <rect x="260" y="20" width="70" height="6" fill="#8f8a83" /><rect x="320" y="16" width="26" height="14" fill="#5a3b26" />
        <path d="M520 26 L600 26 L604 14 L524 14 Z" fill="#8f8a83" /><rect x="600" y="16" width="22" height="8" fill="#5a3b26" />
        <circle cx="700" cy="22" r="7" fill="#2a1d15" /><circle cx="700" cy="22" r="3" fill="#8f8a83" />
      </svg>
    </div>
    <div class="lamp" aria-hidden="true"></div>
  </div>

  <p class="cap" aria-live="polite">{hover ? `${hover.t} (${hover.y}) · logged ${fmtDate(hover.d)} · still no stars` : jobs.length ? `${jobs.length} of ${total} films${sel.year === 'all' ? '' : ` in ${sel.year}${yearNote() ? ` (${yearNote()})` : ''}`} never got a rating. Click one to open it.` : ''}</p>
</div>

<!-- the scene as a table, for screen readers -->
<DataTable hidden caption="Films logged without a rating, newest first" cols={['Film', 'Year', 'Watched']} rows={jobs.map(f => [f.t, f.y, f.d])} />

<style>
  .shop { position: absolute; inset: 0; background: radial-gradient(ellipse 60% 50% at 50% 0%, #f0c98a2a, transparent 70%), var(--tex) center / cover, #2a2118; background-blend-mode: normal, overlay; display: flex; flex-direction: column; align-items: center; padding: 70px 16px 60px; }
  header { align-self: flex-start; max-width: 30em; margin-left: max(4vw, 0px); text-shadow: 0 1px 8px #000; }
  /* a room's name: upright serif, like the other rooms */
  h2 { font-family: var(--serif) !important; font-size-adjust: none; line-height: 1.05 !important; font-weight: 400; font-size: clamp(26px, 3.2vw, 40px); margin: 0; color: var(--ink); }
  header p { color: var(--mute); font-size: 12px; line-height: 1.5; margin: 6px 0 0; }
  /* the workshop wall: board-formed concrete around the pegboard */
  .shed { position: relative; margin-top: 14px; width: min(940px, 96vw); flex: 1; min-height: 0; display: flex; flex-direction: column;
    padding: 22px 22px 0; background: var(--tex) center / cover, #6f6a63; background-blend-mode: overlay;
    border-top: 14px solid #7d776e; border-image: none; outline: 10px solid #4a3a2a; filter: url(#wobble); box-shadow: 0 40px 80px -30px #000; }
  .board { flex: 1; min-height: 0; overflow: hidden; display: flex; flex-wrap: wrap; align-content: center; justify-content: center; gap: 22px 14px; padding: 22px;
    background: #3a2c20 var(--peg) center / cover;
    box-shadow: inset 0 0 60px #000a, inset 0 -40px 80px #f0c98a22; }
  .job { position: relative; width: var(--s); aspect-ratio: 2 / 3; border: 0; padding: 0; background: none; cursor: pointer; transform: rotate(var(--tilt)); transition: transform 0.2s; }
  .job:hover, .job:focus-visible { transform: rotate(0) scale(1.1); z-index: 2; outline: none; }
  .poster { position: absolute; inset: 0; background: #2a2420 center / cover; filter: grayscale(0.85) brightness(0.75) sepia(0.2);
    display: grid; place-items: center; font-size: 10px; color: #d8cfbf; text-align: center; padding: 4px; }
  .job:hover .poster { filter: none; }
  /* a pencil line where the missing piece should go */
  .outline { position: absolute; inset: -1px; border: 1px dashed #e9dfc8aa; pointer-events: none; }
  .clip { filter: url(#wobble); position: absolute; left: 50%; top: -9px; translate: -50% 0; width: 14px; height: 12px; background: #b9b5aa; border-radius: 2px; z-index: 1; }
  .tag { position: absolute; left: 50%; bottom: -14px; translate: -50% 0; font-size: 9px; letter-spacing: 1px; color: #6b6354; background: #e9dfc8; padding: 1px 4px; white-space: nowrap; }
  .none { color: #e9dfc8; font-size: 14px; }
  .bench { height: 46px; background: var(--tex) center / cover, #5a3b26; background-blend-mode: overlay; border-top: 6px solid #6d4a30; filter: url(#rough); }
  .bench svg { width: 100%; height: 100%; display: block; }
  .lamp { position: absolute; left: 50%; top: 0; translate: -50% 0; width: 60%; height: 70%; background: radial-gradient(ellipse at top, #f0c98a33, transparent 70%); pointer-events: none; }
  .cap { position: absolute; left: 50%; bottom: 12px; translate: -50% 0; width: max-content; max-width: min(900px, 92vw); margin: 0; text-align: center;
    font-size: 12px; color: var(--ink); background: #000c; padding: 6px 12px; border-radius: 3px; }
  @media (max-width: 700px) { header p { display: none; } .shed { padding: 12px 12px 0; } .board { padding: 14px 8px; gap: 18px 8px; } }
</style>
