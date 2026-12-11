// Which scene quizzes the visitor has already answered (or skipped) during this visit, and what they answered. Kept in
// memory only, so a reload brings the questions back; within one visit a question is asked once.
export const quizzed = $state({ ids: new Map() })
export const hasQuizzed = id => quizzed.ids.has(id)
export const answerOf = id => quizzed.ids.get(id) ?? null
export function markQuizzed(id, answer) {
  if (quizzed.ids.has(id)) return
  const next = new Map(quizzed.ids)
  next.set(id, answer)
  quizzed.ids = next
}
