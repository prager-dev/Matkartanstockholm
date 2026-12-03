"""Sätter ihop dist/: index.html (med Leaflet-css inbakad), places.json, basemap.json."""
import os, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{R}/dist', exist_ok=True)
css = open(f'{R}/build/leaflet.css').read()
html = open(f'{R}/app/template.html').read().replace('/*LEAFLETCSS*/', css)
open(f'{R}/dist/index.html', 'w').write(html)
shutil.copy(f'{R}/data/places.json', f'{R}/dist/places.json')
shutil.copy(f'{R}/build/basemap.json', f'{R}/dist/basemap.json')
print('dist klar')
