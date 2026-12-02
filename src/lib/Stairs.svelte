<script>
  import PaintedWalk from './PaintedWalk.svelte'
  const ART = import.meta.glob('../art/hall_*.webp', { eager: true, import: 'default' })
  const far = $derived(ART[`../art/hall_${room.id}.webp`]), near = $derived(ART[`../art/hall_${room.id}_near.webp`])
  // A stairwell instead of a corridor: steps drop away (basement) or climb (attic) toward the room's door.
  // a = 0..1 walking progress.
  let { room, a = 0, dir = 'down' } = $props()
  // looking down the stairs (basement) means the horizon sits high in the frame
  const cx = 500, cy = dir === 'down' ? 110 : 300, F = 300
  const HW = 1, CEIL = -1.25, FLOOR = 1, NEAR = 0.3
  const N = 9, L = 0.42, RISE = dir === 'down' ? 0.26 : -0.26   // step depth and height
  const END = N * L + 0.6
  const slope = RISE / L
  const z = $derived(Math.pow(a, 1.2) * (END - 1))
  // absolute height Y at depth Z, seen from a camera that walks (and climbs or descends) along the stairs
  const px = (X, Z) => cx + X * F / Math.max(Z - z, NEAR)
  const py = (Y, Z) => cy + (Y - slope * z) * F / Math.max(Z - z, NEAR)
  const treadY = i => FLOOR + i * RISE
  const zNear = $derived(z + NEAR)
  const steps = $derived(Array.from({ length: N }, (_, i) => i).filter(i => (i + 1) * L > zNear).reverse())
  const landingY = treadY(N)
  const fs = $derived(0.13 * F / (END - z))
  const plateW = $derived(Math.max(0.8 * F / (END - z), room.name.length * fs * 0.66 + fs * 1.4))
  const dark = $derived(dir === 'down' ? 0.15 + a * 0.4 : 0)
</script>

{#if far && near}
  <PaintedWalk {far} {near} {a} dist={t => END - Math.pow(t, 1.2) * (END - 1)}
    door={t => { const zz = Math.pow(t, 1.2) * (END - 1); return cy + (landingY - 0.725 - slope * zz) * F / (END - zz) }} />
{:else}
<svg viewBox="0 0 1000 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
  <rect width="1000" height="600" fill="#080606" />
  <!-- side walls and ceiling follow the slope of the stairs -->
  <!-- the ceiling first, so the red wall is never cut by it -->
  <polygon points="{px(-HW, zNear)},{py(CEIL, zNear)} {px(HW, zNear)},{py(CEIL, zNear)} {px(HW, END)},{py(CEIL + slope * END, END)} {px(-HW, END)},{py(CEIL + slope * END, END)}" fill="#3a3733" />
  <polygon points="{px(-HW, zNear)},{py(CEIL, zNear)} {px(-HW, END)},{py(CEIL + slope * END, END)} {px(-HW, END)},{py(landingY, END)} {px(-HW, zNear)},{py(FLOOR + slope * zNear + 0.4, zNear)}" fill="#4a1512" />
  <polygon points="{px(HW, zNear)},{py(CEIL, zNear)} {px(HW, END)},{py(CEIL + slope * END, END)} {px(HW, END)},{py(landingY, END)} {px(HW, zNear)},{py(FLOOR + slope * zNear + 0.4, zNear)}" fill="#2e2b28" />

  <!-- end wall and the room's door at the foot (or top) of the stairs -->
  <rect x={px(-HW, END)} y={py(CEIL + slope * END, END)} width={2 * HW * F / (END - z)} height={(landingY - CEIL - slope * END) * F / (END - z)} fill="#2e1c1f" />
  <rect x={px(-0.42, END)} y={py(landingY - 1.45, END)} width={0.84 * F / (END - z)} height={1.45 * F / (END - z)} fill="#140b0c" />
  <rect x={px(-0.42, END)} y={py(landingY, END) - 2} width={0.84 * F / (END - z)} height="3" fill={room.lamp} />
  <rect x={cx - plateW / 2} y={py(landingY - 1.72, END)} width={plateW} height={0.2 * F / (END - z)} fill="#b08d57" />
  <text x={cx} y={py(landingY - 1.62, END)} font-size={fs} text-anchor="middle" dominant-baseline="central" fill="#2a1d0f" font-family="IBM Plex Mono, monospace">{room.name}</text>
  <!-- landing in front of the door -->
  <polygon points="{px(-HW, N * L)},{py(landingY, N * L)} {px(HW, N * L)},{py(landingY, N * L)} {px(HW, END)},{py(landingY, END)} {px(-HW, END)},{py(landingY, END)}" fill="#1d1513" />

  <!-- the steps, far to near: tread, then the riser that faces you (climbing) or the drop below the nosing (descending) -->
  {#each steps as i}
    {@const Z0 = Math.max(i * L, zNear)} {@const Z1 = (i + 1) * L} {@const Y = treadY(i)}
    {#if dir === 'up'}
      <polygon points="{px(-HW, Z1)},{py(Y, Z1)} {px(HW, Z1)},{py(Y, Z1)} {px(HW, Z1)},{py(treadY(i + 1), Z1)} {px(-HW, Z1)},{py(treadY(i + 1), Z1)}" fill="#24191a" />
    {/if}
    <polygon points="{px(-HW, Z0)},{py(Y, Z0)} {px(HW, Z0)},{py(Y, Z0)} {px(HW, Z1)},{py(Y, Z1)} {px(-HW, Z1)},{py(Y, Z1)}" fill={dir === 'down' ? (i % 2 ? '#6a645d' : '#5e5852') : (i % 2 ? '#4a4642' : '#423e3a')} />
    {#if dir === 'down' && i > 0 && i * L > zNear}
      <!-- shadow just past the step edge above: the drop you can't see into -->
      <polygon points="{px(-HW, Z0)},{py(Y, Z0)} {px(HW, Z0)},{py(Y, Z0)} {px(HW, Z0 + 0.14)},{py(Y, Z0 + 0.14)} {px(-HW, Z0 + 0.14)},{py(Y, Z0 + 0.14)}" fill="#000" opacity="0.55" />
    {/if}
    <line x1={px(-HW, Z0)} y1={py(Y, Z0)} x2={px(HW, Z0)} y2={py(Y, Z0)} stroke={dir === 'down' ? '#d9b07a' : '#6a5048'} stroke-width={Math.max(2, (dir === 'down' ? 9 : 6) / (Z0 - z))} />
  {/each}

  <!-- handrail along the left wall -->
  <line x1={px(-HW * 0.97, zNear)} y1={py(FLOOR - 0.75 + slope * zNear, zNear)} x2={px(-HW * 0.97, N * L)} y2={py(FLOOR - 0.75 + slope * N * L, N * L)} stroke="#7a5a3a" stroke-width="6" stroke-linecap="round" />
  <!-- one bare bulb over the stairs -->
  {#if END - 1.2 > z + NEAR}
    <line x1={cx} y1={py(CEIL + slope * (END - 1.2), END - 1.2)} x2={cx} y2={py(CEIL + slope * (END - 1.2) + 0.35, END - 1.2)} stroke="#555" stroke-width="2" />
    <circle cx={cx} cy={py(CEIL + slope * (END - 1.2) + 0.4, END - 1.2)} r={0.06 * F / (END - 1.2 - z)} fill="#f3dc9c" class:flicker={dir === 'down'} />
  {/if}
  <rect width="1000" height="600" fill="#000" opacity={dark} />
</svg>
{/if}

<style>
  svg { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
  @media (prefers-reduced-motion: no-preference) { .flicker { animation: flick 3s steps(1) infinite; } }
  @keyframes flick { 0%, 70%, 76%, 100% { opacity: 1; } 72%, 78% { opacity: 0.2; } }
</style>
