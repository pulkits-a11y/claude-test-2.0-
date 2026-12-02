"""Dotted US map data for shot 13 (plan section 8 'Dotted map').

Contiguous US outline from Natural Earth 1:110m (public domain), Albers equal-area
projection (standard parallels 29.5 / 45.5, centre -96 / 37.5), 1500 px wide, centred
on (960, 540). Base dots: a 13 px lattice drawn as one dashed stroke per row span
(round caps, 6 px wide, dash period = lattice pitch). Campus dots: 400 lattice points,
weighted towards the college-dense east and the big metro areas, popped in 24 per frame
in a scattered (shuffled) order.

Writes .tesseract-work/build/map.json (and us_outline.json, the lon/lat outline used).
"""
import json, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'build')
os.makedirs(OUT, exist_ok=True)
SHP = '/tmp/claude-0/-home-user-claude-test-2-0-/6437d923-95b6-51ff-a076-8f0b9b20b20a/scratchpad/ne/geopandas/datasets/naturalearth_lowres/naturalearth_lowres.shp'
OUTLINE = os.path.join(OUT, 'us_outline.json')
PITCH = 13.0
WIDTH = 1500.0

if os.path.exists(OUTLINE):
    ring = json.load(open(OUTLINE))
else:
    import shapefile
    r = shapefile.Reader(SHP)
    idx = [i for i, rec in enumerate(r.records()) if 'United States of America' in list(rec)][0]
    s = r.shape(idx)
    parts = list(s.parts) + [len(s.points)]
    ring = [list(p) for p in s.points[parts[0]:parts[1]]]      # part 0 = contiguous US
    json.dump(ring, open(OUTLINE, 'w'))


def albers(lon, lat, lon0=-96.0, lat0=37.5, p1=29.5, p2=45.5):
    r = math.radians
    n = (math.sin(r(p1)) + math.sin(r(p2))) / 2
    c = math.cos(r(p1)) ** 2 + 2 * n * math.sin(r(p1))
    rho = lambda phi: math.sqrt(c - 2 * n * math.sin(r(phi))) / n
    th = n * r(lon - lon0)
    return rho(lat) * math.sin(th), -(rho(lat0) - rho(lat) * math.cos(th))   # y down


P = [albers(x, y) for x, y in ring]
xs, ys = [p[0] for p in P], [p[1] for p in P]
s = WIDTH / (max(xs) - min(xs))
cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
proj = lambda lon, lat: (960 + (albers(lon, lat)[0] - cx) * s, 540 + (albers(lon, lat)[1] - cy) * s)
poly = [(960 + (x - cx) * s, 540 + (y - cy) * s) for x, y in P]
X0 = 960.0 - PITCH * round(750 / PITCH)


def spans(y):
    xs = []
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 <= y < y2) or (y2 <= y < y1):
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


rows, lattice = [], []
ymin, ymax = min(p[1] for p in poly), max(p[1] for p in poly)
y = 540.0 - PITCH * math.floor((540 - ymin) / PITCH)
while y <= ymax:
    for a, b in spans(y):
        x0 = X0 + math.ceil((a - X0) / PITCH) * PITCH
        x1 = X0 + math.floor((b - X0) / PITCH) * PITCH
        if x1 >= x0:
            rows.append([round(y, 2), round(x0, 2), round(x1, 2)])
            k = 0
            while x0 + k * PITCH <= x1 + 1e-6:
                lattice.append((round(x0 + k * PITCH, 2), round(y, 2)))
                k += 1
    y += PITCH
inside = set(lattice)

METROS = [(-71.06, 42.36, 3), (-74.0, 40.7, 4), (-75.2, 39.95, 2.5), (-77.0, 38.9, 2.5), (-78.5, 38.03, 1.5),
          (-78.6, 35.8, 2), (-84.4, 33.75, 2.5), (-81.4, 28.5, 2.2), (-80.3, 26.0, 1.2), (-86.8, 36.2, 1.5),
          (-83.0, 40.0, 2.5), (-83.7, 42.3, 2), (-87.6, 41.9, 3), (-86.5, 39.2, 1.5), (-89.4, 43.1, 1.5),
          (-93.3, 45.0, 1.5), (-90.2, 38.6, 1.2), (-97.7, 30.3, 2), (-96.8, 32.8, 2), (-95.4, 29.8, 1.5),
          (-90.1, 30.2, 0.8), (-105.0, 39.8, 1.2), (-111.9, 33.4, 1.2), (-111.9, 40.7, 0.8), (-118.2, 34.05, 2.5),
          (-122.2, 37.7, 2), (-122.3, 47.6, 1.2), (-122.7, 45.5, 0.6), (-77.86, 40.8, 1.5), (-76.5, 42.4, 1.2),
          (-97.4, 35.4, 0.8), (-91.5, 41.7, 0.8), (-84.5, 38.0, 1.0), (-81.0, 34.0, 1.0), (-87.5, 33.2, 1.0),
          (-89.5, 34.4, 0.6), (-72.9, 41.3, 1.5), (-79.9, 40.4, 1.2), (-81.7, 41.5, 1.0), (-94.6, 39.1, 0.8),
          (-96.7, 40.8, 0.6), (-106.6, 35.1, 0.5), (-117.2, 32.7, 1.0), (-121.5, 38.6, 0.8), (-116.2, 43.6, 0.4)]
rnd = random.Random(400)
tot = sum(m[2] for m in METROS)
chosen, order = set(), []
while len(order) < 400:
    t = rnd.uniform(0, tot)
    for lon, lat, wgt in METROS:
        t -= wgt
        if t <= 0:
            break
    x, y = proj(lon + rnd.gauss(0, 1.1), lat + rnd.gauss(0, 0.8))
    q = (round(X0 + round((x - X0) / PITCH) * PITCH, 2), round(540.0 + round((y - 540) / PITCH) * PITCH, 2))
    if q in inside and q not in chosen:
        chosen.add(q)
        order.append(q)
rnd.shuffle(order)
batches = [order[i:i + 24] for i in range(0, 400, 24)]
json.dump({"pitch": PITCH, "rows": rows, "campus_batches": batches, "lattice_points": len(lattice)},
          open(os.path.join(OUT, 'map.json'), 'w'))
print('rows', len(rows), 'lattice dots', len(lattice), 'campus batches', len(batches),
      'x range', round(min(p[0] for p in poly)), round(max(p[0] for p in poly)),
      'y range', round(ymin), round(ymax))
