<script>
  // The numbers behind a chart as a plain table. In the end credits it sits under the chart behind a "the numbers"
  // toggle; in the scenes it is there for screen readers only (the scene is the chart, the table is its text version).
  let { caption, cols, rows, open = false, hidden = false } = $props()
</script>

{#snippet table()}
  <table>
    <caption>{caption}</caption>
    <thead><tr>{#each cols as c}<th scope="col">{c}</th>{/each}</tr></thead>
    <tbody>
      {#each rows as r}<tr>{#each r as v, i}{#if i === 0}<th scope="row">{v}</th>{:else}<td>{v}</td>{/if}{/each}</tr>{/each}
    </tbody>
  </table>
{/snippet}

{#if hidden}
  <div class="sr">{@render table()}</div>
{:else}
  <details class="numbers" {open}>
    <summary>The numbers</summary>
    {@render table()}
  </details>
{/if}

<style>
  .sr { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }
  .numbers { margin: 10px auto 0; text-align: left; max-width: 640px; }
  summary { cursor: pointer; font-family: var(--mono); font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; color: #8d867b; text-align: center; list-style: none; }
  summary::-webkit-details-marker { display: none; }
  summary::before { content: '▸ '; }
  .numbers[open] summary::before { content: '▾ '; }
  summary:hover, summary:focus-visible { color: var(--pink); outline: none; }
  table { width: 100%; border-collapse: collapse; margin-top: 10px; font: 12px/1.4 var(--mono); color: #d9d3c7; }
  caption { text-align: left; color: #8d867b; font-size: 11px; padding-bottom: 6px; }
  th, td { padding: 4px 8px; border-bottom: 1px solid #2a2622; text-align: right; font-weight: 400; }
  th:first-child { text-align: left; color: #b5ad9f; }
  thead th { color: var(--pink); font-family: var(--credit); text-transform: uppercase; letter-spacing: 0.14em; font-size: 10px; }
</style>
