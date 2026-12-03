"""Samlar omnämnanden (rubrik, källa, datum, länk) från Google Nyheters RSS för en rad sökfrågor om mat i Stockholm.
Kör: python3 collect.py data/mentions.json  -> lägger till nya poster, dubbletter hoppas över."""
import json, re, sys, html, time, urllib.parse, urllib.request
from email.utils import parsedate_to_datetime
QUERIES = [
 'ny restaurang Stockholm', 'nyöppnad restaurang Stockholm', 'krogrecension Stockholm', 'bästa restaurangerna Stockholm',
 'krog Södermalm', 'krog Östermalm', 'krog Vasastan', 'restaurang Kungsholmen', 'restaurang Gamla stan',
 'streetfood Stockholm', 'hamburgare Stockholm bästa', 'pizza Stockholm bästa', 'ramen Stockholm', 'taco Stockholm',
 'café Stockholm nytt', 'bageri Stockholm', 'kanelbulle bästa Stockholm', 'brunch Stockholm',
 'vinbar Stockholm', 'cocktailbar Stockholm', 'Michelin Stockholm restaurang', 'White Guide Stockholm',
 'DN På Stan restaurang', 'Thatsup Stockholm restaurang', 'Time Out Stockholm restaurant', 'krogöppning Stockholm',
 'sushi Stockholm', 'asiatisk restaurang Stockholm', 'italiensk restaurang Stockholm', 'lunch Stockholm restaurang',
]
out = sys.argv[1]
try: db = json.load(open(out))
except Exception: db = []
seen = {m['link'] for m in db}
UA = {'User-Agent': 'personal-food-map/0.1'}
new = 0
for q in QUERIES:
    url = 'https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': q + ' when:120d', 'hl': 'sv', 'gl': 'SE', 'ceid': 'SE:sv'})
    try: x = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode()
    except Exception as e: print('fel', q, e); continue
    for it in re.findall(r'<item>(.*?)</item>', x, re.S):
        g = lambda t: (re.search(f'<{t}[^>]*>(.*?)</{t}>', it, re.S) or [None, ''])[1]
        link, title, src = g('link'), html.unescape(g('title')), html.unescape(g('source'))
        if link in seen: continue
        if src and title.endswith(' - ' + src): title = title[: -len(src) - 3]
        try: date = parsedate_to_datetime(g('pubDate')).date().isoformat()
        except Exception: date = ''
        db.append({'title': title, 'source': src, 'date': date, 'link': link, 'query': q}); seen.add(link); new += 1
    time.sleep(1)
import datetime as dt
cut = (dt.date.today() - dt.timedelta(days=180)).isoformat()
db = [m for m in db if not m['date'] or m['date'] >= cut]
json.dump(db, open(out, 'w'), ensure_ascii=False, indent=0)
print('nya', new, 'totalt', len(db))
