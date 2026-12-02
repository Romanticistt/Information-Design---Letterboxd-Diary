// The tape index: the walk is one film and every stop is a chapter. STOPS lists them by floor; chapters() puts them in
// the order the tape plays them (by scroll position) and numbers them.
import { ROOMS } from './rooms.js'

const FLOORS = { 0: 'Ground floor', '-1': 'Basement', 1: 'First floor', 2: 'Attic' }
export const STOPS = [
  { id: 'road', name: 'The road', where: 'Opening', lamp: '#f2a0b8' },
  // the prologue: the films rated in the first days but never dated, which is why the diary starts mid-story
  { id: 'pile', name: 'Before the diary', where: 'The doorstep', lamp: '#f2a0b8' },
  ...[0, -1, 1, 2].flatMap(fl => [
    ...(fl === 0 ? [{ id: 'calendar', name: 'Hall calendar', lamp: '#f1ebe0' }] : []),
    ...ROOMS.filter(r => r.floor === fl).map(r => ({ id: r.id, name: r.name, lamp: r.lamp })),
    ...(fl === 2 ? [{ id: 'workshop', name: 'Workshop', lamp: '#d9b072' }, { id: 'cinema', name: 'Screening room', lamp: '#e0404a' }, { id: 'balcony', name: 'Balcony', lamp: '#bcd2ec' }] : []),
  ].map(s => ({ ...s, where: FLOORS[fl] }))),
  ...[['pool', 'Pool', '#7fd0e6'], ['sky', 'Sky', '#f3e6a8'], ['tree', 'Tree', '#e9a86b'], ['garden', 'Garden', '#a9c79f']].map(([id, name, lamp]) => ({ id, name, lamp, where: 'Outside' })),
  { id: 'credits', name: 'End credits', where: 'Ending', lamp: '#f2a0b8' },
  { id: 'closet', name: 'The closet', where: 'Lights on', lamp: '#f6e7a4' },
]

// top(id): where a stop starts, in px of scroll (null if it isn't laid out)
export function chapters(top) {
  return STOPS.map(s => ({ ...s, top: top(s.id) })).filter(c => c.top != null).sort((a, b) => a.top - b.top)
    .map((c, i) => ({ ...c, n: String(i + 1).padStart(2, '0') }))
}
