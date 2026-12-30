# Hoe je iets opschrijft

Elke persoon en elke akte heeft een eigen bestand. Alles staat maar op een plek. Kinderen, partners, plaatsen in de waaier en "welke akten horen bij wie" rekent het programma uit; die schrijf je nergens op.

Datum: `1886-03-14`, `1886-03`, `1886`, `rond 1886`, `voor 1886`, `na 1886`, of leeg.

## Persoon: `gegevens/personen/p0009.json` (maak met `python doen.py persoon`)

| Vak | Wat |
|---|---|
| `naam` | `voornamen`, `tussenvoegsel`, `achternaam`, `roepnaam` |
| `ook_geschreven` | andere volledige schrijfwijzen uit akten |
| `geslacht` | `man`, `vrouw`, `onbekend` |
| `leeft` | `ja`, `nee`, `onbekend`. Alles behalve `nee` telt als levend: alleen de naam komt in de app |
| `geboren`, `overleden` | `datum`, `plaats`, `akten`; `soort: "gedoopt"` als alleen de doop bekend is; `volgens_familie: true` als de familie het zegt |
| `ouders` | `vader` en `moeder`, elk met `id`, `label` (`bewezen`, `waarschijnlijk`, `onzeker`, `familie`) en `akten` |
| `beroepen`, `leven` | voor de familie. In `leven` mag `[naam](p0010)` en `[[a0002]]` |
| `portret` | `bestand` en `herkomst`: hoe we weten wie het is |

## Akte: `gegevens/akten/a0001.json` (maak met `python doen.py akte geboorte`)

| Vak | Wat |
|---|---|
| `soort` | bepaalt welke vakken onder `rollen` verplicht zijn |
| `datum` / `gebeurtenis` | dag van de akte / dag dat het gebeurde. Een aangifte is vaak een dag later |
| `vindplaats` | `archief`, `toegang`, `inventaris`, `blad`, `beeld`, `aktenummer`, `link`. Het archief waar het ligt, geen zoeksite. `blad` staat op het papier, `beeld` is het nummer in de kijker |
| `gezien` | `scan`, `zoeklijst` of `afschrift` |
| `scans` | lijst met `bestand` (in `scans/`) en `bijschrift` |
| `rollen` | elk vak: een lijst namen, of `"niet genoemd"`, of `"onleesbaar"`. Leeg mag niet |
| `kantlijn` | wat er staat, of `geen` |
| `tekst`, `kort`, `uitleg` | letterlijk / een zin / gewone taal voor de familie |
| `gelezen`, `nagekeken` | elk `door` en `op`. Nooit dezelfde |
| `verborgen`, `levenden_nagekeken` | bij akten jonger dan 100 jaar, en bij foto's en familiepapieren met een scan, verplicht een van de twee |
| `ontbreekt` | wat er niet is, met de reden: `{"scan": "archief toont alleen de lijst"}`. Kan voor scan, tekst, plek, datum en plaats |
| `vergissingen` | als de akte zelf fout is: `[{"staat": "1886", "klopt": "1887", "reden": "..."}]`. De tekst blijft zoals hij er staat |
| `plekken`, `plekken_stempel`, `plekken_gezien` | waar elke regel van de tekst op de scan staat, en wie daar met eigen ogen naar keek. Maakt `python doen.py plek`; niet met de hand |

Een naam in `rollen`: `naam` (zoals het er staat), `persoon` (`p0009` of `null`), en als het er staat `leeftijd`, `beroep`, `woonplaats`, `tekent`, `verband`. In een lijst of notarisakte: `kind_van: ["p0011"]`.

Vakken per soort: geboorte (kind, vader, moeder, aangever, getuigen), doop (kind, vader, moeder, peters_en_meters), huwelijk en ondertrouw (bruidegom, bruid, hun vier ouders, getuigen), overlijden (overledene, vader, moeder, partner, aangevers), begraven (overledene, vader, moeder, partner), bevolkingsregister (bewoners), notarieel (partijen, erfgenamen, getuigen), krant, foto en overig (genoemden). Wie nergens past: `anderen`.

## Plaatsen: `gegevens/plaatsen.json`
`"vossenkerk": {"naam": "Vossenkerk", "land": "NL", "lat": 52.32, "lon": 6.05}`

De controle kijkt of de plaats echt in dat land ligt en niet in het water.

## Wat er in de wereld gebeurde: `gegevens/wereld.json`
`{"gebeurtenissen": [{"jaar": 1815, "tekst": "Napoleon verliest de slag bij Waterloo"}]}`. Staat op de tijdlijn naast de familie. Alleen wat je zeker weet.

## Verhaal: `gegevens/verhaal/010-titel.md`
Eerste regel `# Titel`, dan `periode: 1886-1912`, een lege regel, dan alinea's. `[Hendrik](p0009)` maakt een naam klikbaar, `[[a0001]]` is een bron, `![onderschrift](a0001)` toont de scan. `> Toen:` is achtergrond, `~` is van de familie gehoord.

## Onderzoek: `onderzoek/` (ziet de familie nooit)

| Bestand | Wat |
|---|---|
| `notities/p0011.md` of `a0001.md` | reden van een label, voor en tegen |
| `zoeklog.csv` | elke zoekvraag. Uitkomst: gevonden, niet gevonden, deels, uitgesteld, geweigerd, storing |
| `afgewezen.csv` | ouders die het niet zijn, met reden |
| `open.csv` | waarom een lijn hier stopt |
| `uitzonderingen.csv` | meldingen die hier niet kloppen, met reden |
| `vragen.csv` | vragen aan de eigenaar en de antwoorden |
| `wachtrij.csv` | wat er nog komt, op volgorde. Vul `klaar` in als het af is |
| `lessen.csv` | wat er misging, en welke controle dat voortaan voorkomt |
| `verslagen/` | een map per helper. Laatste bestand: `klaar.md` |
| `werk/` | tijdelijk. Kan leeg met `python doen.py opruimen` |
| `leeswerk/` | welke bladen gelezen zijn, en alle namen erop |
