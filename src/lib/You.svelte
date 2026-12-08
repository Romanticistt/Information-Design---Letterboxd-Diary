<script>
  // The visitor's own page at the end: how much of the house they have seen too, and which room their taps lean
  // toward. Only what this browser has tapped (lib/seen.svelte.js); nothing is sent, and it can be cleared.
  import { houseFilms, seenFilms, leaning, clearSeen, seen } from './seen.svelte.js'
  const total = houseFilms().length
  const n = $derived((seen.keys, seenFilms().length))
  const lean = $derived((seen.keys, leaning()))
</script>

<section class="you" id="you">
  <div class="you-card">
    <p class="kick">You, in this house</p>
    {#if n === 0}
      <h2>Nothing tapped yet.</h2>
      <p class="line">Open any film in a room and tap <em>I have seen this too</em>. Then come back here to see what you share with them.</p>
    {:else}
      <h2>You share {n} of their {total} films.</h2>
      {#if lean}
        <p class="line">Your taps lean toward the <b>{lean.room.name}</b>: {lean.got} of its {lean.of} films.</p>
      {:else}
        <p class="line">Your taps don't lean toward one room yet.</p>
      {/if}
      <button class="clear" onclick={clearSeen}>clear my taps</button>
    {/if}
    <p class="note">Kept in this browser only. Nothing you tap is sent anywhere.</p>
  </div>
</section>

<style>
  .you { min-height: 100vh; min-height: 100svh; background: #000; display: grid; place-items: center; padding: 60px 16px; text-align: center; }
  .you-card { max-width: 620px; }
  .kick { font: 12px var(--mono); letter-spacing: 0.2em; text-transform: uppercase; color: var(--mute); margin: 0 0 14px; }
  h2 { font-family: var(--script); font-size-adjust: 0.46; font-weight: 400; font-size: clamp(34px, 5vw, 56px); line-height: 1.2; color: var(--pink); margin: 0 0 18px; }
  .line { font-family: var(--serif); font-size: clamp(20px, 2.6vw, 28px); line-height: 1.35; color: var(--ink); margin: 0 0 22px; }
  .line b { color: var(--pink); font-weight: 400; }
  .line em { font-style: normal; color: var(--pink); }
  .clear { font: 12px var(--mono); background: none; color: var(--mute); border: 1px solid #5a5148; padding: 8px 14px; min-height: 36px; cursor: pointer; }
  .clear:hover, .clear:focus-visible { color: #fff; border-color: var(--pink); }
  .note { font: 12px var(--mono); color: #8b8270; margin: 24px 0 0; }
</style>
