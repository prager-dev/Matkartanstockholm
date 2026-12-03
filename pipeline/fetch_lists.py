"""Hämtar Time Outs topplistor (sex sidor) till build/pages/. Behåller förra versionen om en sida inte går att hämta."""
import os, sys, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from parse_lists import LISTS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(ROOT, 'build', 'pages'); os.makedirs(out, exist_ok=True)
for key, (_, _, url) in LISTS.items():
    try:
        x = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (personal food map)'}), timeout=40).read()
        if len(x) < 50000: raise RuntimeError(f'för kort svar ({len(x)} byte)')
        open(os.path.join(out, key + '.html'), 'wb').write(x); print('ok', key)
    except Exception as e: print('kunde inte hämta', key, e)
