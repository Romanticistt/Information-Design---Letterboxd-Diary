// The visitor's own "I've seen this" taps. They live only in this browser (localStorage), are never sent anywhere,
// and are keyed by title and year, the same way the diary identifies a film.
import { films, ROOMS } from './rooms.js'

const KEY = 'house-of-genres-seen'
const key = f => f.t + '|' + f.y

function load() {
  try { return new Set(JSON.parse(localStorage.getItem(KEY) ?? '[]')) } catch { return new Set() }
}
export const seen = $state({ keys: load() })

export function isSeen(f) {
  return !!f && seen.keys.has(key(f))
}
export function toggleSeen(f) {
  const next = new Set(seen.keys)
  next.has(key(f)) ? next.delete(key(f)) : next.add(key(f))
  seen.keys = next
  try { localStorage.setItem(KEY, JSON.stringify([...next])) } catch { /* private mode: the taps last for this visit only */ }
}

export function clearSeen() {
  seen.keys = new Set()
  try { localStorage.removeItem(KEY) } catch { /* nothing was stored */ }
}

// every film in the house once, by title and year (a film watched twice counts once)
export const houseFilms = () => [...new Map(films.map(f => [key(f), f])).values()]
export const seenFilms = () => houseFilms().filter(isSeen)

// which room the visitor's taps lean toward: the room where the largest share of its films has been tapped.
// Needs at least 3 taps in it, so one tap never decides anything. Returns null when nothing leans clearly.
export function leaning() {
  const all = houseFilms()
  // the hallway mirror is the rewatches, not a room you can be in, so it never leans
  const rooms = ROOMS.filter(r => r.id !== 'mirror').map(r => {
    const inRoom = all.filter(f => f.g === r.id)
    const got = inRoom.filter(isSeen).length
    return { room: r, got, of: inRoom.length, share: inRoom.length ? got / inRoom.length : 0 }
  }).filter(x => x.got >= 3)
  if (!rooms.length) return null
  rooms.sort((a, b) => b.share - a.share)
  // a tie between the top two rooms is not a lean
  if (rooms[1] && rooms[1].share === rooms[0].share) return null
  return rooms[0]
}
