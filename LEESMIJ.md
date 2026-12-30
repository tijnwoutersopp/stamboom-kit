# Een stamboom maken met Claude

Met dit pakket maak je een stamboom die klopt en die je familie graag bekijkt: een waaier, een boom, de oude akten, een tijdlijn, een kaart en een verhaal. Je hoeft niet te kunnen programmeren. Eén regel gaat boven alles: **liever een open plek dan een verkeerde voorouder.**

## Wat je nodig hebt

- Claude Code, met een abonnement. Elk account is goed.
- Python 3.10 of nieuwer (gratis, python.org).
- Chrome of Edge, voor de test van de app.
- Wat je al weet: namen, en liefst een paar data van overleden ouders of grootouders.

## Beginnen

**Alleen met de map, zonder iets te installeren.** Dit werkt op elke laptop.
1. Klik op GitHub op de groene knop "Code" en dan "Download ZIP". Een kopie op een usb-stick mag ook.
2. Pak de map uit en open hem in Claude Code.
3. Zeg: **"Begin een nieuwe stamboom."**

**Als plugin.** Typ in Claude Code `/plugin marketplace add <eigenaar>/<naam op GitHub>` en daarna `/plugin install stamboom@stamboom-kit`. Zeg daarna hetzelfde.

Eerst oefenen? Zeg: "Zet de voorbeeldfamilie klaar." Die is verzonnen.

## De eerste dag, stap voor stap

1. **Vragen beantwoorden (een kwartier).** Wie staat in het midden, wat weet je al, wie leeft er nog, welke tak gaat voor, wat mag het kosten? "Weet ik niet" is een goed antwoord.
2. **Claude zet een eigen map klaar**, buiten dit pakket. Daar staat alles van jouw familie in.
3. **Open die map in Claude Code.** Vanaf nu werk je daar.
4. **Kijk of de namen kloppen.** Zeg: "Laat de app zien."
5. **Verzamel wat er thuis ligt.** Trouwboekjes, bidprentjes, brieven, foto's met namen achterop, een oude stamboom van een oom. Zet foto's daarvan in de map `scans`.
6. **Laat Claude dat eerst lezen**, voordat er iets wordt opgezocht.
7. **Kies samen de eerste vraag.** Bijvoorbeeld: wie waren de ouders van opa? Eén vraag tegelijk.
8. **Sluit af** met: "Hoe ver zijn we?" Je ziet per tak wat zeker is en wat openstaat.

## Wat de labels betekenen

| Label | Wanneer |
|---|---|
| bewezen | Een akte noemt kind en ouder samen, op de scan gelezen en door een ander nagekeken |
| waarschijnlijk | Naam, plaats en tijd passen en er is nog een aanwijzing |
| onzeker | Een spoor. Het kan ook iemand anders zijn |
| van de familie gehoord | Zo heeft de familie het verteld. Dat staat vast, tot een akte iets anders zegt en jij beslist |

## Goed om te weten

- **Levende mensen:** de app toont alleen hun naam. Er wordt nooit iets over hen opgezocht. Bij twijfel telt iemand als levend.
- **De app staat op je eigen computer** en opent zonder internet. Online zetten is een aparte keuze, zie `ONLINE.md` in de map van je stamboom.
- **Wat Claude leest, gaat wel naar Anthropic**, het bedrijf achter Claude.
- **Zet je eigen stamboom nooit in een openbare map op GitHub.**
- **Archieven:** toestemming geldt per persoon en per archief. Wat een ander mag, mag jij niet vanzelf.
- **Claude leest oude akten soms verkeerd.** Daarom kijkt altijd een tweede lezer na. Zie je zelf een fout, zeg het: die wordt hersteld en krijgt een vaste controle.

## Voor wie het pakket onderhoudt

`python gereedschap/proef_controles.py` maakt de voorbeeldfamilie op tientallen manieren stuk en kijkt of elke fout gevonden wordt. `python gereedschap/privacy.py` zoekt of er per ongeluk echte gegevens in het pakket zitten. Draai ze allebei voor elke nieuwe versie.

Dank aan Wouter van Haaften, van wie ideeën en het zoekhandboek komen: https://github.com/woutervhaaften/family-genealogy-archive-kit. De landsgrenzen op de kaart komen van Natural Earth (publiek domein).
