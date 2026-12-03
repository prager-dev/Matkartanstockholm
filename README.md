# Matkartan Stockholm

Din egen karta över Stockholms matställen, med filter för typ och pris. Den bygger på vad som skrivs i media och på kurerade listor, inte på Google-betyg.

## Så fungerar det

```
pipeline/fetch_lists.py    hämtar Time Outs topplistor till build/pages/
pipeline/collect.py        (för nästa steg) allmänna rubriker från Google Nyheters RSS (mat i Stockholm), sparas i data/mentions.json
pipeline/parse_lists.py    Time Outs topplistor 2026 -> namn, adress, pris, kort beskrivning
pipeline/seed.py           kurerat: kategorier, prisnivåer, dina egna ställen (Testat / Vill testa), nya ställen från nyheterna
pipeline/build_places.py   slår ihop allt, geokodar (OpenStreetMap), räknar omnämnanden per ställe, sätter poäng -> data/places.json
pipeline/build_map.py      ritar egen baskarta (vatten, parker, gator) ur ett OpenStreetMap-utdrag -> basemap.json
pipeline/build_app.py      sätter ihop dist/ (index.html + places.json + basemap.json) som publiceras
```

### Poäng
- **Hype (0–100):** plats på kurerade listor (bättre placering ger mer) plus antal *unika* medier som nämnt stället i en rubrik de senaste 120 dagarna.
- **Trendar:** minst 2 omnämnanden de senaste 30 dagarna, och de flesta omnämnandena är nya.

## Automatisk uppdatering

GitHub Actions (`.github/workflows/update.yml`) kör varje natt:

1. `fetch_lists.py` + `parse_lists.py` – hämtar Time Outs topplistor; nya ställen på listorna kommer med automatiskt.
2. `build_places.py` – söker Google Nyheter för varje ställe, räknar omnämnanden de senaste 120 dagarna, geokodar nya adresser, räknar om hype och trend.
3. `build_app.py` – bygger `dist/`, som publiceras på GitHub Pages.

Ny data sparas tillbaka i repot (`data/`), så att historiken syns.

Kör lokalt:

```bash
python3 pipeline/fetch_lists.py && python3 pipeline/parse_lists.py
python3 pipeline/build_places.py
python3 pipeline/build_app.py
```

Lägg till ett eget ställe genom att skriva in det i `MINE` (och `MINE_EXTRA` om det inte redan finns på någon lista) i `pipeline/seed.py`.
