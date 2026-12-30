---
name: stamboom-starten
description: Zet een nieuwe stamboom op. Gebruik dit als iemand een stamboom of familiegeschiedenis wil beginnen, "begin een nieuwe stamboom" zegt, of de voorbeeldfamilie wil bekijken. Stelt de startvragen en maakt een eigen map met gegevens, controles en app.
---

# Een nieuwe stamboom beginnen

Het pakket staat twee mappen boven dit bestand (`${CLAUDE_PLUGIN_ROOT}` als het een geïnstalleerde plugin is). Praat in gewone woorden; de ander is meestal geen programmeur.

**Alleen oefenen?** `python <pakket>/gereedschap/nieuw.py <map> --voorbeeld`, daarna in die map `python doen.py bouw` en `python doen.py bekijk`. Klaar.

## 1. De startvragen

Stel ze in deze volgorde, hoogstens drie tegelijk. "Weet ik niet" is een goed antwoord. Vul nooit zelf iets in.

1. **Wie staat in het midden?** Een persoon, of broers en zussen met dezelfde ouders.
2. **Wat weet de familie al?** Ouders, grootouders, en verder terug zover het gaat. Volledige namen, en van wie overleden is ook data, plaatsen en werk.
3. **Wie leeft er nog?** Vraag dit voor iedereen. Twijfel wordt "onbekend"; de app behandelt die als levend.
4. **Welke tak gaat voor?** Bijvoorbeeld de achternaam.
5. **Wat ligt er thuis?** Papieren, foto's, een stamboom van een familielid, iemand die veel weet. Mag dat gebruikt worden?
6. **Ligt er iets gevoelig?** Wat willen ze niet in de app?
7. **Grenzen.** Hoeveel ruimte op de schijf (gewoon: 10 GB)? Mag het iets kosten (gewoon: nee)? Tot hoeveel procent van het weekverbruik van Claude (gewoon: 60)?
8. **Archieven.** Lees `sjabloon/archieven/goedkeuringen.md` in het pakket. De maker kreeg bij een paar archieven toestemming. Vraag voor elk archief daaruit dat bij de streek van deze familie past: geldt dat ook voor jou? Heeft de familie nog andere toestemmingen? Geen antwoord is geen ja.
9. **Wie gaat het bekijken**, en moet het ooit online? Alleen noteren, nu niets doen.

## 2. De map maken

- Kies samen een plek buiten dit pakket, en liever niet in een map die vanzelf naar een cloud gaat.
- Schrijf de antwoorden in een tijdelijk `antwoorden.json`, niet in het pakket, volgens `gereedschap/antwoorden-voorbeeld.json`. De nummers onder "mensen": 1 is het midden, een vader is twee keer het nummer van het kind, een moeder dat plus een. Dus 2 en 3 zijn de ouders, 4 tot en met 7 de grootouders.
- `python <pakket>/gereedschap/nieuw.py <map> --antwoorden antwoorden.json`
- Zet de antwoorden op vraag 5, 6 en 9 in `AFSPRAKEN.md` van de nieuwe map, onder "Van deze familie", en die op vraag 8 in `archieven/goedkeuringen.md` daar, onder "Voor deze stamboom". Verwijder daarna je eigen `antwoorden.json`.
- In de nieuwe map: `python doen.py bouw`, dan `python doen.py bekijk`.

## 3. De tien lessen

Lees de tien belangrijkste lessen bovenin `LESSEN.md` van de nieuwe map. Vertel de eigenaar in een paar zinnen wat dat betekent: eerst lezen en dan pas ophalen, liever een open plek dan een fout, en een ander kijkt altijd na.

## 4. Overdragen

Laat de namen nakijken. Vraag om de nieuwe map in Claude Code te openen en daar verder te gaan. Begin met wat er thuis ligt, niet met een archief.
