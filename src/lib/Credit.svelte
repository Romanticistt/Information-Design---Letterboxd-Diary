<script>
  // A title the way Lost Highway's credits come at you: heavy yellow capitals out of the dark at the vanishing point,
  // lying back on the road at first and rising as they come, slightly skewed, then rushing up and past the camera.
  // t = 0..1 is this credit's own progress; outside that range it is not drawn. Lines are broken by hand and never
  // re-wrap, and the spacing stays fixed, so a card keeps its shape while it grows.
  import { clamp } from './rooms.js'
  let { t = -1, top = '42%', size = 'line', tilt = -3, children } = $props()   // every title leans the same way, up to the right
  const ease = x => 1 - (1 - x) ** 3
  const come = $derived(ease(clamp(t / 0.42)))
  const rush = $derived(clamp((t - 0.72) / 0.28))
  const scale = $derived((0.1 + 0.9 * come) * (1 + rush ** 2 * 5))
  const opacity = $derived(clamp(t / 0.1) * (1 - rush ** 1.4))
  // lying back while far away, upright when readable; rushing past, it lifts up over the camera like the film's titles
  const lean = $derived(52 * (1 - come) - rush * 24)
  const lift = $derived(-(rush ** 2) * 30)
</script>

{#if t > 0 && t < 1}
  <div class="credit {size}" style:top style:opacity style:transform="translate(-50%, -50%) translateY({lift}vh) perspective(700px) rotateX({lean}deg) rotateZ({tilt}deg) scale({scale})"
>
    {@render children?.()}
  </div>
{/if}

<style>
  .credit { position: absolute; left: 50%; width: min(92vw, 1000px); text-align: center; color: #f3cf1d; pointer-events: none;
    font-family: var(--highway); text-transform: uppercase; transform-origin: 50% 70%;
    font-weight: 400; line-height: 1.12; will-change: transform, opacity; white-space: nowrap; letter-spacing: 0.03em;
    text-shadow: 0 0 1px #f3cf1d88; }
  .line { font-size: min(64px, 8.2vw); }
  .credit :global(small) { display: block; font-size: max(11px, 0.32em); font-weight: 400; margin-bottom: 0.4em; letter-spacing: 0.3em; }
  .credit :global(strong) { display: block; font-size: 1.3em; font-weight: 400; white-space: nowrap; }
</style>
