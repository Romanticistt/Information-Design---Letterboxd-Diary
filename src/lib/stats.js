// Small statistics used by the room findings and the end credits. No randomness leaks out: the bootstrap uses a
// seeded generator, so the page shows the same ranges on every load (and the tests can check them).

export const mean = a => a.reduce((s, v) => s + v, 0) / a.length
export const median = a => { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2 }
export const sd = a => { const m = mean(a); return Math.sqrt(mean(a.map(x => (x - m) ** 2))) }

// mulberry32: a tiny seeded generator
export const seeded = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 }

const resample = (l, rng) => Array.from(l, () => l[Math.floor(rng() * l.length)])

// bootstrap 95% range of stat(a) - stat(b) (or of stat(a) alone): resample each group with replacement n times and keep
// the middle 95% of the results. A range that crosses zero means the difference could be chance.
export function ci(a, b = null, { stat = mean, n = 4000, seed = 1 } = {}) {
  const rng = seeded(seed)
  const d = Array.from({ length: n }, () => stat(resample(a, rng)) - (b ? stat(resample(b, rng)) : 0)).sort((x, y) => x - y)
  return { d: stat(a) - (b ? stat(b) : 0), lo: d[Math.floor(n * 0.025)], hi: d[Math.floor(n * 0.975)] }
}

// Wilson 95% interval for a share k of n: honest at small n, never below 0 or above 1
export function wilson(k, n, z = 1.96) {
  if (!n) return { p: 0, lo: 0, hi: 0 }
  const p = k / n, d = 1 + z * z / n, c = p + z * z / (2 * n), w = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
  return { p, lo: Math.max(0, (c - w) / d), hi: Math.min(1, (c + w) / d) }
}
