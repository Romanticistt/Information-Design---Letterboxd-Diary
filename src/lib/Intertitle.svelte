<script>
  // The black screen once a room's door is open, styled like the end credits: a pink role (the room, its genre, its
  // films), then the answer to the room's question (the verdict, the guess, the reveal), then the room's finding and the
  // range it rests on in small type. card = 0..1 through the intertitle: it fades in, holds while the text comes up, then
  // lifts off the dark room behind it. info is null until the visitor has answered the question (lib/rooms.js guessFor).
  import { clamp } from './rooms.js'
  let { card = 1, role, finding = null, info = null } = $props()
  const skipped = $derived(info?.answer === 'skip')
  const right = $derived(info != null && info.answer === info.truth)
</script>

{#if card > 0 && card < 1}
  <div class="intertitle" style:opacity={clamp(card / 0.05) * (1 - clamp((card - 0.72) / 0.28))}>
    <div style:opacity={clamp((card - 0.04) / 0.2)} style:transform="translateY({(1 - clamp((card - 0.04) / 0.3)) * 14}px)">
      <p class="role">{role}</p>
      {#if info}
        {#if !skipped}<p class="verdict">{right ? 'Right.' : 'Not this time.'}</p>{/if}
        <p class="kick">{skipped ? 'The question was skipped' : `You said ${info.labels[info.answer]}`} · {info.q}</p>
        <p class="reveal">{info.reveal}</p>
      {/if}
      {#if finding}<p class="say">{finding.text}</p><p class="note">{finding.note}</p>{/if}
    </div>
  </div>
{/if}

<style>
  .intertitle { position: absolute; inset: 0; z-index: 30; background: #000; display: grid; place-items: center; text-align: center; padding: 0 max(6vw, 20px); pointer-events: none; }
  .role { font-family: var(--credit); text-transform: uppercase; font-weight: 700; letter-spacing: 0.22em; color: var(--pink); font-size: 16px; margin: 0 0 16px; }
  .verdict { font-family: var(--script); font-size: clamp(26px, 3.2vw, 38px); color: var(--pink); margin: 0 0 8px; }
  .kick { font: 12px var(--mono); letter-spacing: 0.06em; color: #a39b8e; max-width: 40em; margin: 0 auto 14px; line-height: 1.5; }
  .reveal { font-family: var(--serif); font-size: clamp(20px, 2.4vw, 28px); line-height: 1.35; color: var(--ink); max-width: 26em; margin: 0 auto 28px; }
  .note { margin: 18px auto 0; font-family: var(--mono); font-size: 12px; letter-spacing: 0.04em; color: #a39b8e; max-width: 46em; }
  .say { font-family: var(--serif); font-size: clamp(22px, 2.8vw, 32px); line-height: 1.3; max-width: 24em; margin: 0 auto; color: var(--ink); }
</style>
