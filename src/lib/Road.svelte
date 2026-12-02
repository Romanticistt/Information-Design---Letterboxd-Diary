<script>
  import roadArt from '../art/road.webp'
  // Night road, centre line rushing at you. p = 0..1 scroll progress through the scene.
  import { clamp, films, rand } from './rooms.js'
  import Credit from './Credit.svelte'
  let { p = 0 } = $props()
  const cx = 500, hy = 250, F = 340          // vanishing point and focal scale
  const RW = 1.6, N = 18, GAP = 2.2
  const travel = $derived(p * 40)

  // Lost Highway: the camera is bolted to a car at night. It rumbles all the time and shakes harder the faster
  // you scroll; the dashes stretch into streaks with speed. Reduced motion keeps the road still.
  const calm = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches
  let speed = $state(0), sx = $state(0), sy = $state(0), sr = $state(0)
  $effect(() => {
    if (calm) return
    let last = p, raf
    const tick = t => {
      raf = requestAnimationFrame(tick)
      if (p >= 1) return                       // the house covers the road by now
      const dp = Math.abs(p - last); last = p
      speed = speed * 0.82 + Math.min(1, dp * 12) * 0.18
      const amp = 1.6 + speed * 11
      sx = amp * (Math.sin(t * 0.031) + 0.6 * Math.sin(t * 0.087 + 2) + 0.3 * Math.sin(t * 0.21)) / 1.9
      sy = amp * 1.3 * (Math.sin(t * 0.047 + 1) + 0.5 * Math.sin(t * 0.13) + 0.35 * Math.sin(t * 0.29 + 4)) / 1.85
      sr = amp * 0.07 * Math.sin(t * 0.019 + 0.5)
    }
    raf = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(raf)
  })
  const LEN = $derived(1 + speed * 2.6)
  // dashes along the centre line, recycled as they pass you
  // each dash is a little different, like paint put on by hand and worn by the road: its width, its skew, its length
  // and its brightness are fixed per dash (by its index), and a few are missing altogether
  const dashes = $derived.by(() => {
    const out = []
    for (let k = 0; k < N; k++) {
      let d = ((k * GAP - travel) % (N * GAP) + N * GAP) % (N * GAP) + 0.35
      const d2 = d + LEN * (0.8 + rand(k + 91) * 0.4)
      out.push({ d, d2, w: 0.026 + rand(k + 11) * 0.02, skL: (rand(k + 23) - 0.5) * 0.014, skR: (rand(k + 37) - 0.5) * 0.014,
        a: 0.55 + rand(k + 51) * 0.45, gone: rand(k + 77) < 0.12 })
    }
    return out
  })
  const X = (x, d) => cx + x * F / d
  const Y = d => hy + F / d
  const arrive = $derived(clamp((p - 0.78) / 0.22))
</script>

<div class="road">
  <svg viewBox="0 0 1000 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true"
    style:transform="translate({sx}px, {sy}px) rotate({sr}deg) scale(1.04)">
    <!-- the road is painted (scripts/paint/); only the centre line and the speed lines move over it -->
    <image href={roadArt} width="1000" height="600" preserveAspectRatio="none" />
    <!-- speed lines at the edges, only when you scroll fast -->
    <g stroke="#cfcac0" stroke-width="1.2" opacity={Math.max(0, speed - 0.25) * 0.5} class="streaks">
      {#each [[-6, 0.6], [-9, 1.1], [-4.5, 1.6], [7, 0.8], [10, 1.3], [5, 1.9]] as [x, d], i}
        <line x1={X(x, d + ((travel * 0.7 + i) % 2))} y1={Y(d + ((travel * 0.7 + i) % 2)) - 40} x2={X(x, d + 1.2 + ((travel * 0.7 + i) % 2))} y2={Y(d + 1.2 + ((travel * 0.7 + i) % 2)) - 40} />
      {/each}
    </g>
    <!-- the yellow centre line -->
    {#each dashes as s}
      {#if !s.gone}
      <polygon points="{X(s.skL - s.w, s.d)},{Y(s.d)} {X(s.skR + s.w, s.d)},{Y(s.d)} {X(s.skR + s.w * 0.9, s.d2)},{Y(s.d2)} {X(s.skL - s.w * 0.9, s.d2)},{Y(s.d2)}"
        fill="#f2c230" opacity={Math.min(1, 9 / s.d) * s.a} />
      {/if}
    {/each}
  </svg>
  <div class="vignette"></div>
  <!-- one card at a time: each is gone before the next comes out of the dark -->
  <!-- the opening question, cut into title cards that come out of the dark like Lost Highway's credits -->
  <Credit t={(p - 0.015) / 0.24} >Four years of a<br />Letterboxd diary</Credit>
  <Credit t={(p - 0.26) / 0.24} >{films.length} entries,<br />filed room by room</Credit>
  <Credit t={(p - 0.505) / 0.275} >What do they say about<br />the person keeping it?</Credit>
  <p class="hint" style:opacity={1 - clamp(p * 6)}>Scroll to drive</p>
  <div class="fade" style:opacity={arrive}></div>
</div>

<style>
  .road { position: absolute; inset: 0; overflow: hidden; }
  svg { position: absolute; inset: 0; width: 100%; height: 100%; will-change: transform; }
  .vignette { position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse 75% 70% at 50% 62%, transparent 45%, #000c 100%); }
  /* the headlights flutter a little, like an old car on a bad road */
  @media (prefers-reduced-motion: no-preference) { .beams { animation: flutter 2.3s steps(1) infinite; } }
  @keyframes flutter { 0%, 100% { opacity: 1 } 13% { opacity: 0.82 } 17% { opacity: 1 } 52% { opacity: 0.9 } 55% { opacity: 1 } 78% { opacity: 0.7 } 80% { opacity: 1 } }
  .hint { position: absolute; bottom: 24px; left: 0; right: 0; text-align: center; color: var(--mute); font-size: 12px; margin: 0; }
  .fade { position: absolute; inset: 0; background: var(--night); pointer-events: none; }
</style>
