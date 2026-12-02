"""Make the page's own title font, "Highway House", for the opening credits.

It starts from Archivo Black (SIL Open Font License 1.1, which allows modified versions under a new name) and turns
it into hand-cut capitals in the spirit of Lost Highway's credits: a little narrower and taller, tightly spaced, and
with edges that are cut by hand rather than drawn: every outline is flattened, split into short pieces and pushed in
and out by smooth seeded noise, so no stroke is quite straight and no two letters are cut the same.
Only capitals, digits and a little punctuation are kept; lower case maps to the capitals.

    python3 scripts/fonts/make_highway.py   ->  src/fonts/highway-house.woff2
"""
import math, os, random, zlib
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'node_modules/@fontsource/archivo-black/files/archivo-black-latin-400-normal.woff2')
OUT = os.path.join(ROOT, 'src/fonts/highway-house.woff2')
NAME = 'Highway House'
SX, SY = 0.88, 1.06          # narrower, a touch taller
ROUGH = 9                    # how far (font units, of 1000) an edge wanders
STEP = 18                    # length of the pieces an edge is cut into
CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,?!\'’:;-&()/"'

font = TTFont(SRC)
upm = font['head'].unitsPerEm
cmap = font.getBestCmap()
gs = font.getGlyphSet()

def noise(seed):
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.283) for _ in range(4)]
    fr = [1 / 60, 1 / 23, 1 / 9.5, 1 / 4.3]
    am = [0.55, 0.28, 0.12, 0.05]
    return lambda t: sum(a * math.sin(t * f + p) for a, f, p in zip(am, fr, ph))

def flatten(rec):
    """the outline as closed polygons (curves become short straight pieces)"""
    polys, cur, last = [], [], None
    for op, args in rec.value:
        if op == 'moveTo':
            cur = [args[0]]; last = args[0]
        elif op == 'lineTo':
            cur.append(args[0]); last = args[0]
        elif op == 'qCurveTo':
            pts = list(args); start = last
            # implied on-curve points between consecutive off-curve points
            offs, on = pts[:-1], pts[-1]
            segs = []
            for i, o in enumerate(offs):
                end = on if i == len(offs) - 1 else ((o[0] + offs[i + 1][0]) / 2, (o[1] + offs[i + 1][1]) / 2)
                segs.append((start, o, end)); start = end
            for p0, p1, p2 in segs:
                for k in range(1, 9):
                    t = k / 8
                    cur.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
            last = on
        elif op == 'curveTo':
            p0 = last; p1, p2, p3 = args
            for k in range(1, 11):
                t = k / 10
                cur.append(tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3)))
            last = p3
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: polys.append(cur)
            cur = []
    return polys

def roughen(poly, seed):
    """cut into short pieces, each point pushed along the outline's normal by smooth noise"""
    n = noise(seed)
    out, dist = [], 0.0
    m = len(poly)
    for i in range(m):
        a, b = poly[i], poly[(i + 1) % m]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L == 0: continue
        nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        k = max(1, int(L // STEP))
        for j in range(k):
            t = j / k
            d = n(dist + t * L) * ROUGH
            out.append((a[0] + (b[0] - a[0]) * t + nx * d, a[1] + (b[1] - a[1]) * t + ny * d))
        dist += L
    return out

glyf, hmtx = font['glyf'], font['hmtx']
keep = set()
for ch in CHARS:
    if ord(ch) not in cmap: continue
    gname = cmap[ord(ch)]; keep.add(gname)
    rec = RecordingPen(); gs[gname].draw(rec)
    pen = TTGlyphPen(None)
    for pi, poly in enumerate(flatten(rec)):
        pts = roughen([(x * SX, y * SY) for x, y in poly], zlib.crc32(f"{gname}{pi}".encode()))
        pts = [(round(x), round(y)) for x, y in pts]
        pen.moveTo(pts[0])
        for p in pts[1:]: pen.lineTo(p)
        pen.closePath()
    glyf[gname] = pen.glyph()
    aw, lsb = hmtx[gname]
    hmtx[gname] = (round(aw * SX * 0.97), round(lsb * SX))

# lower case is drawn as the capitals
for ch in 'abcdefghijklmnopqrstuvwxyz':
    for table in font['cmap'].tables:
        if table.isUnicode(): table.cmap[ord(ch)] = cmap[ord(ch.upper())]

from fontTools import subset
opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = []; opts.name_IDs = ['*']; opts.notdef_outline = True
sub = subset.Subsetter(opts); sub.populate(unicodes=[ord(c) for c in CHARS + 'abcdefghijklmnopqrstuvwxyz'])
sub.subset(font)
for rec in font['name'].names:
    if rec.nameID in (1, 4, 16): rec.string = NAME
    elif rec.nameID == 6: rec.string = NAME.replace(' ', '')
    elif rec.nameID == 3: rec.string = NAME + ' 1.0'
font['head'].yMax = round(font['head'].yMax * SY)
font.flavor = 'woff2'
font.save(OUT)
print(OUT, os.path.getsize(OUT), 'bytes')
