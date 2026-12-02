<script>
  // Flat silhouettes that make each room read as itself. Drawn in the room's lamp colour, kept dim behind the frames.
  let { id, lamp } = $props()
  // dot grid for the nursery's halftone wall
  const halftone = []
  for (let y = 14; y < 530; y += 26) for (let x = 14; x < 1200; x += 26) {
    const t = Math.min(1, Math.max(0, (x / 1200) * 0.55 + (y / 530) * 0.75 - 0.35))
    if (t > 0.05) halftone.push({ x: x + ((y / 26) % 2) * 13, y, r: 1 + t * 8, c: (Math.round(y / 26) % 2) ? '#e0324b' : '#2a8fe0' })
  }
  // the villa's interior, shared by every room (after photos of the Lost Highway house): polished concrete floor,
  // a low white ceiling with an exposed beam and recessed spots, narrow window slits or black-framed glass doors,
  // and one painted accent wall behind the posters in the room's own colour (the living room gets the deep red wall)
  const ACCENT = { living: '#5a1712', kitchen: '#3b3820', garage: '#2c2d2e', basement: '#262422', bedroom: '#3a1a26',
    study: '#16233a', nursery: '#2f4a42', mirror: '#262626', attic: '#120809' }
  const upstairs = ['bedroom', 'study', 'nursery', 'mirror'].includes(id)
  const concrete = id === 'garage'
  const glassDoor = ['kitchen', 'bedroom', 'study'].includes(id)
  const motes = Array.from({ length: 14 }, (_, i) => ({ x: 480 + ((i * 53) % 240), y: 60 + ((i * 97) % 260), d: 6 + (i % 5) * 1.7, r: 1 + (i % 3) * 0.6 }))
</script>

<svg viewBox="0 0 1200 600" preserveAspectRatio="xMidYMax slice" aria-hidden="true" style:--lamp={lamp}>
  <defs>
    <linearGradient id="spot-{id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff1d6" stop-opacity="0.16" /><stop offset="1" stop-color="#fff1d6" stop-opacity="0" /></linearGradient>
    <linearGradient id="shine-{id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.07" /><stop offset="1" stop-color="#fff" stop-opacity="0" /></linearGradient>
  </defs>
  {#if id !== 'basement' && id !== 'mirror'}
  <!-- walls: warm grey plaster, or board-formed concrete in the garage (basement and mirror room keep their own look) -->
  <rect width="1200" height="600" fill={concrete ? '#2a2826' : '#25211f'} />
  {#if concrete}{#each Array(26) as _, k}<rect x="0" y={k * 22} width="1200" height="1" fill="#000" opacity="0.25" />{/each}{/if}
  <!-- the accent wall behind the posters -->
  <rect x="250" y={id === 'basement' ? 70 : 58} width="700" height={id === 'basement' ? 464 : 476} fill={ACCENT[id]} />
  <!-- ceiling: sloped under the roof in the attic, low concrete with a pipe in the basement, flat white with a beam elsewhere -->
  {#if id === 'attic'}
    <!-- dark like the Red Room: a sloped ceiling you can barely see, the spots dimmed -->
    <rect width="1200" height="600" fill="#0b0607" />
    <polygon points="0,0 1200,0 1200,40 0,175" fill="#1c1012" />
    <line x1="0" y1="175" x2="1200" y2="40" stroke="#2a1416" stroke-width="10" />
  {:else if id === 'basement'}
    <rect width="1200" height="70" fill="#34312e" />
    <rect y="74" width="1200" height="8" rx="4" fill="#4a4642" />
  {:else}
    <rect width="1200" height="44" fill="#d8d2c8" opacity="0.18" />
    <rect y="44" width="1200" height="14" fill="#d8d2c8" opacity="0.3" />
  {/if}
  <!-- recessed spots, each throwing a soft pool of light down the wall -->
  {#each [330, 600, 870] as x}
    <polygon points="{x - 8},58 {x + 8},58 {x + 110},534 {x - 110},534" fill="url(#spot-{id})" opacity={id === 'attic' ? 0.35 : 1} />
    <circle cx={x} cy={id === 'attic' ? 60 : 51} r="4" fill="#fff4dc" opacity={id === 'attic' ? 0.4 : 0.9} />
  {/each}
  <!-- first floor: a timber band of small clerestory windows under the ceiling -->
  {#if upstairs}
    <rect x="130" y="62" width="940" height="30" fill="#0b1220" />
    {#each Array(16) as _, k}<rect x={130 + k * 58.75} y="62" width="5" height="30" fill="#8a5a34" />{/each}
    <rect x="130" y="60" width="940" height="4" fill="#8a5a34" /><rect x="130" y="90" width="940" height="4" fill="#8a5a34" />
  {/if}
  <!-- the villa's narrow window slits, night outside -->
  {#if !concrete && id !== 'attic'}
    {#each [150, 178] as x}<rect {x} y="110" width="12" height="320" fill="#0b1220" /><rect {x} y="110" width="12" height="320" fill="#2a3a5a" opacity="0.3" />{/each}
  {/if}
  <!-- black-framed sliding glass doors to the terrace -->
  {#if glassDoor}
    <rect x="975" y="120" width="90" height="414" fill="#101a26" />
    <line x1="985" y1="140" x2="1050" y2="300" stroke="#fff" stroke-width="2" opacity="0.06" />
    <rect x="975" y="120" width="90" height="414" fill="none" stroke="#0a0a0a" stroke-width="7" />
    <rect x="1018" y="120" width="5" height="414" fill="#0a0a0a" />
  {/if}
  <!-- polished concrete floor with a soft reflection and the seams of the pour -->
  <rect x="0" y="534" width="1200" height="66" fill="#4f4b46" />
  <rect x="0" y="534" width="1200" height="66" fill="url(#shine-{id})" />
  {#each [0, 1, 2, 3, 4, 5] as k}<line x1={k * 240} y1="534" x2={k * 240 - 60} y2="600" stroke="#000" stroke-width="1" opacity="0.2" />{/each}
  <rect x="0" y="530" width="1200" height="5" fill="#1a1716" />
  {:else}
    <!-- basement and mirror room: the old look, just the dark floor -->
    <rect x="0" y="540" width="1200" height="60" class="floor" />
    <rect x="0" y="534" width="1200" height="6" class="solid" opacity="0.25" />
  {/if}

  {#if id === 'living'}
    <ellipse cx="600" cy="560" rx="360" ry="22" class="solid" opacity="0.12" />
    <!-- the raw concrete fireplace from the Lost Highway house, with embers -->
    <polygon points="930,120 1080,80 1080,534 930,534" fill="#8f8a83" opacity="0.75" />
    <rect x="955" y="430" width="100" height="74" fill="#120c0a" />
    <ellipse cx="1005" cy="496" rx="38" ry="8" fill="#e07a3a" opacity="0.6" class="flicker" />
    <!-- the red egg chair -->
    <path d="M830 534 L842 470 Q836 420 868 412 Q902 410 900 452 L892 534 Z" fill="#c1272d" opacity="0.9" />
    <rect x="852" y="530" width="30" height="6" fill="#c1272d" opacity="0.9" />
    <g fill="#e9e4da" opacity="0.26">
      <rect x="40" y="400" width="300" height="70" rx="14" /><rect x="30" y="450" width="320" height="70" rx="10" />
      <rect x="20" y="430" width="40" height="90" rx="10" /><rect x="320" y="430" width="40" height="90" rx="10" />
      <rect x="50" y="520" width="10" height="20" /><rect x="320" y="520" width="10" height="20" />
    </g>
  {:else if id === 'garage'}
    <line x1="600" y1="0" x2="600" y2="90" class="stroke" />
    <circle cx="600" cy="102" r="14" class="solid bulb" />
    <polygon points="586,110 614,110 860,600 340,600" class="beam" />
    <!-- Max's Interceptor from Mad Max: a black muscle car, the supercharger standing out of the hood, side pipes -->
    <g class="interceptor">
      <ellipse cx="885" cy="536" rx="200" ry="10" fill="#000" opacity="0.5" />
      <path d="M700 522 L703 490 Q712 474 756 468 L826 462 L858 428 Q874 418 934 418 L988 420 Q1012 424 1032 456 L1062 464 Q1074 470 1074 492 L1074 522 Z" fill="#0c0c0d" />
      <path d="M866 430 Q878 424 930 424 L984 426 Q1000 430 1014 456 L846 458 Z" fill="#22262c" />
      <line x1="930" y1="426" x2="926" y2="458" stroke="#0c0c0d" stroke-width="5" />
      <line x1="704" y1="484" x2="1070" y2="486" stroke="#3a3a3c" stroke-width="1.5" />
      <rect x="764" y="442" width="40" height="26" fill="#9c9c9c" />
      <rect x="756" y="432" width="56" height="12" rx="2" fill="#2a2a2c" />
      {#each [0, 1, 2, 3] as k}<rect x={768 + k * 9} y="446" width="4" height="18" fill="#6a6a6a" />{/each}
      <rect x="800" y="506" width="170" height="6" rx="3" fill="#b5b5b5" /><rect x="800" y="514" width="170" height="6" rx="3" fill="#9a9a9a" />
      <rect x="702" y="488" width="8" height="10" fill="#e9e4d6" opacity="0.8" />
      {#each [774, 1010] as cx}<circle {cx} cy="524" r="30" fill="#050505" /><circle {cx} cy="524" r="12" fill="#55575a" />{/each}
    </g>
    <g class="stroke" opacity="0.5">
      {#each [0, 1, 2, 3, 4, 5] as i}<line x1={50 + i * 40} y1="300" x2={50 + i * 40} y2={350 + (i % 3) * 25} />{/each}
      <line x1="30" y1="300" x2="290" y2="300" />
    </g>
    <ellipse cx="430" cy="565" rx="90" ry="10" fill="#000" opacity="0.5" />
  {:else if id === 'study'}
    <g class="solid" opacity="0.32">
      <rect x="840" y="430" width="330" height="16" /><rect x="860" y="446" width="12" height="94" /><rect x="1140" y="446" width="12" height="94" />
      {#each [0, 1, 2, 3] as i}<rect x={70 + (i % 2) * 6} y={500 - i * 22} width={150 - i * 12} height="20" />{/each}
      <circle cx="320" cy="470" r="44" /><rect x="315" y="514" width="10" height="20" /><rect x="290" y="532" width="60" height="8" />
    </g>
    <path d="M1100 430 L1080 360 L1030 330" class="stroke" fill="none" />
    <polygon points="1010,318 1050,322 1044,346 1004,340" class="solid" opacity="0.85" />
    <polygon points="1010,342 1046,346 1150,600 900,600" class="beam" />
  {:else if id === 'kitchen'}
    <!-- the marble tulip table -->
    <path d="M286 534 Q300 520 300 480 L310 480 Q310 520 324 534 Z" fill="#e9e4da" opacity="0.7" />
    <ellipse cx="305" cy="476" rx="96" ry="14" fill="#e9e4da" opacity="0.8" />
    <g class="solid" opacity="0.3">
      <rect x="20" y="420" width="420" height="120" /><rect x="20" y="410" width="430" height="12" />
      <path d="M150 410 L160 370 Q190 350 220 370 L230 410 Z" />
    </g>
    <!-- a cream mid-century fridge: rounded top, small freezer door, chrome handles, grille at the foot -->
    <g class="fridge">
      <path d="M930 534 L930 196 Q930 172 954 172 L1046 172 Q1070 172 1070 196 L1070 534 Z" fill="#e6dfcc" />
      <rect x="1058" y="180" width="12" height="354" fill="#000" opacity="0.08" />
      <rect x="930" y="214" width="140" height="3" fill="#b9b19c" />
      <rect x="1054" y="186" width="6" height="22" rx="3" fill="#cfd3d6" />
      <rect x="1054" y="232" width="6" height="70" rx="3" fill="#cfd3d6" />
      <rect x="930" y="516" width="140" height="18" fill="#c9c1ac" />
      {#each [0, 1, 2, 3, 4, 5, 6] as k}<rect x={942 + k * 18} y="520" width="10" height="2" fill="#8a826e" />{/each}
    </g>
    <line x1="500" y1="40" x2="760" y2="40" class="stroke" />
    {#each [540, 610, 680] as x}<line x1={x} y1="40" x2={x} y2="80" class="stroke" /><circle cx={x} cy="100" r="20" class="solid" opacity="0.4" />{/each}
    <polygon points="560,0 640,0 900,600 300,600" class="beam" />
  {:else if id === 'bedroom'}
    <g class="solid" opacity="0.3">
      <rect x="60" y="360" width="30" height="180" /><rect x="90" y="450" width="520" height="60" rx="8" />
      <rect x="110" y="420" width="120" height="34" rx="14" /><rect x="600" y="470" width="14" height="70" />
      <rect x="660" y="460" width="90" height="80" />
    </g>
    <polygon points="680,410 730,410 718,440 692,440" class="solid" opacity="0.85" />
    <line x1="705" y1="440" x2="705" y2="460" class="stroke" />
    <polygon points="692,440 718,440 900,600 520,600" class="beam" />

  {:else if id === 'nursery'}
    <!-- a soft nursery with a Spider-Verse nod: the mobile over the crib is four little cartoon spiders dangling on
         their silk in Miles' red and blue, a soft web in the corner, and the whole wall printed off-register like a
         comic (Across the Spider-Verse is the brightest film in here). Plus a crib, a teddy bear, letter blocks,
         a round rug and a star night-light -->
    <g stroke="#f6efe2" stroke-width="1.6" fill="none" opacity="0.4">
      {#each [0, 18, 36, 54, 72, 90] as a}<line x1="1200" y1="40" x2={1200 - Math.cos(a * Math.PI / 180) * 220} y2={40 + Math.sin(a * Math.PI / 180) * 220} />{/each}
      {#each [60, 110, 160, 210] as r}<path d="M{1200 - r} 40 {[18, 36, 54, 72, 90].map(a => `Q${1200 - Math.cos((a - 9) * Math.PI / 180) * r * 0.86} ${40 + Math.sin((a - 9) * Math.PI / 180) * r * 0.86} ${1200 - Math.cos(a * Math.PI / 180) * r} ${40 + Math.sin(a * Math.PI / 180) * r}`).join(' ')}" />{/each}
    </g>
    <line x1="600" y1="58" x2="600" y2="96" stroke="#e9e2d0" stroke-width="2" opacity="0.6" />
    <line x1="500" y1="96" x2="700" y2="96" stroke="#e9e2d0" stroke-width="2" opacity="0.6" />
    <g class="mobile">
      {#each [500, 566, 634, 700] as x, i}
        {@const y = 140 + (i % 2) * 30}
        {@const c = i % 2 ? '#7fa8e8' : '#ef6f7f'}
        <line x1={x} y1="96" x2={x} y2={y - 12} stroke="#f6efe2" stroke-width="1.5" opacity="0.7" />
        <g transform="translate({x} {y})">
          {#each [-1, 1] as side}
            {#each [-6, -1, 4, 9] as ly, k}
              <path d="M{side * 8} {ly} q{side * 10} {-8 + k * 3} {side * 17} {2 + k * 4}" stroke={c} stroke-width="2.6" stroke-linecap="round" fill="none" />
            {/each}
          {/each}
          <ellipse cy="4" rx="11" ry="12" fill={c} />
          <circle cy="-10" r="9" fill={c} />
          <ellipse cx="-4" cy="-11" rx="3.6" ry="4.4" fill="#fff" /><ellipse cx="4" cy="-11" rx="3.6" ry="4.4" fill="#fff" />
          <circle cx="-3.4" cy="-10" r="1.7" fill="#24202a" /><circle cx="4.6" cy="-10" r="1.7" fill="#24202a" />
          <path d="M-3 -4 q3 2.4 6 0" stroke="#24202a" stroke-width="1.3" fill="none" stroke-linecap="round" />
        </g>
      {/each}
    </g>
    <ellipse cx="560" cy="560" rx="300" ry="26" fill="#f2b6c2" opacity="0.22" />
    <g>
      <rect x="40" y="410" width="300" height="124" rx="10" fill="#f6efe2" opacity="0.18" />
      <rect x="54" y="470" width="272" height="40" rx="12" fill="#bcd2ec" opacity="0.55" />
      <rect x="40" y="404" width="300" height="10" rx="5" fill="#f6efe2" opacity="0.7" />
      {#each Array(9) as _, i}<rect x={52 + i * 33} y="414" width="5" height="112" rx="2" fill="#f6efe2" opacity="0.7" />{/each}
      <rect x="40" y="526" width="300" height="8" rx="4" fill="#f6efe2" opacity="0.7" />
    </g>
    <!-- teddy bear -->
    <g fill="#c99a6b" transform="translate(1012 470)">
      <circle cx="-16" cy="-44" r="9" /><circle cx="16" cy="-44" r="9" /><circle cy="-30" r="20" />
      <ellipse cy="12" rx="26" ry="30" /><circle cx="-22" cy="40" r="11" /><circle cx="22" cy="40" r="11" />
      <circle cx="-7" cy="-33" r="2.5" fill="#3a2a1d" /><circle cx="7" cy="-33" r="2.5" fill="#3a2a1d" /><ellipse cy="-24" rx="6" ry="4" fill="#e8c9a4" />
    </g>
    <!-- letter blocks -->
    {#each [['A', 870, 504, '#f2b6c2'], ['B', 904, 504, '#bcd2ec'], ['C', 887, 474, '#f6e7a4']] as [l, x, y, c]}
      <rect {x} {y} width="30" height="30" rx="3" fill={c} /><text x={x + 15} y={y + 21} text-anchor="middle" font-size="18" font-weight="700" fill="#3a3040" font-family="sans-serif">{l}</text>
    {/each}
    <!-- star night-light -->
    <circle cx="380" cy="510" r="40" fill="#f6e7a4" opacity="0.12" />
    <path d="M380 492 l5 11 l12 1 l-9 8 l3 12 l-11 -7 l-11 7 l3 -12 l-9 -8 l12 -1 Z" fill="#f6e7a4" />
  {:else if id === 'mirror'}
    <ellipse cx="600" cy="300" rx="330" ry="250" class="stroke" fill="none" stroke-width="10" opacity="0.35" />
    <ellipse cx="600" cy="300" rx="310" ry="232" class="solid" opacity="0.04" />
    <line x1="400" y1="130" x2="470" y2="90" class="stroke" opacity="0.4" /><line x1="410" y1="160" x2="500" y2="105" class="stroke" opacity="0.3" />
  {:else if id === 'attic'}
    <polygon points="0,0 380,0 0,300" fill="#05060a" opacity="0.8" />
    <polygon points="1200,0 820,0 1200,300" fill="#05060a" opacity="0.8" />
    <polygon points="500,0 700,0 680,40 520,40" class="solid" opacity="0.7" />
    <polygon points="520,40 680,40 920,600 280,600" class="beam" />
    <g class="solid" opacity="0.3">
      <rect x="60" y="450" width="200" height="90" rx="6" /><rect x="60" y="440" width="200" height="14" rx="6" />
      <rect x="950" y="470" width="180" height="70" /><circle cx="1030" cy="465" r="34" opacity="0.6" />
    </g>
    <path d="M1100 470 L1120 420 L1080 400" class="stroke" fill="none" />
  {:else if id === 'basement'}
    <g class="stroke" opacity="0.45" stroke-width="10">
      <line x1="0" y1="40" x2="1200" y2="40" /><line x1="0" y1="70" x2="900" y2="70" />
      <line x1="900" y1="70" x2="900" y2="300" />
    </g>
    <g class="solid" opacity="0.3"><rect x="980" y="300" width="170" height="240" rx="16" /></g>
    <circle cx="1065" cy="360" r="22" class="stroke" fill="none" />
    <line x1="1065" y1="360" x2="1078" y2="348" class="stroke" />
    <line x1="600" y1="70" x2="600" y2="170" class="stroke" />
    <g class="flicker">
      <circle cx="600" cy="184" r="14" class="solid bulb" />
      <polygon points="586,190 614,190 900,600 300,600" class="beam" />
    </g>
    <g class="solid" opacity="0.32">
      <rect x="560" y="470" width="80" height="10" /><rect x="560" y="400" width="10" height="140" />
      <rect x="630" y="480" width="10" height="60" /><rect x="570" y="480" width="8" height="60" />
    </g>
  {/if}

  <!-- one film reference per room, drawn as a plain motif -->
  {#if id === 'living'}
    <g transform="translate(-540 -140)"><rect x="690" y="390" width="190" height="10" fill="#4a3424" />
    <rect x="745" y="374" width="80" height="16" rx="3" fill="#3a2a1d" />
    <path d="M760 374 Q748 330 770 318 Q780 290 800 304 Q826 296 822 330 Q836 350 812 374 Z" fill="#8e8a80" />
    <circle cx="786" cy="330" r="5" fill="#5f5c55" /><circle cx="806" cy="348" r="4" fill="#5f5c55" /></g>
  {:else if id === 'garage'}
    {#each [150, 222] as x, i}
      <g transform="translate({x} {470 - i * 4}) rotate({i ? 4 : -3})">
        <rect width="62" height="74" rx="5" fill="#7a2b1c" />
        <path d="M6 10 L56 64 M56 10 L6 64" stroke="#5a1d12" stroke-width="5" />
        <rect x="8" y="-10" width="20" height="12" rx="3" fill="#5a1d12" />
        <rect x="34" y="-6" width="18" height="8" rx="2" fill="#3a130c" />
      </g>
    {/each}
  {:else if id === 'study'}
    <g transform="translate(135 215) scale(0.5 1) translate(-40 -110)"><rect x="40" y="110" width="280" height="200" fill="#d9884a" />
    <rect x="40" y="110" width="280" height="80" fill="#e8a868" />
    <path d="M40 250 Q110 200 190 240 Q250 210 320 236 L320 310 L40 310 Z" fill="#b8693a" />
    <path d="M40 280 Q140 250 230 286 Q280 270 320 284 L320 310 L40 310 Z" fill="#9c5530" />
    <rect x="40" y="110" width="280" height="200" fill="none" stroke="#2a3140" stroke-width="10" />
    <line x1="180" y1="110" x2="180" y2="310" stroke="#2a3140" stroke-width="6" /></g>
    <path d="M330 540 Q420 528 520 540 Z" fill="#c98a52" opacity="0.5" />
  {:else if id === 'kitchen'}
    <g transform="translate(-112 0)"><rect x="1058" y="230" width="104" height="120" fill="#f4f1e8" />
    <rect x="1058" y="230" width="104" height="22" fill="#e27aa6" />
    <rect x="1104" y="224" width="12" height="12" rx="6" fill="#444" />
    {#each Array(35) as _, k}
      {@const cx = 1066 + (k % 7) * 14.5} {@const cy = 264 + Math.floor(k / 7) * 17}
      <rect x={cx - 4} y={cy - 4} width="8" height="7" fill="#c9c3b4" />
      {#if k % 7 === 2}<circle cx={cx} cy={cy - 0.5} r="6.5" fill="none" stroke="#e2508e" stroke-width="2" />{/if}
    {/each}</g>
  {:else if id === 'bedroom'}
    <defs><linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b2152" /><stop offset="0.6" stop-color="#6a3f86" /><stop offset="1" stop-color="#c76f8e" /></linearGradient></defs>
    <rect x="930" y="110" width="220" height="270" fill="url(#dusk)" />
    {#each [[960, 140], [1010, 170], [1100, 130], [1060, 210], [990, 230], [1120, 190]] as [x, y]}<circle cx={x} cy={y} r="2" fill="#fff" opacity="0.9" />{/each}
    <path d="M930 380 L930 330 Q990 300 1050 336 Q1100 310 1150 330 L1150 380 Z" fill="#241634" />
    <rect x="930" y="110" width="220" height="270" fill="none" stroke="#3a2230" stroke-width="10" />
  {:else if id === 'nursery'}
    <!-- the wall: soft pastel polka dots, printed a little off-register like Spider-Verse -->
    <!-- the off-register comic print is drawn, not filtered: each dot gets a red and a cyan ghost a few px off.
         (A drop-shadow filter over the whole wall did the same but cost a full redraw on every scroll frame.) -->
    {#each halftone as d}
      {@const o = 0.35 * Math.min(1, Math.max(0, (d.y - 170) / 160))}
      {#if o > 0}
        <circle cx={d.x + 3} cy={d.y} r={Math.min(d.r, 5)} fill="#e0324b" opacity={o * 0.5} />
        <circle cx={d.x - 3} cy={d.y + 1} r={Math.min(d.r, 5)} fill="#22b8e0" opacity={o * 0.5} />
        <circle cx={d.x} cy={d.y} r={Math.min(d.r, 5)} fill={d.c === '#e0324b' ? '#f2b6c2' : '#bcd2ec'} opacity={o} />
      {/if}
    {/each}
  {:else if id === 'mirror'}
    <g stroke="#f0efe9" stroke-width="2" opacity="0.5" fill="none">
      <path d="M720 210 L640 120 L600 60" /><path d="M720 210 L840 150" /><path d="M720 210 L860 300 L900 380" />
      <path d="M720 210 L700 340 L660 470" /><path d="M720 210 L560 250 L420 230" /><path d="M640 120 L560 130" /><path d="M860 300 L800 360" />
    </g>
  {:else if id === 'attic'}
    <defs><pattern id="zig" width="60" height="30" patternUnits="userSpaceOnUse">
      <rect width="60" height="30" fill="#e9e6dc" /><path d="M0 30 L15 0 L30 30 L45 0 L60 30 Z" fill="#141414" /></pattern></defs>
    <rect x="0" y="540" width="1200" height="60" fill="url(#zig)" />
    {#each [0, 1, 2, 3, 4, 5] as i}
      <rect x={i * 34} y="150" width="34" height="390" fill={i % 2 ? '#6e1414' : '#8a1c1c'} />
      <rect x={1200 - 34 - i * 34} y="150" width="34" height="390" fill={i % 2 ? '#6e1414' : '#8a1c1c'} />
    {/each}
  {:else if id === 'basement'}
    <rect x="150" y="430" width="150" height="110" rx="8" fill="#2a2522" />
    <rect x="164" y="442" width="104" height="82" rx="10" fill="#cfd3d6" class="static" />
    <rect x="164" y="442" width="104" height="82" rx="10" fill="url(#noise)" />
    <defs><pattern id="noise" width="8" height="8" patternUnits="userSpaceOnUse" class="noise">
      <rect width="2" height="2" fill="#222" /><rect x="4" y="2" width="2" height="2" fill="#555" /><rect x="2" y="5" width="2" height="2" fill="#333" /><rect x="6" y="6" width="2" height="2" fill="#111" /></pattern></defs>
    <circle cx="284" cy="460" r="5" fill="#555" /><circle cx="284" cy="480" r="5" fill="#555" />
    <polygon points="216,442 300,600 130,600" fill="#e6ecf0" opacity="0.05" />
  {/if}

  {#if id !== 'mirror'}
    {#each motes as m}<circle cx={m.x} cy={m.y} r={m.r} class="mote" style:animation-duration="{m.d}s" />{/each}
  {/if}
</svg>

<style>
  svg { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
  .floor { fill: #000; opacity: 0.35; }
  /* the spiders keep the off-register print as a filter: it only covers their small group */
  .mobile { filter: drop-shadow(3px 0 0 #e0324b77) drop-shadow(-3px 1px 0 #22b8e077); }
  .solid { fill: var(--lamp); }
  .stroke { stroke: var(--lamp); stroke-width: 4; opacity: 0.4; fill: none; }
  .beam { fill: var(--lamp); opacity: 0.06; }
  .bulb { opacity: 0.95; filter: drop-shadow(0 0 12px var(--lamp)); }
  .mote { fill: var(--lamp); opacity: 0.35; }
  .rain { stroke: #9fb1c8; stroke-width: 1.5; opacity: 0.35; }
  @media (prefers-reduced-motion: no-preference) {
    .mote { animation: drift linear infinite alternate; }
    .flicker { animation: flicker 4s steps(1) infinite; }
    .rain { animation: rain 0.9s linear infinite; }
    .mobile { transform-origin: 600px 0; animation: sway 6s ease-in-out infinite alternate; }
  }
  /* on a phone the mobile hangs right over the stats, so it steps back */
  @media (max-width: 640px) { .mobile { opacity: 0.3; } }
  .static { animation: static 0.15s steps(2) infinite; }
  @keyframes static { 50% { opacity: 0.75; } }
  @keyframes drift { from { transform: translate(0, 0); } to { transform: translate(18px, -40px); } }
  @keyframes flicker { 0%, 61%, 66%, 90% { opacity: 1; } 60%, 64%, 89%, 93% { opacity: 0.25; } }
  @keyframes rain { from { transform: translateY(-20px); opacity: 0; } 30% { opacity: 0.35; } to { transform: translateY(40px); opacity: 0; } }
  @keyframes sway { from { transform: rotate(-3deg); } to { transform: rotate(3deg); } }
</style>
