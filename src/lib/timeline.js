// The scroll timeline: how long each scene lasts and when things happen inside it, in one place.
// Every number is in vh of scrolling (100 = one screen of scroll), so a scene can be lengthened or cut here
// without touching the components. Room heights grow with the number of films on their walls.

// scene lengths, in the order you scroll through them
export const HEIGHT = {
  road: 220,       // the drive with the three opening title cards
  facade: 210,     // the dark house; overlaps the end of the road by one screen
  tape: 330,       // the year tapes and the 259 early films
  calendar: 200,   // the hall calendar
  menu: 120,       // the DVD menu after the tape: every scene, Start, and the film picker
  workshop: 300,   // after the attic
  cinema: 340,     // the screening room
  balcony: 300,    // the view from the balcony
  credits: 340,    // director's credit and the one-line answer; overlaps the end of the garden by one screen
}
// a room is short now: its black card (the finding, with the guess before it) and one screen of walking past the wall.
// Every room is the same length, so the walk does not grow with the number of films in a room.
export const ROOM = { card: 60, walk: 100 }
export const roomSection = () => ROOM.card + ROOM.walk + 100   // vh: the card, the walk, and one screen to end on

// the outside walk, from leaving the balcony to the end of the garden
export const OUT = 1580
export const OUTSIDE = {
  pull:      [0, 45],       // back out of the house until it stands whole in the night
  lightsOn:  [39, 104],     // "Every light is on." (in over 39-65, out over 91-104)
  shine:     [46, 100],     // the warm halo around the windows, only while the house stands still
  turn:      [100, 172],    // the house turns around: the view from behind
  shrink:    [172, 224],    // the house moves up and back, over the pool
  pool:      [178, 508],    // films sink and float in
  poolIn:    [178, 204],
  tiltUp:    [530, 580],    // the camera looks up from the pool to the sky
  sky:       [540, 730],    // stars, constellations, the brightest person
  tiltDown:  [740, 790],    // the camera looks down from the sky to the tree
  treeOut:   [905, 931],    // months are clicked, not scrolled, so the tree only needs a short stretch
  gardenIn:  [931, 957],
  garden:    [957, 1412],   // the watchlist grows; ends on "Still waiting since the first day"
  petal:     [1450, 1580],  // the jasmine drops a petal; it falls while the garden goes black
  black:     [1475, 1545],
}
// where the lift menu jumps to, and from where it names the scene you are in
export const STOP = { pool: 360, sky: 680, tree: 850, garden: 1230 }
export const ENTER = { pool: 170, sky: 555, tree: 765, garden: 931 }

// the end titles, as fractions of the credits scene: [fade in from, to, fade out from, to]
export const CREDITS = {
  director: [0.04, 0.14, 0.30, 0.38],
  answer:   [0.44, 0.54, 0.84, 0.94],
}

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
// progress through a stretch: 0 before it, 1 after it
export const seg = (v, [a, b]) => clamp((v - a) / (b - a))
// opacity of something that fades in and later out again
export const inOut = (p, [a, b, c, d]) => clamp((p - a) / (b - a)) * (1 - clamp((p - c) / (d - c)))
