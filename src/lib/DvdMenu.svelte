<script>
  // The menu after the tape, before the house: like a DVD's main menu, every scene of the walk is a button. Press
  // Start to go on with the tour, or pick a scene to jump there. Here the visitor can also pick a film they have seen too
  // (lib/seen.svelte.js); the house counts those at the end.
  import { films, clamp } from './rooms.js'
  // each scene's picture: the painted set of the room (or the place), from the project's art
  const ART = import.meta.glob('../art/*.webp', { eager: true, import: 'default' })
  const PICTURE = { living: 'room_living', kitchen: 'room_kitchen', basement: 'room_basement', garage: 'room_garage', bedroom: 'room_bedroom',
    study: 'room_study', nursery: 'room_nursery', mirror: 'hall_mirror', attic: 'room_attic', workshop: 'hall_workshop', cinema: 'screening_cinema',
    balcony: 'balcony_set', pool: 'pool', sky: 'sky', tree: 'tree', garden: 'lawn', calendar: 'facade_front_dark', credits: 'night', closet: 'pegboard' }
  const picture = id => { const k = PICTURE[id]; return k ? ART[`../art/${k}.webp`] : null }
  import { isSeen, toggleSeen, seenFilms, houseFilms } from './seen.svelte.js'
  let { p = 0, chapters = [], onstart, onpick } = $props()

  // the scenes in the order the walk plays them, without the tape's own prologue and the end
  const scenes = $derived(chapters.filter(c => c.id !== 'pile' && c.id !== 'road'))
  const up = $derived(clamp(p / 0.25))

  let q = $state('')
  const matches = $derived.by(() => {
    const t = q.trim().toLowerCase()
    if (t.length < 2) return []
    return houseFilms().filter(f => f.t.toLowerCase().includes(t)).slice(0, 6)
  })
  const count = $derived(seenFilms().length)
</script>

<div class="menu grain" style:opacity={up}>
  <div class="inner">
    <p class="title">A house of genres</p>
    <p class="sub">Pick a scene, or press start and go on with the tour.</p>
    <p class="sub">In any room, click a film on the wall and mark it “I have seen this too”. The search below is only for films you can't find there.</p>
    <button class="start" onclick={() => onstart?.()}>▶ Start</button>

    <ul class="scenes" aria-label="Scenes">
      {#each scenes as c}
        <li><button class="tile" style:--lamp={c.lamp} style:--img={picture(c.id) ? `url(${picture(c.id)})` : 'none'} onclick={() => onpick?.(c)}><span class="nm"><span class="n">{c.n}</span> {c.name}</span></button></li>
      {/each}
    </ul>

    <div class="picker">
      <p class="pk">Have you seen one of their films too? Pick it.</p>
      <input type="search" bind:value={q} placeholder="Search their films" aria-label="Search their films" />
      {#if matches.length}
        <ul class="hits">
          {#each matches as f}
            <li><button class:on={isSeen(f)} onclick={() => toggleSeen(f)} aria-pressed={isSeen(f)}>{isSeen(f) ? '✓ ' : ''}{f.t} <small>({f.y})</small></button></li>
          {/each}
        </ul>
      {/if}
      <p class="count">You have picked {count} of their {houseFilms().length} films. The house counts them at the end.</p>
    </div>
  </div>
</div>

<style>
  .menu { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 30%, #1a0f17, #000 70%); color: #e7e2d6; overflow-y: auto; }
  .inner { min-height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 18px; padding: 72px 16px 40px; text-align: center; }
  .title { font-family: var(--script); font-size-adjust: 0.46; font-size: clamp(44px, 7vw, 84px); color: var(--pink); margin: 0; line-height: 1.1; }
  .sub { font: 13px var(--mono); color: #a39b8e; margin: 0; }
  .start { font: 700 16px var(--mono); letter-spacing: 0.16em; text-transform: uppercase; color: #120e0c; background: var(--pink); border: 0; padding: 14px 34px; min-height: 48px; cursor: pointer; }
  .start:hover, .start:focus-visible { background: #fff; outline: 2px solid var(--pink); outline-offset: 3px; }
  .scenes { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; width: min(960px, 100%); }
  .scenes .tile { width: 100%; height: 96px; display: flex; align-items: flex-end; text-align: left; font: 13px var(--mono); color: #fff; background: linear-gradient(#0000 30%, #000d), var(--img) center / cover no-repeat, #15121a; border: 0; border-bottom: 3px solid var(--lamp); padding: 8px 10px; cursor: pointer; }
  .scenes .tile .nm { text-shadow: 0 1px 4px #000; }
  .scenes button:hover, .scenes button:focus-visible { background: #1b2a7a; color: #fff; outline: none; }
  .n { font-size: 10px; color: #d8d2c4; }
  .picker { width: min(560px, 100%); border-top: 1px dashed #5a514888; padding-top: 16px; display: flex; flex-direction: column; align-items: center; gap: 8px; }
  .pk { margin: 0; font-size: 13px; color: #e7e2d6; }
  input { width: min(360px, 100%); font: 14px var(--mono); padding: 9px 12px; background: #0a0b11; color: #e7e2d6; border: 1px solid #5a5148; min-height: 40px; }
  .hits { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 4px; width: min(360px, 100%); }
  .hits button { width: 100%; text-align: left; font: 13px var(--mono); color: #e7e2d6; background: #15121a; border: 0; padding: 8px 10px; min-height: 36px; cursor: pointer; }
  .hits button.on { background: #2a1d26; color: #fff; box-shadow: inset 0 0 0 1px var(--pink); }
  .hits small { color: #a39b8e; }
  .count { margin: 4px 0 0; font-size: 12px; color: #a39b8e; }
</style>
