"""Läser Time Out-listor (sparade html-sidor) -> lista med {name, area, rank, list, blurb, addr, price_sek, url}."""
import re, html, json, sys, glob, os
LISTS = {  # fil -> (källa, listnamn, url)
 'to_rest': ('Time Out', '25 bästa restaurangerna 2026', 'https://www.timeout.com/sv/stockholm/restauranger/stockholms-basta-restauranger'),
 'to_street': ('Time Out', '15 bästa streetfood 2026', 'https://www.timeout.com/sv/stockholm/restauranger/stockholms-basta-streetfood'),
 'to_frukost': ('Time Out', 'Bästa frukostställena', 'https://www.timeout.com/sv/stockholm/restauranger/stockholms-basta-frukoststallen'),
 'to_lunch': ('Time Out', 'Bästa lunchställena', 'https://www.timeout.com/stockholm/restaurants/stockholms-best-lunch-restaurants'),
 'to_cheap': ('Time Out', 'Bästa budgetkrogarna', 'https://www.timeout.com/stockholm/restaurants/stockholms-best-cheap-eats-from-tunnbroedsrulle-to-meze-feasts'),
 'to_michelin': ('Time Out', 'Michelinkrogarna', 'https://www.timeout.com/sv/stockholm/restauranger/michelinrestauranger-stockholm'),
}
def txt(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' | ', s))).strip()
def main():
    out = []
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'pages')
    dest = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'build', 'lists.json')
    if not os.path.exists(os.path.join(d, 'to_rest.html')): print('inga sparade sidor – behåller', dest); return
    for key, (src, lst, url) in LISTS.items():
        f = os.path.join(d, key + '.html')
        if not os.path.exists(f): continue
        x = open(f, errors='ignore').read()
        heads = [(m.start(), txt(m.group(1)).strip(' |')) for m in re.finditer(r'<h3[^>]*>(.*?)</h3>', x, re.S)]
        heads = [(p, h) for p, h in heads if h and len(h) < 80]
        for i, (p, h) in enumerate(heads):
            seg = txt(x[p: heads[i+1][0] if i+1 < len(heads) else p + 15000])
            m = re.match(r'(\d+)\.\s*(.+)', h)
            rank, title = (int(m.group(1)), m.group(2).strip(' |')) if m else (None, h)
            name, _, area = title.partition(',')
            if not m and '–' in title: name, area = title.split('–', 1)[0], title.split(',', 1)[1] if ',' in title else ''
            name = name.strip(); area = re.sub(r'–.*', '', area).strip()
            parts = [s.strip() for s in seg.split('|') if len(s.strip()) > 30]
            blurb = next((parts[j+1] for j, s in enumerate(parts[:-1]) if False), '')
            for lab in ('Vad det är:', 'What is it:'):
                k = seg.find(lab)
                if k >= 0: blurb = seg[k+len(lab):].strip(' |').split(' | ')[0]; break
            if not blurb and parts: blurb = parts[0]
            addr = next((s for s in parts if re.search(r'(kronor|SEK|kr\b)', s) and re.search(r'\d', s)), '')
            price = [int(n.replace(' ', '')) for n in re.findall(r'(\d[\d ]{1,5})\s*(?:–|-|kronor|SEK|kr)', addr)]
            out.append({'name': name, 'area': area, 'rank': rank, 'source': src, 'list': lst, 'url': url,
                        'blurb': blurb[:230], 'addr_line': addr[:200], 'price_nums': price})
    if len(out) < 40: print('för få poster (', len(out), ') – behåller', dest); return
    json.dump(out, open(dest, 'w'), ensure_ascii=False, indent=1)
    print(len(out), 'poster från listorna')

if __name__ == '__main__':
    main()
