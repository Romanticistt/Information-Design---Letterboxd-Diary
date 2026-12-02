// The photographs every scene is shot on, with credits. All from Unsplash, free to use under the Unsplash License
// (https://unsplash.com/license); credit is not required there, but every photographer is named in the end credits.
// file: the image in src/photos/, graded and resized by scripts/grade_photos.py
export const PHOTOS = {
  road:        { id: 'GYnwI91PTIU', by: 'Billy Freeman',        slug: 'black-asphalt-road-during-night-time-GYnwI91PTIU' },
  door:        { id: 'f6ZnBEGV18A', by: 'Chelaxy Designs',      slug: 'a-dark-room-with-a-door-and-windows-f6ZnBEGV18A' },
  hall:        { id: 'ftqAxkAqb9c', by: 'Soliman Cifuentes',    slug: 'a-long-hallway-with-red-walls-and-a-red-door-ftqAxkAqb9c' },
  living:      { id: 'X2oJO-LwsGw', by: 'Farzad',               slug: 'a-living-room-with-a-couch-and-lamps-X2oJO-LwsGw' },
  kitchen:     { id: 'PC67Im71yVk', by: 'Ty Rethy',             slug: 'a-kitchen-with-a-microwave-coffee-maker-and-other-appliances-PC67Im71yVk' },
  basement:    { id: 'EJlTyhHkzRE', by: 'Oleksandr Chernobai',  slug: 'a-dark-room-with-pipes-and-a-sheet-of-paper-on-the-floor-EJlTyhHkzRE' },
  garage:      { id: 'TwDWlhvocew', by: 'Claudio Pantoni',      slug: 'a-black-car-is-parked-under-a-carport-TwDWlhvocew' },
  bedroom:     { id: 'DE9MM2voqKc', by: 'Jp Valery',            slug: 'table-lamp-turned-on-near-bed-DE9MM2voqKc' },
  study:       { id: 'teRVpNnlR_c', by: 'Zoshua Colah',         slug: 'a-dark-office-space-with-computer-and-desk-teRVpNnlR_c' },
  nursery:     { id: 'NvfwIN43ZPU', by: 'João Emanuel',         slug: 'wooden-baby-crib-with-a-canopy-pillows-and-teddy-bear-NvfwIN43ZPU' },
  mirror:      { id: 'IfrZ_fEpO2Y', by: 'Nasim Keshmiri',       slug: 'ornate-gold-mirror-reflecting-bokeh-lights-toy-car-below-IfrZ_fEpO2Y' },
  attic:       { id: 'n55sEIu-KkA', by: 'Lydia Williams',       slug: 'a-attic-with-a-lot-of-clutter-on-the-floor-n55sEIu-KkA' },
  workshop:    { id: 'o3PCXg7qN64', by: 'Emmanuel M',           slug: 'dark-workshop-with-tools-and-stool-o3PCXg7qN64' },
  hometheater: { id: 'RBWK3YcwIOQ', by: 'IRa Kang',             slug: 'home-theater-with-a-screen-and-comfortable-seating-RBWK3YcwIOQ' },
  cinema:      { id: 'i9QI5bXDXmc', by: 'Amina',                slug: 'empty-cinema-hall-with-red-lighting-and-seats-i9QI5bXDXmc' },
  balcony:     { id: 'pBtdIO99UIc', by: 'Melissa',              slug: 'wide-angle-photography-of-buildings-during-daytime-pBtdIO99UIc' },
  pool:        { id: 'r6gAiPV5CDg', by: 'Erwan Hesry',          slug: 'a-glowing-blue-swimming-pool-at-night-r6gAiPV5CDg' },
  sky:         { id: 'tKkcPKULeVQ', by: 'neida zarate',         slug: 'mountain-under-blue-sky-tKkcPKULeVQ' },
  tree:        { id: 'ZaccLFPr7Ok', by: 'Wolfgang Hasselmann',  slug: 'a-lone-tree-in-the-middle-of-the-night-ZaccLFPr7Ok' },
  garden:      { id: 'zGL6Ow8VjS0', by: 'm y v i b e',          slug: 'red-roses-bloom-over-white-wall-clear-blue-sky-zGL6Ow8VjS0' },
}
export const photoLink = k => `https://unsplash.com/photos/${PHOTOS[k].slug}`
