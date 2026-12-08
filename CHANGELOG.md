# Changelog

Numbered like the project diary (the last row there is #190). Each change lists what it did and how to undo it.
Every change also has a git tag: `before-map-change` is the state before #191, `after-map-change` the state after it.

| # | Change | Undo |
|---|--------|------|
| 192 | **House plan as a scene.** The plan is now a scene of the walk right after the hall calendar, the house drawn floor by floor with each room a tile, instead of a floating button. | `git revert` of this commit brings back the button version |
| 191 | **House plan, short rooms, guess and taps.** The house plan opens from the bottom-left button (from the hall calendar on) and reaches every room and outside stop from any point. Rooms are the same short length (60 vh black card with the guess, then 100 vh of wall): about 1,100 vh less walking across the nine rooms, roughly 11 screens. Each room asks one higher-or-lower guess about its average, when the gap is at least 0.2 stars. "I have seen this too" on any film, kept in the browser only. The end card says how many films the visitor has seen too and which room their taps lean toward. Nothing merged: the pool, sky, tree and garden are as before. | `git checkout before-map-change -- .` then delete the new files (`src/lib/HouseMap.svelte`, `src/lib/seen.svelte.js`, `src/lib/You.svelte`, `tests/house.test.js`) |
