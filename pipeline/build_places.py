"""Slår ihop listor + nyheter + dina ställen -> data/places.json (med koordinater, omnämnanden och poäng).
Kör: python3 pipeline/build_places.py   (cachar geokodning och nyhetssök i data/)"""
import json, re, time, unicodedata, urllib.parse, urllib.request, html, math, os, datetime as dt
from email.utils import parsedate_to_datetime
import sys; sys.path.insert(0, os.path.dirname(__file__))
from seed import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)
UA = {'User-Agent': 'personal-food-map/0.1'}
TODAY = dt.date.today()

def norm(s):
    s = unicodedata.normalize('NFKD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', ' ', s.replace('&', ' och ')).strip()
def slug(s): return norm(s).replace(' ', '-')
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode('utf-8', 'ignore')

places = {}
def add(name, **kw):
    name = RENAME.get(name, name)
    p = places.setdefault(norm(name), dict(name=name, cat=None, price=None, price_src='', addr='', area='', blurb='', sources=[], status=None, note='', price_est=False))
    for k, v in kw.items():
        if k == 'source': p['sources'].append(v)
        elif v and not p.get(k): p[k] = v
    return p

PRICE_RE = re.compile(r'SEK\s*(\d[\d ]*\d)(?:\s*[–-]\s*(\d[\d ]*\d))?|(\d[\d ]*\d)(?:\s*[–-]\s*(\d[\d ]*\d))?\s*(?:kronor|kr\b|SEK)')
def price_level(line):
    """Första beloppet med valuta i Time Outs prisrad -> (nivå 1–4, mening som underlag). Mitt i intervallet, per person."""
    for m in PRICE_RE.finditer(line):
        a, c = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        lo = int(a.replace(' ', '')); hi = int(c.replace(' ', '')) if c else lo
        if lo < 50: continue
        v = (lo + hi) / 2
        if re.search(r'för två personer|for two|nota för två', line): v /= 2
        sent = next((s for s in re.split(r'(?<=[a-zåäö]\.)\s*(?=[A-ZÅÄÖ])', line) if m.group(0) in s), m.group(0)).strip()
        return (1 if v < 250 else 2 if v < 600 else 3 if v <= 1200 else 4), sent[:140]
    return None, ''

for e in json.load(open(D('build', 'lists.json'))):
    name = re.sub(r',.*', '', e['name']).strip()
    if name in SKIP: continue
    m = re.search(r'(?:Adress:?\s*|Address:\s*|Available at\s*)?([A-ZÅÄÖ][a-zåäöéü]+(?:[ -][A-Za-zåäöÅÄÖ.:]+)*\s\d+[A-Za-z]?(?:[–-]\d+)?)', e['addr_line'])
    cat, pr = OVERRIDE.get(name, (LIST_CAT[e['list']], None))
    lvl, why = price_level(e['addr_line'])
    if lvl and not places.get(norm(RENAME.get(name, name)), {}).get('price_src'):
        pr, src = lvl, f"{e['source']}: {why}"
    else: src = ''
    p0 = add(name, cat=cat, price=pr, price_src=src, addr=m.group(1) if m else '', area=e['area'],
        blurb=e['blurb'] if len(e['blurb']) >= 45 and not e['blurb'].startswith(name) else '', source=dict(kind='lista', source=e['source'], label=e['list'] + (f" – plats {e['rank']}" if e['rank'] else ''), rank=e['rank'], url=e['url']))
for n in NEWS:
    add(n['name'], cat=n['cat'], addr=n['addr'], area=n['area'], blurb=n['blurb'])
DISC_PRICE = {}
if os.path.exists(D('data', 'discovered.json')):
    for d in json.load(open(D('data', 'discovered.json'))):
        if not d.get('name') or not d.get('addr'): continue
        src = (d.get('sources') or [{}])[0]
        add(d['name'], cat=d.get('cat') if d.get('cat') in CATS else 'middag', addr=d['addr'], area=d.get('area', ''), blurb=d.get('blurb', ''),
            source=dict(kind='upptäckt', source='AI-genomgång', label=f"hittad {d.get('found', '')} via {src.get('source', 'nyheterna')}", rank=None, url=src.get('link', '')))
        if d.get('price') in (1, 2, 3, 4): DISC_PRICE[d['name']] = (d['price'], d.get('price_src') or 'Uppskattat')
for name, (cat, pr, area) in MINE_EXTRA.items():
    add(name, cat=cat, area=area)
for name, (st, note) in MINE.items():
    p = add(name); p['status'] = st; p['note'] = note
for p in places.values():
    p['aliases'] = ALIASES.get(p['name'], [])
    if p['name'] in PRICE or p['name'] in DISC_PRICE:
        p['price'], p['price_src'] = PRICE.get(p['name']) or DISC_PRICE[p['name']]; p['price_est'] = p['price_src'].startswith('Uppskattat')
    if p['price'] is not None and not p['price_src']: p['price_est'] = True
    if p['price'] is None: p['price'], p['price_est'] = {'street':1,'cafe':1,'lunch':2,'middag':3,'lyx':4,'bar':2}[p['cat'] or 'middag'], True

# ---- Koordinater: adress via Nominatim, sedan "snäpp" till OSM-ställe med samma namn inom 300 m
pois = json.load(open(D('build', 'pois.json')))
byname = {}
for q in pois: byname.setdefault(norm(q['name']), []).append(q)
gc_path = D('data', 'geocache.json'); gc = json.load(open(gc_path)) if os.path.exists(gc_path) else {}
def geocode(addr):
    if addr in gc: return gc[addr]
    time.sleep(1.1)
    try: r = json.loads(get('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': addr + ', Stockholm', 'format': 'json', 'limit': 1, 'countrycodes': 'se'})))
    except Exception as ex: print('geo-fel', addr, ex); return None
    gc[addr] = [float(r[0]['lat']), float(r[0]['lon'])] if r else None
    return gc[addr]
def dist(a, b): return math.hypot((a[0]-b[0]) * 111000, (a[1]-b[1]) * 56700)
for p in places.values():
    cands = [q for n in [p['name']] + p['aliases'] for k in (norm(n), norm('restaurang ' + n), norm(n + ' restaurang')) for q in byname.get(k, [])]
    if p['name'] in ADDR: p['addr'] = ADDR[p['name']]
    a = geocode(p['addr']) if p['addr'] else None
    if a:
        near = sorted((dist(a, (q['lat'], q['lon'])), q) for q in cands)
        q = near[0][1] if near and near[0][0] < 300 else None
        p['lat'], p['lon'], p['loc'] = (q['lat'], q['lon'], 'osm') if q else (a[0], a[1], 'adress')
    elif len(cands) >= 1:
        cands.sort(key=lambda q: dist((59.334, 18.065), (q['lat'], q['lon'])))
        q = cands[0]; p['lat'], p['lon'], p['loc'] = q['lat'], q['lon'], 'osm' if len(cands) == 1 else 'osm-osäker'
        if not p['addr'] and q['addr']: p['addr'] = q['addr']
    else: p['lat'] = p['lon'] = None; p['loc'] = 'saknas'
    q = next((q for q in cands if q.get('web')), None)
    p['web'] = q['web'] if q else ''
json.dump(gc, open(gc_path, 'w'), ensure_ascii=False, indent=0)

# ---- Omnämnanden i nyheter (Google Nyheter RSS, 120 dagar). Kräver att namnet står i rubriken.
FOOD = r'krog|restaurang|bar\b|vinbar|kafé|café|bageri|meny|kock|recension|öppnar|stjärn|michelin|lunch|middag|pizza|burgare|taco|sushi|ramen|bistro|matsal|grill|dumpling|korv|kebab|italiensk|fransk|asiatisk'
AMBIG = {'liv', 'bord', 'ted', 'solen', 'kanon', 'ag', 'bird', 'ruth', 'eken', 'amo', 'cong', 'petri', 'animo', 'nektar', 'sempre', 'mahalo', 'tosto', 'surfers', 'xulo', 'savoj', 'k25', 'fomo', 'ergo', 'nour', 'aira', 'dashi', 'celeste', 'etoile', 'triton', 'gondolen', 'pataka', 'emberlin', 'farang', 'mancini'}
OTHER_CITY = r'Göteborg|Malmö|Uppsala|Örebro|Umeå|Motala|Helsingborg|Linköping|Västerås|Köpenhamn|Oslo|London|Paris|New York|Båstad|Österlen'
os.makedirs(D('data', 'news'), exist_ok=True)
for p in places.values():
    f = D('data', 'news', slug(p['name']) + '.json')
    cached = json.load(open(f)) if os.path.exists(f) else None
    if not cached or cached.get('fetched') != TODAY.isoformat():
        q = f'"{p["name"]}" Stockholm when:120d'
        x = None
        for wait in (0, 20, 60, 120):
            time.sleep(wait)
            try: x = get('https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': q, 'hl': 'sv', 'gl': 'SE', 'ceid': 'SE:sv'})); break
            except Exception as ex: print('nyhetsfel, försöker igen', p['name'], ex)
        try:
            if x is None: raise RuntimeError('gav upp')
            x = x or get('https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': q, 'hl': 'sv', 'gl': 'SE', 'ceid': 'SE:sv'}))
            items = []
            for it in re.findall(r'<item>(.*?)</item>', x, re.S):
                g = lambda t: html.unescape((re.search(f'<{t}[^>]*>(.*?)</{t}>', it, re.S) or [None, ''])[1])
                t, s = g('title'), g('source')
                if s and t.endswith(' - ' + s): t = t[:-len(s)-3]
                try: d = parsedate_to_datetime(g('pubDate')).date().isoformat()
                except Exception: d = ''
                items.append(dict(title=t, source=s, date=d, link=g('link')))
            cached = dict(fetched=TODAY.isoformat(), items=items); json.dump(cached, open(f, 'w'), ensure_ascii=False)
        except Exception as ex:
            print('nyhetsfel', p['name'], ex); cached = cached or dict(items=[])
        time.sleep(4)
    names = [p['name']] + p['aliases']
    pat = re.compile(r'(?<![\wåäö])(' + '|'.join(re.escape(n) for n in names) + r')(?![\wåäö])')
    keep, seen = [], set()
    for it in cached['items']:
        t = it['title']
        if not pat.search(t) or re.search(OTHER_CITY, t): continue
        if p['name'] in EXCLUDE and re.search(EXCLUDE[p['name']], t): continue
        if norm(p['name']) in AMBIG and not (re.search(FOOD, t, re.I) or re.match(re.escape(p['name']) + r'\s*[:–-]', t)): continue
        k = norm(t)[:60]
        if k in seen: continue
        seen.add(k); keep.append(it)
    keep.sort(key=lambda i: i['date'], reverse=True)
    p['news'] = keep[:12]

# ---- Poäng: hype (hur mycket det pratas om) + trend (senaste 30 dagarna jämfört med tidigare)
for p in places.values():
    d30 = sum(1 for i in p['news'] if i['date'] and (TODAY - dt.date.fromisoformat(i['date'])).days <= 30)
    d120 = len(p['news']); srcs = len({i['source'] for i in p['news']})
    lists = [s for s in p['sources'] if s['kind'] == 'lista']
    list_pts = sum(3 + (max(0, 16 - s['rank']) / 5 if s['rank'] else 1) for s in lists)
    news_pts = min(srcs, 8) * 1.5 + min(d120, 12) * 0.5
    p['m30'], p['m120'], p['msrc'] = d30, d120, srcs
    p['raw'] = list_pts + news_pts
    p['trending'] = d30 >= 2 and d30 * 3 >= d120 - d30
mx = max(p['raw'] for p in places.values()) or 1
for p in places.values(): p['score'] = round(100 * math.sqrt(p['raw'] / mx))

out = sorted(places.values(), key=lambda p: -p['score'])
for p in out: p['id'] = slug(p['name']); p.pop('raw')
json.dump(dict(updated=TODAY.isoformat(), cats=CATS, places=out), open(D('data', 'places.json'), 'w'), ensure_ascii=False, indent=0)
print(len(out), 'ställen;', sum(1 for p in out if p['lat']), 'med position')
for p in out: print(f"{p['score']:3} {p['name'][:22]:22} {p['cat']:7} {p['price']} {p['loc']:10} m30={p['m30']} m120={p['m120']} src={p['msrc']} {'TREND' if p['trending'] else ''} {p['status'] or ''}")
