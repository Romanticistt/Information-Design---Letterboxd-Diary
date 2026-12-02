// Where in a room's scroll section the walk is. A room section is: the corridor up to the door (the room's own
// progress 0..DOOR), then CARD vh of black intertitle, then the room itself. While the card is fully black the walk
// jumps from DOOR (door closed) to AFTER (door open, light coming on), so when the card lifts the room is already there.
import { clamp } from './rooms.js'

export const CARD = 110, DOOR = 0.12, AFTER = 0.22

// pos: px scrolled into the section, height: the section's height in px, vh: the viewport height in px
export function roomPhase(pos, height, vh, card = CARD, door = DOOR, after = Math.max(door, AFTER)) {
  const c = card / 100 * vh, r = Math.max(1, height - c - vh), s = door * r
  const k = clamp((pos - s) / c)
  const room = pos < s ? pos / r : k < 1 ? (k < 0.5 ? door : after) : after + (pos - s - c) / Math.max(1, r - s) * (1 - after)
  return { room: clamp(room), card: k }
}
