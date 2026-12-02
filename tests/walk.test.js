import { describe, it, expect } from 'vitest'
import { roomPhase, CARD, DOOR, AFTER } from '../src/lib/walk.js'
import { timecode, RUN, modeFor } from '../src/lib/tape.svelte.js'
import { chapters, STOPS } from '../src/lib/chapters.js'

describe('a room section', () => {
  const vh = 800, H = 3000 + CARD / 100 * vh + vh
  const at = pos => roomPhase(pos, H, vh)
  it('starts at 0 and ends at 1', () => {
    expect(at(0)).toEqual({ room: 0, card: 0 })
    expect(at(H - vh).room).toBeCloseTo(1, 6)
    expect(at(H - vh).card).toBe(1)
  })
  it('never moves backwards; behind the black card it jumps from the closed door to the open room', () => {
    let last = -1
    for (let pos = 0; pos <= H - vh; pos += 7) { const p = at(pos).room; expect(p).toBeGreaterThanOrEqual(last); last = p }
    const s = DOOR * 3000
    expect(at(s + 0.2 * CARD / 100 * vh).room).toBe(DOOR)
    expect(at(s + 0.6 * CARD / 100 * vh).room).toBe(AFTER)
    expect(at(s + 0.6 * CARD / 100 * vh).card).toBeCloseTo(0.6, 6)
  })
})

describe('the tape', () => {
  it('counts H:MM:SS and runs 2:14:00, the length of Lost Highway', () => {
    expect(timecode(0, 1000)).toBe('0:00:00')
    expect(timecode(1000, 1000)).toBe('2:14:00')
    expect(timecode(500, 1000)).toBe('1:07:00')
    expect(RUN).toBe(8040)
  })
  it('shows REW going back and FF during a jump', () => {
    expect(modeFor(10, 20, false)).toBe('rew')
    expect(modeFor(30, 20, true)).toBe('ff')
    expect(modeFor(30, 20, false)).toBe('play')
  })
  it('numbers chapters in the order they play and skips stops that are not laid out', () => {
    const tops = Object.fromEntries(STOPS.map((s, i) => [s.id, (STOPS.length - i) * 100]))
    tops.sky = null
    const ch = chapters(id => tops[id])
    expect(ch.length).toBe(STOPS.length - 1)
    expect(ch[0].n).toBe('01')
    for (let i = 1; i < ch.length; i++) expect(ch[i].top).toBeGreaterThan(ch[i - 1].top)
  })
})
