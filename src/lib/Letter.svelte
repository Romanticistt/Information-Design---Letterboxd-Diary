<script>
  import { stars, fmtDate, company } from './rooms.js'
  let { film, onclose } = $props()
  let btn = $state()
  $effect(() => { if (film) btn?.focus() })
</script>

<svelte:window onkeydown={e => film && e.key === 'Escape' && onclose()} />

{#if film}
  <div class="veil" role="presentation" onclick={onclose}>
    <article class="letter" role="dialog" aria-modal="true" aria-labelledby="letter-title" tabindex="-1" onclick={e => e.stopPropagation()} onkeydown={() => {}}>
      <div class="head">
        <span>{fmtDate(film.d)}</span>
        <button bind:this={btn} onclick={onclose} aria-label="Close entry">close</button>
      </div>
      <h3 id="letter-title">{film.t} <span>({film.y})</span></h3>
      <p class="meta">{stars(film.r)}{film.rw ? ' · rewatch' : ''}{company(film) ? ' · ' + company(film) : ''}</p>
      {#if film.rev}
        <p class="rev">{film.rev}</p>
      {:else}
        <p class="rev empty">No review. Just the date and the stars.</p>
      {/if}
    </article>
  </div>
{/if}

<style>
  .veil { position: fixed; inset: 0; z-index: 50; background: #000a; display: grid; place-items: center; padding: 16px; }
  /* the paper is a torn layer behind the text (app.css), so the letter itself doesn't scroll: a long review scrolls inside */
  .letter { background: var(--paper); color: #26221b; width: min(520px, 100%);
    padding: 26px 28px 30px; transform: rotate(-1.5deg); box-shadow: 0 40px 80px -20px #000; }
  .head { display: flex; justify-content: space-between; font-size: 12px; color: #6b6354; }
  .head button { background: none; border: 1px solid #b9b08f; padding: 6px 12px; cursor: pointer; min-height: 32px; color: #26221b; }
  h3 { font-size: 40px; margin: 18px 0 4px; }
  h3 span { color: #8b8270; font-size: 26px; }
  .meta { font-size: 13px; margin: 0 0 18px; color: #6b6354; }
  .rev { white-space: pre-wrap; font-size: 15px; line-height: 1.6; margin: 0; overflow-wrap: anywhere; }
  .empty { color: #8b8270; font-style: italic; }
  .rev { max-height: 52vh; overflow: auto; }
</style>
