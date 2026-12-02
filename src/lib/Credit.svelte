<script>
  // A title the way Lost Highway's credits come at you: yellow, out of the dark at the vanishing point, growing
  // until it can be read, holding there for a moment, then rushing past the camera.
  // t = 0..1 is this credit's own progress; outside that range it is not drawn. Lines are broken by hand and never
  // re-wrap, and the spacing stays fixed, so a card keeps its shape while it grows.
  import { clamp } from './rooms.js'
  let { t = -1, top = '42%', size = 'line', children } = $props()
  const ease = x => 1 - (1 - x) ** 3
  const come = $derived(ease(clamp(t / 0.42)))
  const rush = $derived(clamp((t - 0.72) / 0.28))
  const scale = $derived((0.1 + 0.9 * come) * (1 + rush ** 2 * 5))
  const opacity = $derived(clamp(t / 0.1) * (1 - rush ** 1.4))
</script>

{#if t > 0 && t < 1}
  <div class="credit {size}" style:top style:opacity style:transform="translate(-50%, -50%) scale({scale})"
>
    {@render children?.()}
  </div>
{/if}

<style>
  .credit { position: absolute; left: 50%; width: min(92vw, 1000px); text-align: center; color: #f2c230; pointer-events: none;
    font-family: var(--credit); text-transform: uppercase;
    font-weight: 800; line-height: 1.1; will-change: transform, opacity; white-space: nowrap; letter-spacing: 0.08em; }
  .line { font-size: min(66px, 8.4vw); }
  .credit :global(small) { display: block; font-size: max(11px, 0.32em); font-weight: 600; margin-bottom: 0.4em; letter-spacing: 0.3em; }
  .credit :global(strong) { display: block; font-size: 1.3em; font-weight: 800; white-space: nowrap; }
</style>
