<script>
  import PaintedWalk from './PaintedWalk.svelte'
  const ART = import.meta.glob('../art/hall_*.webp', { eager: true, import: 'default' })
  const key = $derived(room.id ?? room.name.toLowerCase().replace(/\s+/g, '-'))
  const far = $derived(ART[`../art/hall_${key}.webp`]), near = $derived(ART[`../art/hall_${key}_near.webp`])
  const distAt = t => 6 - Math.pow(t, 1.25) * 5
  // A corridor drawn with real depth: you walk forward, side doors come toward you and pass out of view,
  // the room's door at the end grows until it fills the frame. a = 0..1 walking progress.
  let { room, a = 0, index = 0, stairs = 'flat', mirror = false } = $props()
  const cx = 500, cy = 300, F = 300           // vanishing point and focal scale
  const HW = 1.5, FLOOR = 1, CEIL = -1, END = 6, NEAR = 0.32
  const z = $derived(Math.pow(a, 1.25) * (END - 1))  // camera depth; stops one unit before the end wall
  const px = (X, d) => cx + X * F / d
  // stairs: the corridor tilts down (basement) or up (attic) as it recedes
  const slope = stairs === 'down' ? 0.5 : stairs === 'up' ? -0.4 : 0
  const py = (Y, d) => cy + (Y + slope * d) * F / d
  const steps = $derived.by(() => {
    if (!slope) return []
    const out = []
    for (let Z = 0.3; Z < END - 0.2; Z += 0.32) { const d = Z - z; if (d > NEAR && d < dEnd) out.push(d) }
    return out
  })
  const dEnd = $derived(END - z)
  const doors = [1.2, 2.7, 4.1]               // depth of the side doors along the corridor
  const lamps = [0.8, 1.9, 3, 4.1, 5.2]
  const sideDoor = (side, Z) => {
    let d1 = Z - z, d2 = d1 + 0.55
    if (d2 <= NEAR) return null
    d1 = Math.max(d1, NEAR)
    const X = side * HW
    return `${px(X, d1)},${py(-0.3, d1)} ${px(X, d2)},${py(-0.3, d2)} ${px(X, d2)},${py(FLOOR, d2)} ${px(X, d1)},${py(FLOOR, d1)}`
  }
  const fs = $derived(0.075 * F / dEnd)
  const plateW = $derived(Math.max(0.5 * F / dEnd, room.name.length * fs * 0.66 + fs * 1.4))
</script>

{#if far && near}
  <PaintedWalk {far} {near} {a} dist={distAt} door={t => 300 + 0.275 * 300 / distAt(t)} />
{:else}
<svg viewBox="0 0 1000 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<g filter="url(#rough)" class="ink">
  <!-- ceiling, floor and the two side walls, from the near plane to the end wall -->
  <polygon points="{px(-HW, NEAR)},{py(CEIL, NEAR)} {px(HW, NEAR)},{py(CEIL, NEAR)} {px(HW, dEnd)},{py(CEIL, dEnd)} {px(-HW, dEnd)},{py(CEIL, dEnd)}" fill="#3a3733" />
  <polygon points="{px(-HW, NEAR)},{py(FLOOR, NEAR)} {px(HW, NEAR)},{py(FLOOR, NEAR)} {px(HW, dEnd)},{py(FLOOR, dEnd)} {px(-HW, dEnd)},{py(FLOOR, dEnd)}" fill="#3d3a36" />
  <polygon points="{px(-HW, NEAR)},{py(CEIL, NEAR)} {px(-HW, dEnd)},{py(CEIL, dEnd)} {px(-HW, dEnd)},{py(FLOOR, dEnd)} {px(-HW, NEAR)},{py(FLOOR, NEAR)}" fill="#4a1512" />
  <polygon points="{px(HW, NEAR)},{py(CEIL, NEAR)} {px(HW, dEnd)},{py(CEIL, dEnd)} {px(HW, dEnd)},{py(FLOOR, dEnd)} {px(HW, NEAR)},{py(FLOOR, NEAR)}" fill="#2e2b28" />
  <!-- skirting and floorboards -->
  {#each [-1, 1] as side}
    <line x1={px(side * HW, NEAR)} y1={py(0.88, NEAR)} x2={px(side * HW, dEnd)} y2={py(0.88, dEnd)} stroke="#3a2629" stroke-width="2" />
  {/each}
  {#each [-1, -0.6, -0.2, 0.2, 0.6, 1] as X}
    <line x1={px(X, NEAR)} y1={py(FLOOR, NEAR)} x2={px(X, dEnd)} y2={py(FLOOR, dEnd)} stroke="#120d0c" stroke-width="2" />
  {/each}
  <!-- stair nosings: light edges across the floor, one per step -->
  {#each steps as d, k}
    <line x1={px(-HW, d)} y1={py(FLOOR, d)} x2={px(HW, d)} y2={py(FLOOR, d)} stroke={stairs === 'down' ? '#4a3233' : '#5a4446'} stroke-width={Math.max(1, 5 / d)} />
    <line x1={px(-HW, d)} y1={py(FLOOR, d) + 3 / d} x2={px(HW, d)} y2={py(FLOOR, d) + 3 / d} stroke="#0c0909" stroke-width={Math.max(1, 8 / d)} />
  {/each}
  <!-- ceiling lamps you walk under -->
  {#each lamps as Z}
    {#if Z - z > NEAR}
      <ellipse cx={cx} cy={py(CEIL, Z - z) + 4} rx={0.32 * F / (Z - z)} ry={0.05 * F / (Z - z)} fill="#f3dc9c" opacity="0.75" />
    {/if}
  {/each}
  <!-- side doors: they come toward you and slide out of view -->
  {#each doors as Z}
    {#each [-1, 1] as side}
      {@const pts = sideDoor(side, Z)}
      {#if pts}<polygon points={pts} fill="#140c0d" />{/if}
    {/each}
  {/each}
  <!-- the end wall with this room's door -->
  <rect x={px(-HW, dEnd)} y={py(CEIL, dEnd)} width={2 * HW * F / dEnd} height={(FLOOR - CEIL) * F / dEnd} fill={mirror ? '#5a1814' : '#2e1c1f'} />
  {#if mirror}
    <!-- no door here: a tall mirror in a gold frame hangs on the end wall of the corridor -->
    <defs><linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f5d98a" /><stop offset="0.3" stop-color="#a8792c" />
      <stop offset="0.55" stop-color="#f8e3a0" /><stop offset="0.8" stop-color="#8a5d1e" /><stop offset="1" stop-color="#e9c46a" /></linearGradient>
      <linearGradient id="glassg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a5157" /><stop offset="0.5" stop-color="#1f2427" /><stop offset="1" stop-color="#2f363a" /></linearGradient></defs>
    <rect x={px(-0.95, dEnd)} y={py(-0.85, dEnd)} width={1.9 * F / dEnd} height={1.55 * F / dEnd} fill="url(#gold)" />
    <rect x={px(-0.87, dEnd)} y={py(-0.77, dEnd)} width={1.74 * F / dEnd} height={1.39 * F / dEnd} fill="url(#glassg)" />
  {:else}
  <rect x={px(-0.45, dEnd)} y={py(-0.45, dEnd)} width={0.9 * F / dEnd} height={1.45 * F / dEnd} fill="#140b0c" />
  <rect x={px(-0.45, dEnd)} y={py(FLOOR, dEnd) - 0.02 * F / dEnd} width={0.9 * F / dEnd} height={0.02 * F / dEnd + 1} fill={room.lamp} opacity="0.9" />
  <rect x={cx - plateW / 2} y={py(-0.72, dEnd)} width={plateW} height={0.16 * F / dEnd} fill="#b08d57" />
  <text x={cx} y={py(-0.64, dEnd)} font-size={fs} text-anchor="middle" dominant-baseline="central" fill="#2a1d0f" font-family="IBM Plex Mono, monospace">{room.name}</text>
  <!-- light from under the door, spilling toward you -->
  <polygon points="{px(-0.45, dEnd)},{py(FLOOR, dEnd)} {px(0.45, dEnd)},{py(FLOOR, dEnd)} {px(0.9, NEAR + 0.4)},{py(FLOOR, NEAR + 0.4)} {px(-0.9, NEAR + 0.4)},{py(FLOOR, NEAR + 0.4)}"
    fill={room.lamp} opacity={0.05 + 0.08 * a} />
  {/if}
  {#if stairs === 'down'}<rect width="1000" height="600" fill="#000" opacity={0.15 + a * 0.35} />{/if}
  <!-- your shadow, cast forward by the lamp behind you -->
  <ellipse cx={cx - 40} cy="585" rx="70" ry="14" fill="#000" opacity="0.5" />
  <polygon points="{cx - 70},585 {cx - 10},585 {cx + 8},{py(FLOOR, Math.min(dEnd, 2.2))} {cx - 8},{py(FLOOR, Math.min(dEnd, 2.2))}" fill="#000" opacity="0.35" />
</g>
</svg>
{/if}

<style>
  /* every edge of the corridor is gone over with a dark brush line; the rough filter makes it drift */
  .ink :global(polygon), .ink :global(rect) { stroke: #0c0707; stroke-width: 3.5; stroke-linejoin: round; }
  svg { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
</style>
