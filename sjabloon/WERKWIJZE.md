# Zo werken we

## De weg van een vondst

| Stap | Wie | Klaar als |
|---|---|---|
| 1. Vraag | hoofdsessie | een vraag, over een persoon |
| 2. Zoeken | zoeker | elke zoekvraag in `onderzoek/zoeklog.csv` |
| 3. Lezen | lezer | de akte heeft alle vakken ingevuld, ook getuigen en kantlijn |
| 4. Nakijken | nakijker, nooit de lezer | `python doen.py nagekeken` is gedaan, of de fout is gemeld. Verandert de akte later, dan vervalt dit |
| 5. Label | hoofdsessie | label gekozen, reden in de notitie |
| 6. Verwerken | verwerker, een tegelijk | `python doen.py controle` geeft 0 fouten |
| 7. Testen | verwerker | `python doen.py test` geeft 0 fouten, en zelf gekeken |
| 8. Melden | hoofdsessie | eigenaar weet wat er nieuw is, `STAND.md` is bij |

Doe dit per vondst of per klein bundeltje. Niet eerst honderden scans ophalen en later lezen.

## Welk model

| Werk | Model |
|---|---|
| Zoeken in bestanden, tellen | klein (Haiku) |
| Duidelijk schrift, verwerken, testen, controles schrijven | middel (Sonnet) |
| Moeilijk oud schrift, blind nalezen, besluiten over een voorouder, het verhaal | groot (Opus) |

Bekijk eerst een blad en kies dan: het schrift telt, niet het jaartal. Klein werk doet de hoofdsessie zelf. Begin met een lezer tegelijk; meer alleen als de hoofdsessie alles nog kan nakijken.

## In elke opdracht aan een helper
Sjablonen staan in `handboek/sessies.md`. Altijd erin: Doel, bestanden, eigen map onder `onderzoek/verslagen/`, wat niet mag, wanneer klaar, en wanneer stoppen. Helpers vragen aan de hoofdsessie, niet aan de eigenaar.

## Hoe lees je een blad
- Alles, regel voor regel. Een blad heet in `leeslog.csv` pas `heel` als alle namen in `namen.csv` staan. `deels` met uitleg is prima; een onterecht `heel` is de ergste fout.
- Het blad, het folio en het scannummer zijn drie dingen. Schrijf op welke je bedoelt.
- Bekijk een beeld van hoogstens ongeveer 1600 beeldpunten breed, in stukken als het schrift klein is.

## Verbruik
De grens staat in `instellingen.json` (`verbruik_week_stop_procent`). Vlak daarvoor niets nieuws beginnen.

## Wanneer is een lijn klaar?
Elke open plek heeft een reden in `onderzoek/open.csv`, elke bewezen stap is nagekeken en `python doen.py stand` laat geen "nog geen reden" meer zien. Schrijf dan pas het hoofdstuk.

## Een melding die hier niet klopt
Soms klopt een melding niet voor dit ene geval, bijvoorbeeld een echt zeer jong huwelijk. Zet hem dan in `onderzoek/uitzonderingen.csv` met de code, waar, de reden en de datum. Hij blijft zichtbaar als BEKEND. Regels over levende mensen en bewijs kun je zo niet wegzetten.

## Wanneer is alles klaar?
Als `python doen.py eindcontrole` geen open regels meer heeft en de punten met de hand gedaan zijn. Zeg het niet eerder.
