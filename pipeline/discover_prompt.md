# Uppgift: hitta nya matställen i Stockholm

Du kör i ett GitHub-repo för en personlig matkarta. Arbeta bara med filerna som nämns här.

1. Läs `data/mentions.json`. Den innehåller rubriker från Google Nyheter (title, source, date, link). Titta bara på poster från de **senaste 21 dagarna** (dagens datum står i `data/places.json` under `updated`).
2. Läs `data/places.json` och `data/discovered.json` (om den finns). Ställen som redan finns där ska inte läggas till igen. Jämför namn utan hänsyn till stora/små bokstäver och accenter.
3. Hitta **namngivna** restauranger, kaféer, bagerier, barer och streetfood-ställen **i Stockholms stad med närmaste förorter** som rubrikerna handlar om: nyöppningar, recensioner, priser, utmärkelser, hyllningar.
   Hoppa över: kedjor (McDonald's, Burger King, Max, Taco Bell, Five Guys, Pizza Hut, Espresso House m.fl.), ställen i andra städer, ställen som stänger, och rubriker som handlar om personer, musik, sport eller annat.
4. För varje kandidat: använd WebSearch för att bekräfta **adress i Stockholm**, typ av ställe och prisnivå. Hittar du ingen säker adress – hoppa över stället.
5. Lägg till kandidaterna sist i `data/discovered.json` (en JSON-lista; skapa filen med `[]` om den saknas). Högst 15 nya per körning. Varje post:

```json
{
  "name": "Exakt namn",
  "cat": "street | cafe | lunch | middag | lyx | bar",
  "price": 1,
  "price_src": "Kort underlag, t.ex. 'Huvudrätter ca 250 kr (Thatsup)' eller 'Uppskattat'",
  "addr": "Gatunamn 12",
  "area": "Södermalm",
  "blurb": "En mening på svenska med egna ord om vad stället är och varför det uppmärksammas.",
  "found": "ÅÅÅÅ-MM-DD",
  "sources": [{"title": "Rubriken", "source": "Mediet", "date": "ÅÅÅÅ-MM-DD", "link": "länken från mentions.json"}]
}
```

Prisnivå per person för en vanlig middag med dryck (lunch för lunchställen): 1 = under 250 kr, 2 = 250–600 kr, 3 = 600–1200 kr, 4 = över 1200 kr.
"lyx" är för avsmakningsmenyer och fine dining; "lunch" bara för ställen som främst är lunchställen.

6. Ändra inga andra filer. Skriv till sist en kort sammanfattning: vilka ställen du lade till och vilka du hoppade över och varför.
