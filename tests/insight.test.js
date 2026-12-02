import { describe, it, expect } from 'vitest'
import { ROOMS, films, insight, robustness, SMALL } from '../src/lib/rooms.js'
import { mean } from '../src/lib/stats.js'

const inRoom = id => films.filter(f => id === 'mirror' ? f.rw : f.g === id)
const genreRooms = ROOMS.filter(r => r.id !== 'mirror').map(r => r.id)

describe('room findings', () => {
  it('every room has a finding with a 95% range and a film count', () => {
    for (const r of ROOMS) {
      const f = insight(r.id, films, false)
      expect(f, r.id).toBeTruthy()
      expect(f.text.length).toBeGreaterThan(20)
      expect(f.note).toMatch(/95% range|rated/)
    }
  })
  it('rooms under SMALL films make no superlative and say so', () => {
    for (const r of ROOMS) {
      if (inRoom(r.id).length >= SMALL) continue
      const f = insight(r.id, films, false)
      expect(f.text, r.id).not.toMatch(/most|harshest|oldest|any other room/)
      if (f.kind === 'company' || f.kind === 'alone') expect(f.text).toMatch(/hint, not a pattern/)
    }
  })
  it('"the harshest room" is true: no room is further below everyone else', () => {
    const gap = id => mean(inRoom(id).filter(f => f.r != null && f.avg).map(f => f.r - f.avg))
    for (const r of ROOMS) {
      const f = insight(r.id, films, false)
      if (!/harshest room/.test(f.text)) continue
      for (const o of genreRooms) if (inRoom(o).length >= 4) expect(gap(r.id)).toBeLessThanOrEqual(gap(o))
    }
  })
  it('"the oldest in the house" is true', () => {
    const med = l => { const s = l.map(f => +f.d.slice(0, 4) - f.y).sort((a, b) => a - b); return s[s.length >> 1] }
    for (const r of ROOMS) {
      const f = insight(r.id, films, false)
      if (!/oldest in the house/.test(f.text)) continue
      for (const o of genreRooms) if (inRoom(o).length >= 4) expect(med(inRoom(r.id))).toBeGreaterThanOrEqual(med(inRoom(o)))
    }
  })
  it('the bedroom floor is the real minimum', () => {
    const f = insight('bedroom', films, false)
    const lo = Math.min(...inRoom('bedroom').filter(x => x.r != null).map(x => x.r))
    expect(f.text).toContain(`${lo % 1 ? lo : lo.toFixed(0)} stars`)
  })
  it('works for every single year, and never claims a trend inside one year', () => {
    for (const y of [...new Set(films.map(f => f.d.slice(0, 4)))]) {
      const list = films.filter(f => f.d.startsWith(y))
      for (const r of ROOMS) {
        const f = insight(r.id, list, y)
        if (f) { expect(f.kind).not.toBe('trend'); expect(f.kind).not.toBe('peak') }
      }
    }
  })
  it('the robustness check covers every room and only says yes, weaker or no', () => {
    const rb = robustness(films)
    expect(rb.length).toBe(ROOMS.length)
    for (const x of rb) expect(['yes', 'weaker', 'no']).toContain(x.holds)
    // counting a film in every genre it has can only grow a room
    for (const x of rb) expect(x.n2).toBeGreaterThanOrEqual(x.n1)
  })
})

describe('the data is anonymous', () => {
  it('tags are only "cinema" or anonymous ids', () => {
    for (const f of films) for (const t of f.tags) expect(t).toMatch(/^(cinema|p\d+)$/)
  })
})

import { sceneInsight, robustSay } from '../src/lib/rooms.js'
describe('the workshop and the screening room', () => {
  it('have a finding with a range, for all years and each single year', () => {
    for (const id of ['workshop', 'cinema', 'balcony', 'tree']) {
      expect(sceneInsight(id, films, false).note).toMatch(/95% range/)
      for (const y of [...new Set(films.map(f => f.d.slice(0, 4)))]) expect(sceneInsight(id, films.filter(f => f.d.startsWith(y)), y).text).toContain(y)
    }
  })
  it('"every film was watched alone" is true for the years it covers', () => {
    const t = sceneInsight('cinema', films, false).text, m = t.match(/Until (\d{4})/)
    if (m) for (const f of films.filter(f => f.d.slice(0, 4) >= '2023' && f.d.slice(0, 4) < m[1])) expect(f.tags.filter(x => x !== 'cinema')).toEqual([])
  })
})
describe('the robustness sentences', () => {
  it('say still/no longer in line with the verdict', () => {
    for (const x of robustness(films)) {
      const s = robustSay(x)
      if (x.holds === 'yes') expect(s).toMatch(/^Still/)
      if (x.holds === 'weaker') expect(s).toMatch(/disappears|weaker/)
    }
  })
})
