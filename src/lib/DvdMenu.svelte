<script>
  // The menu after the tape, before the house: like a DVD's main menu, every scene of the walk is a button. Press
  // Start to go on with the tour, or pick a scene to jump there. Here the visitor can also pick a film they have seen too
  // (lib/seen.svelte.js); the house counts those at the end.
  import { films } from './rooms.js'
  // each scene's picture: the painted set of the room (or the place), from the project's art
  const ART = import.meta.glob('../art/*.webp', { eager: true, import: 'default' })
  const PICTURE = { living: 'room_living', kitchen: 'room_kitchen', basement: 'room_basement', garage: 'room_garage', bedroom: 'room_bedroom',
    study: 'room_study', nursery: 'room_nursery', mirror: 'hall_mirror', attic: 'room_attic', workshop: 'hall_workshop', cinema: 'screening_cinema',
    balcony: 'balcony_set', pool: 'pool', sky: 'sky', tree: 'tree', garden: 'lawn', calendar: 'facade_front_dark', credits: 'night', closet: 'pegboard' }
  const picture = id => { const k = PICTURE[id]; return k ? ART[`../art/${k}.webp`] : null }
  import { isSeen, toggleSeen, seenFilms, houseFilms } from './seen.svelte.js'
  let { chapters = [], onstart, onpick } = $props()

  // the scenes in the order the walk plays them, without the tape's own prologue and the end
  const scenes = $derived(chapters.filter(c => c.id !== 'pile' && c.id !== 'road'))

  let q = $state('')
  const matches = $derived.by(() => {
    const t = q.trim().toLowerCase()
    if (t.length < 2) return []
    return houseFilms().filter(f => f.t.toLowerCase().includes(t)).slice(0, 6)
  })
  const count = $derived(seenFilms().length)
</script>

<div class="menu grain">
  <header>
    <p class="title">A house of genres</p>
    <p class="sub">Pick a scene, or press start and go on with the tour.</p>
  </header>

  <div class="toolbar">
    <button class="start" onclick={() => onstart?.()}>▶ Start</button>
    <div class="find">
      <input type="search" bind:value={q} placeholder="Search their films" aria-label="Search their films" />
      {#if matches.length}
        <ul class="hits">
          {#each matches as f}
            <li><button class:on={isSeen(f)} onclick={() => toggleSeen(f)} aria-pressed={isSeen(f)}>{isSeen(f) ? '✓ ' : ''}{f.t} <small>({f.y})</small></button></li>
          {/each}
        </ul>
      {/if}
    </div>
  </div>

  <ul class="scenes" aria-label="Scenes">
    {#each scenes as c}
      <li><button class="tile" style:--lamp={c.lamp} style:--img={picture(c.id) ? `url(${picture(c.id)})` : 'none'} onclick={() => onpick?.(c)}><span class="nm"><span class="n">{c.n}</span> {c.name}</span></button></li>
    {/each}
  </ul>

  <footer>
    <p>In any room, click a film on the wall and mark it “I have seen this too”. The search is only for films you can't find there.</p>
    <p class="count">You have picked {count} of their {houseFilms().length} films. The house counts them at the end.</p>
  </footer>
</div>

<style>
  /* one screen, no scrolling: the scenes fill what is left under the title and the search */
  .menu { position: absolute; inset: 0; display: flex; flex-direction: column; gap: 10px; background: radial-gradient(ellipse at 50% 20%, #1a0f17, #000 75%); color: #e7e2d6; font-family: var(--mono);
    padding: 64px max(3vw, 14px) 12px; overflow: hidden; }
  header { text-align: center; }
  .title { font-family: var(--script); font-size-adjust: 0.46; font-size: clamp(34px, 5vw, 60px); color: var(--pink); margin: 0; line-height: 1.05; }
  .sub { font-size: 13px; color: #a39b8e; margin: 2px 0 0; }
  .toolbar { display: flex; gap: 12px; align-items: center; justify-content: center; flex-wrap: wrap; position: relative; z-index: 3; }
  .start { font: 700 15px var(--mono); letter-spacing: 0.16em; text-transform: uppercase; color: #120e0c; background: var(--pink); border: 0; padding: 12px 26px; min-height: 46px; cursor: pointer; }
  .start:hover, .start:focus-visible { background: #fff; outline: 2px solid var(--pink); outline-offset: 3px; }
  .find { position: relative; width: min(340px, 100%); }
  input { width: 100%; font: 14px var(--mono); padding: 11px 12px; background: #0a0b11; color: #e7e2d6; border: 1px solid #5a5148; min-height: 46px; box-sizing: border-box; }
  .hits { position: absolute; top: calc(100% + 4px); left: 0; right: 0; list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 3px; max-height: 50vh; overflow: hidden; background: #0a0b11; border: 1px solid #5a5148; }
  .hits button { width: 100%; text-align: left; font: 13px var(--mono); color: #e7e2d6; background: #15121a; border: 0; padding: 8px 10px; min-height: 36px; cursor: pointer; }
  .hits button:hover, .hits button:focus-visible { background: #1b2a7a; color: #fff; outline: none; }
  .hits button.on { background: #2a1d26; color: #fff; box-shadow: inset 0 0 0 1px var(--pink); }
  .hits small { color: #a39b8e; }
  /* the scenes fill the rest of the screen: as many rows as fit, each row the same height */
  .scenes { list-style: none; margin: 0; padding: 0; flex: 1; min-height: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); grid-auto-rows: minmax(0, 1fr); gap: 8px; }
  .scenes li { min-height: 0; }
  .tile { width: 100%; height: 100%; display: flex; align-items: flex-end; text-align: left; font: 13px var(--mono); color: #fff; background: linear-gradient(#0000 30%, #000d), var(--img) center / cover no-repeat, #15121a; border: 0; border-bottom: 3px solid var(--lamp); padding: 8px 10px; cursor: pointer; }
  .tile:hover, .tile:focus-visible { outline: 2px solid #fff; outline-offset: -2px; }
  .tile .nm { text-shadow: 0 1px 4px #000; }
  .n { font-size: 10px; color: #d8d2c4; }
  footer { text-align: center; font-size: 12px; color: #a39b8e; }
  footer p { margin: 0; }
  .count { margin-top: 3px !important; color: #cfc8ba !important; }
  @media (max-width: 600px) { .scenes { grid-template-columns: repeat(3, 1fr); } .tile { font-size: 11px; } .title { font-size: 34px; } footer p:first-child { display: none; } }
</style>
