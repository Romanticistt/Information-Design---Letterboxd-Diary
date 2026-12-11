import { describe, it, expect } from 'vitest'
import { films, ROOMS, filmsIn, guessFor, sceneQuiz, SMALL } from '../src/lib/rooms.js'
import { ROOM, roomSection } from '../src/lib/timeline.js'
import { roomPhase, CARD, DOOR } from '../src/lib/walk.js'
import { isSeen, toggleSeen, leaning, houseFilms, clearSeen } from '../src/lib/seen.svelte.js'

describe('the guess before a room', () => {
  it('every room gets its own question, and its answer is worked out from the room\'s films', () => {
    const qs = []
    for (const r of ROOMS) {
      const g = guessFor(r.id, films)
      expect(g).not.toBeNull()
      expect(g.kind).toBe('room')
      expect(['higher', 'lower']).toContain(g.truth)
      expect(g.labels).toEqual({ higher: 'Yes', lower: 'No' })
      expect(g.reveal).toMatch(/\d/)
      qs.push(g.q)
    }
    expect(new Set(qs).size).toBe(ROOMS.length)
  })
  it('no two rooms or scenes share a question', () => {
    const qs = ROOMS.map(r => guessFor(r.id, films).q)
    for (const id of ['calendar', 'workshop', 'cinema', 'balcony', 'pool', 'sky', 'tree', 'garden']) qs.push(sceneQuiz(id, films).q)
    expect(new Set(qs).size).toBe(qs.length)
  })
  it('the basement answer follows its share of the diary', () => {
    const g = guessFor('basement', films)
    const share = films.filter(f => f.g === 'basement').length / films.length
    expect(g.truth).toBe(share >= 0.2 ? 'higher' : 'lower')
  })
  it('never speaks to the visitor as "you" about the diarist, and hints when a room is small', () => {
    for (const r of ROOMS) {
      const g = guessFor(r.id, films)
      if (!g) continue
      expect(g.q + ' ' + g.reveal).not.toMatch(/\byou\b/i)
      if (filmsIn(r.id).length < SMALL) expect(g.reveal).toMatch(/a hint, not a pattern/)
    }
  })
})

describe('the shorter rooms', () => {
  it('every room is the same length: its card, one screen of wall, and a screen to end on', () => {
    expect(roomSection()).toBe(ROOM.card + ROOM.walk + 100)
    expect(ROOM.card).toBeLessThan(CARD)
  })
  it('the guess is on screen right after the seek point, and the room is not yet lit', () => {
    const vh = 800, H = roomSection() / 100 * vh
    const c = ROOM.card / 100 * vh, r = H - c - vh
    const pos = DOOR * r + 0.2 * c
    const ph = roomPhase(pos, H, vh, ROOM.card)
    expect(ph.card).toBeGreaterThan(0)
    expect(ph.card).toBeLessThan(0.6)
  })
})

describe('the visitor\'s own taps', () => {
  it('a tap is remembered, and one film is never counted twice', () => {
    clearSeen()
    const f = houseFilms()[0]
    expect(isSeen(f)).toBe(false)
    toggleSeen(f)
    expect(isSeen(f)).toBe(true)
    toggleSeen(f)
    expect(isSeen(f)).toBe(false)
    expect(new Set(houseFilms().map(x => x.t + '|' + x.y)).size).toBe(houseFilms().length)
  })
  it('a lean needs at least three taps in a room, and a single tap never decides it', () => {
    clearSeen()
    const one = houseFilms().find(f => f.g === 'nursery')
    toggleSeen(one)
    expect(leaning()).toBeNull()
    // the first nursery film is already tapped, so the next three make four in all
    const more = houseFilms().filter(f => f.g === 'nursery').slice(1, 4)
    more.forEach(toggleSeen)
    expect(leaning()?.room.id).toBe('nursery')
    clearSeen()
  })
})
