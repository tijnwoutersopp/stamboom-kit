---
name: stamboom-onderzoek
description: Zoeken en lezen voor een stamboom die met dit pakket is gemaakt. Gebruik dit bij het zoeken naar voorouders, het lezen van akten of scans, het kiezen van archieven, of het verdelen van leeswerk.
---

# Zoeken en lezen

Werk in de map van de stamboom (daar staat `doen.py`). Lees eerst `AFSPRAKEN.md` en `WERKWIJZE.md` daar. Die gaan voor op alles hier.

1. **Een vraag.** Bijvoorbeeld: wie waren de ouders van p0011? Kijk in `onderzoek/zoeklog.csv` en `onderzoek/afgewezen.csv` of het al gedaan is.
2. **Eerst thuis.** Is alles gelezen wat de familie zelf heeft?
3. **Zoeken.** Kies het archief met `archieven/LEESMIJ.md` en kijk in `archieven/goedkeuringen.md` wat er mag. `python doen.py gaten` toont welke akten er zouden moeten zijn. Voor adressen en zoekmanieren: `references/zoekhandboek.md` bij deze skill (Engels, naslag). Elke zoekvraag komt in het zoeklog. "Niet gevonden" mag pas als dezelfde vraag iets vindt dat er zeker is.
4. **Meteen lezen.** Haal alleen op wat je nu gaat lezen. Lees de hele akte: ook getuigen, peters, aangevers, beroepen, handtekeningen en de kantlijn.
5. **Vastleggen.** `python doen.py akte <soort>` maakt een leeg bestand met alle vakken. Werk je als helper, zet de vakken dan in je eigen map; de verwerker maakt de akte. Schrijf namen zoals ze er staan. Onleesbaar is `[?]`. Je vermoeden komt in `onderzoek/notities/`.
6. **Voorstel.** Stel een label voor, met wat ervoor en ertegen spreekt. Naam en plaats alleen is geen bewijs: er moeten twee andere gegevens bij passen.
7. **Klaar met een boek?** Vul `leeslog.csv` en `namen.csv` en draai `python doen.py namen <bestand.csv>` en `python doen.py leesstand`.

Lezen: `handboek/oud-schrift.md`, `akten.md` en `talen.md`. Naamgenoten: `handboek/namen.md`. Werk verdelen: `handboek/sessies.md`.

Stop op een lijn als twee zoekrondes na elkaar niets nieuws gaven. Schrijf de reden in `onderzoek/open.csv`.
