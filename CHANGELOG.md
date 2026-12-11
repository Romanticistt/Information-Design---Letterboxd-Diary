# Changelog

Numbered like the project diary (the last row there is #190). Each change lists what it did and how to undo it.
Every change also has a git tag: `before-map-change` is the state before #191, `after-map-change` the state after it.

| # | Change | Undo |
|---|--------|------|
| 191 | **House plan, short rooms, guess and taps.** The house plan opens from the bottom-left button (from the hall calendar on) and reaches every room and outside stop from any point. Rooms are the same short length (60 vh black card with the guess, then 100 vh of wall): about 1,100 vh less walking across the nine rooms, roughly 11 screens. Each room asks one higher-or-lower guess about its average, when the gap is at least 0.2 stars. "I have seen this too" on any film, kept in the browser only. The end card says how many films the visitor has seen too and which room their taps lean toward. Nothing merged: the pool, sky, tree and garden are as before. | `git checkout before-map-change -- .` then delete the new files (`src/lib/HouseMap.svelte`, `src/lib/seen.svelte.js`, `src/lib/You.svelte`, `tests/house.test.js`) |
| 192 | Plan as a scene after the hall; links to other rooms inside each room. (Later removed in favour of the menu.) | `git revert 1d17ad8` |
| 193 | DVD menu after the tape: every scene, Start, and a film picker. Quiz gate before each room; the walk holds until it is answered, also on jumps. Plan and links removed. | `git revert 4f5f071` |
| 194 | Quiz before every scene (hall calendar, workshop, screening room, balcony, outside stops). "Where next?" card at the end of each scene. | `git revert cfd739e` |
| 195 | Quizzes asked once; leave prompt after a scene; scene pictures on the menu; the menu says a film can be marked as seen from its wall. | `git revert b49025b` |
| 196 | Menu on one screen (search beside Start); quiz stays until Go in; leave prompt stays until chosen. | `git revert 14be6d1` |
| 197 | Top bar sits above a question; a jump from the index closes an unanswered question (it comes back later). | `git revert 64f59eb` |
| 198 | Go outside on the leave prompt goes to "Every light is on." | `git revert 4388864` |
| 199 | Answered questions and film marks reset on reload (kept in memory for the visit). | `git revert 439cdc6` |
| 200 | Visitor's card follows "The house remembers."; zero case reads "no films in common yet". | `git revert 439cdc6` |
| 201 | Leave prompt: a slim bar along the bottom, shown on the last screen of the room being left, gone when the next door opens. | `git revert 50f1b10` |
| 202 | Rewind button uses the same jump as the index, so questions do not block it. | `git revert e52fa7c` |
| 203 | More fun guess questions: named rooms, livelier scene wording. | `git revert e47071a` |
| 204 | Each room asks in its own words; the calendar's question comes before the calendar. | `git revert 600846a` |
| 205 | Every room and scene has its own question; the calendar asks about months with no films. | `git revert 5d915a3` |
| 206 | Workshop, screening room and balcony: Go in enters the room; the leave bar waits for the scene. | `git revert 549e9e9` |
| 207 | A room's info card is its answer screen: verdict, what was said, the reveal, then the finding. | `git revert 18b4235` |
| 208 | Doorway questions wait for their doors; outside questions come up as each scene starts. | `git revert c4883a5` |
| 209 | Doorway answers on their info cards; sky question changed (directors among the people in the sky) and timed after the tilt up. | `git revert 7520186` |
| 210 | Tree question after the tilt down; garden question once the garden has come in. | `git revert 3e8e279` |
| 211 | Reviews published: src/data.json has the review texts (257 of 287 films), with friends' names censored. | `git revert 2ff83ce` |
