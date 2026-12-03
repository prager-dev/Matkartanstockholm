"""Bygger kartlager (vatten, parker, gator) + ett register över matställen ur ett OSM-utdrag."""
import json, sys, osmium
from shapely import wkb, ops
from shapely.geometry import box, LineString, Point, mapping, shape
from shapely.geometry.polygon import orient

PBF, OUT = sys.argv[1], sys.argv[2]
BB = box(17.90, 59.26, 18.20, 59.39)
fab = osmium.geom.WKBFactory()
water, parks, roads, coast, pois = [], [], {}, [], []
RANK = {'motorway':1,'trunk':1,'primary':1,'secondary':2,'tertiary':2,'residential':3,'living_street':3,'pedestrian':3,'unclassified':3}
FOOD = {'restaurant','cafe','bar','pub','fast_food','ice_cream','food_court'}

class H(osmium.SimpleHandler):
    def area(self, a):
        t = a.tags
        kind = None
        if t.get('natural') == 'water' or t.get('waterway') == 'riverbank' or t.get('landuse') in ('basin','reservoir'): kind = water
        elif t.get('leisure') in ('park','garden') or t.get('landuse') in ('forest','grass','cemetery','recreation_ground','meadow') or t.get('natural') == 'wood': kind = parks
        if kind is None: return
        try: g = wkb.loads(fab.create_multipolygon(a), hex=True)
        except Exception: return
        if g.intersects(BB): kind.append(g.intersection(BB))
    def way(self, w):
        t = w.tags
        hw = t.get('highway')
        try:
            if t.get('natural') == 'coastline':
                coast.append(wkb.loads(fab.create_linestring(w), hex=True))
            elif hw in RANK:
                g = wkb.loads(fab.create_linestring(w), hex=True)
                if g.intersects(BB): roads.setdefault(RANK[hw], []).append(g.intersection(BB))
        except Exception: pass
    def _poi(self, o, lon, lat):
        t = o.tags
        am, shop = t.get('amenity'), t.get('shop')
        if (am in FOOD or shop in ('bakery','pastry','deli')) and 'name' in t:
            pois.append({'name': t['name'], 'type': am or shop, 'cuisine': t.get('cuisine',''), 'lat': round(lat,6), 'lon': round(lon,6),
                         'addr': ' '.join(x for x in (t.get('addr:street',''), t.get('addr:housenumber','')) if x),
                         'web': t.get('website') or t.get('contact:website',''), 'osm': f"{o.__class__.__name__[0].lower()}{o.id}"})
    def node(self, n):
        if n.location.valid(): self._poi(n, n.location.lon, n.location.lat)

H().apply_file(PBF, locations=True, idx='flex_mem')

# Hav: polygonisera kustlinjen + ramen; vatten ligger till höger om kustlinjens riktning.
cl = [c.intersection(BB) for c in coast if c.intersects(BB)]
faces = list(ops.polygonize(ops.unary_union(cl + [BB.boundary])))
votes = [0]*len(faces)
for c in coast:
    cs = list(c.coords)
    for (x1,y1),(x2,y2) in zip(cs, cs[1:]):
        mx, my, dx, dy = (x1+x2)/2, (y1+y2)/2, x2-x1, y2-y1
        L = (dx*dx+dy*dy)**.5 or 1
        for sgn in (1,-1):
            p = Point(mx + sgn*dy/L*1e-5, my - sgn*dx/L*1e-5)   # sgn=1 -> höger sida (vatten)
            for i,f in enumerate(faces):
                if f.contains(p): votes[i] += sgn; break
sea = [f for f,v in zip(faces,votes) if v > 0]
print('coast faces', len(faces), 'sea faces', len(sea))

def fc(geoms, tol):
    g = ops.unary_union(geoms).simplify(tol, preserve_topology=True)
    j = json.loads(json.dumps(mapping(g)), parse_float=lambda s: round(float(s),5))
    return {'type':'Feature','properties':{},'geometry':j}
layers = {'water': fc(water+sea, 0.00004), 'parks': fc([p for p in parks if p.area > 2e-8], 0.00005)}
for r,ls in roads.items(): layers[f'roads{r}'] = fc(ls, 0.00003)
json.dump(layers, open(f'{OUT}/basemap.json','w'), separators=(',',':'))
json.dump(pois, open(f'{OUT}/pois.json','w'), ensure_ascii=False)
print('pois', len(pois))
