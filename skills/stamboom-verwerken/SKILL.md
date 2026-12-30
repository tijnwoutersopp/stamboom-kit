---
name: stamboom-verwerken
description: Goedgekeurde vondsten in een stamboom en de app zetten, het verhaal schrijven, controles draaien en de app testen, voor een stamboom die met dit pakket is gemaakt.
---

# Verwerken

Een sessie tegelijk schrijft in `gegevens/`. Lees eerst `GEGEVENS.md` en `AFSPRAKEN.md` in de map van de stamboom.

1. Neem alleen vondsten die zijn nagekeken. Bundel ze.
2. Werk bij: de akte, de persoon, de stap naar de ouder met label, `plaatsen.json`. Een reden komt in `onderzoek/notities/`.
3. `python doen.py controle`. Los elke fout op in de gegevens. Maak een controle nooit soepeler om erlangs te komen; klopt de controle zelf niet, leg dat dan voor.
4. `python doen.py test`. Dat maakt de app en klikt hem helemaal door.
5. Veranderde er iets aan het scherm? Kijk zelf, breed en smal.
6. Werk `STAND.md` bij: wat is er nieuw, wat staat open.

**Het verhaal komt laat.** Schrijf een hoofdstuk pas als die lijn klaar is, anders schrijf je het tien keer. Schrijf voor een tante die niets van het onderzoek weet: niet hoe wij iets vonden, wel wie iemand was. Elke alinea heeft een bron, of begint met `> Toen:` (achtergrond) of `~` (van de familie gehoord).

**Glipte er een fout door?** Herstel hem en voeg een controle toe aan `gereedschap/controle.py`. Meld dat ook aan wie het pakket beheert, zodat de volgende stamboom hem ook heeft.
