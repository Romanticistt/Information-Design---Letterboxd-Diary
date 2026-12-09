// Which scene quizzes the visitor has already answered (or skipped). Kept in this browser only, so a question is asked
// once: after that the walk goes straight through that scene.
const KEY = 'house-of-genres-quizzed'
function load() {
  try { return new Set(JSON.parse(localStorage.getItem(KEY) ?? '[]')) } catch { return new Set() }
}
export const quizzed = $state({ ids: load() })
export const hasQuizzed = id => quizzed.ids.has(id)
export function markQuizzed(id) {
  if (quizzed.ids.has(id)) return
  const next = new Set(quizzed.ids).add(id)
  quizzed.ids = next
  try { localStorage.setItem(KEY, JSON.stringify([...next])) } catch { /* private mode: asked again next visit */ }
}
