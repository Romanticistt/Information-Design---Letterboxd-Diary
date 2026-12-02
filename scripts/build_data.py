"""Turn the Letterboxd export into src/data.json for the house of genres.

Usage: python3 scripts/build_data.py <export_dir>
Genres are hand-assigned (one primary genre per film) until TMDB enrichment replaces them.
"""
import csv, json, sys, os
from collections import Counter

EXPORT = sys.argv[1]
def find(name):
    for f in os.listdir(EXPORT):
        if f.endswith(name):
            return os.path.join(EXPORT, f)
    raise FileNotFoundError(name)

def read(name):
    with open(find(name), newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh))

# Genres come from Letterboxd (scripts/letterboxd_genres.csv, read from each film's /genres/ page).
# Each film gets ONE room: the first rule below that matches any of its genres.
RULES = [
    ('nursery',  {'Ani'}),                 # animation first: Perfect Blue is a cartoon before it is a thriller
    ('basement', {'Hor'}),
    ('garage',   {'Act'}),
    ('study',    {'SF', 'Fan'}),
    ('attic',    {'Mys'}),
    ('bedroom',  {'Rom'}),
    ('living',   {'Thr', 'Cri'}),
    ('garage',   {'Adv', 'War', 'Wes'}),
    ('kitchen',  {'Com'}),
]
FALLBACK = 'attic'                         # pure drama, documentary, history
OVERRIDES = {}                             # slug -> room, for films you want to move by hand
# Letterboxd lists series and episodes like films. Episodes carry the 'TV Movie' genre; these series do not, so they
# are marked by hand: (title, year). Found by runtime on Letterboxd (whole series run 393-1,800 minutes; the two
# Attack on Titan entries are the TV finale) and checked by hand. Love Exposure (237 min) is a real film.
SERIES = {('Twin Peaks', 1989), ('Twin Peaks: The Return', 2017), ('Monster', 2004), ('Vincenzo', 2021), ('My Name', 2021),
          ("The Queen's Gambit", 2020), ('Attack on Titan The Final Chapters: Special 1', 2023),
          ('Attack on Titan The Final Chapters: Special 2', 2023)}

PEOPLE = {}                                # tag -> anonymous id, filled while reading the diary

def kind_of(name, year, genres):
    if 'Doc' in genres: return 'doc'
    if 'TV' in genres or (name, year) in SERIES: return 'tv'
    return ''

LB = {}
with open(os.path.join(os.path.dirname(__file__), 'letterboxd_genres.csv'), encoding='utf-8') as fh:
    for row in csv.DictReader(fh, delimiter=';'):
        LB[row['slug']] = {'genres': row['genres'].split(','), 'country': row['country']}

# Letterboxd average rating per film ("everyone else"), read from each film page
AVG = {}
with open(os.path.join(os.path.dirname(__file__), 'letterboxd_avg.csv'), encoding='utf-8') as fh:
    for row in csv.DictReader(fh, delimiter=';'):
        AVG[row['slug']] = float(row['avg']) if row['avg'] else None

# poster image URL per film (Letterboxd's poster CDN), read from each film page
POSTER = {}
_pp = os.path.join(os.path.dirname(__file__), 'letterboxd_posters.csv')
if os.path.exists(_pp):
    with open(_pp, encoding='utf-8') as fh:
        for row in csv.DictReader(fh, delimiter=';'):
            POSTER[row['slug']] = row['url'] or None

import re, unicodedata
def slugify(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t.replace("'", '')).strip('-')

ALIAS = {'Nymphomaniac: Vol. I': 'nymphomaniac-volume-i'}

def find_slug(name, year):
    if name in ALIAS: return ALIAS[name]
    base = slugify(name)
    cands = [sl for sl in LB if sl == base or sl.startswith(base + '-')]
    with_year = [sl for sl in cands if str(year) in sl]
    if with_year: return with_year[0]
    if base in LB: return base
    return None

def room_for(slug):
    if slug in OVERRIDES: return OVERRIDES[slug]
    gs = set(LB[slug]['genres']) if slug else set()
    for room, want in RULES:
        if gs & want: return room
    return FALLBACK

SKIP = {'Grand Theft Auto VI: An Extended Look'}


reviews = {r['Letterboxd URI']: r['Review'] for r in read('reviews.csv')}
diary = []
for r in read('diary.csv'):
    if r['Name'] in SKIP:
        continue
    # tags name the people a film was watched with. The page only needs to know whether there was company, so every
    # tag except "cinema" becomes an anonymous id (p1, p2, ...) here and no name ever reaches the page
    tags = [t.strip() for t in r['Tags'].split(',') if t.strip()]
    tags = [t if t == 'cinema' else PEOPLE.setdefault(t, f'p{len(PEOPLE) + 1}') for t in tags]
    slug = find_slug(r['Name'], r['Year'])
    if not slug:
        print('no genres for', r['Name'], r['Year'])
    diary.append({
        't': r['Name'], 'y': int(r['Year']) if r['Year'] else None,
        'd': r['Watched Date'], 'r': float(r['Rating']) if r['Rating'] else None,
        'rw': r['Rewatch'] == 'Yes', 'g': room_for(slug),
        'gs': LB[slug]['genres'] if slug else [], 'c': LB[slug]['country'] if slug else '', 'avg': AVG.get(slug), 'po': POSTER.get(slug),
        'tags': tags, 'rev': reviews.get(r['Letterboxd URI'], ''),
        'k': kind_of(r['Name'], int(r['Year']) if r['Year'] else None, LB[slug]['genres'] if slug else []),
    })
diary.sort(key=lambda f: f['d'])

diary_names = {f['t'] for f in diary}
pile = [{'t': r['Name'], 'y': r['Year']} for r in read('watched.csv')
        if r['Date'] <= '2022-10-31' and r['Name'] not in diary_names]
watchlist = [{'t': r['Name'], 'y': r['Year'], 'd': r['Date']}
             for r in read('watchlist.csv')]
watchlist.sort(key=lambda w: w['d'])

# --- the balcony: films joined by shared directors / main actors -------------------------
# scripts/letterboxd_people.csv: one row per person who appears in 2+ of the diary films
# (director or one of the first 8 billed actors on the film's Letterboxd page)
sky = {'nodes': [], 'edges': [], 'people': []}
_pc = os.path.join(os.path.dirname(__file__), 'letterboxd_people.csv')
if os.path.exists(_pc):
    import math, random
    with open(_pc, encoding='utf-8') as fh:
        people = [r for r in csv.DictReader(fh, delimiter=';')]
    latest = {}
    for f in diary:
        sl = find_slug(f['t'], f['y'])
        if sl: latest[sl] = f
    for p_ in people:
        p_['films'] = [s for s in p_['films'].split() if s in latest]
    people = [p_ for p_ in people if len(p_['films']) >= 2]
    # directors first when tied, then by name, so the list is stable
    people.sort(key=lambda p_: (-len(p_['films']), p_['role'] != 'd', p_['name']))
    pairs = {}
    for i, p_ in enumerate(people):
        fs = sorted(p_['films'])
        for a in range(len(fs)):
            for b in range(a + 1, len(fs)):
                pairs.setdefault((fs[a], fs[b]), []).append(i)
    ids = sorted({s for pr in pairs for s in pr})
    deg = {s: 0 for s in ids}
    for a, b in pairs: deg[a] += 1; deg[b] += 1
    # Layout: the biggest connected group fills the centre (Fruchterman-Reingold, fixed seed),
    # smaller separate groups sit around it on an ellipse, like separate constellations.
    adj = {s_: set() for s_ in ids}
    for a_, b_ in pairs: adj[a_].add(b_); adj[b_].add(a_)
    seen_c, comps = set(), []
    for s_ in ids:
        if s_ in seen_c: continue
        stack, c = [s_], []
        seen_c.add(s_)
        while stack:
            x = stack.pop(); c.append(x)
            for y in adj[x]:
                if y not in seen_c: seen_c.add(y); stack.append(y)
        comps.append(c)
    comps.sort(key=len, reverse=True)

    def fr(nodes, iters, seed):
        rnd = random.Random(seed)
        pos = {s_: [rnd.random(), rnd.random()] for s_ in nodes}
        k = math.sqrt(1 / len(nodes)); t = 0.15
        es = [(a_, b_) for a_, b_ in pairs if a_ in pos and b_ in pos]
        for _ in range(iters):
            d = {s_: [0.0, 0.0] for s_ in nodes}
            for i, a_ in enumerate(nodes):
                for b_ in nodes[i + 1:]:
                    dx = pos[a_][0] - pos[b_][0]; dy = pos[a_][1] - pos[b_][1]; r = math.hypot(dx, dy) or 1e-4; f = k * k / r
                    d[a_][0] += dx / r * f; d[a_][1] += dy / r * f; d[b_][0] -= dx / r * f; d[b_][1] -= dy / r * f
            for a_, b_ in es:
                dx = pos[a_][0] - pos[b_][0]; dy = pos[a_][1] - pos[b_][1]; r = math.hypot(dx, dy) or 1e-4; f = r * r / k
                d[a_][0] -= dx / r * f; d[a_][1] -= dy / r * f; d[b_][0] += dx / r * f; d[b_][1] += dy / r * f
            for s_ in nodes:
                d[s_][0] += (0.5 - pos[s_][0]) * 0.05; d[s_][1] += (0.5 - pos[s_][1]) * 0.05
                dx, dy = d[s_]; r = math.hypot(dx, dy) or 1e-4
                pos[s_][0] += dx / r * min(r, t); pos[s_][1] += dy / r * min(r, t)
            t *= 0.99
        xs = [v[0] for v in pos.values()]; ys = [v[1] for v in pos.values()]
        w = (max(xs) - min(xs)) or 1; h = (max(ys) - min(ys)) or 1
        return {s_: ((v[0] - min(xs)) / w, (v[1] - min(ys)) / h) for s_, v in pos.items()}

    final = {s_: (0.14 + 0.72 * x, 0.1 + 0.8 * y) for s_, (x, y) in fr(comps[0], 500, 7).items()}
    small = comps[1:]
    for i, c in enumerate(small):
        ang = 2 * math.pi * i / len(small) + 0.3
        cx, cy = 0.5 + 0.47 * math.cos(ang), 0.5 + 0.46 * math.sin(ang)
        sub = fr(c, 200, i) if len(c) > 2 else {s_: (j / max(len(c) - 1, 1), 0.5) for j, s_ in enumerate(c)}
        sc = 0.035 + 0.012 * math.sqrt(len(c))
        for s_, (x, y) in sub.items():
            final[s_] = (min(0.99, max(0.01, cx + (x - 0.5) * sc * 2)), min(0.99, max(0.01, cy + (y - 0.5) * sc * 2)))
    nx = lambda v: v
    ny = lambda v: v
    pos = {s_: list(v) for s_, v in final.items()}
    sky['nodes'] = [{'sl': s_, 't': latest[s_]['t'], 'yr': latest[s_]['y'], 'r': latest[s_]['r'], 'deg': deg[s_], 'po': latest[s_]['po'],
                     'x': round(nx(pos[s_][0]), 4), 'y': round(ny(pos[s_][1]), 4)} for s_ in ids]
    sky['edges'] = [[a, b, ps] for (a, b), ps in pairs.items()]
    sky['people'] = [{'name': p_['name'], 'role': p_['role'], 'films': p_['films']} for p_ in people]
    print('sky:', len(ids), 'films,', len(pairs), 'links,', len(people), 'people; top:',
          ', '.join(f"{p_['name']} ({len(p_['films'])})" for p_ in people[:8]))

# --- the balcony: where the films were made ---------------------------------------------
# scripts/letterboxd_countries.csv: every production country listed on each film's page
countries_out, n_unique = [], 0
_cc = os.path.join(os.path.dirname(__file__), 'letterboxd_countries.csv')
if os.path.exists(_cc):
    with open(_cc, encoding='utf-8') as fh:
        CC = {r['slug']: [c for c in r['countries'].split('|') if c] for r in csv.DictReader(fh, delimiter=';')}
    uniq = {}
    for f in diary:
        sl = find_slug(f['t'], f['y'])
        if sl and sl in CC and CC[sl]: uniq[sl] = f
    n_unique = len(uniq)
    # every film also carries its own countries, so the balcony can be counted for a single year
    for f in diary:
        sl = find_slug(f['t'], f['y'])
        f['cs'] = CC.get(sl, []) if sl else []
    per = {}
    for sl, f in uniq.items():
        for c in CC[sl]: per.setdefault(c, []).append(f['t'])
    countries_out = sorted(([c, len(ts), sorted(ts)] for c, ts in per.items()), key=lambda x: (-x[1], x[0]))
    print('countries:', n_unique, 'films;', ', '.join(f'{c} {n}' for c, n, _ in countries_out[:12]))

out = {'films': diary, 'pile': pile, 'watchlist': watchlist, 'sky': sky, 'countries': countries_out, 'countriesTotal': n_unique}
os.makedirs('src', exist_ok=True)
with open('src/data.json', 'w', encoding='utf-8') as fh:
    json.dump(out, fh, ensure_ascii=False)

print(len(diary), 'diary entries,', len(pile), 'in the pile,', len(watchlist), 'on watchlist,')
print(Counter(f['g'] for f in diary).most_common())
seen = {}
for f in diary:
    if f['r'] is not None and f['avg'] is not None: seen[f['t'] + str(f['y'])] = f
gaps = sorted(((f['r'] - f['avg'], f['t'], f['r'], f['avg']) for f in seen.values() if abs(f['r'] - f['avg']) >= 1.5))
print('pool:', len(gaps), 'films at least 1.5 stars from the crowd')
for g in gaps: print(f'  {g[0]:+.2f}  {g[1]}  you {g[2]}  everyone {g[3]}')
