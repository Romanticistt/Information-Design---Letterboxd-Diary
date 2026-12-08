<script>
  // The house plan: every room and outside stop on one page, floor by floor, so the visitor can walk in order or
  // go straight to any room. Nothing here forces the next room; leaving a room is always this button.
  // It reuses the chapter list (lib/chapters.js) and seeks with the same positions as the tape index.
  let { chapters = [], chapterId = 'road', visible = false, onpick } = $props()
  let open = $state(false)

  // the house from the top down, then outside, then the start and the end
  const FLOORS = [
    { name: 'Attic', where: ['Attic'] },
    { name: 'First floor', where: ['First floor'] },
    { name: 'Ground floor', where: ['Ground floor'] },
    { name: 'Basement', where: ['Basement'] },
    { name: 'Outside', where: ['Outside'] },
    { name: 'Before the house', where: ['Opening', 'The doorstep'] },
    { name: 'The end', where: ['Ending', 'Lights on'] },
  ]
  const groups = $derived(FLOORS.map(f => ({ ...f, items: chapters.filter(c => f.where.includes(c.where)) })).filter(f => f.items.length))
  const current = $derived(chapters.find(c => c.id === chapterId))

  function pick(c) {
    open = false
    onpick?.(c)
  }
</script>

<svelte:window onkeydown={e => e.key === 'Escape' && (open = false)} />

{#if visible}
  <button class="plan-button" onclick={() => open = !open} aria-expanded={open} aria-controls="house-plan">
    <span class="sq" aria-hidden="true"></span>House plan
  </button>
{/if}

{#if open}
  <div class="veil" role="presentation" onclick={() => open = false}>
    <section id="house-plan" class="plan" role="dialog" aria-modal="true" aria-labelledby="plan-title" onclick={e => e.stopPropagation()}>
      <header>
        <h2 id="plan-title">The house</h2>
        <p>Pick a room, or the garden. You don't have to see the others.{current ? ` You are in ${current.name}.` : ''}</p>
        <button class="close" onclick={() => open = false} aria-label="Close the house plan">close</button>
      </header>
      {#each groups as g}
        <div class="floor">
          <p class="fl">{g.name}</p>
          <ul>
            {#each g.items as c}
              <li>
                <button class:on={chapterId === c.id} style:--lamp={c.lamp} onclick={() => pick(c)}>
                  <span class="nm">{c.name}</span>
                  <span class="tc">{c.n}</span>
                </button>
              </li>
            {/each}
          </ul>
        </div>
      {/each}
    </section>
  </div>
{/if}

<style>
  .plan-button { position: fixed; left: max(4vw, 16px); bottom: 16px; z-index: 25; display: flex; align-items: center; gap: 8px; background: #0a0c1ef2; color: #f2a0b8;
    border: 1px solid #f2a0b866; font: 700 12px var(--mono); letter-spacing: 0.12em; text-transform: uppercase; padding: 9px 14px; min-height: 40px; cursor: pointer; }
  .plan-button:hover, .plan-button:focus-visible { background: #1b2a7a; color: #fff; outline: none; }
  .plan-button .sq { width: 10px; height: 10px; border: 1px solid #f2a0b8; background: #f2a0b833; }
  .veil { position: fixed; inset: 0; z-index: 45; background: #000b; display: grid; place-items: center; padding: 16px; }
  .plan { position: relative; width: min(560px, 100%); max-height: 88vh; overflow-y: auto; background: #0c0d14; border: 1px solid #f2a0b855; padding: 22px 24px 24px;
    box-shadow: 0 30px 70px -20px #000; font-family: var(--mono); color: #e7e2d6; }
  header { position: relative; padding-right: 80px; margin-bottom: 14px; }
  h2 { font-family: var(--serif); font-size: 34px; margin: 0 0 4px; color: var(--pink); font-weight: 400; }
  header p { margin: 0; font-size: 13px; color: #a39b8e; line-height: 1.45; }
  .close { position: absolute; right: 0; top: 0; background: none; border: 1px solid #5a5148; color: #e7e2d6; padding: 6px 10px; min-height: 32px; cursor: pointer; font: 12px var(--mono); }
  .floor { border-top: 1px dashed #5a514888; padding: 10px 0 8px; }
  .fl { margin: 0 0 6px; font-size: 11px; letter-spacing: 0.16em; text-transform: uppercase; color: #a39b8e; }
  ul { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 6px; }
  li button { display: flex; gap: 8px; align-items: baseline; background: #151722; color: #e7e2d6; border: 0; border-left: 4px solid var(--lamp); padding: 8px 10px; min-height: 40px; cursor: pointer; font: 13px var(--mono); }
  li button:hover, li button:focus-visible { background: #1b2a7a; color: #fff; outline: none; }
  li button.on { background: #2a1d26; color: #fff; box-shadow: inset 0 0 0 1px var(--lamp); }
  .tc { font-size: 10px; color: #a39b8e; }
  @media (max-width: 600px) { .plan { padding: 18px 16px; } h2 { font-size: 28px; } }
</style>
