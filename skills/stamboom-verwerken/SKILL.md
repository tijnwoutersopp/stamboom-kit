---
name: stamboom-verwerken
description: Goedgekeurde vondsten in een stamboom en de app zetten, het verhaal schrijven, controles draaien en de app testen, voor een stamboom die met dit pakket is gemaakt.
---

# Verwerken

Een sessie tegelijk schrijft in `gegevens/`. Lees eerst `GEGEVENS.md` en `AFSPRAKEN.md` in de map van de stamboom.

1. Neem alleen vondsten die zijn nagekeken. Bundel ze.
2. Werk bij: de akte, de persoon, de stap naar de ouder met label, `plaatsen.json`. Een reden komt in `onderzoek/notities/`.
3. Wijs de regels aan op de scan: `python doen.py plek <akte>`. Bekijk daarna het hulpblad: staan in elk vak de woorden die eronder staan? Dan `python doen.py plek <akte> gezien <wie>`.
4. `python doen.py controle`. Los elke fout op in de gegevens. Maak een controle nooit soepeler om erlangs te komen; klopt de controle zelf niet, leg dat dan voor.
5. `python doen.py test`. Dat maakt de app en klikt hem helemaal door.
6. Veranderde er iets aan het scherm? Kijk zelf, breed en smal.
7. Werk `STAND.md` bij: wat is er nieuw, wat staat open.

**Het verhaal komt laat.** Schrijf een hoofdstuk pas als die lijn klaar is, anders schrijf je het tien keer. Schrijf voor een tante die niets van het onderzoek weet: niet hoe wij iets vonden, wel wie iemand was. Elke alinea heeft een bron, of begint met `> Toen:` (achtergrond) of `~` (van de familie gehoord).

Lees eerst `handboek/verhaal.md`, en `handboek/gevoelig.md` als het schuurt.

**Alles af?** `python doen.py eindcontrole`. Zeg pas "klaar" als daar niets meer openstaat.

**Glipte er een fout door?** Voeg eerst een controle toe aan `gereedschap/extra.py`, kijk of die de fout vindt, en herstel hem dan. Leg de les vast met `python doen.py les`. Meld dat ook aan wie het pakket beheert, zodat de volgende stamboom hem ook heeft.
