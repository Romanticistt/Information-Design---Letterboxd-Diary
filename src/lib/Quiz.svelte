<script>
  // The quiz before a scene. It comes up when the walk reaches the scene (App.svelte holds the scroll there) and stays
  // until the visitor answers. Then the verdict and the reveal show, and "Go in" carries on into the scene. Nothing
  // moves on by itself: the reveal stays up as long as the visitor wants to read it.
  let { q = null, title = '', answer = null, onanswer = null, onenter = null } = $props()
  const labels = $derived(q?.labels ?? { higher: 'Yes', lower: 'No' })
</script>

{#if q}
  <div class="quiz" role="dialog" aria-modal="true" aria-label="A quick question">
    <div class="inner">
      <p class="title">{title}</p>
      <p class="kick">A quick question before you go in</p>
      {#if answer == null}
        <p class="say">{q.q}</p>
        <div class="choices" role="group" aria-label="Your answer">
          <button onclick={() => onanswer?.('higher')}>{labels.higher}</button>
          <button onclick={() => onanswer?.('lower')}>{labels.lower}</button>
          <button class="skip" onclick={() => onanswer?.('skip')}>skip</button>
        </div>
      {:else}
        {#if answer !== 'skip'}<p class="verdict">{answer === q.truth ? 'Right.' : 'Not this time.'}</p>{/if}
        <p class="reveal">{q.reveal}</p>
        <div class="choices"><button onclick={() => onenter?.()}>Go in</button></div>
      {/if}
    </div>
  </div>
{/if}

<style>
  .quiz { position: fixed; inset: 0; z-index: 60; background: #000; display: grid; place-items: center; text-align: center; padding: 0 max(6vw, 20px); }
  .inner { max-width: 760px; }
  .title { font-family: var(--credit); text-transform: uppercase; font-weight: 700; letter-spacing: 0.22em; color: var(--pink); font-size: 16px; margin: 0 0 16px; }
  .kick { font: 12px var(--mono); letter-spacing: 0.2em; text-transform: uppercase; color: #a39b8e; margin: 0 0 14px; }
  .say { font-family: var(--serif); font-size: clamp(24px, 3vw, 36px); line-height: 1.3; color: var(--ink); margin: 0; }
  .verdict { font-family: var(--script); font-size: clamp(28px, 3.4vw, 40px); color: var(--pink); margin: 0 0 12px; }
  .reveal { font-family: var(--serif); font-size: clamp(20px, 2.4vw, 28px); line-height: 1.35; color: var(--ink); margin: 0; }
  .choices { display: flex; gap: 12px; justify-content: center; align-items: center; margin-top: 28px; }
  .choices button { font: 700 14px var(--mono); letter-spacing: 0.12em; text-transform: uppercase; color: #120e0c; background: var(--pink); border: 0; padding: 12px 24px; min-height: 44px; cursor: pointer; }
  .choices button:hover, .choices button:focus-visible { background: #fff; outline: 2px solid var(--pink); outline-offset: 3px; }
  .choices .skip { background: none; color: #a39b8e; border: 1px solid #5a5148; text-transform: lowercase; font-weight: 400; letter-spacing: 0.04em; }
</style>
