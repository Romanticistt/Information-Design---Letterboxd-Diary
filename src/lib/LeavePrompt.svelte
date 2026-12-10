<script>
  // Asked once the walk has left a scene: where to now? It does not stop the scroll. The visitor can carry on to the
  // scene the walk is in, go to somewhere else (the menu), or go outside. It stays until they choose or walk on.
  let { from = '', to = null, outside = true, y = 0, startY = 0, vh = 800, onwalk, onmenu, onoutside } = $props()
  // it stays until the visitor chooses, dismisses it, or has walked on more than a screen from where they left
  $effect(() => { if (Math.abs(y - startY) > 1.2 * vh) onwalk?.() })
</script>

<div class="leave" role="dialog" aria-label="Where next?">
  <p class="said">You have left the {from}.</p>
  <p class="ask">Where to now?</p>
  <div class="choices">
    {#if to}<button onclick={() => onwalk?.()}>On to the {to}</button>{/if}
    {#if outside && to}<button class="alt" onclick={() => onoutside?.()}>Go outside</button>{/if}
    <button class="alt" onclick={() => onmenu?.()}>Somewhere else</button>
    <button class="skip" onclick={() => onwalk?.()}>keep walking</button>
  </div>
</div>

<style>
  .leave { position: fixed; left: 50%; bottom: 20px; transform: translateX(-50%); z-index: 55; width: min(560px, calc(100vw - 32px)); background: #0a0b11f2; border: 1px solid #f2a0b866;
    padding: 16px 18px; text-align: center; box-shadow: 0 20px 50px -10px #000; animation: rise 0.4s ease-out; }
  @keyframes rise { from { opacity: 0; transform: translate(-50%, 12px); } to { opacity: 1; transform: translate(-50%, 0); } }
  .said { margin: 0; font: 13px var(--mono); letter-spacing: 0.14em; text-transform: uppercase; color: #a39b8e; }
  .ask { margin: 4px 0 14px; font-family: var(--serif); font-size: 30px; color: var(--pink); }
  .choices { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; }
  .choices button { font: 15px var(--mono); color: #120e0c; background: var(--pink); border: 0; padding: 12px 18px; min-height: 48px; cursor: pointer; }
  .choices button:hover, .choices button:focus-visible { background: #fff; outline: 2px solid var(--pink); outline-offset: 2px; }
  .choices .alt { background: none; color: #e7e2d6; border: 1px solid #5a5148; }
  .choices .skip { background: none; color: #a39b8e; border: 0; text-decoration: underline; }
</style>
