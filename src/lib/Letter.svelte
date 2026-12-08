<script>
  import { stars, fmtDate, company } from './rooms.js'
  import { isSeen, toggleSeen } from './seen.svelte.js'
  let { film, onclose } = $props()
  let btn = $state()
  $effect(() => { if (film) btn?.focus() })
</script>

<svelte:window onkeydown={e => film && e.key === 'Escape' && onclose()} />

{#if film}
  <div class="veil" role="presentation" onclick={onclose}>
    <article class="letter" role="dialog" aria-modal="true" aria-labelledby="letter-title" tabindex="-1" onclick={e => e.stopPropagation()} onkeydown={() => {}}>
      <!-- the poster, clipped to the corner of the letter like a photo: big enough to see, wherever the film was opened from -->
      {#if film.po}<img class="photo" src={film.po} alt="Poster of {film.t}" loading="lazy" />{/if}
      <div class="head">
        <span>{film.note ?? fmtDate(film.d)}</span>
        <button bind:this={btn} onclick={onclose} aria-label="Close entry">close</button>
      </div>
      <h3 id="letter-title">{film.t} <span>({film.y})</span></h3>
      {#if film.meta}
        <!-- a film from the closet that has no diary entry (before the diary, or the watchlist) -->
        <p class="rev empty">{film.meta}</p>
      {:else}
      <p class="meta">{stars(film.r)}{film.rw ? ' · rewatch' : ''}{company(film) ? ' · ' + company(film) : ''}</p>
      {#if film.rev}
        <p class="rev">{film.rev}</p>
      {:else}
        <p class="rev empty">No review. Just the date and the stars.</p>
      {/if}
      {/if}
      {#if !film.meta}
        <!-- the visitor's own tap, kept in this browser only (lib/seen.svelte.js) -->
        <button class="seen" class:on={isSeen(film)} aria-pressed={isSeen(film)} onclick={() => toggleSeen(film)}>{isSeen(film) ? '✓ I have seen this' : 'I have seen this too'}</button>
      {/if}
    </article>
  </div>
{/if}

<style>
  .veil { position: fixed; inset: 0; z-index: 50; background: #000a; display: grid; place-items: center; padding: 16px; }
  /* the paper is a torn layer behind the text (app.css), so the letter itself doesn't scroll: a long review scrolls inside */
  .letter { position: relative; background: var(--paper); color: #26221b; width: min(520px, 100%);
    padding: 26px 28px 30px; transform: rotate(-1.5deg); box-shadow: 0 40px 80px -20px #000; }
  .photo { position: absolute; right: -46px; top: -58px; width: 150px; aspect-ratio: 2 / 3; object-fit: cover; transform: rotate(5deg);
    box-shadow: 0 18px 30px -10px #000c; border: 5px solid #efe8d6; background: #1a1712; z-index: 2; }
  .letter:has(.photo) h3, .letter:has(.photo) .meta { padding-right: 96px; }
  .letter:has(.photo) .head button { margin-right: 96px; }
  @media (max-width: 600px) { .photo { width: 96px; right: -8px; top: -40px; } .letter:has(.photo) h3, .letter:has(.photo) .meta { padding-right: 70px; } .letter:has(.photo) .head button { margin-right: 70px; } }
  .head { display: flex; justify-content: space-between; font-size: 12px; color: #6b6354; }
  .head button { background: none; border: 1px solid #b9b08f; padding: 6px 12px; cursor: pointer; min-height: 32px; color: #26221b; }
  h3 { font-size: 40px; margin: 18px 0 4px; }
  h3 span { color: #8b8270; font-size: 26px; }
  .meta { font-size: 13px; margin: 0 0 18px; color: #6b6354; }
  .rev { white-space: pre-wrap; font-size: 15px; line-height: 1.6; margin: 0; overflow-wrap: anywhere; }
  .empty { color: #8b8270; font-style: italic; }
  .rev { max-height: 52vh; overflow: auto; }
  .seen { margin-top: 20px; font: 13px var(--mono); padding: 8px 14px; min-height: 36px; background: none; color: #26221b; border: 1px dashed #8b8270; cursor: pointer; }
  .seen.on { background: var(--pink); border: 1px solid var(--pink); color: #120e0c; }
</style>
