<script>
  // Shown once the walk leaves a scene: a slim bar along the bottom, not a box. It does not stop the scroll; it is gone
  // once the visitor enters the next room (App.svelte decides when). Choices: the next room, outside, the menu, or close.
  let { from = '', to = null, outside = true, onnext, onmenu, onoutside, onclose } = $props()
</script>

<div class="leave" role="region" aria-label="Where next?">
  <p class="said">Left the {from}.</p>
  <div class="choices">
    {#if to}<button class="next" onclick={() => onnext?.()}>On to the {to}</button>{/if}
    {#if outside}<button onclick={() => onoutside?.()}>Go outside</button>{/if}
    <button onclick={() => onmenu?.()}>Somewhere else</button>
  </div>
  <button class="close" aria-label="Close" onclick={() => onclose?.()}>×</button>
</div>

<style>
  .leave { position: fixed; left: 0; right: 0; bottom: 0; z-index: 55; display: flex; align-items: center; justify-content: center; gap: 14px; flex-wrap: wrap;
    padding: 14px 56px 14px 18px; background: linear-gradient(#0000, #05060acc 40%); color: #e7e2d6; font: 13px var(--mono); animation: rise 0.25s ease-out; }
  @keyframes rise { from { opacity: 0; } to { opacity: 1; } }
  .said { margin: 0; color: #a39b8e; letter-spacing: 0.06em; }
  .choices { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; }
  .choices button { font: 13px var(--mono); color: #e7e2d6; background: none; border: 1px solid #5a5148; padding: 8px 12px; min-height: 40px; cursor: pointer; }
  .choices button:hover, .choices button:focus-visible { border-color: var(--pink); color: #fff; outline: none; }
  .choices .next { background: var(--pink); border-color: var(--pink); color: #120e0c; }
  .choices .next:hover, .choices .next:focus-visible { background: #fff; border-color: #fff; color: #120e0c; }
  .close { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); font: 20px var(--mono); line-height: 1; color: #a39b8e; background: none; border: 0; width: 36px; height: 36px; cursor: pointer; }
  .close:hover, .close:focus-visible { color: #fff; }
</style>
