// The walk as one VHS tape: shared between the top bar (counter + chapter index) and anything that jumps the walk.
import { clamp } from './rooms.js'

// the tape runs 2:14:00, the length of Lost Highway
export const RUN = 2 * 3600 + 14 * 60
// a scroll position as tape time, H:MM:SS
export function timecode(y, docH, run = RUN) {
  const t = Math.round(clamp(y / Math.max(1, docH)) * run), h = Math.floor(t / 3600), m = Math.floor(t / 60) % 60, s = t % 60
  return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}
// the deck's mode: REW going back, FF while a chapter jump runs forward, PLAY otherwise; PAUSE is set when scrolling stops
export const modeFor = (y, lastY, seeking) => y < lastY ? 'rew' : seeking ? 'ff' : 'play'

export const tape = $state({ seeking: false })
// jump the walk to a scroll position; the counter shows FF (or REW) until it arrives
export function seek(top) { tape.seeking = true; window.scrollTo({ top, behavior: 'smooth' }) }
