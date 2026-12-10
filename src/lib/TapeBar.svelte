<script>
  // The top bar: a VHS on-screen display (counter and deck mode) in the middle, the tape index on the right
  import { sel, YEARS } from './year.svelte.js'
  import { tape, seek, timecode, modeFor } from './tape.svelte.js'
  import Sound from './Sound.svelte'
  // soundAct: set by the end credits, so the calm starts on the director's card rather than at the chapter's start
  let { y = 0, vh = 800, chapters = [], chapterId = 'road', soundAct = null } = $props()

  let docH = $state(1), tapeMode = $state('play'), lastY = 0, idle
  $effect(() => {
    const yy = y
    docH = Math.max(1, document.documentElement.scrollHeight - vh)
    if (yy !== lastY) { tapeMode = modeFor(yy, lastY, tape.seeking); lastY = yy }
    clearTimeout(idle); idle = setTimeout(() => { tapeMode = 'pause'; tape.seeking = false }, 350)
  })
  const tc = yy => timecode(yy, docH)
  const now = $derived(tc(y))

  // which act of the walk is playing, for the soundtrack
  const ACT = { road: 'road', pile: 'house', pool: 'outside', sky: 'outside', tree: 'outside', garden: 'outside', credits: 'credits', closet: 'credits' }
  const act = $derived(soundAct ?? ACT[chapterId] ?? 'house')
  let menu = $state(false)
  const chapter = $derived(chapters.find(c => c.id === chapterId) ?? { n: '01', name: 'The road' })
  let chapterList = $state()
  // opening the index scrolls the playing chapter into view
  $effect(() => { if (!menu || !chapterList) return; const on = chapterList.querySelector('li .on'); if (on) chapterList.scrollTop = on.offsetTop - chapterList.clientHeight / 2 })
</script>

<svelte:window onkeydown={e => e.key === 'Escape' && (menu = false)} />

<!-- while the tape winds (REW, or FF during a chapter jump) the picture breaks up like a VHS deck's: a band of tracking
     noise rolls down the screen and the lines jitter sideways. Gone as soon as it plays or pauses -->
<div class="tracking" class:on={tapeMode === 'rew' || tapeMode === 'ff'} class:back={tapeMode === 'rew'} aria-hidden="true">
  <i class="band"></i><i class="band two"></i><i class="lines"></i>
</div>

<nav>
  <Sound {act} mode={tapeMode} />
  <!-- the whole walk is one tape playing: a VHS on-screen display counts the scroll as running time (2:14:00, the length
       of Lost Highway), shows PLAY going forward, REW going back, PAUSE when you stop. Click it to rewind to the start -->
  <button class="vhs" onclick={() => window.scrollTo({ top: 0, behavior: 'smooth' })} aria-label="Rewind to the start">
    <span class="mode">{tapeMode === 'rew' ? '◀◀ REW' : tapeMode === 'ff' ? '▶▶ FF' : tapeMode === 'pause' ? '❚❚ PAUSE' : '▶ PLAY'}</span>
    <span class="tc">{now}</span>
  </button>
  <!-- the tape index: which chapter is playing; opening it lists every chapter with the time it starts, and the tape's year -->
  <div class="lift">
    <button class="display" onclick={() => menu = !menu} aria-expanded={menu} aria-controls="floors" aria-label="Chapter {chapter.n}, {chapter.name}. Open the tape index">
      <span class="ch">CH {chapter.n}</span><span class="rm">{chapter.name}</span>{#if sel.year !== 'all'}<span class="yr">{sel.year}</span>{/if}<span class="caret" aria-hidden="true">▾</span>
    </button>
    {#if menu}
      <div class="floors" id="floors" bind:this={chapterList}>
        <p class="fh">Tape</p>
        <div class="years" role="radiogroup" aria-label="Which year the tape plays">
          {#each ['all', ...YEARS] as yr}
            <button role="radio" aria-checked={sel.year === yr} class:on={sel.year === yr} onclick={() => sel.year = yr}>{yr === 'all' ? 'All' : yr}</button>
          {/each}
        </div>
        <p class="fh">Chapters</p>
        <ol>
          {#each chapters as c}
            <li><button class:on={chapterId === c.id} style:--lamp={c.lamp} onclick={() => { menu = false; seek(c.top) }}>
              <span class="n">{c.n}</span><span class="t">{tc(c.top)}</span><span class="nm">{c.name}<small>{c.where}</small></span>
            </button></li>
          {/each}
        </ol>
      </div>
    {/if}
  </div>
</nav>

<style>
  .tracking { position: fixed; inset: 0; z-index: 15; pointer-events: none; opacity: 0; transition: opacity 0.18s; overflow: hidden; }
  .tracking.on { opacity: 1; }
  .tracking .lines { position: absolute; inset: 0; background: repeating-linear-gradient(#ffffff08 0 1px, transparent 1px 3px), repeating-linear-gradient(#0000 0 37px, #ffffff10 37px 39px, #0000 39px 91px);
    animation: jitter 0.12s steps(2) infinite; }
  .tracking .band { position: absolute; left: -5%; right: -5%; height: 9vh; top: -12vh;
    background: linear-gradient(transparent, #ffffff18 30%, #ffffff40 48%, #ff3b6b22 52%, #3bd4ff22 56%, #ffffff18 70%, transparent),
      repeating-linear-gradient(90deg, #fff3 0 2px, transparent 2px 7px, #fff1 7px 9px, transparent 9px 23px);
    filter: blur(0.6px); animation: roll 0.9s linear infinite; }
  .tracking .band.two { height: 4vh; animation-duration: 1.35s; animation-delay: -0.5s; opacity: 0.7; }
  .tracking.back .band { animation-direction: reverse; }
  @keyframes roll { to { transform: translateY(124vh); } }
  @keyframes jitter { 50% { transform: translateX(3px); } }
  @media (prefers-reduced-motion: reduce) { .tracking .band, .tracking .lines { animation: none; } .tracking .band { top: 40vh; } .tracking.on { opacity: 0.5; } }
  nav { position: fixed; top: 0; left: 0; right: 0; z-index: 62; display: flex; justify-content: space-between; align-items: center;
    gap: 16px; padding: 12px max(4vw, 16px); background: linear-gradient(#0a0909e6, #0a090900); }
  nav button { background: none; border: 0; cursor: pointer; padding: 6px 4px; min-height: 36px; }
  .floors .years button { min-height: 0; }
  /* centred at the top of the frame, like the counter on a VCR's display */
  .vhs { position: absolute; left: 50%; translate: -50% 0; display: flex; flex-direction: column; align-items: center; gap: 1px; background: none; border: 0; padding: 2px 0; cursor: pointer;
    font: 700 15px/1.15 var(--mono); letter-spacing: 0.08em; color: #eef2ff; text-shadow: 1px 0 #ff3b6b99, -1px 0 #3bd4ff99, 0 0 6px #fff6; }
  .vhs .tc { font-size: 18px; letter-spacing: 0.12em; }
  .vhs:hover .mode::after { content: ' · REWIND'; opacity: 0.7; }
  @media (prefers-reduced-motion: no-preference) { .vhs { animation: osd 4s steps(1) infinite; } }
  @keyframes osd { 0%, 100% { opacity: 0.92; } 41% { opacity: 0.7; } 42% { opacity: 0.95; } 77% { opacity: 0.82; } }
  .lift { margin-left: auto; position: relative; }
  /* the index looks like the VCR's own on-screen menu: same mono, same colour fringe as the counter */
  .display { display: flex; align-items: baseline; gap: 10px; border: 0; padding: 6px 2px !important; font: 700 13px var(--mono); letter-spacing: 0.08em;
    color: #eef2ff; text-shadow: 1px 0 #ff3b6b99, -1px 0 #3bd4ff99, 0 0 6px #fff6; text-transform: uppercase; }
  .display span { white-space: nowrap; }
  .display .ch { font-size: 15px; }
  .display .rm { color: #eef2ffcc; font-weight: 400; }
  .display .caret { color: #eef2ff99; }
  .display:hover .rm, .display:focus-visible .rm { color: #fff; }
  .floors { position: absolute; right: 0; top: calc(100% + 6px); width: 300px; max-height: 75vh; overflow-y: auto; padding: 10px 14px 12px;
    background: #0a0c1ef2; border: 1px solid #eef2ff33; font-family: var(--mono); color: #eef2ff; text-shadow: 1px 0 #ff3b6b66, -1px 0 #3bd4ff66; }
  .floors .fh { margin: 8px 0 4px; color: #eef2ff88; font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; }
  .floors ol { list-style: none; margin: 0; padding: 0; }
  .floors button { display: grid; grid-template-columns: 2.2em 5.6em 1fr; align-items: baseline; width: calc(100% + 16px); margin: 0 -8px; padding: 4px 8px;
    text-align: left; color: #eef2ffcc; font: 13px var(--mono); letter-spacing: 0.04em; transition: background 0.15s, color 0.15s; }
  .floors .n { font-weight: 700; color: #eef2ff88; }
  .floors .t { color: #eef2ff77; font-size: 12px; }
  .floors .nm small { display: block; font-size: 10px; color: #eef2ff66; letter-spacing: 0.1em; text-transform: uppercase; }
  .floors button.on { color: #fff; }
  .floors button.on .n::before { content: '▶'; position: absolute; margin-left: -1.1em; font-size: 10px; color: #f2a0b8; }
  .floors button.on .n { color: #f2a0b8; position: relative; }
  .floors button:hover, .floors button:focus-visible { background: #1b2a7a; color: #fff; outline: none; }
  .floors button:hover .nm, .floors button:focus-visible .nm { color: color-mix(in srgb, var(--lamp) 55%, #fff); }
  .years { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 4px; }
  .floors .years button { display: block; width: auto; margin: 0; padding: 3px 5px; font-size: 11px !important; border: 1px solid #eef2ff33; font-size: 12px; }
  .floors .years button.on { border-color: #f2a0b8; color: #fff; background: #f2a0b822; }
  .yr { color: #f2a0b8; }
  .vhs { white-space: nowrap; }
  @media (max-width: 700px) { .vhs { font-size: 12px; } .vhs .tc { font-size: 14px; } .display .rm, .display .yr { display: none; } .display { gap: 6px; } .floors { width: min(300px, calc(100vw - 32px)); } }
</style>
