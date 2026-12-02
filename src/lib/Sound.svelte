<script>
  // Sound, off until the visitor switches it on (browsers only allow audio after a click anyway).
  // The ambience: tracks from src/sound/ if there are any, crossfading by act (road, house, outside, credits).
  // Without tracks, a drone is made right here with the Web Audio API, in the manner of Lynch's sound design: a low
  // rumble, an electrical hum that slowly swells, and wind. Each act tunes it differently. The tape is made here too:
  // a winding whirr with hiss while it rewinds or fast-forwards, a mechanical click when it stops.
  let { act = 'road', mode = 'play' } = $props()

  const FILES = import.meta.glob('../sound/*.{mp3,ogg,m4a,wav}', { eager: true, query: '?url', import: 'default' })
  const TRACKS = Object.fromEntries(Object.entries(FILES).map(([p, url]) => [p.split('/').pop().replace(/\.\w+$/, ''), url]))
  const pick = a => TRACKS[a] ?? TRACKS.house ?? Object.values(TRACKS)[0]

  // always starts off: a page should never start making noise on its own
  let on = $state(false), ctx, players = {}, whirr = null

  // the drone: rumble (brown noise, low-passed), hum (two detuned saws at mains pitch, filtered, slowly swelling),
  // wind (noise through a band-pass whose pitch and level drift). One master gain fades it in and out.
  const TUNE = {        // per act: [rumble, hum, wind, wind pitch, hum pitch]
    road:    [0.55, 0.10, 0.55, 520, 55],
    house:   [0.12, 0.85, 0.03, 340, 50],   // the engine is gone: a thin, eerie hum with almost no rumble or wind
    outside: [0.40, 0.12, 0.60, 900, 55],
    credits: [0.70, 0.22, 0.10, 260, 41],
  }
  // the calm (credits): a slow minor-key pad and sparse piano-like notes through a soft echo, in the spirit of
  // Silent Hill 2's quiet themes. Generated here, so nothing is copied from the game's soundtrack.
  let calm = null, calmOn = false
  const midi = m => 440 * 2 ** ((m - 69) / 12)
  function makeCalm() {
    const master = ctx.createGain(); master.gain.value = 0; master.connect(ctx.destination)
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 800; lp.connect(master)
    const echo = ctx.createDelay(2); echo.delayTime.value = 0.46
    const fb = ctx.createGain(); fb.gain.value = 0.42
    echo.connect(fb).connect(echo); echo.connect(lp)
    const chords = [[45, 52, 57], [41, 48, 53], [48, 55, 60], [43, 50, 55]]  // Am, F, C, G
    const pad = (ms, at) => {
      const now = ctx.currentTime
      for (const m of ms) {
        const o = ctx.createOscillator(), g = ctx.createGain()
        o.type = 'triangle'; o.frequency.value = midi(m); o.detune.value = (Math.random() - 0.5) * 9
        g.gain.setValueAtTime(0, now); g.gain.linearRampToValueAtTime(0.035, now + 3.5); g.gain.linearRampToValueAtTime(0, now + 8)
        o.connect(g).connect(lp); o.connect(g).connect(echo)
        o.start(now); o.stop(now + 8.1)
      }
    }
    const note = () => {
      const now = ctx.currentTime
      // A3 to G4: the low register of the minor pentatonic, so the notes sit low and dark
      const m = [57, 60, 62, 64, 67][Math.floor(Math.random() * 5)] - (Math.random() < 0.3 ? 12 : 0)
      const o = ctx.createOscillator(), g = ctx.createGain()
      o.type = 'sine'; o.frequency.value = midi(m)
      g.gain.setValueAtTime(0, now); g.gain.linearRampToValueAtTime(0.11, now + 0.015); g.gain.exponentialRampToValueAtTime(0.001, now + 4)
      o.connect(g); g.connect(lp); g.connect(echo)
      o.start(now); o.stop(now + 4.1)
    }
    let step = 0
    setInterval(() => { if (calmOn) { pad(chords[step++ % chords.length]); } }, 8000)
    setInterval(() => { if (calmOn && Math.random() < 0.6) note() }, 2600)
    if (calmOn) pad(chords[0])
    calm = { master }
  }
  // the credits switch the drone for the calm; every other act brings the drone back
  function mix(a, t = 2.5) {
    const isCalm = a === 'credits'
    calmOn = isCalm && on
    const now = ctx.currentTime
    if (drone) drone.master.gain.setTargetAtTime(isCalm ? 0 : 0.5, now, t)
    if (calm) calm.master.gain.setTargetAtTime(isCalm ? 0.9 : 0, now, t)
  }

  let drone = null
  function brown(sec) {
    const b = ctx.createBuffer(1, ctx.sampleRate * sec, ctx.sampleRate), d = b.getChannelData(0)
    let last = 0
    for (let i = 0; i < d.length; i++) { last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; d[i] = last * 3.5 }
    return b
  }
  function lfo(rate, depth, target, offset = 0) {
    const o = ctx.createOscillator(); o.frequency.value = rate
    const g = ctx.createGain(); g.gain.value = depth
    o.connect(g).connect(target); o.start(ctx.currentTime + offset)
    return o
  }
  function makeDrone() {
    const master = ctx.createGain(); master.gain.value = 0; master.connect(ctx.destination)
    const loop = (buf) => { const s = ctx.createBufferSource(); s.buffer = buf; s.loop = true; s.start(); return s }
    // rumble
    const rum = loop(brown(6)), rlp = ctx.createBiquadFilter(); rlp.type = 'lowpass'; rlp.frequency.value = 90
    const rg = ctx.createGain(); rum.connect(rlp).connect(rg).connect(master)
    // hum
    const hg = ctx.createGain(), hlp = ctx.createBiquadFilter(); hlp.type = 'lowpass'; hlp.frequency.value = 220; hlp.Q.value = 6
    const h1 = ctx.createOscillator(), h2 = ctx.createOscillator(); h1.type = h2.type = 'sawtooth'; h2.detune.value = 7
    h1.connect(hlp); h2.connect(hlp); hlp.connect(hg).connect(master); h1.start(); h2.start()
    lfo(0.05, 90, hlp.frequency)                       // the hum opens and closes, very slowly
    // wind
    const wind = loop(noise(6)), wbp = ctx.createBiquadFilter(); wbp.type = 'bandpass'; wbp.Q.value = 1.4
    const wg = ctx.createGain(); wind.connect(wbp).connect(wg).connect(master)
    lfo(0.07, 180, wbp.frequency, 1); lfo(0.11, 0.08, wg.gain, 2)
    drone = { master, rg, hg, wg, wbp, h1, h2 }
  }
  function tune(a, t = 2.5) {
    if (!drone) return
    const [r, h, w, wf, hf] = TUNE[a] ?? TUNE.house, now = ctx.currentTime
    drone.rg.gain.setTargetAtTime(r, now, t); drone.hg.gain.setTargetAtTime(h * 0.25, now, t); drone.wg.gain.setTargetAtTime(w * 0.5, now, t)
    drone.wbp.frequency.setTargetAtTime(wf, now, t); drone.h1.frequency.setTargetAtTime(hf, now, t); drone.h2.frequency.setTargetAtTime(hf, now, t)
  }

  function start() {
    ctx ??= new (window.AudioContext || window.webkitAudioContext)()
    ctx.resume()
    if (!Object.keys(TRACKS).length) {
      if (!drone) makeDrone()
      if (!calm) makeCalm()
      tune(act, 0.1)
      drone.master.gain.cancelScheduledValues(ctx.currentTime); drone.master.gain.setTargetAtTime(0.5, ctx.currentTime, 1.2)
      mix(act, 0.1)
      return
    }
    for (const a of ['road', 'house', 'outside', 'credits']) {
      const url = pick(a)
      if (!url || players[a]) continue
      // acts that fall back to the same file share one player, so the music doesn't restart between them
      const same = Object.entries(players).find(([, p]) => p.src.endsWith(url) || p.src === url)
      if (same) { players[a] = same[1]; continue }
      const el = new Audio(url); el.loop = true; el.volume = 0; el.preload = 'auto'
      players[a] = el
    }
  }
  function toggle() {
    on = !on
    if (on) start()
    else {
      for (const p of new Set(Object.values(players))) { p.pause(); p.volume = 0 }
      if (drone) drone.master.gain.setTargetAtTime(0, ctx.currentTime, 0.3)
      calmOn = false
      if (calm) calm.master.gain.setTargetAtTime(0, ctx.currentTime, 0.3)
    }
    stopWhirr()
  }

  // crossfade: the current act's player fades up to 0.55, every other one fades out
  let fade
  $effect(() => {
    const a = act
    if (!on) return
    if (drone) { tune(a); mix(a); return }
    clearInterval(fade)
    const target = players[a]
    if (target && target.paused) target.play().catch(() => {})
    fade = setInterval(() => {
      let done = true
      for (const p of new Set(Object.values(players))) {
        const want = p === target ? 0.55 : 0
        const v = p.volume + Math.sign(want - p.volume) * Math.min(0.03, Math.abs(want - p.volume))
        p.volume = Math.max(0, Math.min(1, v))
        if (Math.abs(p.volume - want) > 0.001) done = false
        else if (want === 0 && !p.paused) p.pause()
      }
      if (done) clearInterval(fade)
    }, 50)
    return () => clearInterval(fade)
  })

  // the tape: winding sound while REW/FF, a click when it stops
  function noise(sec) {
    const b = ctx.createBuffer(1, ctx.sampleRate * sec, ctx.sampleRate), d = b.getChannelData(0)
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1
    return b
  }
  function startWhirr(back) {
    if (whirr || !ctx) return
    const src = ctx.createBufferSource(); src.buffer = noise(2); src.loop = true
    const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = back ? 900 : 1300; bp.Q.value = 2.5
    const motor = ctx.createOscillator(); motor.type = 'sawtooth'; motor.frequency.value = back ? 95 : 120
    const mg = ctx.createGain(); mg.gain.value = 0.025
    const g = ctx.createGain(); g.gain.setValueAtTime(0, ctx.currentTime); g.gain.linearRampToValueAtTime(0.12, ctx.currentTime + 0.15)
    src.connect(bp).connect(g); motor.connect(mg).connect(g); g.connect(ctx.destination)
    src.start(); motor.start()
    // the motor speeds up as the tape winds
    motor.frequency.linearRampToValueAtTime((back ? 95 : 120) * 1.6, ctx.currentTime + 1.5)
    whirr = { src, motor, g }
  }
  function stopWhirr() {
    if (!whirr || !ctx) return
    const { src, motor, g } = whirr, t = ctx.currentTime
    g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(g.gain.value, t); g.gain.linearRampToValueAtTime(0, t + 0.12)
    src.stop(t + 0.15); motor.stop(t + 0.15); whirr = null
  }
  function click() {
    if (!ctx) return
    const src = ctx.createBufferSource(); src.buffer = noise(0.05)
    const hp = ctx.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 1800
    const g = ctx.createGain(), t = ctx.currentTime
    g.gain.setValueAtTime(0.35, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.05)
    src.connect(hp).connect(g).connect(ctx.destination); src.start()
  }
  $effect(() => {
    const m = mode
    if (!on) return
    if (m === 'rew' || m === 'ff') startWhirr(m === 'rew')
    else if (whirr) { stopWhirr(); click() }
  })
</script>

<button class="snd" class:on onclick={toggle} aria-pressed={on} aria-label={on ? 'Sound on. Switch it off' : 'Sound off. Switch it on'}>
  <span>{on ? '♪ SOUND' : '♪ MUTE'}</span>
</button>

<style>
  .snd { background: none; border: 0; cursor: pointer; padding: 6px 2px; min-height: 36px; font: 700 13px var(--mono); letter-spacing: 0.08em;
    color: #eef2ff99; text-shadow: 1px 0 #ff3b6b66, -1px 0 #3bd4ff66; }
  .snd.on { color: #eef2ff; text-shadow: 1px 0 #ff3b6b99, -1px 0 #3bd4ff99, 0 0 6px #fff6; }
  .snd:hover, .snd:focus-visible { color: #fff; outline: none; }
</style>
