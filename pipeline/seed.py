"""Kurerad grund: kategorier, prisnivå och dina egna ställen. Slås ihop med listor (lists.json) av build_places.py.
Kategorier: street, cafe, lunch, middag, lyx, bar.  Prisnivå 1–4 = under 250 / 250–600 / 600–1200 / över 1200 kr per person (middag med dryck, lunch för lunchställen)."""
CATS = {'street': 'Streetfood', 'cafe': 'Café & bageri', 'lunch': 'Lunch', 'middag': 'Middag', 'lyx': 'Lyxigare middag', 'bar': 'Vin & bar'}

# Kategori per lista (standard) + undantag per ställe
LIST_CAT = {'15 bästa streetfood 2026': 'street', 'Bästa frukostställena': 'cafe', 'Bästa lunchställena': 'lunch',
            'Bästa budgetkrogarna': 'street', 'Michelinkrogarna': 'lyx', '25 bästa restaurangerna 2026': 'middag'}
OVERRIDE = {  # namn: (kategori, prisnivå om Time Out saknar siffror – annars styr siffrorna)
 'Bar Agrikultur': ('bar', 3), 'Ett Hem': ('lyx', 4), 'Miyakodori': ('middag', 3), 'Surfers': ('middag', 3), 'Babette': ('middag', 3),
 'Petri': ('lyx', None), 'Bord': ('middag', 3), 'Leijontornet': ('lyx', 4), 'AG': ('middag', None), 'Tosto': ('middag', None),
 'Bistro Zissou': ('middag', 3), 'Liv': ('middag', 3), 'Nektar': ('middag', 3), 'Lilla Ego': ('middag', 3), 'Mancini': ('lyx', None),
 'Teatergrillen': ('middag', None), 'Lennart & Bror Fisk': ('middag', 3), 'Thongwiset': ('street', 1), 'Gaia Matbar': ('middag', 3),
 'Bar Ottocento': ('bar', 2), 'Farang': ('middag', 3), 'Animo': ('middag', 2), 'PA&Co': ('middag', 3), 'Landbyska Verket': ('middag', 3),
 'Bistrot Paname': ('middag', 2), 'Bird': ('street', 2), 'Savoj': ('bar', 2), 'K25': ('street', 1), 'Gondolen': ('lunch', 3),
 'Coco & Carmen': ('middag', 3), 'Restaurang Dagmar': ('lunch', 2), 'Omnipollos Hatt': ('street', 1), 'Kalf & Hansen': ('street', 1),
 'Misshumasshu': ('lunch', 2), 'Soppteatern (Soup Theatre)': ('lunch', 1), 'Crème Nybrogatan': ('cafe', 1), 'Mahalo': ('cafe', 1),
 'Operakällaren': ('lyx', 4), 'Frantzén': ('lyx', 4),
}
# Michelin-namn i Time Out heter "Dashi, Vasastan" osv – städa
RENAME = {'Soppteatern (Soup Theatre)': 'Soppteatern', 'Bullar&Bröd': 'Bullar & Bröd', 'Adam Albin': 'Adam/Albin'}
SKIP = {'Frantzén'}  # tre ställen i en post, ej en adress

# Ställen från nyhetsflödet (rubriker senaste 120 dagarna) som inte finns på listorna
NEWS = [
 dict(name='Emberlin', cat='lyx', price=4, addr='Stureplan 2', area='Östermalm', blurb='Björn Frantzéns nya grillkrog vid Stureplan – en av höstens mest omskrivna öppningar.'),
 dict(name='Non Grata', cat='middag', price=3, addr='Storgatan 35B', area='Östermalm', blurb='Recenserad i DN På Stan i november: "En välkommen bekantskap namnet till trots".'),
 dict(name="Maison d'Alsace", cat='middag', price=3, addr='', area='', blurb='DN På Stan: "Genuin fransk bistro som förvaltar det kulinariska arvet".'),
 dict(name='Kafé Söder', cat='cafe', price=1, addr='Medborgarplatsen 3', area='Södermalm', blurb='Nytt kafé i de ombyggda Söderhallarna som öppnade i oktober.'),
 dict(name='MXCO', cat='middag', price=3, addr='Klarabergsviadukten 70', area='City', blurb='Prisad i Mexiko och utsedd till en av världens främsta mexikanska restauranger (nov 2026).'),
 dict(name='Bonaccorso', cat='middag', price=2, addr='Runebergsgatan 1', area='Östermalm', blurb='DN På Stan: familjär italienare där entusiasmen vinner över perfektionen.'),
 dict(name='Triton', cat='middag', price=3, addr='', area='Södermalm', blurb='Recenserad av DN, DI och SvD – "prisvärt med vårkänsla".'),
]

# Dina ställen. status: 'tested' (testat & gott) eller 'want' (vill testa)
MINE = {
 'Lilla Ego': ('tested', ''), 'Babette': ('tested', ''), 'Miyakodori': ('tested', ''), 'Coco & Carmen': ('tested', ''),
 'Kanon': ('want', ''), 'Ted': ('want', ''), 'Bar Nîmes': ('want', ''), 'Bord': ('want', ''), 'Solen': ('want', ''),
 'Hantverket': ('want', ''), 'Bonaccorso': ('want', ''), 'Bar Nacka': ('want', 'Vinbar'), 'Bar Agrikultur': ('want', ''),
 'Rolfs kök': ('want', ''), 'Allegrine': ('want', ''), 'Liv': ('want', ''), 'Animo': ('want', ''), 'Triton': ('want', ''),
 'Hongkist': ('want', 'Kantonesiskt, lite mindre lyxigt – testa sizzling black pepper oxfilé'), 'Mellqvist Kaffebar': ('want', ''),
}
# Egna ställen som inte finns i listor/nyheter: kategori, pris (uppskattat), område
MINE_EXTRA = {
 'Kanon': ('middag', 3, 'Södermalm'), 'Ted': ('middag', 3, 'Östermalm'), 'Bar Nîmes': ('bar', 3, 'Vasastan'),
 'Solen': ('middag', 3, ''), 'Hantverket': ('middag', 3, 'Östermalm'), 'Bar Nacka': ('bar', 2, 'Södermalm'),
 'Rolfs kök': ('middag', 3, 'Vasastan'), 'Allegrine': ('middag', 3, 'Norrmalm'), 'Hongkist': ('middag', 2, 'Östermalm'),
}
ALIASES = {'Mellqvist Kaffebar': ['Mellqvist'], 'Coco & Carmen': ['Coco Carmen'], 'Triton': ['Restaurang Triton'],
           'Bar Nîmes': ['Bar Nimes'], 'Adam/Albin': ['Adam Albin', 'Adam & Albin'], 'Amida Kolgrill': ['Amida'], 'Hongkist': ['Restaurang Hongkist', 'Honkist']}

# Adresser som saknades eller tolkades fel i källorna
ADDR = {'Ett Hem': 'Sköldungagatan 2', 'Leijontornet': 'Lilla Nygatan 5', 'Seafood Gastro': 'Södra Blasieholmshamnen 6',
        'Celeste': 'Torkel Knutssonsgatan 24', 'Drop Coffee': 'Wollmar Yxkullsgatan 10', 'PA&Co': 'Riddargatan 8',
        'Soppteatern': 'Sergels torg', 'Coco & Carmen': 'Banérgatan 7', 'Liv': 'Södermalmstorg 1', 'Emberlin': 'Stureplan 2', 'Hongkist': 'Linnégatan 13', 'Bonaccorso': 'Runebergsgatan 1',
        'Mormors Dumplings': 'Bondegatan 58', '800 Grader Slice Shop': 'Kocksgatan 3', 'Non Grata': 'Storgatan 35B',
        'Ruth': 'Surbrunnsgatan 38', 'Bageri Slipen': 'Beckholmsvägen 26', 'M.O.A.S': 'Skånegatan 88'}

# Rubriker som matchar namnet men handlar om något annat (person, musik, sport, annan ort)
EXCLUDE = {'Ekstedt': r'Niklas Ekstedt|Mästerkock', 'Nour': r'Mohammed Nour|Oklah|Netflix', 'Amo': r'stjärnan|förlust',
           'Bord': r'Österlen|Pizza-Bord', 'Bar Nîmes': r'Petter|album|turné|Primi'}

# Pris där Time Out saknar siffror: (nivå, underlag som visas i appen)
PRICE = {
 'Animo': (2, 'Time Out: förrätt ca 115 kr, huvudrätt ca 250 kr'),
 'Ett Hem': (4, 'Avsmakningsmeny – fine dining'), 'Leijontornet': (4, 'Avsmakningsmeny – fine dining'),
 'Farang': (3, 'Uppskattat'), 'Landbyska Verket': (3, 'Uppskattat'), 'Falafelbaren': (1, 'Uppskattat'),
 'Ted': (2, 'Lunch ca 150 kr, helgbrunch ca 170 kr (Novacircle)'),
 'Kanon': (3, 'Uppskattat – vinfokuserad krog, inga prisuppgifter hittade'),
 'Bar Nîmes': (3, 'Uppskattat – recensenter kallar det dyrt'),
 'Solen': (3, 'Michelin €€, Thatsup mellanklass'), 'Hantverket': (3, 'Ca 600–700 kr per person'),
 'Rolfs kök': (3, 'Michelin Bib Gourmand €€'), 'Allegrine': (3, 'Michelin Bib Gourmand €€'),
 'Triton': (3, 'Michelin Bib Gourmand, avsmakningsmeny i tre rätter'), 'Bar Nacka': (2, 'Thatsup: lägre mellanklass'),
 'Hongkist': (2, 'Thatsup: prisvärt'), 'Bonaccorso': (2, 'Thatsup: medelpris'),
 'Emberlin': (4, 'Uppskattat – Frantzéns grillkrog vid Stureplan'), 'MXCO': (3, 'Uppskattat'),
 'Non Grata': (3, 'Uppskattat'), 'Gondolen': (3, 'Uppskattat – lunch ca 225 kr enligt Time Out, middag klart dyrare'), "Maison d'Alsace": (3, 'Uppskattat'), 'Kafé Söder': (1, 'Kafé'),
}
