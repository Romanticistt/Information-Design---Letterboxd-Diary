<script>
  import { ROOMS } from './rooms.js'
  // the house is painted (scripts/paint/): one painting with every window dark and one with every window lit, per side.
  // Each window shows its own patch of the lit painting, as bright as the room is full, so the data stays live.
  import frontDark from '../art/facade_front_dark.webp'
  import frontLit from '../art/facade_front_lit.webp'
  import backDark from '../art/facade_back_dark.webp'
  import backLit from '../art/facade_back_lit.webp'
  let uid = Math.random().toString(36).slice(2, 8)
  import { yFilmsIn, yFilms } from './year.svelte.js'
  // shine: the warm halo around lit windows. It is a filter, so it is only switched on while the house stands still
  let { p = 0, allLit = false, dark = 0, caption = true, porch = false, back = false, shine = false, onpick } = $props()

  // window brightness = films per room in the year you picked
  const counts = $derived(Object.fromEntries(ROOMS.map(r => [r.id, yFilmsIn(r.id).length])))
  // the screening room's window burns with the films you did not watch alone (company or the cinema)
  const together = $derived(yFilms().filter(f => f.tags.length).length)
  const max = $derived(Math.max(1, ...Object.values(counts)))
  // one window per room, placed on the floor the room is on
  const WINDOWS = [
    { id: 'living',   x: 236, y: 282, w: 96,  h: 118 },
    { id: 'kitchen',  x: 372, y: 300, w: 46,  h: 70 },
    { id: 'garage',   x: 590, y: 318, w: 170, h: 102 },
    { id: 'bedroom',  x: 318, y: 178, w: 100, h: 48 },
    { id: 'study',    x: 444, y: 178, w: 100, h: 48 },
    { id: 'nursery',  x: 570, y: 178, w: 100, h: 48 },
    { id: 'mirror',   x: 696, y: 182, w: 40,  h: 40 },
    { id: 'cinema',   x: 770, y: 162, w: 62,  h: 20 },
    { id: 'balcony',  x: 864, y: 160, w: 30,  h: 52 },
    { id: 'attic',    x: 330, y: 146, w: 440, h: 11 },
    { id: 'basement', x: 230, y: 444, w: 480, h: 14 },
  ]
  // order in which windows switch on as you scroll
  const wins = $derived(WINDOWS.map(w => !back ? w : w.id === 'garage' ? { ...w, x: 690, y: 300, w: 12, h: 90 } : w.id === 'living' ? { ...w, x: 232, y: 282, w: 104, h: 138 } : w))
  const order = [...ROOMS.map(r => r.id), 'cinema', 'balcony']
  let hover = $state(null)

  const lit = id => (allLit || p > (order.indexOf(id) + 1) / (order.length + 2)) && dark < (order.indexOf(id) + 1) / (order.length + 1)
  const glow = id => !lit(id) ? 0.05 : id === 'balcony' ? 0.5 : id === 'cinema' ? 0.3 + 0.7 * together / max : 0.3 + 0.7 * counts[id] / max
  const lampOf = id => id === 'balcony' ? '#bcd2ec' : id === 'cinema' ? '#e0404a' : ROOMS.find(r => r.id === id).lamp
  const label = id => {
    if (id === 'balcony') return 'Balcony · the view: where their films were made'
    if (id === 'cinema') return `Screening room · who they watched with · ${together} films not alone`
    const r = ROOMS.find(r => r.id === id)
    return `${r.name} · ${r.genre} · ${counts[id]} films`
  }
</script>

<svg viewBox="0 0 1000 520" role="img" aria-label="A pink modernist house at night with a ground floor, an upper floor with a balcony, an attic strip and a basement. Each window is a genre; brighter windows hold more films.">
  <image href={back ? backDark : frontDark} x="0" y="0" width="1000" height="520" preserveAspectRatio="none" />
  <defs>
    {#each wins as w}<clipPath id="c{uid}{w.id}"><rect x={w.x} y={w.y} width={w.w} height={w.h} /></clipPath>{/each}
  </defs>
  {#if false}
  <rect x="0" y="420" width="1000" height="100" fill="#140f0e" />
  <!-- basement, cut into the ground -->
  <rect x="190" y="420" width="560" height="62" fill="#241614" />
  <!-- ground floor -->
  <rect x="140" y="250" width="660" height="170" fill="var(--pink)" />
  <rect x="140" y="250" width="660" height="6" fill="#ecb3bd" />
  <!-- upper floor, cantilevered, slanted roof -->
  <polygon points="250,250 905,250 905,150 270,112" fill="var(--pink)" />
  <polygon points="250,250 270,112 262,112 242,250" fill="#ecb3bd" />
  <rect x="140" y="414" width="660" height="6" fill="var(--pink-deep)" />
  {#if !back}
    <!-- front door -->
    <rect x="158" y="330" width="34" height="90" fill="#3a1d22" />
  {:else}
    <!-- the back of the villa: a concrete terrace along the ground floor and the edge of the pool below it -->
    <rect x="120" y="420" width="720" height="10" fill="#8f8a83" />
    <rect x="250" y="436" width="440" height="12" fill="#3aa0c0" opacity="0.75" />
    <rect x="250" y="436" width="440" height="2" fill="#bfeaf5" opacity="0.8" />
  {/if}
  {/if}
  {#if porch}
    <!-- a single porch lamp over the door: the only light on when you arrive -->
    <ellipse cx="175" cy="370" rx="40" ry="62" fill="#f3dc9c" opacity="0.1" class="porch" />
    <rect x="171" y="318" width="8" height="7" fill="#f3dc9c" />
  {/if}
  {#if false}
  <rect x="800" y="250" width="105" height="12" fill="#5b2e36" />
  <!-- supports in the villa's own material: a board-formed concrete pier carries the overhang where the screening room
       sits, and the balcony stands on a column of the same concrete -->
  <g class="concrete">
    <rect x="852" y="262" width="34" height="158" fill="#8f8a83" />
    {#each [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] as k}<rect x="852" y={270 + k * 15} width="34" height="1.2" fill="#77726b" />{/each}
    <rect x="852" y="262" width="5" height="158" fill="#a29d96" />
    <!-- the balcony stands on its own square concrete column -->
    <rect x="944" y="232" width="22" height="188" fill="#8f8a83" />
    {#each [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] as k}<rect x="944" y={240 + k * 15} width="22" height="1.2" fill="#77726b" />{/each}
    <rect x="944" y="232" width="4" height="188" fill="#a29d96" />
  </g>
  <!-- the balcony juts out of the attic wall on the right, reached through the tall door beside it -->
  <rect x="900" y="212" width="78" height="8" fill="var(--pink-deep)" />
  <rect x="900" y="220" width="78" height="12" fill="#8f8a83" />
  {#each Array(7) as _, k}<rect x={906 + k * 11} y="190" width="2" height="22" fill="#e9c4cb" />{/each}
  <rect x="903" y="188" width="76" height="3" fill="#e9c4cb" />
  {/if}

  <!-- from behind: the garage is plain pink wall with one narrow slit, and the living room opens onto the terrace
       through a floor-to-ceiling glass wall -->
  {#each wins as w}
    <g class="win" role="button" tabindex="0" aria-label={label(w.id)}
       onmouseenter={() => hover = w.id} onmouseleave={() => hover = null}
       onfocus={() => hover = w.id} onblur={() => hover = null}
       onclick={() => onpick?.(w.id)} onkeydown={e => e.key === 'Enter' && onpick?.(w.id)}>
      <g class="lamp" class:shine={allLit && shine} style:--halo="{8 + glow(w.id) * 22}px" style:--la={0.4 + glow(w.id) * 0.6}
         style:opacity={allLit ? 0.6 + 0.4 * glow(w.id) : glow(w.id)}>
        <image href={back ? backLit : frontLit} x="0" y="0" width="1000" height="520" preserveAspectRatio="none" clip-path="url(#c{uid}{w.id})" />
      </g>
      <rect x={w.x - 8} y={w.y - 8} width={w.w + 16} height={w.h + 16} fill="transparent" />
    </g>
  {/each}
</svg>
{#if caption}<p class="caption" aria-live="polite">{hover ? label(hover) : 'Each window is a genre. The brighter it burns, the more films live inside.'}</p>{/if}

<style>
  svg { width: 100%; height: auto; display: block; overflow: visible; }
  .win { cursor: pointer; outline: none; }
  .win .lamp { transition: opacity 0.8s ease; }
  /* with every light on, each window throws warm lamplight into the night, the same light for every room; the
     fuller the room, the wider and stronger the halo */
  /* lit windows take the same lamp colours you see when you hover a window on the dark house at the start */
  .shine { filter: drop-shadow(0 0 calc(var(--halo) * 0.35) rgb(255 228 170 / var(--la))) drop-shadow(0 0 var(--halo) rgb(255 214 140 / calc(var(--la) * 0.7))); }
  .win:hover .lamp, .win:focus-visible .lamp { opacity: 1 !important; }
  @media (prefers-reduced-motion: no-preference) { .porch { animation: hum 4s ease-in-out infinite; } }
  @keyframes hum { 50% { opacity: 0.16; } }
  .caption { color: var(--mute); font-size: 13px; text-align: center; margin: 10px 0 0; min-height: 1.6em; }
</style>
