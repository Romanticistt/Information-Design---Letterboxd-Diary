<script>
  // The house plan, as a scene of the walk right after the hall calendar: the house drawn floor by floor, every room
  // and outside stop a tile. Each tile seeks to its place (the same positions as the tape index), so the visitor can
  // pick a room from here or keep scrolling to walk the house in order. The floors come up one by one as you scroll.
  import { clamp } from './rooms.js'
  let { p = 0, chapters = [], chapterId = 'calendar', onpick } = $props()

  // the house from the top down; the attic group holds the attic, the workshop, the screening room and the balcony
  const FLOORS = [
    { name: 'Attic', where: 'Attic' },
    { name: 'First floor', where: 'First floor' },
    { name: 'Ground floor', where: 'Ground floor' },
    { name: 'Basement', where: 'Basement' },
  ]
  const floors = $derived(FLOORS.map(f => ({ ...f, items: chapters.filter(c => c.where === f.where) })).filter(f => f.items.length))
  const outside = $derived(chapters.filter(c => c.where === 'Outside'))
  const before = $derived(chapters.filter(c => c.where === 'Opening' || c.where === 'The doorstep'))
  const end = $derived(chapters.filter(c => c.where === 'Ending' || c.where === 'Lights on'))
  // floor i comes up after the one above it
  const up = i => clamp((p - 0.1 - i * 0.12) / 0.12)
  const outO = $derived(clamp((p - 0.5) / 0.15))
</script>

<div class="plan grain">
  <header>
    <p class="kick">The house plan</p>
    <h2>Pick a room, or keep walking.</h2>
    <p class="sub">Every room is one tap away. Nothing makes you see the next one; the garden is always there at the end.</p>
  </header>

  <div class="house">
    <svg class="roof" viewBox="0 0 100 20" preserveAspectRatio="none" aria-hidden="true"><polygon points="0,20 50,0 100,20" /></svg>
    {#each floors as f, i}
      <div class="floor" style:opacity={up(i)}>
        <p class="fl">{f.name}</p>
        <ul>
          {#each f.items as c}
            <li>
              <button class:on={chapterId === c.id} style:--lamp={c.lamp} style:pointer-events={up(i) > 0.6 ? 'auto' : 'none'} onclick={() => onpick?.(c)}>
                <span class="nm">{c.name}</span><span class="tc">{c.n}</span>
              </button>
            </li>
          {/each}
        </ul>
      </div>
    {/each}
  </div>

  <div class="out" style:opacity={outO}>
    {#if before.length}
      <div class="strip"><p class="fl">Before the house</p>
        <ul>{#each before as c}<li><button style:--lamp={c.lamp} style:pointer-events={outO > 0.6 ? 'auto' : 'none'} onclick={() => onpick?.(c)}><span class="nm">{c.name}</span><span class="tc">{c.n}</span></button></li>{/each}</ul>
      </div>
    {/if}
    <div class="strip"><p class="fl">Outside</p>
      <ul>{#each outside as c}<li><button style:--lamp={c.lamp} style:pointer-events={outO > 0.6 ? 'auto' : 'none'} onclick={() => onpick?.(c)}><span class="nm">{c.name}</span><span class="tc">{c.n}</span></button></li>{/each}</ul>
    </div>
    {#if end.length}
      <div class="strip"><p class="fl">The end</p>
        <ul>{#each end as c}<li><button style:--lamp={c.lamp} style:pointer-events={outO > 0.6 ? 'auto' : 'none'} onclick={() => onpick?.(c)}><span class="nm">{c.name}</span><span class="tc">{c.n}</span></button></li>{/each}</ul>
      </div>
    {/if}
  </div>
</div>

<style>
  .plan { position: absolute; inset: 0; background: #0c0d14; color: #e7e2d6; font-family: var(--mono); display: flex; flex-direction: column; align-items: center;
    padding: 64px max(4vw, 16px) 24px; gap: 14px; overflow-y: auto; }
  header { text-align: center; max-width: 620px; }
  .kick { margin: 0 0 6px; font-size: 11px; letter-spacing: 0.2em; text-transform: uppercase; color: #a39b8e; }
  h2 { font-family: var(--serif); font-weight: 400; font-size: clamp(30px, 4.4vw, 46px); color: var(--pink); margin: 0 0 8px; line-height: 1.1; }
  .sub { margin: 0; font-size: 13px; color: #a39b8e; line-height: 1.5; }
  .house { position: relative; margin-top: 40px; width: min(720px, 100%); border: 1px solid #f2a0b866; padding: 14px 16px 12px; background: #0a0b11; }
  .roof { position: absolute; left: -1px; right: -1px; top: -40px; width: calc(100% + 2px); height: 40px; overflow: visible; }
  .roof polygon { fill: #0a0b11; stroke: #f2a0b866; stroke-width: 1; vector-effect: non-scaling-stroke; }
  .floor { border-top: 1px dashed #5a514888; padding: 10px 0 8px; transition: opacity 0.3s; }
  .floor:first-of-type { border-top: 0; }
  .fl { margin: 0 0 6px; font-size: 11px; letter-spacing: 0.16em; text-transform: uppercase; color: #a39b8e; }
  ul { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 6px; }
  button { display: flex; gap: 8px; align-items: baseline; background: #151722; color: #e7e2d6; border: 0; border-left: 4px solid var(--lamp); padding: 8px 10px; min-height: 40px; cursor: pointer; font: 13px var(--mono); }
  button:hover, button:focus-visible { background: #1b2a7a; color: #fff; outline: none; }
  button.on { background: #2a1d26; color: #fff; box-shadow: inset 0 0 0 1px var(--lamp); }
  .tc { font-size: 10px; color: #a39b8e; }
  .out { display: flex; flex-direction: column; gap: 10px; width: min(720px, 100%); transition: opacity 0.3s; }
  .strip { border-top: 1px dashed #5a514888; padding-top: 8px; }
  @media (max-width: 600px) { h2 { font-size: 28px; } .plan { padding-top: 56px; } }
</style>
