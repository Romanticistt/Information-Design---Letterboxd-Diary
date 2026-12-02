<script>
  // The doorstep. Like in Lost Highway, somebody left videotapes at the door: one per year, and one with every year.
  // The page always starts on "All years"; picking a tape shows the house as it was in that year.
  // After the tapes, the first-day films: rated in October 2022 but never logged, so they have no watch date.
  import { pile, films, rand, clamp } from './rooms.js'
  import { sel, YEARS } from './year.svelte.js'
  let { p = 0 } = $props()

  const TAPES = [{ id: 'all', label: 'All years', n: films.length }, ...YEARS.map(y => ({ id: y, label: y, n: films.filter(f => f.d.startsWith(y)).length }))]
  const note = y => y === '2022' ? 'from Oct' : y === YEARS.at(-1) ? 'so far' : ''
  const pileOn = $derived(sel.year === 'all' || sel.year === '2022')
  const tapesOut = $derived(clamp((p - 0.36) / 0.1))
  const shown = $derived(pileOn ? Math.round(pile.length * clamp((p - 0.42) / 0.4)) : 0)
  const picked = $derived(TAPES.find(t => t.id === sel.year))
</script>

<div class="room grain">
  <div class="pile" aria-hidden="true">
    {#each pile as f, i}
      <span style:left="{4 + rand(i) * 88}%" style:top="{6 + rand(i + 500) * 84}%"
            style:transform="rotate({(rand(i + 900) - 0.5) * 50}deg)"
            style:opacity={i < shown ? 0.25 + rand(i + 300) * 0.55 : 0}>{f.t}</span>
    {/each}
  </div>

  <div class="doorstep" style:opacity={1 - tapesOut} style:transform="translateY({tapesOut * -40}px)"
       style:pointer-events={tapesOut > 0.5 ? 'none' : 'auto'}>
    <p class="lead">Somebody left tapes at the door.</p>
    <div class="tapes" role="radiogroup" aria-label="Which year to walk through">
      {#each TAPES as t, i}
        <button class="tape" class:on={sel.year === t.id} role="radio" aria-checked={sel.year === t.id}
          style:--tilt="{(rand(i + 40) - 0.5) * 6}deg" onclick={() => sel.year = t.id}>
          <span class="label"><strong>{t.label}</strong><small>{t.n} films{note(t.id) ? ` · ${note(t.id)}` : ''}</small></span>
          <span class="reels"><i></i><i></i></span>
        </button>
      {/each}
    </div>
    <p class="hint">Pick a year, or keep every year. It can be changed any time in the chapter index at the top.</p>
  </div>

  <div class="text" style:opacity={clamp((p - 0.46) / 0.08)}>
    {#if pileOn}
      <p class="role">Before the diary</p>
      <h2 class="count">{pile.length} films got here first.</h2>
      <p>October 2022, their first days on Letterboxd. They gave these films stars but didn't know yet that they had to log them in the diary, so they have no watch date, and the diary starts in the middle of the story. Marvel, Fast &amp; Furious, Harry Potter, Shrek: they wait here instead of on the walls, and nothing after the door counts them.</p>
    {:else}
      <h2>{picked?.label}</h2>
      <p>{picked?.n} films{note(sel.year) ? ` (${note(sel.year)})` : ''}. The house shows only this year now: the rooms, the windows, the pool, the balcony, the tree and the garden.</p>
    {/if}
  </div>
</div>

<style>
  .room { position: absolute; inset: 0; background: #0d0b0b; display: grid; place-items: center; }
  .pile span { position: absolute; font-size: 11px; color: var(--ink); white-space: nowrap; transition: opacity 0.4s; }
  .doorstep { position: absolute; display: grid; justify-items: center; gap: 18px; text-align: center; z-index: 4; padding: 0 16px; }
  .lead { font-family: var(--serif); font-size: clamp(24px, 3.2vw, 36px); color: var(--ink); margin: 0; }
  .hint { color: var(--mute); font-size: 12px; margin: 0; }
  .role { font-family: var(--credit); text-transform: uppercase; font-weight: 700; letter-spacing: 0.22em; color: var(--pink); font-size: 14px; margin: 0 0 8px; }
  .tapes { display: flex; flex-wrap: wrap; justify-content: center; gap: 14px; max-width: 980px; }
  .tape { width: 140px; aspect-ratio: 1.75; background: #151313; border: 0; border-radius: 5px; padding: 8px; cursor: pointer;
    box-shadow: 0 18px 30px -14px #000, inset 0 0 0 1px #2a2626; display: grid; grid-template-rows: auto 1fr;
    transform: rotate(var(--tilt)); transition: transform 0.25s, box-shadow 0.25s; }
  .tape:hover, .tape:focus-visible { transform: rotate(0) translateY(-4px); outline: none; box-shadow: 0 22px 34px -14px #000, inset 0 0 0 1px #5a4d40; }
  .label { background: #d8cfbf; color: #2b2620; border-radius: 2px; padding: 5px 8px; display: grid; text-align: left; transition: background 0.25s; }
  .label strong { font-family: var(--serif); font-weight: 400; font-size: 20px; line-height: 1.05; }
  .label small { font-size: 10px; font-family: var(--mono); }
  .reels { display: flex; justify-content: center; align-items: center; gap: 34px; }
  .reels i { width: 22px; height: 22px; border-radius: 50%; border: 4px solid #2c2828; background: #0a0909; }
  /* the tape in the player: lit label, raised, reels turning */
  .tape.on { transform: rotate(0) translateY(-8px); box-shadow: 0 0 0 2px #f2a0b8, 0 22px 40px -12px #000; }
  .tape.on .label { background: #f6e7c8; }
  @media (prefers-reduced-motion: no-preference) { .tape.on .reels i { animation: spin 2.4s linear infinite; border-top-color: #6a5a50; } }
  @keyframes spin { to { transform: rotate(360deg); } }
  .text { position: relative; z-index: 3; max-width: 580px; padding: 28px; text-align: center; background: radial-gradient(#0d0b0bee 50%, #0d0b0b00 72%); }
  h2 { font-size: clamp(36px, 6vw, 60px); color: var(--pink); }
  /* a statement with a number, not a scene line: upright serif */
  h2.count { font-family: var(--serif) !important; font-size-adjust: none; line-height: 1.05 !important; }
  .text p { color: var(--ink); font-size: 15px; }
  @media (max-width: 700px) { .tape { width: 104px; } .label strong { font-size: 16px; } .reels { gap: 22px; } .reels i { width: 16px; height: 16px; } }
</style>
