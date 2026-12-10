// Which scene quizzes the visitor has already answered (or skipped) during this visit. Kept in memory only, so a
// reload brings the questions back; within one visit a question is asked once.
export const quizzed = $state({ ids: new Set() })
export const hasQuizzed = id => quizzed.ids.has(id)
export function markQuizzed(id) {
  if (quizzed.ids.has(id)) return
  quizzed.ids = new Set(quizzed.ids).add(id)
}
