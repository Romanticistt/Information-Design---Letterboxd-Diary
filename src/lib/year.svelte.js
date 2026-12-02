// The year you picked from the tapes on the doorstep. The page always starts on every year ('all');
// a single year filters the rooms, windows, pool, balcony, tree, calendar and garden. Sky and findings stay all-years.
import { films, watchlist, poolPicks } from './rooms.js'

export const YEARS = [...new Set(films.map(f => f.d.slice(0, 4)))].sort()
export const sel = $state({ year: 'all' })

export const inYear = d => sel.year === 'all' || (d ?? '').startsWith(sel.year)
export const yFilms = () => sel.year === 'all' ? films : films.filter(f => inYear(f.d))
export const yFilmsIn = id => yFilms().filter(f => id === 'mirror' ? f.rw : f.g === id)
export const yPool = () => poolPicks().filter(f => inYear(f.d))
export const yWatchlist = () => sel.year === 'all' ? watchlist : watchlist.filter(w => inYear(w.d))
export const yearLabel = () => sel.year === 'all' ? 'all years' : sel.year
// 2022 starts in October (first diary entry), the current year is not over yet
export const yearNote = () => sel.year === '2022' ? 'from October' : sel.year === YEARS.at(-1) ? 'so far' : ''
