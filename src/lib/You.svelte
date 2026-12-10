<script>
  // The visitor's own page at the end: how many films you and the diarist have both seen, and which room the visitor's
  // taps lean toward. Only what this browser has tapped or picked (lib/seen.svelte.js); nothing is sent, and it can be cleared.
  import { houseFilms, seenFilms, leaning, clearSeen, seen } from './seen.svelte.js'
  const total = houseFilms().length
  const n = $derived((seen.keys, seenFilms().length))
  const lean = $derived((seen.keys, leaning()))
</script>

<section class="you" id="you">
  <div class="you-card">
    <p class="kick">You, in this house</p>
    {#if n === 0}
      <h2>You and they have no films in common yet.</h2>
      <p class="line">Pick one from the menu at the start, or tap <em>I have seen this too</em> in a room.</p>
    {:else}
      <h2>You and they have both seen {n} {n === 1 ? 'film' : 'films'}.</h2>
      <p class="line">Out of their {total} films in this house.</p>
    {/if}
    {#if lean}
      <p class="line small">Your taps lean toward the <b>{lean.room.name}</b>: {lean.got} of its {lean.of} films.</p>
    {/if}
    {#if n > 0}<button class="clear" onclick={clearSeen}>clear my taps</button>{/if}
    <p class="note">Kept in this browser only. Nothing you tap or pick is sent anywhere.</p>
  </div>
</section>

<style>
  .you { min-height: 100vh; min-height: 100svh; background: #000; display: grid; place-items: center; padding: 60px 16px; text-align: center; }
  .you-card { max-width: 620px; }
  .kick { font: 12px var(--mono); letter-spacing: 0.2em; text-transform: uppercase; color: var(--mute); margin: 0 0 14px; }
  h2 { font-family: var(--script); font-size-adjust: 0.46; font-weight: 400; font-size: clamp(34px, 5vw, 56px); line-height: 1.2; color: var(--pink); margin: 0 0 18px; }
  .line { font-family: var(--serif); font-size: clamp(20px, 2.6vw, 28px); line-height: 1.35; color: var(--ink); margin: 0 0 22px; }
  .line.small { font-size: clamp(17px, 2vw, 21px); color: #cfc8ba; }
  .line b { color: var(--pink); font-weight: 400; }
  .line em { font-style: normal; color: var(--pink); }
  .clear { font: 12px var(--mono); background: none; color: var(--mute); border: 1px solid #5a5148; padding: 8px 14px; min-height: 36px; cursor: pointer; }
  .clear:hover, .clear:focus-visible { color: #fff; border-color: var(--pink); }
  .note { font: 12px var(--mono); color: #8b8270; margin: 24px 0 0; }
</style>
