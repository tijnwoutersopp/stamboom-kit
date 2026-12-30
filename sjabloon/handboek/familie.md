# Beginnen bij de familie

Wat thuis ligt en wat mensen weten is het snelst en vaak het enige. Doe dit voor je een archief opent.

## Papieren inventariseren
Vraag rond naar:
- trouwboekjes, paspoorten, militaire papieren, rapporten, diploma's
- bidprentjes, rouwkaarten, geboortekaartjes, familieberichten uit de krant
- brieven, dagboeken, poëziealbums, de bijbel met aantekeningen voorin
- fotoalbums en losse foto's (kijk ook achterop)
- een oude stamboom of verslag van een familielid
- huisraad met een naam of jaartal

Per stuk:
1. Fotografeer voor- en achterkant, recht van boven, met daglicht. Niets schoonmaken, losmaken of erop schrijven.
2. Zet het bestand in `scans/`, met een naam die zegt wat het is. Verander het daarna niet meer.
3. Noteer in `onderzoek/verslagen/thuis.md`: wat, bij wie het ligt, van wie het komt, en of het in de app mag.
4. Lees het en boek het in `leeslog.csv`. Een stuk dat iets zegt over iemand, wordt een akte (soort `overig`, `foto`, `krant` of de soort die past).

Staat er iemand op die leeft, denk dan aan `verborgen`. Regels: `AFSPRAKEN.md`.

## Een oude stamboom van een familielid
Heel waardevol als wegwijzer. Vraag waar het vandaan komt. Neem per persoon over wat erin staat, en noteer dat het uit dit werk komt. Fouten worden vaak overgeschreven: twee bomen met dezelfde bron tellen als een.

## Een gesprek voeren
- Vraag of je mag meeschrijven of opnemen. Zonder ja geen opname.
- Begin met een foto of voorwerp, niet met jaartallen.
- Vraag open: "Hoe was het huis?", "Wie kwam er over de vloer?", "Wat werd er niet over gesproken?"
- Vraag bij elk verhaal: "Heb je dat zelf meegemaakt, of gehoord van wie?"
- Vraag namen, bijnamen en plaatsen, en laat ze spellen.
- Niet verbeteren tijdens het gesprek. Een tegenspraak noteer je.
- Stop als het te veel wordt. Oude mensen zijn vaak snel moe.

## Goede vragen
| Over | Vraag |
|---|---|
| mensen | Wie waren je ouders en grootouders? Had je ooms en tantes die niemand meer noemt? |
| plaatsen | Waar woonden ze? Verhuisden ze, en waarom? |
| werk | Wat deden ze? Waar werkten ze? |
| gebeurtenissen | Wat gebeurde er in de oorlog, bij een brand, ziekte of overstroming? |
| spullen | Is er nog iets van ze? Wie heeft het? |
| twijfel | Is er iets waarvan je niet zeker weet of het klopt? |

## Uitschrijven
Een bestand per gesprek: `onderzoek/verslagen/gesprek-[datum].md`.

```
Met wie, wanneer, wie schreef mee. Opgenomen: ja/nee.
## Feiten die ze zelf meemaakten
## Verhalen van horen zeggen (van wie)
## Namen en plaatsen om na te gaan
## Niet in de app (op verzoek)
```

Schrijf de woorden van de verteller, niet je eigen samenvatting, bij alles wat in het verhaal kan komen.

## Wat van de familie komt
Dat staat vast, volgens de regel in `AFSPRAKEN.md`. Zo boek je het:
- ouder en kind: label `familie`
- geboorte of overlijden: `volgens_familie: true`
- in het verhaal: een alinea die begint met `~`

Vindt een akte later iets anders, leg het voor met beide naast elkaar, en laat de familie kiezen.

## Een dag voor de volgende keer
Sluit elk gesprek af met: wat mag erin, wie mag het zien, en wie weet er nog meer.
