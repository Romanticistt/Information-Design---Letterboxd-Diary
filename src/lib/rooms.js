import data from '../data.json'

// Walk order through the house: living room and kitchen, down to the basement, back up through the garage,
// then the first floor and the attic (then the balcony). Every floor change is a staircase, never a skipped floor.
export const ROOMS = [
  { id: 'living', floor: 0, chart: '#f3c46b',   name: 'Living room', genre: 'Thriller & crime', tint: '#1d150f', lamp: '#f3dc9c', line: "Korean thrillers and American crime." },
  { id: 'kitchen', floor: 0, chart: '#b6e07a',  name: 'Kitchen',     genre: 'Comedy',           tint: '#1d1a0c', lamp: '#f6e7a4', line: "The smallest room in the house." },
  { id: 'basement', floor: -1, chart: '#ff6b5a', name: 'Basement',    genre: 'Horror',           tint: '#1c0505', lamp: '#ff8f7a', line: "The biggest room by far." },
  { id: 'garage', floor: 0, chart: '#b9b5aa',   name: 'Garage',      genre: 'Action & adventure',           tint: '#111416', lamp: '#e9e4d6', line: "Loud, fast, and the lowest ratings in the house." },
  { id: 'bedroom', floor: 1, chart: '#f2a0b8',  name: 'Bedroom',     genre: 'Romance',          tint: '#200d14', lamp: '#f2b6c2', line: "The genre they watch with someone." },
  { id: 'study', floor: 1, chart: '#6fc3d6',    name: 'Study',       genre: 'Sci-fi & fantasy', tint: '#0e1520', lamp: '#bcd2ec', line: "Other worlds. Dune lives here." },
  { id: 'nursery', floor: 1, chart: '#6fd39a',  name: 'Nursery',     genre: 'Animation',        tint: '#0d1a14', lamp: '#cde8c9', line: "Only a few films, and almost half of them five stars." },
  { id: 'mirror', floor: 1, chart: '#f0efe9',   name: 'Hallway mirror', genre: 'Rewatches',     tint: '#3d0f0c', lamp: '#f0efe9', line: "The films they came back to. Each has its own room; here they hang a second time, at the end of the hall." },
  { id: 'attic', floor: 2, chart: '#8fa2ee',    name: 'Attic',       genre: 'Mystery & drama', tint: '#101219', lamp: '#dfe4f0', line: "Lynch lives up here, with the most five-star films in the house." },
]

export const films = data.films
export const pile = data.pile
export const watchlist = data.watchlist
export const sky = data.sky ?? { nodes: [], edges: [], people: [] }
// [country, number of your films made there, titles]; co-productions count for every country
export const countries = data.countries ?? []
countries.total = data.countriesTotal ?? 0

export function filmsIn(id) {
  return id === 'mirror' ? films.filter(f => f.rw) : films.filter(f => f.g === id)
}

export function stats(list) {
  const rated = list.filter(f => f.r != null)
  const avg = rated.length ? rated.reduce((s, f) => s + f.r, 0) / rated.length : null
  const best = [...rated].sort((a, b) => b.r - a.r || b.d.localeCompare(a.d))[0]
  const worst = [...rated].sort((a, b) => a.r - b.r || a.d.localeCompare(b.d))[0]
  return { n: list.length, avg, best, worst }
}

export const fmtDate = d => new Date(d + 'T12:00:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
export const stars = r => r == null ? 'unrated' : '★'.repeat(Math.floor(r)) + (r % 1 ? '½' : '')
export const rand = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x) }
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v))

// films where you and the Letterboxd average are at least GAP stars apart (one entry per film, latest rating)
export const GAP = 1.5
export function poolPicks() {
  const seen = new Map()
  for (const f of films) if (f.r != null && f.avg != null) seen.set(f.t + f.y, f)
  return [...seen.values()]
    .map(f => ({ ...f, diff: +(f.r - f.avg).toFixed(2) }))
    .filter(f => Math.abs(f.diff) >= GAP)
}

// how a diary entry was watched, from its tags, without ever naming anyone: any tag other than "cinema" is a person or group
export const company = f => [f.tags.includes('cinema') ? 'at the cinema' : '', f.tags.some(t => t !== 'cinema') ? 'with others' : ''].filter(Boolean).join(', ')

// one insight per room, computed from the diary (never typed in): what this room shows that the rest of the house doesn't.
// `kind` picks the measure; every superlative is checked against the other rooms, and dropped if it isn't true.
// Each finding comes with a note: its 95% range (Wilson for shares, a seeded bootstrap for averages and medians) and
// how many films it rests on. With a single year picked, the measures that need several years fall back to the average.
import { mean, median, ci, wilson } from './stats.js'
export const INSIGHT = { living: 'peak', kitchen: 'company', basement: 'trend', garage: 'gap', bedroom: 'floor', study: 'avg', nursery: 'alone', attic: 'age', mirror: 'trend' }
export const SMALL = 15
const pct = v => `${Math.round(v * 100)}%`
const span = w => `${Math.round(w.lo * 100)}–${Math.round(w.hi * 100)}%`
const social = f => f.tags.some(t => t !== 'cinema')
const signed = x => (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(x).toFixed(1)
// the genres behind each room (the same rules as scripts/build_data.py). The build puts a film in the first room its
// genres match; the robustness check below instead counts a film in every room any of its genres belongs to
export const ROOM_GENRES = { nursery: ['Ani'], basement: ['Hor'], garage: ['Act', 'Adv', 'War', 'Wes'], study: ['SF', 'Fan'],
  attic: ['Mys', 'Dra', 'Doc', 'His'], bedroom: ['Rom'], living: ['Thr', 'Cri'], kitchen: ['Com'] }
const oneRoom = (f, r) => r === 'mirror' ? f.rw : f.g === r
const everyGenre = (f, r) => r === 'mirror' ? f.rw : f.gs.some(g => ROOM_GENRES[r].includes(g)) || f.g === r
export function insight(id, all, yearMode, member = oneRoom) {
  const inRoom = r => all.filter(f => member(f, r))
  const L = inRoom(id), R = L.filter(f => f.r != null)
  if (L.length < 4) return null
  // a room under SMALL films never gets a superlative, and its shares are given as counts (5 of 8, not 63%)
  const small = L.length < SMALL
  const others = ROOMS.map(r => r.id).filter(r => r !== 'mirror' && inRoom(r).length >= 4)
  const top = (fn, hi = true) => { if (small) return false; const v = others.map(r => fn(inRoom(r))); return hi ? fn(L) >= Math.max(...v) : fn(L) <= Math.min(...v) }
  // only years the diary covers from the start (2022 begins in October); the last one is marked 'so far' if it has no December yet
  const years = [...new Set(all.map(f => f.d.slice(0, 4)))].sort().filter(y => all.some(f => f.d.startsWith(y) && f.d.slice(5, 7) <= '03'))
  const label = y => y === years.at(-1) && !all.some(f => f.d.startsWith(y + '-12')) ? `${y} so far` : y
  const where = id === 'mirror' ? 'was a rewatch' : 'was in here'
  const inY = y => L.filter(f => f.d.startsWith(y)).length, allY = y => all.filter(f => f.d.startsWith(y)).length
  const share = y => inY(y) / allY(y)
  const houseAvg = mean(all.filter(f => f.r != null).map(f => f.r))
  const films = n => `${n} ${n === 1 ? 'film' : 'films'}`
  const hint = small ? ' Few films, so a hint, not a pattern.' : ''
  let kind = INSIGHT[id]
  if (yearMode && (kind === 'trend' || kind === 'peak')) kind = 'avg'
  if (kind === 'trend' && years.length > 1) {
    const a = years[0], b = years.at(-1)
    return { kind, key: `${pct(share(a))} → ${pct(share(b))}`, dir: Math.sign(share(b) - share(a)), text: `In ${label(a)}, ${pct(share(a))} of everything they watched ${where}; in ${label(b)}, ${pct(share(b))}.`,
      note: `95% ranges ${span(wilson(inY(a), allY(a)))} of ${films(allY(a))} and ${span(wilson(inY(b), allY(b)))} of ${films(allY(b))}` }
  }
  if (kind === 'peak' && years.length > 1) {
    const y = [...years].sort((a, b) => share(b) - share(a))[0]
    return { kind, key: `${label(y)} (${pct(share(y))})`, dir: y, text: `Busiest in ${label(y)}, when ${pct(share(y))} of everything they watched ${where}.`,
      note: `${inY(y)} of ${films(allY(y))} that year · 95% range ${span(wilson(inY(y), allY(y)))}` }
  }
  if (kind === 'company' || kind === 'alone') {
    const k = kind === 'company' ? L.filter(social).length : L.filter(f => !social(f)).length
    const houseK = kind === 'company' ? all.filter(social).length : all.filter(f => !social(f)).length
    const what = kind === 'company' ? 'watched with someone' : 'watched alone'
    const best = kind === 'company' ? top(l => l.filter(social).length / l.length) : top(l => l.filter(social).length / l.length, false)
    const sup = best ? (kind === 'company' ? ', the most of any room' : ', more than in any other room') : ''
    return { kind, key: `${pct(k / L.length)}${sup ? ', most' : ''}`, dir: Math.sign(k / L.length - houseK / all.length), sup: !!sup, mag: k / L.length - houseK / all.length, text: `${small ? `${k} of ${L.length}` : pct(k / L.length)} ${what}${sup}; across the house it is ${pct(houseK / all.length)}.${hint}`,
      note: `95% range ${span(wilson(k, L.length))} · ${films(L.length)}` }
  }
  if (kind === 'gap' && R.length) {
    const d = R.filter(f => f.avg).map(f => f.r - f.avg), c = ci(d)
    const harsh = c.d < 0 && top(l => mean(l.filter(f => f.r != null && f.avg).map(f => f.r - f.avg)), false)
    return { kind, key: `${signed(c.d)}★${harsh ? ', harshest' : ''}`, dir: Math.sign(c.d), sup: harsh, mag: c.d, text: `Rated ${Math.abs(c.d).toFixed(1)} stars ${c.d < 0 ? 'below' : 'above'} everyone else on average${harsh ? ', the harshest room in the house' : ''}.${hint}`,
      note: `95% range ${signed(c.lo)} to ${signed(c.hi)} stars · ${films(d.length)} with a Letterboxd average` }
  }
  if (kind === 'floor' && R.length) {
    const lo = Math.min(...R.map(f => f.r))
    return { kind, key: `lowest ${lo}★`, dir: lo >= 2.5, text: `Not one film in here got less than ${lo % 1 ? lo : lo.toFixed(0)} stars.${hint}`,
      note: `all ${films(R.length)} rated · in the rest of the house ${all.filter(f => f.r != null && f.r < lo && !L.includes(f)).length} films got less` }
  }
  if (kind === 'age') {
    const a = L.map(f => +f.d.slice(0, 4) - f.y), c = ci(a, null, { stat: median })
    const old = top(l => median(l.map(f => +f.d.slice(0, 4) - f.y)))
    return { kind, key: `${c.d} years${old ? ', oldest' : ''}`, dir: true, sup: old, mag: c.d, text: `The films are typically ${c.d} years old when watched${old ? ', the oldest in the house' : ''}.${hint}`,
      note: `median · 95% range ${c.lo} to ${c.hi} years · ${median(all.map(f => +f.d.slice(0, 4) - f.y))} across the house` }
  }
  if (!R.length) return null
  const c = ci(R.map(f => f.r)), d = c.d - houseAvg
  return { kind: 'avg', key: `${c.d.toFixed(1)}★ (${signed(d)})`, dir: Math.sign(d), mag: d, text: `${c.d.toFixed(1)} stars on average, ${Math.abs(d).toFixed(1)} ${d >= 0 ? 'above' : 'below'} the house ${yearMode ? `in ${yearMode}` : 'as a whole'}.${hint}`,
    note: `95% range ${(c.lo - houseAvg >= 0 ? '+' : '−') + Math.abs(c.lo - houseAvg).toFixed(1)} to ${(c.hi - houseAvg >= 0 ? '+' : '−') + Math.abs(c.hi - houseAvg).toFixed(1)} against the house · ${films(R.length)} rated` }
}

// the quiz before a room: every room gets one question, computed from the diary (never typed in). Its first choice is
// the rating: higher or lower than the rest of the diary, asked only when the gap is clear (0.2 stars or more). A room
// without a clear gap gets the share question instead: bigger or smaller than an even share of the diary (1 of the 8
// genre rooms). `truth` is the answer ('higher' or 'lower'), `labels` are the two buttons, `reveal` is what the page says.
// each room has its own question about its own films. The question is typed here; the answer is computed from the data
// by `measure`, which returns { yes, reveal } (or null when there is nothing to measure).
const pc = x => `${Math.round(x * 100)}%`
const ROOM_QUIZ = {
  living: { q: 'Do they rate their living-room films above the Letterboxd average?', measure: L => {
    const d = L.filter(f => f.r != null && f.avg).map(f => f.r - f.avg)
    if (!d.length) return null
    const m = mean(d)
    return { yes: m > 0, reveal: `On average ${Math.abs(m).toFixed(1)} stars ${m > 0 ? 'above' : 'below'} the Letterboxd average, over ${d.length} rated films.` }
  } },
  kitchen: { q: 'Are more than half the kitchen films from 2025 or later?', measure: L => {
    const recent = L.filter(f => f.d >= '2025-01-01').length
    return { yes: recent / L.length > 0.5, reveal: `${recent} of ${L.length} kitchen films, ${pc(recent / L.length)}, are from 2025 or later.` }
  } },
  basement: { q: 'Is the basement a fifth of the whole diary, or more?', measure: (L, all) => ({
    yes: L.length / all.length >= 0.2, reveal: `${L.length} of ${all.length} films, ${pc(L.length / all.length)}.` }) },
  garage: { q: 'Does one garage film in four get fewer than three stars?', measure: L => {
    const rated = L.filter(f => f.r != null)
    if (!rated.length) return null
    const low = rated.filter(f => f.r < 3).length
    return { yes: low / rated.length > 0.25, reveal: `${low} of ${rated.length} rated garage films, ${pc(low / rated.length)}, got under three stars.` }
  } },
  bedroom: { q: 'Do they watch their romances mostly at weekends?', measure: L => {
    const weekend = L.filter(f => { const day = new Date(f.d + 'T12:00:00').getDay(); return day === 0 || day === 6 }).length
    return { yes: weekend / L.length > 0.5, reveal: `${weekend} of ${L.length} romances were watched on a Saturday or Sunday, ${pc(weekend / L.length)}.` }
  } },
  study: { q: 'Are more than a quarter of the study films from before 2010?', measure: L => {
    const old = L.filter(f => f.y < 2010).length
    return { yes: old / L.length > 0.25, reveal: `${old} of ${L.length} study films, ${pc(old / L.length)}, came out before 2010.` }
  } },
  nursery: { q: 'Does almost half the nursery have five stars?', measure: L => {
    const rated = L.filter(f => f.r != null)
    if (!rated.length) return null
    const five = rated.filter(f => f.r === 5).length
    return { yes: five / rated.length >= 0.4, reveal: `${five} of ${rated.length} rated nursery films have five stars, ${pc(five / rated.length)}.` }
  } },
  mirror: { q: 'Do they go back to more than one film in five?', measure: (L, all) => {
    const rw = all.filter(f => f.rw).length
    return { yes: rw / all.length > 0.2, reveal: `${rw} of ${all.length} films are rewatches, ${pc(rw / all.length)}.` }
  } },
  attic: { q: 'Is a third of the attic five stars?', measure: L => {
    const rated = L.filter(f => f.r != null)
    if (!rated.length) return null
    const five = rated.filter(f => f.r === 5).length
    return { yes: five / rated.length >= 1 / 3, reveal: `${five} of ${rated.length} rated attic films, ${pc(five / rated.length)}, have five stars.` }
  } },
}

export function guessFor(id, all) {
  const Q = ROOM_QUIZ[id]
  const inRoom = f => id === 'mirror' ? f.rw : f.g === id
  const L = all.filter(inRoom)
  if (!Q || !all.length || !L.length) return null
  const m = Q.measure(L, all)
  if (!m) return null
  const hint = L.length < SMALL ? ' Few films, so a hint, not a pattern.' : ''
  return { kind: 'room', q: Q.q, truth: m.yes ? 'higher' : 'lower', labels: { higher: 'Yes', lower: 'No' }, reveal: m.reveal + hint }
}

// the quiz before every other scene (the hall calendar, the workshop, the screening room, the balcony and the four
// stops outside). Each is a yes/no question the diary can answer, computed here, never typed in. `truth` is 'higher' for
// yes, 'lower' for no. `all` is the films the page is showing (the year picked, or every film).
export const SCENE_QUIZ = ['calendar', 'workshop', 'cinema', 'balcony', 'pool', 'sky', 'tree', 'garden']
const yesNo = (q, yes, reveal, title) => ({ kind: 'scene', title, q, truth: yes ? 'higher' : 'lower', labels: { higher: 'Yes', lower: 'No' }, reveal })
export function sceneQuiz(id, all) {
  const n = all.length
  if (!n) return null
  const pc = x => `${Math.round(x * 100)}%`
  if (id === 'calendar') {
    const months = new Set(all.map(f => f.d.slice(0, 7)))
    const first = all.map(f => f.d).sort()[0], last = all.map(f => f.d).sort().at(-1)
    const span = (Number(last.slice(0, 4)) - Number(first.slice(0, 4))) * 12 + Number(last.slice(5, 7)) - Number(first.slice(5, 7)) + 1
    const gap = span - months.size
    return yesNo('Did they ever go a whole month without logging a film?', gap > 0, `${gap} of the ${span} months between the first film and the last had none logged.`, 'The hall calendar')
  }
  if (id === 'workshop') {
    const rated = new Set(all.filter(f => f.r != null).map(f => f.t + '|' + f.y))
    const open = all.filter(f => f.r == null && !rated.has(f.t + '|' + f.y)).length
    return yesNo('Do one film in ten leave the workshop with no stars at all?', open / n > 0.1, `${open} of ${n} films never got their stars, ${pc(open / n)}.`, 'The workshop')
  }
  if (id === 'cinema') {
    const c = all.filter(f => f.tags.includes('cinema')).length
    return yesNo('Do they mostly watch films in a cinema, the red seats, rather than at home?', c / n > 0.5, `${c} of ${n} films were seen in a cinema, ${pc(c / n)}. The rest were at home.`, 'The screening room')
  }
  if (id === 'balcony') {
    const countries = new Set(all.flatMap(f => f.cs ?? [])).size
    return yesNo('Has their diary been to more than ten countries?', countries > 10, `The films were made in ${countries} countries.`, 'The balcony')
  }
  if (id === 'pool') {
    const d = all.filter(f => f.r != null && f.avg).map(f => f.r - f.avg)
    const m = d.reduce((s, x) => s + x, 0) / Math.max(1, d.length)
    return yesNo('Do they dive in generously: higher stars than the Letterboxd crowd, on average?', m > 0, `On average ${Math.abs(m).toFixed(1)} stars ${m > 0 ? 'above' : 'below'} the Letterboxd average, over ${d.length} rated films.`, 'The pool')
  }
  if (id === 'sky') {
    const people = sky.people ?? []
    const directors = people.filter(p => p.role === 'd').length
    return yesNo('Are more than one in ten of the people in the sky directors?', directors / people.length > 0.1, `${directors} of the ${people.length} people in the sky directed their films, ${pc(directors / people.length)}. The rest acted in them.`, 'The sky')
  }
  if (id === 'tree') {
    const y4 = all.filter(f => f.d.startsWith('2024')).length, y5 = all.filter(f => f.d.startsWith('2025')).length
    return yesNo('Did they watch more in 2024 than in 2025? Are the branches still growing?', y4 > y5, `${y4} films in 2024, ${y5} in 2025.`, 'The tree')
  }
  if (id === 'garden') {
    const w = watchlist.length
    return yesNo('Is the to-watch pile taller than the diary itself?', w > n, `${w} films are waiting on the watchlist. The diary has ${n} entries.`, 'The garden')
  }
  return null
}

// does each room's finding survive a different way of sorting films into rooms? `holds` compares the direction of the
// claim (up or down, above or below the house) and any superlative the room makes, not the exact number; a claim that
// keeps its direction but loses more than half its size is 'weaker'
export function robustness(all) {
  return ROOMS.map(r => {
    const a = insight(r.id, all, false), b = insight(r.id, all, false, everyGenre)
    if (!a || !b) return null
    return { r, kind: a.kind, a, b, one: a.key, every: b.key, n1: all.filter(f => oneRoom(f, r.id)).length, n2: all.filter(f => everyGenre(f, r.id)).length, holds: a.dir !== b.dir || (a.sup && !b.sup) ? 'no' : a.mag != null && Math.abs(b.mag) < Math.abs(a.mag) / 2 ? 'weaker' : 'yes' }
  }).filter(Boolean)
}

// the black-screen findings for the two rooms that are not genres. Same shape as insight(): { kind, text, note }
export const uniqueFilms = all => [...new Map(all.filter(f => f.cs?.length).map(f => [f.t + '|' + f.y, f])).values()]
export function sceneInsight(id, all, yearMode) {
  const years = [...new Set(all.map(f => f.d.slice(0, 4)))].sort().filter(y => all.some(f => f.d.startsWith(y) && f.d.slice(5, 7) <= '03'))
  const label = y => y === years.at(-1) && !all.some(f => f.d.startsWith(y + '-12')) ? `${y} so far` : y
  const inY = y => all.filter(f => f.d.startsWith(y))
  const span = w => `${Math.round(w.lo * 100)}–${Math.round(w.hi * 100)}%`
  if (id === 'workshop') {
    // unfinished: logged but never rated, and not rated in another entry either
    const rated = new Set(films.filter(f => f.r != null).map(f => f.t + '|' + f.y))
    const open = l => l.filter(f => f.r == null && !rated.has(f.t + '|' + f.y))
    if (yearMode) { const n = open(all).length; return { kind: 'workshop', text: `${n} of ${all.length} films in ${yearMode} never got their stars.`, note: `95% range ${span(wilson(n, all.length))}` } }
    const a = years[0], b = years.at(-1), na = open(inY(a)).length, nb = open(inY(b)).length
    return { kind: 'workshop', text: `In ${label(a)}, ${na} of ${inY(a).length} films never got their stars; in ${label(b)}, ${nb} of ${inY(b).length}. They leave less unfinished now.`,
      note: `95% ranges ${span(wilson(na, inY(a).length))} and ${span(wilson(nb, inY(b).length))} · ${open(all).length} unfinished films in all` }
  }
  if (id === 'cinema') {
    const withO = l => l.filter(social).length, cin = l => l.filter(f => f.tags.includes('cinema')).length
    if (yearMode) return { kind: 'cinema', text: `In ${yearMode}, ${withO(all)} of ${all.length} films were watched with someone, ${cin(all)} at the cinema.`, note: `95% range ${span(wilson(withO(all), all.length))} with someone` }
    const alone = years.filter(y => withO(inY(y)) === 0), peak = [...years].sort((x, y) => withO(inY(y)) / inY(y).length - withO(inY(x)) / inY(x).length)[0]
    return { kind: 'cinema', text: `${alone.length ? `Until ${+alone.at(-1) + 1}, every film was watched alone. ` : ''}In ${label(peak)}, ${withO(inY(peak))} of ${inY(peak).length} were watched with someone.`,
      note: `95% range ${span(wilson(withO(inY(peak)), inY(peak).length))} · cinema visits: ${years.map(y => `${cin(inY(y))} in ${label(y)}`).join(', ')}` }
  }
  if (id === 'tree') {
    // films per calendar month, averaged over the years that month is fully in the diary (the first and the last
    // month are partial, so they are left out)
    const ds = all.map(f => f.d).sort(), first = ds[0].slice(0, 7), last = ds.at(-1).slice(0, 7)
    const ym = []; for (let [yy, mm] = first.split('-').map(Number); `${yy}-${String(mm).padStart(2, '0')}` <= last; mm === 12 ? (mm = 1, yy++) : mm++) ym.push(`${yy}-${String(mm).padStart(2, '0')}`)
    const full = ym.slice(1, -1), cnt = k => all.filter(f => f.d.startsWith(k)).length
    const NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    if (yearMode) {
      // only the months the diary covers that year (2022 starts in October, the last year is not over)
      const m0 = +first.slice(5), m1 = +last.slice(5)
      const by = NAMES.map((n, i) => [n, all.filter(f => +f.d.slice(5, 7) === i + 1).length]).filter((x, i) => i + 1 >= m0 && i + 1 <= m1)
      const hi = [...by].sort((a, b) => b[1] - a[1])[0], lo = [...by].sort((a, b) => a[1] - b[1])[0]
      return { kind: 'tree', text: `In ${yearMode}, the busiest month was ${hi[0]} (${hi[1]} ${hi[1] === 1 ? 'film' : 'films'}), the quietest ${lo[0]} (${lo[1]}).`, note: `${all.length} films in ${yearMode}` }
    }
    const of = ms => full.filter(k => ms.includes(+k.slice(5))).map(cnt)
    const spring = of([2, 3, 4, 5]), summer = of([7, 8, 9]), c = ci(summer, spring)
    const jan = full.filter(k => k.endsWith('-01')).map(k => [k.slice(0, 4), cnt(k)]), janTop = [...jan].sort((a, b) => b[1] - a[1])[0]
    return { kind: 'tree', text: `Spring is their quiet season: about ${Math.round(mean(spring))} films a month from February to May, against ${Math.round(mean(summer))} from July to September. January looks busiest, but only because of one: ${janTop[1]} films in January ${janTop[0]}.`,
      note: `per month, averaged over the full months in the diary · difference ${c.d >= 0 ? '+' : '−'}${Math.abs(c.d).toFixed(1)} films a month · 95% range ${c.lo >= 0 ? '+' : '−'}${Math.abs(c.lo).toFixed(1)} to ${c.hi >= 0 ? '+' : '−'}${Math.abs(c.hi).toFixed(1)} · Januaries: ${jan.map(x => x[1]).join(', ')}` }
  }
  if (id === 'balcony') {
    // where the films were made: American films against everything else (co-productions with the USA count as American)
    // each film once, as on the balcony itself (a rewatch is the same film); its latest rating
    const U = [...new Map(all.filter(f => f.cs?.length).map(f => [f.t + '|' + f.y, f])).values()]
    const L = U.filter(f => f.r != null), us = L.filter(f => f.cs.includes('USA')).map(f => f.r), rest = L.filter(f => !f.cs.includes('USA')).map(f => f.r)
    const n = U.length, nUS = U.filter(f => f.cs.includes('USA')).length
    if (us.length < 4 || rest.length < 4) return { kind: 'balcony', text: `${nUS} of ${n} films${yearMode ? ` in ${yearMode}` : ''} were made in the USA.`, note: `95% range ${span(wilson(nUS, n))}` }
    const c = ci(rest, us), more = c.d >= 0
    return { kind: 'balcony', text: `${Math.round(nUS / n * 100)}% of their films${yearMode ? ` in ${yearMode}` : ''} were made in the USA, ${more ? `but the films from everywhere else get more stars: ${mean(rest).toFixed(1)} on average, against ${mean(us).toFixed(1)}` : `and those get more stars: ${mean(us).toFixed(1)} on average, against ${mean(rest).toFixed(1)} for the rest`}.`,
      note: `difference ${c.d >= 0 ? '+' : '−'}${Math.abs(c.d).toFixed(2)} · 95% range ${c.lo >= 0 ? '+' : '−'}${Math.abs(c.lo).toFixed(2)} to ${c.hi >= 0 ? '+' : '−'}${Math.abs(c.hi).toFixed(2)} · ${rest.length} and ${us.length} rated films · co-productions with the USA count as American` }
  }
  return null
}

// the robustness result in words, one plain sentence per room: "X, or Y counted the other way"
export function robustSay(x) {
  const v = x.holds === 'yes', a = x.a, b = x.b
  const strip = k => k.replace(/, \w+$/, '')
  const or = (p, q, then = '') => p === q ? `${p}${then} either way` : `${p}${then}, or ${q} counted the other way`
  if (x.kind === 'trend') { const [p0, p1] = a.key.split(' → '), [q0, q1] = b.key.split(' → ')
    return `${v ? 'Still falling' : 'No longer falling'}: from ${p0} to ${p1}${a.key === b.key ? ' either way' : `, or from ${q0} to ${q1} counted the other way`}.` }
  if (x.kind === 'peak') { const y = a.dir, p = a.key.match(/\((.*)\)/)[1], q = b.key.match(/\((.*)\)/)[1]
    return v ? `Still busiest in ${y}: ${or(p, q, ' of everything they watched')}.` : `Busiest in ${b.dir} instead of ${y}.` }
  if (x.kind === 'company') return `${v ? 'Still' : 'No longer'} watched with someone more than the house: ${or(strip(a.key), strip(b.key))}.`
  if (x.kind === 'alone') return `${v ? 'Still' : 'No longer'} watched alone more than the house: ${or(strip(a.key), strip(b.key))}.`
  if (x.kind === 'gap') return `${b.sup ? 'Still the harshest room' : 'No longer the harshest room'}: ${or(strip(a.key), strip(b.key), ' against everyone else')}.`
  if (x.kind === 'floor') return `${v ? 'Still nothing' : 'Now films'} under ${a.key.replace('lowest ', '')}, even with ${x.n2} films instead of ${x.n1}.`
  if (x.kind === 'age') return `${b.sup ? 'Still the oldest films in the house' : 'No longer the oldest films'}: typically ${or(strip(a.key), strip(b.key), ' old')}.`
  const sg = m => (m >= 0 ? '+' : '−') + Math.abs(m).toFixed(1) + '★'
  return x.holds === 'weaker' ? `Its lead over the house mostly disappears: ${sg(a.mag)}, but only ${sg(b.mag)} counted the other way.` : `${v ? 'Still' : 'No longer'} above the house: ${or(sg(a.mag), sg(b.mag))}.`
}
// a film that shows the sorting problem: several genres, several possible rooms, one room on the wall
export function exampleFilm(all) {
  const rooms = f => Object.keys(ROOM_GENRES).filter(r => f.gs.some(g => ROOM_GENRES[r].includes(g)))
  return all.find(f => f.t === 'Fallen Angels') ?? [...all].sort((x, y) => rooms(y).length - rooms(x).length)[0]
}
