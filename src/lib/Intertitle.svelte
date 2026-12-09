<script>
  // The black screen once a room's door is open, styled like the end credits: a pink role (the room, its genre, its
  // films) over the room's finding, and the range it rests on in small type. card = 0..1 through the intertitle: it
  // fades in, holds while the text comes up, then lifts off the dark room behind it.
  // Every room starts with its quiz (lib/rooms.js guessFor): the question and two answers. The walk holds the visitor
  // here until they answer (App.svelte). After the answer the verdict and the finding show, and "Go in" carries on.
  import { clamp } from './rooms.js'
  let { card = 1, role, finding = null, guess = null, answer = null, onanswer = null, onenter = null } = $props()
  const asking = $derived(!!guess && answer == null)
  const labels = $derived(guess?.labels ?? { higher: 'Higher', lower: 'Lower' })
</script>

{#if card > 0 && card < 1}
  <div class="intertitle" style:opacity={clamp(card / 0.05) * (1 - clamp((card - 0.72) / 0.28))}>
    <div style:opacity={clamp((card - 0.04) / 0.2)} style:transform="translateY({(1 - clamp((card - 0.04) / 0.3)) * 14}px)">
      <p class="role">{role}</p>
      {#if asking}
        <p class="kick">A quick question before you go in</p>
        <p class="say">{guess.q}</p>
        <div class="guess" role="group" aria-label="Your answer">
          <button onclick={() => onanswer?.('higher')}>{labels.higher}</button>
          <button onclick={() => onanswer?.('lower')}>{labels.lower}</button>
          <button class="skip" onclick={() => onanswer?.('skip')}>skip</button>
        </div>
      {:else}
        {#if guess && answer && answer !== 'skip'}
          <p class="verdict">{answer === guess.truth ? 'Right.' : 'Not this time.'}</p>
        {/if}
        {#if finding}<p class="say">{finding.text}</p><p class="note">{finding.note}</p>{/if}
        {#if guess && answer}<p class="note">{guess.reveal}</p>{/if}
        {#if guess && answer}
          <div class="go"><button onclick={() => onenter?.()}>Go in</button></div>
        {/if}
      {/if}
    </div>
  </div>
{/if}

<style>
  .intertitle { position: absolute; inset: 0; z-index: 30; background: #000; display: grid; place-items: center; text-align: center; padding: 0 max(6vw, 20px); pointer-events: none; }
  .role { font-family: var(--credit); text-transform: uppercase; font-weight: 700; letter-spacing: 0.22em; color: var(--pink); font-size: 16px; margin: 0 0 16px; }
  .kick { font: 12px var(--mono); letter-spacing: 0.2em; text-transform: uppercase; color: #a39b8e; margin: 0 0 12px; }
  .note { margin: 18px auto 0; font-family: var(--mono); font-size: 12px; letter-spacing: 0.04em; color: #a39b8e; max-width: 46em; }
  .say { font-family: var(--serif); font-size: clamp(22px, 2.8vw, 32px); line-height: 1.3; max-width: 24em; margin: 0 auto; color: var(--ink); }
  .verdict { font-family: var(--script); font-size: clamp(26px, 3.2vw, 38px); color: var(--pink); margin: 0 0 10px; }
  /* the buttons take clicks even though the card itself lets the scroll through */
  .guess, .go { display: flex; gap: 12px; justify-content: center; align-items: center; margin-top: 26px; pointer-events: auto; }
  .guess button, .go button { font: 700 14px var(--mono); letter-spacing: 0.12em; text-transform: uppercase; color: #120e0c; background: var(--pink); border: 0; padding: 12px 22px; min-height: 44px; cursor: pointer; }
  .guess button:hover, .guess button:focus-visible, .go button:hover, .go button:focus-visible { background: #fff; outline: 2px solid var(--pink); outline-offset: 3px; }
  .guess .skip { background: none; color: #a39b8e; border: 1px solid #5a5148; text-transform: lowercase; font-weight: 400; letter-spacing: 0.04em; }
</style>
