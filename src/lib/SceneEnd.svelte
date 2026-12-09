<script>
  // The choice at the end of a scene: where next? The next room, outside, or somewhere else (the menu). It sits on the
  // black at the scene's end and does not stop the scroll: a visitor who keeps scrolling simply walks on.
  import { clamp } from './rooms.js'
  let { p = 0, next = null, outside = null, menu = null, onpick } = $props()
  const o = $derived(clamp((p - 0.9) / 0.08))
</script>

<div class="end" style:opacity={o} style:pointer-events={o > 0.5 ? 'auto' : 'none'} aria-hidden={o < 0.5}>
  <p class="kick">Where next?</p>
  <div class="choices">
    {#if next}<button onclick={() => onpick?.(next.top)}>Next: {next.name}</button>{/if}
    {#if outside != null}<button onclick={() => onpick?.(outside)}>Go outside</button>{/if}
    {#if menu != null}<button class="alt" onclick={() => onpick?.(menu)}>Somewhere else</button>{/if}
  </div>
</div>

<style>
  .end { position: absolute; inset: 0; z-index: 8; display: grid; place-content: center; justify-items: center; gap: 18px; background: #000; text-align: center; padding: 0 16px; }
  .kick { font: 12px var(--mono); letter-spacing: 0.2em; text-transform: uppercase; color: #a39b8e; margin: 0; }
  .choices { display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; }
  .choices button { font: 13px var(--mono); letter-spacing: 0.06em; color: #120e0c; background: var(--pink); border: 0; padding: 12px 18px; min-height: 44px; cursor: pointer; }
  .choices button:hover, .choices button:focus-visible { background: #fff; outline: 2px solid var(--pink); outline-offset: 3px; }
  .choices .alt { background: none; color: #e7e2d6; border: 1px solid #5a5148; }
</style>
