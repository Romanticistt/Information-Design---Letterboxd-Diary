<script>
  import Facade from './lib/Facade.svelte'
  import Tape from './lib/Tape.svelte'
  import Room from './lib/Room.svelte'
  import Letter from './lib/Letter.svelte'
  import Garden from './lib/Garden.svelte'
  import Road from './lib/Road.svelte'
  import Pool from './lib/Pool.svelte'
  import night from './art/night.webp'
  import pinkwall from './art/pinkwall.webp'
  import bluesky from './art/bluesky.webp'
  import tex from './art/texture.webp'
  import Filters from './lib/Filters.svelte'
  import TapeBar from './lib/TapeBar.svelte'
  import Intertitle from './lib/Intertitle.svelte'
  import Closet from './lib/Closet.svelte'
  import { seek, tape } from './lib/tape.svelte.js'
  import DvdMenu from './lib/DvdMenu.svelte'
  import { untrack } from 'svelte'
  import { roomPhase, CARD, DOOR } from './lib/walk.js'
  import You from './lib/You.svelte'
  import { chapters } from './lib/chapters.js'
  import { HEIGHT, ROOM, roomSection, OUT, OUTSIDE, STOP, ENTER, CREDITS, seg, inOut } from './lib/timeline.js'
  import Findings from './lib/Findings.svelte'
  import View from './lib/View.svelte'
  import Sky from './lib/Sky.svelte'
  import Tree from './lib/Tree.svelte'
  import Calendar from './lib/Calendar.svelte'
  import Cinema from './lib/Cinema.svelte'
  import Workshop from './lib/Workshop.svelte'
  import Enter from './lib/Enter.svelte'
  import { sel, YEARS, yWatchlist, yFilms } from './lib/year.svelte.js'
  import { ROOMS, films, pile, watchlist, clamp, stats, sceneInsight, uniqueFilms, guessFor, sceneQuiz, SCENE_QUIZ } from './lib/rooms.js'
  import Quiz from './lib/Quiz.svelte'
  import LeavePrompt from './lib/LeavePrompt.svelte'
  import { hasQuizzed, markQuizzed, answerOf } from './lib/quizzed.svelte.js'

  let y = $state(0), vh = $state(800), vw = $state(1200), hw = $state(820)
  let open = $state(null)
  let mx = $state(0), my = $state(0)
  const calm = typeof matchMedia !== 'undefined' && (matchMedia('(prefers-reduced-motion: reduce)').matches || !matchMedia('(pointer: fine)').matches)
  function look(e) { if (!calm) { mx = e.clientX / vw * 2 - 1; my = e.clientY / vh * 2 - 1 } }
  const els = $state({})

  // section positions are measured once (and on resize), not on every scroll frame
  let off = $state({})
  function measure() {
    const o = {}
    for (const [k, el] of Object.entries(els)) if (el) o[k] = [el.offsetTop, el.offsetHeight]
    off = o
  }
  $effect(() => { vw; vh; measure(); document.fonts?.ready.then(measure) })
  const prog = k => off[k] ? clamp((y - off[k][0]) / Math.max(1, off[k][1] - vh)) : 0
  const at = (k, f) => off[k] ? off[k][0] + (off[k][1] - vh) * f : 0
  // every scene length and every moment of the outside walk lives in lib/timeline.js
  // the painted relief every inside scene is overlaid with (app.css)
  $effect(() => { document.documentElement.style.setProperty('--tex', `url(${tex})`) })
  const V = x => x / OUT
  // stairs whenever the walk changes floor
  const stairsFor = i => i === 0 ? 'flat' : ROOMS[i].floor > ROOMS[i - 1].floor ? 'up' : ROOMS[i].floor < ROOMS[i - 1].floor ? 'down' : 'flat'
  // every room has a black intertitle with its finding after the door opens (lib/walk.js)
  // every room is the same short length (lib/timeline.js ROOM): its black card with the guess, then one screen of wall
  const roomH = () => roomSection()
  const isRoom = id => ROOMS.some(r => r.id === id)
  // the workshop's count: logged but never rated, and not rated in another entry either
  const unfinished = $derived.by(() => { const r = new Set(films.filter(f => f.r != null).map(f => f.t + '|' + f.y)); return yFilms().filter(f => f.r == null && !r.has(f.t + '|' + f.y)).length })
  // the prologue chapter starts where the undated films come in on the doorstep
  const pileTop = () => at('tape', 0.5)
  const balc = $derived(off.balcony ? roomPhase(y - off.balcony[0], off.balcony[1], vh, CARD, 0, 0) : { room: 0, card: 0 })
  const phase = id => off[id] ? roomPhase(y - off[id][0], off[id][1], vh, isRoom(id) ? ROOM.card : CARD) : { room: 0, card: 0 }
  // the quiz before every scene (lib/rooms.js guessFor and sceneQuiz). A quiz is a stretch of the walk that starts at the
  // scene's entry: the scroll is held there until the visitor answers. A room's entry is the start of its black card.
  const cardOf = id => { const c = ROOM.card / 100 * vh, r = Math.max(1, off[id][1] - c - vh); return { s: off[id][0] + DOOR * r, c } }
  // the outside stops hold at the same point the tape index jumps to, so a jump lands on the quiz
  // the outside scenes' questions come up as each scene begins (timeline.js OUTSIDE: pool, tilt to the sky, the tree, the garden)
  const OUTENTRY = { pool: 170, sky: 580, tree: 790, garden: 957 }
  const entryOf = id => {
    if (isRoom(id)) return off[id] ? cardOf(id).s : null
    // the hall calendar's question comes a screen before the calendar starts to show, so it is answered first
    if (id === 'calendar') return off.calendar ? off.calendar[0] - vh : null
    // the doorway scenes wait for their door, like the rooms: the hallway gives time to leave or go on
    if (DOORS.includes(id)) return off[id] ? cardOfScene(id).s : null
    if (OUTENTRY[id] != null) return off.outro ? at('outro', V(OUTENTRY[id])) : null
    return off[id] ? off[id][0] : null
  }
  const windowOf = id => isRoom(id) ? ROOM.card / 100 * vh + vh : id === 'calendar' ? 1.5 * vh : 0.5 * vh
  const quizFor = id => isRoom(id) ? guessFor(id, yFilms()) : sceneQuiz(id, yFilms())
  const titleOf = id => isRoom(id) ? `${ROOMS.find(r => r.id === id).name} · ${ROOMS.find(r => r.id === id).genre}` : (CHAPTERS.find(c => c.id === id)?.name ?? '')
  const QUIZ_IDS = ['calendar', ...ROOMS.map(r => r.id), 'workshop', 'cinema', 'balcony', 'pool', 'sky', 'tree', 'garden']
  // the quiz the walk is at now, if any
  // (a 2px allowance: the walk can stop a fraction of a pixel short of the entry, and that still counts as there)
  const activeQuiz = $derived(QUIZ_IDS.find(id => { const e = entryOf(id); return e != null && !hasQuizzed(id) && y >= e - 2 && y < e + windowOf(id) && quizFor(id) }) ?? null)
  let quiz = $state({ id: null, answer: null, passed: false })
  // a new visit to a scene starts its quiz afresh, so every time you enter a scene the question comes up again. An
  // unanswered quiz keeps holding the walk, even if a fast scroll goes past its window: only going back above its entry
  // (or a jump, which is not held) lets it go
  $effect(() => {
    const a = activeQuiz
    untrack(() => {
      if (quiz.id === a) return
      // a quiz on screen stays until the visitor goes in: answering marks it done, which takes it out of the walk's list
      if (quiz.id && !quiz.passed) {
        if (quiz.answer != null) return
        const e = entryOf(quiz.id)
        if (!tape.seeking && (e == null || y >= e - 2)) return
      }
      quiz = { id: a, answer: null, passed: false }
    })
  })
  // hold the walk at the quiz until it is answered. A jump (seek) is not held: it lands on the quiz, and the walk stops there
  $effect(() => {
    const q = quiz.id
    if (!q || tape.seeking || quiz.answer != null) return
    const e = entryOf(q)
    if (e != null && y > e) window.scrollTo({ top: e })
  })
  const quizData = $derived(quiz.id && !quiz.passed ? quizFor(quiz.id) : null)
  function answerQuiz(a) {
    quiz = { ...quiz, answer: a }
    const id = quiz.id
    markQuizzed(id, a)
    // a room's answer is shown on its own info card, so the walk goes straight there (lib/Intertitle.svelte)
    if (isRoom(id) || DOORS.includes(id)) enterScene(id)
  }
  // the info card of a room after its question: the visitor's answer and the computed reveal (null until answered)
  const roomInfo = id => { const a = answerOf(id); const g = a != null ? quizFor(id) : null; return g ? { ...g, answer: a } : null }
  // the walk goes on into the scene: a room's card lifts and the room opens; another scene simply starts
  function enterScene(id = quiz.id) {
    if (!id || quiz.id !== id || quiz.answer == null || quiz.passed) return
    const e = entryOf(id)
    quiz = { ...quiz, passed: true }
    if (e == null) return
    // a room: the card comes up to where its finding is fully readable, and stays there until the visitor scrolls on
    // a scene with a door: its card comes up to where its finding is readable, inside the room (not in front of the door)
    const top = isRoom(id) || DOORS.includes(id) ? cardOfScene(id).s + 0.3 * cardOfScene(id).c : id === 'calendar' ? off.calendar[0] + 0.25 * vh : e + 0.25 * vh
    window.scrollTo({ top, behavior: 'smooth' })
  }
  const gardenTop = $derived(CHAPTERS.find(c => c.id === 'garden')?.top ?? null)
  // "Go outside" from the leave prompt takes the visitor to the house with every light on (fully lit, outside walk)
  const lightsTop = $derived(off.outro ? at('outro', V(52)) : null)
  const menuTop = $derived(off.menu ? off.menu[0] : null)
  // leaving a scene (lib/LeavePrompt.svelte): from the last screen of a scene until the next room's door opens. Shown once
  // per scene left; it is not shown inside a room, and a jump (the index, the menu) clears it
  const SCENES = [...ROOMS.map(r => r.id), 'workshop', 'cinema', 'balcony']
  const DOORS = ['workshop', 'cinema', 'balcony']
  const sceneAt = $derived(SCENES.find(id => off[id] && y >= off[id][0] && y < off[id][0] + off[id][1]) ?? null)
  const nameOf = id => id ? (isRoom(id) ? ROOMS.find(r => r.id === id).name : (CHAPTERS.find(c => c.id === id)?.name ?? '')) : null
  let leftDone = $state(null)
  const leaving = $derived.by(() => {
    for (let i = 0; i < SCENES.length; i++) {
      const id = SCENES[i], o = off[id]
      if (!o) continue
      const end = o[0] + o[1], next = SCENES[i + 1] ?? null
      // the leaving zone ends where the next scene's question starts, so answering that question does not bring it up
      const enterAt = next && off[next] ? entryOf(next) : end + vh
      if (y >= end - vh && y < enterAt && !tape.seeking) return { from: id, to: next && off[next] ? next : null }
    }
    return null
  })
  const leave = $derived(leaving && leaving.from !== leftDone && !activeQuiz ? leaving : null)
  function leaveDone() { leftDone = leaving?.from ?? leftDone }
  // where a room's walk starts: just inside the door, so its guess is on screen (the card is the first fifth of it)
  const roomTop = id => cardOf(id).s
  // the black card of a scene with a door (the rooms, the workshop, the screening room, the balcony); its s is where the card starts
  const cardOfScene = id => {
    if (isRoom(id)) return cardOf(id)
    const c = CARD / 100 * vh, r = Math.max(1, off[id][1] - c - vh)
    return { s: off[id][0] + (id === 'balcony' ? 0 : DOOR) * r, c }
  }

  const current = $derived.by(() => {
    let cur = null
    for (const k of ['calendar', ...ROOMS.map(r => r.id), 'workshop', 'cinema', 'balcony']) if (off[k] && y >= off[k][0] - vh * 0.3 && (!cur || off[k][0] > off[cur][0])) cur = k
    if (off.findings && y >= off.findings[0] - vh * 0.5) return null
    if (off.outro && y >= off.outro[0] - vh * 0.5)
      return y >= at('outro', V(OUTENTRY.garden)) ? 'garden' : y >= at('outro', V(OUTENTRY.tree)) ? 'tree' : y >= at('outro', V(OUTENTRY.sky)) ? 'sky' : y >= at('outro', V(OUTENTRY.pool)) ? 'pool' : null
    return cur
  })

  // where a scene's tape chapter starts: rooms at their card, the scenes with a quiz at their start, the rest at 3/4
  const SCENE_START = ['calendar', 'workshop', 'cinema', 'balcony']
  const topOf = id => id === 'calendar' && off.calendar ? entryOf('calendar') : isRoom(id) && off[id] ? roomTop(id) : DOORS.includes(id) && off[id] ? entryOf(id) : SCENE_START.includes(id) && off[id] ? off[id][0] : off[id] ? at(id, 0.75) : null
  function go(id) {
    const t = topOf(id)
    if (t != null) seek(t)
  }
  // the tape index (lib/chapters.js): where each stop starts. Rooms and attic scenes open at 3/4 of their section, the
  // outside stops at their resting points on the walk
  const OUTSTOP = OUTENTRY
  const CHAPTERS = $derived.by(() => {
    if (!off.calendar || !off.outro || !off.findings) return []
    return chapters(id => id === 'closet' ? (off.closet ? off.closet[0] : null) : id === 'road' ? 0 : id === 'pile' ? pileTop() : id === 'credits' ? off.findings[0] : OUTSTOP[id] ? at('outro', V(OUTSTOP[id])) : topOf(id))
  })
  const chapterId = $derived(current ?? (off.closet && y >= off.closet[0] - vh * 0.5 ? 'closet' : off.findings && y >= off.findings[0] - vh * 0.5 ? 'credits' : off.tape && y >= pileTop() - vh * 0.3 ? 'pile' : 'road'))
  const all = stats(films)
  const ease = t => t * t * (3 - 2 * t)
  // opening: the camera walks into the front door
  const pF = $derived(prog('facade'))
  const dive = $derived(clamp((pF - 0.68) / 0.32))
  // the house sits on top of the end of the road, but only shows once the drive is over
  const facadeOn = $derived(!!off.facade && y >= off.facade[0] - 2)
  // outside: back out from the balcony to the lit house, then the pool, the sky, and the garden last
  const pOut = $derived(prog('outro'))
  // the end titles sit on top of the last screen of the garden and only show once the garden is done
  const pC = $derived(prog('credits'))
  const pA = $derived(prog('again'))
  const creditsOn = $derived(!!off.credits && y >= off.credits[0] - 2)
  // the falling petal starts where the jasmine's bloom is on screen when it lets go
  const fall = $derived(seg(v, OUTSIDE.petal))
  let petal0 = $state({ x: 0, y: 0 })
  $effect(() => {
    if (v < OUTSIDE.petal[0] - 10 || (v > OUTSIDE.petal[0] + 2 && petal0.x)) return
    const r = document.getElementById('jasmine-bloom')?.getBoundingClientRect()
    if (r && r.width) petal0 = { x: r.left + r.width / 2, y: r.top + r.height * 0.8 }
  })
  const v = $derived(pOut * OUT)
  const pull = $derived(ease(seg(v, OUTSIDE.pull)))
  const turn = $derived(ease(seg(v, OUTSIDE.turn)))
  const shrink = $derived(seg(v, OUTSIDE.shrink))
  const poolP = $derived(seg(v, OUTSIDE.pool))
  const poolO = $derived(seg(v, OUTSIDE.poolIn))
  // camera tilts: up from the pool to the sky, then down from the sky to the tree. The scenes move and turn away
  // in perspective (rotateX) instead of fading, so it feels like lifting and lowering your head.
  const tiltUp = $derived(ease(seg(v, OUTSIDE.tiltUp)))
  const tilt = $derived(ease(seg(v, OUTSIDE.tiltDown)))
  const skyP = $derived(seg(v, OUTSIDE.sky))
  const skyO = $derived(tiltUp > 0 && tilt < 1 ? 1 : 0)
  // head angle: 0 = looking ahead, 90 = looking straight up into the sky
  const headAngle = $derived(90 * (tilt > 0 ? 1 - tilt : tiltUp))
  const P = 480
  const FACE = { up: `translateZ(${P}px) rotateX(-90deg) translateZ(${-P}px)` }
  // each face fades out before it passes the eye, so its near edge never cuts through the camera
  const frontFace = $derived(1 - clamp((headAngle - 55) / 15))
  const skyFace = $derived(skyO * clamp((headAngle - 20) / 15))
  const treeO = $derived(tilt > 0 ? 1 - seg(v, OUTSIDE.treeOut) : 0)
  const pG = $derived(0.2 + 0.8 * seg(v, OUTSIDE.garden))
  const gardenO = $derived(seg(v, OUTSIDE.gardenIn))
  // side panels of the turning house: x of the wall in the 1000-wide facade gives its depth from the centre (z)
  const SIDES = [
    { dir: 1, z: (800 - 500) / 1000, y: 250, h: 170, slit: [25, 55] },               // ground floor, balcony side
    { dir: 1, z: (905 - 500) / 1000, y: 150, h: 100, slit: [22, 55] },               // upper floor, balcony side
    { dir: -1, z: (500 - 140) / 1000, y: 250, h: 170, slit: [25, 55], dark: true },  // ground floor, door side
    { dir: -1, z: (500 - 256) / 1000, y: 112, h: 138, slit: [28, 45], dark: true },  // upper floor, door side
  ]
  const houseT = $derived(pull < 1 ? `scale(${4 - 3 * pull})` : `translateY(${-shrink * 8}vh) scale(${1 - shrink * 0.68})`)
  const houseO = $derived(pull < 1 ? '86% 24%' : '50% 0')
</script>

<Filters />
<svelte:window bind:scrollY={y} bind:innerHeight={vh} bind:innerWidth={vw} onpointermove={look} />

<TapeBar {y} {vh} chapters={CHAPTERS} {chapterId} soundAct={creditsOn && pC >= CREDITS.director[0] ? 'credits' : null} />
{#if leave}<LeavePrompt from={nameOf(leave.from)} to={nameOf(leave.to)} outside={true} onnext={() => { leaveDone(); if (leave.to) go(leave.to) }} onmenu={() => { leaveDone(); if (menuTop != null) seek(menuTop) }} onoutside={() => { leaveDone(); if (lightsTop != null) seek(lightsTop) }} onclose={leaveDone} />{/if}
<!-- the quiz before a scene: the walk waits here until it is answered (lib/Quiz.svelte) -->
<Quiz q={quizData} title={quiz.id ? titleOf(quiz.id) : ''} answer={quiz.answer} onanswer={answerQuiz} onenter={() => enterScene()} />
<!-- the house plan: from the hall on, every room and the garden can be picked directly; hidden at the end titles -->

<section class="scene" style:height="{HEIGHT.road}vh" bind:this={els.road}>
  <div class="stage grain notex"><Road p={prog('road')} /></div>
</section>

<!-- the house overlaps the end of the road, so there is no screen of black scrolling past in between -->
<section class="scene over" style:height="{HEIGHT.facade}vh" bind:this={els.facade}>
  <div class="stage facade grain painted" style:--night-art="url({night})" style:visibility={facadeOn ? 'visible' : 'hidden'}>
    <div class="arrive" style:opacity={1 - clamp(pF * 14)}></div>
    <div class="intro" style:opacity={clamp((pF - 0.1) / 0.12) * (1 - clamp((pF - 0.62) / 0.1))}>
      <h1>A house of genres</h1>
      <p>Every room has its own genre. The lights are still off.</p>
    </div>
    <!-- you arrive at a dark house; the lights only come on once you have been inside -->
    <div class="house" style:transform="scale({1 + dive ** 2.2 * 11})" style:transform-origin="17.5% 72%"><Facade p={0} porch caption={false} onpick={go} /></div>
    <p class="hint" style:opacity={clamp(pF * 5) * (1 - clamp(pF * 2.5))}>Keep scrolling to walk in</p>
    <div class="blackout" style:opacity={clamp((dive - 0.55) / 0.45)}></div>
  </div>
</section>

<section class="scene" style:height="{HEIGHT.tape}vh" bind:this={els.tape}>
  <div class="stage"><Tape p={prog('tape')} /></div>
</section>
<!-- the entrance hall: the year you picked, day by day, before the first room -->
<!-- the menu after the tape: every scene of the walk as a button, Start to go on with the tour, and the film picker -->
<section class="scene" style:height="{HEIGHT.menu}vh" bind:this={els.menu} id="menu">
  <div class="stage"><DvdMenu chapters={CHAPTERS} onstart={() => off.calendar && seek(entryOf('calendar'))} onpick={c => seek(c.top)} /></div>
</section>
<section class="scene" style:height="{HEIGHT.calendar}vh" bind:this={els.calendar} id="calendar">
  <div class="stage"><Calendar p={prog('calendar')} {vw} {vh} onopen={f => open = f} /></div>
</section>

{#each ROOMS as room, i}
  <section class="scene" style:height="{roomH(room.id)}vh" bind:this={els[room.id]} id={room.id}>
    <div class="stage">
      <Room {room} index={i} stairs={stairsFor(i)} p={phase(room.id).room} card={phase(room.id).card} {vw} {vh} {mx} {my} info={roomInfo(room.id)} onopen={f => open = f}
        />
          </div>
  </section>
  {#if room.id === 'attic'}
    <!-- next to the attic, under the roof: the workshop with the unfinished films on its board -->
    <section class="scene" style:height="{HEIGHT.workshop + CARD}vh" bind:this={els.workshop} id="workshop">
      <div class="stage"><Enter p={phase('workshop').room} card={phase('workshop').card} name="Workshop" role="Workshop · unrated films · {unfinished} films" finding={sceneInsight('workshop', yFilms(), sel.year !== 'all' && sel.year)} info={roomInfo('workshop')} lamp="#d9b072" index={9}><Workshop onopen={f => open = f} /></Enter></div>
    </section>
    <!-- then the screening room, then out onto the balcony.
         Its films are clicked through, not scrolled, so the scene only holds for a screen and a half. -->
    <section class="scene" style:height="{HEIGHT.cinema + CARD}vh" bind:this={els.cinema} id="cinema">
      <div class="stage"><Enter p={phase('cinema').room} card={phase('cinema').card} name="Screening room" role="Screening room · who and where · {yFilms().length} films" finding={sceneInsight('cinema', yFilms(), sel.year !== 'all' && sel.year)} info={roomInfo('cinema')} lamp="#e0404a" index={10}><Cinema active={current === 'cinema' && phase('cinema').room > 0.2 && phase('cinema').room < 0.94} onopen={f => open = f} /></Enter></div>
    </section>
    <section class="scene" style:height="{HEIGHT.balcony + CARD}vh" bind:this={els.balcony} id="balcony">
      <!-- the balcony has no door: its black intertitle comes first, as you step out from the screening room -->
      <div class="stage"><View p={balc.room} onopen={f => open = f} /><Intertitle card={balc.card} role="The balcony · where the films were made · {uniqueFilms(yFilms()).length} films" finding={sceneInsight('balcony', yFilms(), sel.year !== 'all' && sel.year)} info={roomInfo('balcony')} /></div>
    </section>
  {/if}
{/each}

<section class="scene" style:height="{OUT + 100}vh" bind:this={els.outro} id="garden">
  <div class="stage outside grain" style:--wall-art="url({pinkwall})" style:perspective="{v < OUTSIDE.turn[1] + 4 ? 900 : 480}px">
    <!-- the painted night only stands behind the house; once you are at the pool it goes, so the walk is not framed by it -->
    <div class="nightart" style:background-image="url({night})" style:opacity={1 - shrink}></div>
    <!-- the house turns with your head too: when you look up from the pool it sinks away with the pool, and it is
         gone by the time you look back down at the tree -->
    <div class="head" style:transform="translateZ({P}px) rotateX({headAngle}deg) translateZ({-P}px)" style:opacity={tilt > 0 ? 0 : frontFace} style:z-index="0">
      <div class="house out" style:transform={houseT} style:transform-origin={houseO} bind:clientWidth={hw}>
        <!-- after "Every light is on" the house turns around, so the pool and the garden are seen from behind it.
             It is a real box: front, back and two side walls, so its depth shows while it turns -->
        <div class="turner" style:transform="translateZ({-hw * 0.17}px) rotateY({turn * 180}deg)">
          <div class="face" style:transform="translateZ({hw * 0.17}px)"><Facade allLit shine={v > OUTSIDE.shine[0] && v < OUTSIDE.shine[1]} caption={false} onpick={go} /></div>
          <!-- seen from behind, left and right swap: the balcony and the screening room end up on the left -->
          <div class="face backside" style:transform="rotateY(180deg) translateZ({hw * 0.17}px)"><div class="mirror"><Facade allLit back caption={false} onpick={go} /></div></div>
          <!-- the sides are stepped like the villa: on the balcony side the upper floor sticks out past the ground floor,
               on the door side it starts further in. Each floor gets its own panel at its true depth, a shade darker
               than the front as if lit from the street. y and height are in the facade's 520-unit drawing -->
          {#each SIDES as sd}
            <div class="face side" class:dark={sd.dark} style:width="{hw * 0.34}px" style:margin-left="{-hw * 0.17}px"
              style:top="{sd.y / 520 * 100}%" style:height="{sd.h / 520 * 100}%"
              style:transform="rotateY({sd.dir * 90}deg) translateZ({hw * sd.z}px)">
              <i style:top="{sd.slit[0]}%" style:height="{sd.slit[1]}%"></i>
            </div>
          {/each}
        </div>
      </div>
    </div>
    <div class="end" style:opacity={inOut(v, [OUTSIDE.lightsOn[0], 65, 91, OUTSIDE.lightsOn[1]])}>
      <h2>Every light is on.</h2>
      <p>The brighter the window, the more films live inside.</p>
    </div>
    <div class="turn" style:opacity={gardenO * clamp((pG - 0.2) / 0.06) * (1 - clamp((pG - 0.86) / 0.06))}>
      <p>Everything they watched is inside.<br />Everything they still want to watch is out here.</p>
      <strong>{Math.round(yWatchlist().length * clamp((pG - 0.32) / 0.5))}</strong><span> {sel.year === 'all' ? 'films waiting on the watchlist' : `films they added to the watchlist in ${sel.year}`}</span>
    </div>
    <div class="turn last" style:opacity={clamp((pG - 0.88) / 0.06)}>
      <p>Still waiting since the first day.</p>
    </div>
    <!-- the camera is your head: the pool ahead, the sky above, the tree ahead again. Looking up and down turns
         the whole view around your eye (the pivot sits at the viewer, P px in front of the screen) -->
    <div class="head" style:transform="translateZ({P}px) rotateX({headAngle}deg) translateZ({-P}px)">
      <div class="layer" style:transform={FACE.up} style:opacity={skyFace} style:pointer-events={skyO > 0.5 && tiltUp > 0.5 && tilt < 0.5 ? 'auto' : 'none'} style:visibility={skyO > 0 ? 'visible' : 'hidden'}><Sky p={skyP} onopen={f => open = f} moving={(tiltUp > 0 && tiltUp < 1) || (tilt > 0 && tilt < 1)} /></div>
      <div class="layer" style:opacity={poolO * frontFace} style:pointer-events={poolO > 0.5 && tiltUp < 0.5 ? 'auto' : 'none'} style:visibility={poolO > 0 && tiltUp < 1 ? 'visible' : 'hidden'}><Pool p={poolP} onopen={f => open = f} /></div>
      <div class="layer" style:opacity={treeO * frontFace} style:pointer-events={treeO > 0.5 ? 'auto' : 'none'} style:visibility={treeO > 0 ? 'visible' : 'hidden'}><Tree active={treeO > 0.5} {vw} onopen={f => open = f} /></div>
    </div>
    <div style:opacity={gardenO} style:pointer-events={gardenO > 0.5 ? 'auto' : 'none'}><div class="bluesky" style:background-image="url({bluesky})"></div><Garden p={pG} drop={fall > 0} ending={fall} /></div>
    <div class="blackout" style:opacity={Math.max(1 - pull, seg(v, OUTSIDE.black))}></div>
    <!-- the petal: from the jasmine to the middle of the black screen, swaying as it falls -->
    {#if fall > 0}
      {@const e = fall * fall * (3 - 2 * fall)}
      <svg class="petal" viewBox="-12 -6 24 12" style:left="{petal0.x + (vw / 2 - petal0.x) * e + Math.sin(fall * 9) * 40 * (1 - fall)}px"
        style:top="{petal0.y + (vh * 0.64 - petal0.y) * fall}px" style:width="{18 + e * 16}px"
        style:transform="translate(-50%, -50%) rotate({fall * 540 + Math.sin(fall * 7) * 30}deg)"><ellipse rx="11" ry="5" fill="#fbf8ee" /></svg>
    {/if}
  </div>
</section>
<!-- the end titles: the garden cuts to black, the petal lands under the director's credit; when that fades, a black
     screen answers the question from the road in one line; then the findings roll up as the end credits -->
<section class="scene over" style:height="{HEIGHT.credits}vh" bind:this={els.credits}>
  <div class="stage credits grain" style:visibility={creditsOn ? 'visible' : 'hidden'} style:background="#000">
    <svg class="petal" viewBox="-12 -6 24 12" style:left="50%" style:top="64%" style:width="34px" style:transform="translate(-50%, -50%) rotate(540deg)"
      style:opacity={1 - seg(pC, CREDITS.director.slice(2))}><ellipse rx="11" ry="5" fill="#fbf8ee" /></svg>
    <div class="director" style:opacity={inOut(pC, CREDITS.director)}>
      <small>directed by</small>
      <strong>Titat Aksonpan</strong>
    </div>
    <!-- the answer to "What do they say about the person keeping it?", alone in the middle of the black screen -->
    <!-- the answer to the road's question, written across the black as if by hand: the line is revealed left to right
         by a soft-edged mask while you scroll -->
    <div class="answer" style:opacity={1 - seg(pC, CREDITS.answer.slice(2))}>
      <p style:--w="{seg(pC, [CREDITS.answer[0], CREDITS.answer[1] + 0.16]) * 112 - 6}%">The house remembers.</p>
    </div>
  </div>
</section>
<!-- right after "The house remembers.": the films the visitor has tapped as seen, and the room their taps lean toward (lib/You.svelte) -->
<You />
<div class="roll" bind:this={els.findings}><Findings /></div>
<!-- after the credits the road's question comes back, written by the same hand: the film doesn't answer it, the credits
     just did. Two lines, each revealed left to right in turn, like the opening title card -->
<section class="scene again" style:height="200vh" bind:this={els.again}>
  <div class="stage notex">
    <div class="answer">
      <p style:--w="{seg(pA, [0.12, 0.42]) * 112 - 6}%">So, what does this diary say</p>
      <p style:--w="{seg(pA, [0.42, 0.72]) * 112 - 6}%">about the person who kept it?</p>
    </div>
  </div>
</section>
<!-- after the question the lights come on: every film in the house, searchable -->
<div bind:this={els.closet} id="closet"><Closet onopen={f => open = f} /></div>
<footer>A house of genres · built from a personal Letterboxd export · November 2026</footer>

<Letter film={open} onclose={() => open = null} />

<style>

  .facade { background: var(--night); display: grid; grid-template-rows: auto 1fr auto; align-items: center; padding: 90px max(4vw, 16px) 24px; }
  .house { width: min(1000px, 100%); margin: 0 auto; }
  .house.small { width: min(760px, 100%); }
  .hint { text-align: center; color: var(--mute); font-size: 12px; margin: 0; }

  .outside { background: radial-gradient(ellipse at 50% 30%, #17111a, var(--night) 70%); }
  .layer { position: absolute; inset: 0; backface-visibility: hidden; }
  .stage.outside { perspective: 480px; }
  .head { position: absolute; inset: 0; transform-style: preserve-3d; }
  .turner { position: relative; transform-style: preserve-3d; }
  .house.out { perspective: 1100px; }
  .face { backface-visibility: hidden; -webkit-backface-visibility: hidden; }
  .face.backside { position: absolute; inset: 0; }
  /* the side walls carry the same painted pink as the front */
  .face.side { position: absolute; left: 50%; background: var(--wall-art) center / 300px; border-top: 3px solid #e2a9b3; }
  .face.side.dark { filter: brightness(0.82); }
  .nightart { position: absolute; inset: 0; background: center 70% / cover no-repeat; pointer-events: none; }
  .stage.painted { background: #0c0d0f var(--night-art) center 70% / cover no-repeat; }
  .face.side i { position: absolute; left: 46%; width: 4%; background: #f3dc9c; opacity: 0.55; }
  .mirror { transform: scaleX(-1); }
  .house.out { position: absolute; top: 12vh; left: 0; right: 0; width: min(820px, 92%); transform-origin: 50% 0; }
  /* text over the outside scenes never catches the mouse, so the sky, pool and garden underneath stay hoverable */
  .end, .turn { pointer-events: none; }
  .end { position: absolute; left: 0; right: 0; bottom: 10vh; max-width: 640px; margin: 0 auto; text-align: center; padding: 0 16px; }
  .turn { position: absolute; top: 24vh; left: 0; right: 0; text-align: center; padding: 0 16px; z-index: 2; }
  .turn p { font-family: var(--serif); font-size: clamp(24px, 3.4vw, 36px); line-height: 1.15; margin: 0 0 10px; color: var(--ink); }
  .turn strong { font-family: var(--serif); font-weight: 400; font-size: clamp(36px, 5vw, 56px); color: #a9c79f; }
  .turn span { color: #eef3fb; font-size: 13px; }
  .turn { text-shadow: 0 1px 8px #0b2a5c88; }
  .turn.last { top: 31vh; }
  .blackout { position: absolute; inset: 0; background: #000; pointer-events: none; z-index: 4; }
  .facade .house { position: relative; z-index: 1; }
  .intro { text-align: center; position: relative; z-index: 2; }
  .intro h1 { font-size: clamp(44px, 8vw, 96px); color: var(--pink); }
  .intro p { color: var(--mute); max-width: 52ch; margin: 12px auto 0; }
  .roll, footer, .again .stage { background: #000; }
  .bluesky { position: absolute; inset: 0; background: #0d2a6e center / cover no-repeat; }
  .petal { position: absolute; z-index: 5; pointer-events: none; overflow: visible; filter: drop-shadow(0 0 6px #fffbe8aa); }
  .director { position: absolute; left: 0; right: 0; top: 42%; transform: translateY(-50%); text-align: center; padding: 0 16px; }
  .answer { position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%); text-align: center; padding: 0 6vw; }
  .answer p { font-family: var(--script); font-size-adjust: 0.46; font-size: clamp(30px, 4.6vw, 56px); line-height: 1.25; color: var(--pink); margin: 0 auto; width: max-content; white-space: nowrap; padding: 0.25em 0.6em 0.45em;
    -webkit-mask-image: linear-gradient(90deg, #000 calc(var(--w) - 4%), transparent calc(var(--w) + 2%)); mask-image: linear-gradient(90deg, #000 calc(var(--w) - 4%), transparent calc(var(--w) + 2%)); }
  @media (max-width: 640px) { .answer p { font-size: 5.4vw; } }
  .director small { display: block; font: 15px var(--mono); letter-spacing: 0.2em; color: var(--mute); margin-bottom: 22px; }
  .director strong { display: block; font-family: var(--script); font-size-adjust: 0.46; font-weight: 400; font-size: clamp(44px, 6.5vw, 80px); color: var(--pink); line-height: 1.25; }
  .scene.over { margin-top: -100vh; margin-top: -100svh; z-index: 1; }
  .arrive { position: absolute; inset: 0; background: var(--night); z-index: 3; pointer-events: none; }
  h2 { font-size: clamp(40px, 6vw, 64px); color: var(--pink); }
  /* "Every light is on." glows like the lit windows above it, and breathes a little, like a lamp warming up */
  .end h2 { color: #f7d3da; text-shadow: 0 0 6px #fff3d6aa, 0 0 18px #f3dc9c99, 0 0 42px #d9939fcc, 0 0 80px #d9939f88; }
  @media (prefers-reduced-motion: no-preference) { .end h2 { animation: glow 3.2s ease-in-out infinite alternate; } }
  @keyframes glow { from { opacity: 0.82; } to { opacity: 1; } }   /* opacity, not a filter: cheap to animate */
  .end h2 { will-change: opacity; }
  .end p { color: var(--ink); }
  footer { color: var(--mute); font-size: 12px; text-align: center; padding: 40px 16px 60px; }
</style>
