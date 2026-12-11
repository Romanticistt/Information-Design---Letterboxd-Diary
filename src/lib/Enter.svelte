<script>
  // The same way into a room as the genre rooms: walk down the hallway to a door with the room's name,
  // the door opens from the middle, the light stutters on, and at the end the room goes black.
  // Used for the rooms that are not genres (the workshop and the screening room). p = 0..1 through the section; like
  // the genre rooms they get a black intertitle with their finding once the door is open.
  import Hallway from './Hallway.svelte'
  import Intertitle from './Intertitle.svelte'
  import { clamp } from './rooms.js'
  let { p = 0, name, lamp = '#f3dc9c', index = 0, card = 1, role = name, finding = null, info = null, children } = $props()

  const walk = $derived(clamp(p / 0.12))
  const door = $derived(clamp((p - 0.12) / 0.08))
  const light = $derived.by(() => {
    const t = clamp((p - 0.19) / 0.07)
    return t >= 1 ? 1 : [0.08, 0.6, 0.12, 0.85, 0.4, 1][Math.floor(t * 6)]
  })
  const out = $derived(clamp((p - 0.94) / 0.06))
</script>

<Hallway room={{ name, lamp }} a={walk} {index} />
<div class="inside" style:clip-path="inset(0 calc(50% - {door} * 50%))" style:visibility={door > 0 ? 'visible' : 'hidden'}>
  {@render children()}
  <div class="dim" style:opacity={(1 - light) * 0.9}></div>
</div>
<div class="black" style:opacity={out}></div>
<!-- the black screen with the room's finding, once the door is open (lib/walk.js times it) -->
<Intertitle {card} {role} {finding} {info} />

<style>
  .inside { position: absolute; inset: 0; }
  .dim { position: absolute; inset: 0; background: #000; z-index: 20; pointer-events: none; }
  .black { position: absolute; inset: 0; background: #000; pointer-events: none; z-index: 21; }
</style>
