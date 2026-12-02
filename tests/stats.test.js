import { describe, it, expect } from 'vitest'
import { mean, median, sd, ci, wilson } from '../src/lib/stats.js'

describe('stats', () => {
  it('mean, median, sd', () => {
    expect(mean([1, 2, 3, 6])).toBe(3)
    expect(median([5, 1, 3])).toBe(3)
    expect(median([4, 1, 3, 2])).toBe(2.5)
    expect(sd([2, 4, 4, 4, 5, 5, 7, 9])).toBe(2)
  })
  it('wilson matches the textbook value and stays inside 0..1', () => {
    const w = wilson(5, 8)
    expect(w.lo).toBeCloseTo(0.306, 2)
    expect(w.hi).toBeCloseTo(0.863, 2)
    expect(wilson(0, 10).lo).toBe(0)
    expect(wilson(10, 10).hi).toBeCloseTo(1, 10)
  })
  it('the bootstrap is seeded, brackets the estimate, and narrows with more data', () => {
    const a = [3, 3.5, 4, 2.5, 5, 4, 3, 4.5, 2, 3.5]
    const c1 = ci(a), c2 = ci(a)
    expect(c1).toEqual(c2)
    expect(c1.lo).toBeLessThanOrEqual(c1.d)
    expect(c1.hi).toBeGreaterThanOrEqual(c1.d)
    const big = ci([...a, ...a, ...a, ...a])
    expect(big.hi - big.lo).toBeLessThan(c1.hi - c1.lo)
  })
  it('a difference of two identical groups is centred on zero', () => {
    const a = [1, 2, 3, 4, 5, 2, 3, 4], c = ci(a, a)
    expect(c.d).toBe(0)
    expect(c.lo).toBeLessThan(0)
    expect(c.hi).toBeGreaterThan(0)
  })
})
