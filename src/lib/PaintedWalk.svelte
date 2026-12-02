<script>
  // The walk to a room's door, in paint: the corridor (or stairwell) is a painting made at the first step and one made
  // further in (scripts/paint/bake_halls.py). Walking pushes the camera into them, centred on the door, as far as the
  // real geometry would (door size = 1 / distance), and the near painting takes over halfway so it never goes soft.
  let { far, near, a = 0, dist, door } = $props()
  // dist(a): distance to the door at walk progress a; door(a): the door's centre y in the 1000 × 600 view
  const A_NEAR = 0.6
  const s0 = $derived(dist(0) / dist(a)), s1 = $derived(dist(A_NEAR) / dist(a))
  const mix = $derived(Math.min(1, Math.max(0, (a - 0.5) / 0.1)))
</script>

<svg viewBox="0 0 1000 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
  {#if mix < 1}
    <image href={far} width="1000" height="600" preserveAspectRatio="none"
      transform="translate(500 {door(0)}) scale({s0}) translate(-500 {-door(0)})" />
  {/if}
  {#if mix > 0}
    <image href={near} width="1000" height="600" preserveAspectRatio="none" opacity={mix}
      transform="translate(500 {door(A_NEAR)}) scale({s1}) translate(-500 {-door(A_NEAR)})" />
  {/if}
</svg>

<style>
  svg { position: absolute; inset: 0; width: 100%; height: 100%; display: block; background: #0c0909; }
</style>
