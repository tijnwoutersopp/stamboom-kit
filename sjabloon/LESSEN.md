# Lessen: wat we leerden door zelf een grote stamboom te bouwen

Wij bouwden met Claude een stamboom met ruim duizend plekken en meer dan tweeduizend akten. Dit ging mis en dit werkte. Lees bij de start de tien belangrijkste. De rest zoek je op als je bij dat onderdeel bent.

Woorden als `rol-leeg` zijn namen van controles in `python doen.py controle`. Staat er "NOG NIETS", dan vangt niets deze fout op en moet je er zelf op letten.

## De tien belangrijkste

1. **Eerst lezen, dan pas nieuwe scans ophalen.** Lees wat je hebt voordat je iets nieuws ophaalt. Een stapel ongelezen scans lijkt vooruitgang, maar de vondsten zitten er nog in. Zie L01.
2. **"Heel gelezen" terwijl getuigen, peters of ouders ontbraken.** Een blad is pas gelezen als alle namen opgeschreven zijn, ook getuigen, peters en de kantlijn. Laat een ander een paar bladen naast de lijst leggen. Zie L02.
3. **Een voorouder op alleen een naam of alleen getuigen.** Liever een open plek dan een verkeerde voorouder. Alleen dezelfde naam is nooit genoeg. Zie L05.
4. **De zoeklijst van een archief is geen bron.** De zoeklijst van een archief bevat fouten. "Bewezen" kan pas als iemand de scan zelf heeft gelezen. Zie L09.
5. **Naamgenoten en vernoemde kinderen.** Kinderen kregen de naam van een overleden broer of zus, en dorpen hadden naamgenoten. Bekijk altijd het hele gezin. Zie L04.
6. **Elke fout die erdoor glipte, wordt een vaste controle.** Vind je een fout, maak er dan een controle van die een programma kan uitvoeren. Anders komt hij terug. Zie L28.
7. **Onderzoekspraat in wat de familie leest.** De familie leest wat er gebeurde, niet hoe je het uitzocht. Houd twijfel en bewijs in de notities. Zie L32.
8. **"Alles gecontroleerd" zonder telling.** Zeg nooit "alles gecontroleerd" zonder getal. Zeg ook wat niet bekeken is. Zie L52.
9. **Akten vielen stil uit een overzicht, en getallen verwarden.** Kijk na elke ronde op het scherm of de vondst overal staat. Er kan ongemerkt veel wegvallen. Zie L25.
10. **Testbrowsers vulden de schijf en bleven draaien.** Scans, testbrowsers en gesprekken vullen de schijf sneller dan je denkt. Meet na elk groot stuk werk. Zie L54.

## Inhoud

- Onderzoek: L01 tot en met L19
- Bouwen van de app: L20 tot en met L30
- Verhaal en scherm: L31 tot en met L42
- Samenwerken met Claude: L43 tot en met L53
- Computer en veiligheid: L54 tot en met L64
- Wat goed werkte en moet blijven: L65 tot en met L70
- Later geleerd: L71 en L72

## Onderzoek

### L01. Eerst lezen, dan pas nieuwe scans ophalen

- **Wat gebeurde er:** We haalden duizenden scans op voordat ze gelezen waren.
- **Wat het kostte:** Van 7.548 beelden waren er 3.899 zonder bewijs dat het blad zelf gelezen was.
- **Hoe opgelost:** Ophalen stilgezet. Per beeld bijgehouden of het gelezen is.
- **Wat het nu voorkomt:** `stapel`, regel "Eerst lezen wat er ligt".

### L02. "Heel gelezen" terwijl getuigen, peters of ouders ontbraken

- **Wat gebeurde er:** Lezers noteerden alleen de hoofdpersonen en schreven dat het blad klaar was. Namen van onze eigen familie stonden er gewoon op.
- **Wat het kostte:** Eén lezer miste ongeveer 24 namen op tien bladen en moest die aanvullen.
- **Hoe opgelost:** Alle namen van een blad in een lijst, die lijst naast de stamboom leggen, en de steekproef op het beeld zelf.
- **Wat het nu voorkomt:** `rol-leeg`, `leeslog-namen`, `python doen.py namen`.

### L03. Een keer nakijken is niet genoeg

- **Wat gebeurde er:** Bij de slotcontrole las een tweede lezer een groot deel van de akten nog een keer. Die vond steeds punten die de eerste had gemist, vooral ontbrekende getuigen.
- **Wat het kostte:** In een deel van 168 akten miste de eerste lezer 78 punten, waarvan 9 fouten.
- **Hoe opgelost:** Belangrijke delen door een tweede lezer helemaal laten nalopen.
- **Wat het nu voorkomt:** `rol-leeg`, `rol-tekst`, `nagekeken` door een ander dan de lezer, en de telling in `python doen.py eindcontrole`.

### L04. Naamgenoten en vernoemde kinderen

- **Wat gebeurde er:** Stierf een kind, dan kreeg het volgende vaak dezelfde naam. Ook in hetzelfde dorp liepen mensen met precies dezelfde naam rond. Zo kwam een doop of huwelijk bij de verkeerde.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Altijd het hele gezin bekijken voordat een doop of overlijden aan iemand vastgaat. Afgewezen kandidaten met reden bewaren.
- **Wat het nu voorkomt:** `dubbel`, `reden`, `afgewezen`.

### L05. Een voorouder op alleen een naam of alleen getuigen

- **Wat gebeurde er:** Ouders waren ingevuld omdat naam en plaats pasten. Later nieuw bewijs haalde ze er weer uit.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Alleen dezelfde naam telt niet. Er moet iets bij: ouders, partner, getuigen, beroep of plaats. Anders blijft de plek open.
- **Wat het nu voorkomt:** `bewijs`, `reden`, `afgewezen`.

### L06. De sterfdag van een kind of zus kwam bij de ouder terecht

- **Wat gebeurde er:** Een programma pakte de laatste overlijdensakte waarin iemand stond. Dat was soms het overlijden van een zoon of zus.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** De datum alleen overnemen uit de akte waarin die persoon zelf de overledene of het kind is.
- **Wat het nu voorkomt:** `akte-persoon`, `datum-anders`.

### L07. De akte kan zich zelf vergissen

- **Wat gebeurde er:** Een later stuk noemde een ander jaar dan het oudere stuk. Een controleur wilde dat jaar "verbeteren". Het oudere stuk en een sterfdatum lieten zien dat het latere stuk fout was.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Niet aanpassen. De akte letterlijk laten en apart opschrijven wat erin niet klopt, met de reden.
- **Wat het nu voorkomt:** Vak `vergissingen` bij de akte, met verplichte reden (`vergissing`). De app laat zien wat er staat en wat het moet zijn.

### L08. Een verbetering kan zelf fout zijn

- **Wat gebeurde er:** Voorstellen om fouten te herstellen waren soms zelf een leesfout of berustten op een verkeerde uitleg. Een paar zijn na vergroten ingetrokken.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Ook elke verbetering naast de scan leggen, vergroot, voordat hij erin gaat.
- **Wat het nu voorkomt:** Verandert een akte, dan vervalt het nakijken: `nagekeken-verlopen`.

### L09. De zoeklijst van een archief is geen bron

- **Wat gebeurde er:** De zoeklijst gaf soms een verkeerde dag, verkeerde rollen, twee bruidegoms, of zette een overleden vorige partner als getuige.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Wat alleen uit de zoeklijst komt, is hoogstens "waarschijnlijk". "Bewezen" kan pas met de scan.
- **Wat het nu voorkomt:** `bewijs-scan`, `gezien`.

### L10. Kopieën tellen als een bron

- **Wat gebeurde er:** Een zoeklijst, een overgetypte lijst, een stamboom op internet en de samenvatting van een zoekmachine leken samen op veel bewijs. Ze kwamen uit hetzelfde stuk, of waren nooit zelf gezien.
- **Wat het kostte:** Een lezer moest een eerdere bewering dat iets letterlijk geciteerd was intrekken: het was een samenvatting van een zoekmachine.
- **Hoe opgelost:** Alleen wat zelf geopend is, heet gelezen. Een overgetypte lijst heet een afschrift.
- **Wat het nu voorkomt:** `gezien` (scan, zoeklijst of afschrift), `vindplaats` (een zoeksite is geen bron).

### L11. De datum is niet altijd wat hij lijkt

- **Wat gebeurde er:** Aangiftedag, ondertrouw of inschrijving werd als geboortedag of trouwdag genomen. Ook is eens het jaar van een lijst geraden, terwijl de bladzijde al in de app stond.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Datum van de akte en van de gebeurtenis apart invullen. Het jaar op het beeld zelf lezen en eerst zoeken of het blad al in de stamboom staat.
- **Wat het nu voorkomt:** `datum-anders`, apart vak `gebeurtenis`, `dubbel`.

### L12. Twee akten met bijna hetzelfde nummer

- **Wat gebeurde er:** We kortten lange aktenummers van een archief af. Twee akten hadden dezelfde eerste tekens, en in de app stond bij iemand een huurcontract in plaats van de goede akte.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Altijd het hele nummer vergelijken.
- **Wat het nu voorkomt:** Een bestand per akte met een eigen naam, `dubbel`.

### L13. "Niet gevonden" terwijl de site stuk was

- **Wat gebeurde er:** Een lege pagina, een foutmelding of een afgekapte lijst werd als "niet gevonden" opgeschreven.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Eerst dezelfde zoekvraag proberen op iets dat er zeker is.
- **Wat het nu voorkomt:** `proefvraag`, en een eigen uitkomst "storing" met verplichte uitleg (`zoeklog`).

### L14. "Niet gevonden" terwijl de helper niet mocht bladeren

- **Wat gebeurde er:** Een helper schreef bij honderden akten "niet gevonden", omdat het nummer van het beeld ontbrak en hij niet mocht bladeren.
- **Wat het kostte:** Voor 384 akten moest een nieuwe opdracht gemaakt worden.
- **Hoe opgelost:** Bij elke opdracht het beeldnummer meegeven, of zeggen dat bladeren mag. "Niet geprobeerd" is een eigen uitkomst.
- **Wat het nu voorkomt:** Uitkomst `uitgesteld` in `zoeklog.csv`, `proefvraag`.

### L15. Verkeerde bladzijde opgehaald

- **Wat gebeurde er:** Bladzijde, folio (genummerd blad) en scannummer werden door elkaar gehaald.
- **Wat het kostte:** Van 211 opgehaalde scans waren er 182 van de verkeerde bladzijde.
- **Hoe opgelost:** Eerst een proefblad ophalen, kijken wat erop staat, en dan pas de rest.
- **Wat het nu voorkomt:** Regel "Blad, folio en scannummer zijn drie dingen", `vindplaats`.

### L16. Een scan die er al lag, werd niet gezien

- **Wat gebeurde er:** Claude meldde dat een scan ontbrak, terwijl hij al in de map stond.
- **Wat het kostte:** niet gemeten. De eigenaar moest het zelf uitzoeken.
- **Hoe opgelost:** Elk verslag van het ophalen naast de map zelf leggen voordat je zegt dat iets ontbreekt.
- **Wat het nu voorkomt:** `stapel` (meldt elke scan die nog niet gelezen is).

### L17. Niet elk blad hoeft gelezen te worden, maar kies wel goed

- **Wat gebeurde er:** Alles lezen duurde te lang. De eerste keuzelijst sloeg eerder leeswerk over, waardoor twee lezers dubbel werk deden.
- **Wat het kostte:** Na herstel daalde de eerste groep van 999 naar 388 beelden.
- **Hoe opgelost:** Alleen lezen wat een open plek of de vraag van de eigenaar kan oplossen. De rest met reden overslaan. De keuze eerst tegen alle leeslijsten leggen.
- **Wat het nu voorkomt:** `python doen.py leeslijst` maakt pakketten van wat nog niet gelezen is. `leeslog` eist een reden bij "overgeslagen".

### L18. Een uitsnede of klein plaatje verbergt de helft

- **Wat gebeurde er:** Op een uitsnede ontbraken de getuigenregel, de maand of het jaar. Sommige plaatjes waren te klein om te lezen en een paar uitsneden waren verkeerd geknipt.
- **Wat het kostte:** 13 te kleine plaatjes zijn uit de app gehaald.
- **Hoe opgelost:** Uitsnede met kop (maand en jaar) en hele inschrijving. Te klein beeld opnieuw ophalen of weglaten.
- **Wat het nu voorkomt:** `scan-klein` en `scan-kapot`. Of een uitsnede de kop en de hele inschrijving toont, moet je zelf zien.

### L19. Blind laten nalezen werkt, mits echt blind

- **Wat gebeurde er:** Een verse lezer las een beslissend woord zonder te weten wat we hoopten. Dat hielp. Maar soms werden de projectbestanden met onze namen vanzelf meegeladen, of miste de uitsnede de beslissende regel.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** De nalezer krijgt alleen de uitsnede, in een lege map, zonder projectbestanden. Verschillen de lezingen, dan blijven ze allebei staan.
- **Wat het nu voorkomt:** `python doen.py blind` maakt een blad met alleen de uitsnede en geen namen. `zelf-nagekeken`.

## Bouwen van de app

### L20. Niet steeds een nieuw programma bovenop het vorige

- **Wat gebeurde er:** Elke nieuwe vondst werd een nieuw bestand dat de oude gegevens aanpaste. Latere stappen zetten eerdere verbeteringen soms weer terug.
- **Wat het kostte:** Bijna 300 van die bestanden op elkaar. Een rolverbetering moest twee keer draaien.
- **Hoe opgelost:** Een bestand per persoon en per akte. Een fout herstel je op die ene plek.
- **Wat het nu voorkomt:** Opzet `gegevens/`, een bestand per persoon en akte.

### L21. De bouw viel halverwege stil of gaf elke keer iets anders

- **Wat gebeurde er:** Het bouwprogramma stopte soms zonder melding, of de app las een half geschreven bestand. Een onderdeel kreeg bij elke bouw een andere volgorde, zodat alles veranderd leek.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Eerst controleren, dan alles in een keer wegschrijven. Altijd sorteren. Vergelijken op inhoud.
- **Wat het nu voorkomt:** `python doen.py bouw` maakt bij een fout geen app, en `proef_controles.py` bouwt twee keer en vergelijkt.

### L22. Dezelfde mens op twee plekken in de boom

- **Wat gebeurde er:** Elke plek in de boom had een vast nummer. Door een huwelijk tussen verwanten kan een mens op twee plekken horen. Dan konden de gegevens uit elkaar lopen en werd de tekening verwarrend.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Een mens is een bestand; de plekken in de boom worden berekend. In de tekening staat het paar een keer.
- **Wat het nu voorkomt:** Plekken worden berekend, `dubbel`, `kring`.

### L23. Tekst wijzigen verschuift de klikplekken

- **Wat gebeurde er:** Bij een klik op een regel zoomt de scan naar die plek. Na een tekstverbetering klopten die plekken niet meer of ontbraken ze.
- **Wat het kostte:** Bij 581 akten ontbraken klikplekken geheel of deels.
- **Hoe opgelost:** Na tekstwijzigingen de plekken opnieuw maken en tellen hoeveel er missen.
- **Wat het nu voorkomt:** `plek-verlopen` en `mist-plek`; opnieuw aanwijzen met `python doen.py plek`.

### L24. Akten zonder scan, tekst of vindplaats telde niemand

- **Wat gebeurde er:** De eigenaar zag zelf dat ruim de helft van de akten een scan had. Geen controle meldde de gaten.
- **Wat het kostte:** Op een dag stonden er 1546 akten in de app, waarvan 852 met scan.
- **Hoe opgelost:** Elke akte heeft scan, tekst en vindplaats, of een reden waarom niet. De telling hoort bij elk overzicht.
- **Wat het nu voorkomt:** `mist-scan`, `mist-tekst`, `mist-datum`, `mist-plaats`, `vindplaats`. Ontbreken mag alleen met een reden.

### L25. Akten vielen stil uit een overzicht, en getallen verwarden

- **Wat gebeurde er:** Een oude regel in de code sloeg doop, trouw en overlijden op de kaart over. Een telling bovenaan telde alleen de gekozen tak, zonder dat te zeggen.
- **Wat het kostte:** Ongeveer 1.015 akten ontbraken op de kaart.
- **Hoe opgelost:** Na elke ronde op het scherm kijken of de vondst overal staat. Bij een filter "zoveel van zoveel" tonen.
- **Wat het nu voorkomt:** Alle schermen komen uit dezelfde gegevens. De schermtest telt mensen, akten en plaatsen op het scherm na, ook per soort akte.

### L26. Lijnen naar het verkeerde kind

- **Wat gebeurde er:** In de tekening liep een lijn naar de verkeerde ouder, of dwars door een ander vakje. De eigenaar zag het.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Nieuwe weergave zelf nakijken: loopt elke lijn van het goede kind naar de goede ouder?
- **Wat het nu voorkomt:** `python doen.py test` (controleert elke lijn).

### L27. De familie zag een oude versie

- **Wat gebeurde er:** De browser bewaart oude bestanden. Zonder nieuw versienummer zag niemand de wijziging.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Het nummer achter de bestandsnaam uit de inhoud berekenen.
- **Wat het nu voorkomt:** `python doen.py bouw` zet het versienummer zelf.

### L28. Elke fout die erdoor glipte, wordt een vaste controle

- **Wat gebeurde er:** Dezelfde soort fout kwam terug, tot er een programma op lette. Een nieuwe controle vond meteen een oudere fout: een bron die naar het verkeerde bestand wees.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Na een fout eerst de controle schrijven, dan de fout herstellen, en bewijzen dat de controle hem vindt.
- **Wat het nu voorkomt:** `python doen.py les` vraagt bij elke les om een controle. `proef_controles.py` meldt elke controle zonder proef.

### L29. Een grote boom wordt traag

- **Wat gebeurde er:** Inzoomen op de boom haperde, omdat de browser steeds duizenden onderdelen opnieuw tekende.
- **Wat het kostte:** Bij uitzoomen kwamen 45 van de 116 beeldjes niet op het scherm.
- **Hoe opgelost:** Tijdens het bewegen een plaatje verschuiven en pas daarna scherp tekenen. Meten wat er echt op het scherm komt.
- **Wat het nu voorkomt:** `proef_groot.py` laat de schermtest los op ruim duizend verzonnen mensen.

### L30. Een test kan blijven hangen

- **Wat gebeurde er:** De browser gaf geen antwoord en de test wachtte eindeloos. Een tweede keer ging het meestal goed.
- **Wat het kostte:** Een keer een half uur.
- **Hoe opgelost:** Elk onderdeel een tijdslimiet. Zware stappen een voor een.
- **Wat het nu voorkomt:** Tijdslimiet in `python doen.py test`.

## Verhaal en scherm

### L31. Niet schrijven voordat de lijn klaar is

- **Wat gebeurde er:** Het verhaal is meerdere keren herschreven en herschikt terwijl de feiten nog veranderden.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Eerst de lijn afmaken: elke open plek een reden, elke bewezen stap nagekeken.
- **Wat het nu voorkomt:** `verhaal-vroeg` waarschuwt als een hoofdstuk over een lijn gaat die nog open is.

### L32. Onderzoekspraat in wat de familie leest

- **Wat gebeurde er:** In de app stonden zinnen over hoe we iets wisten, wat er niet stond, hoe een cijfer te lezen was en wat we eerst dachten.
- **Wat het kostte:** In twee leesrondes kwamen er 680 voorstellen bij 435 akten en 505 bij 359 akten.
- **Hoe opgelost:** Op het scherm alleen wat er gebeurde, hoogstens met "waarschijnlijk". Bewijs en twijfel in de notities.
- **Wat het nu voorkomt:** `werktaal`, `onbekend-vak` (notities horen in `onderzoek/`).

### L33. Het verhaal las niet als een verhaal

- **Wat gebeurde er:** Hoofdstukken begonnen met wat er ging komen, uitleg stond twee keer en er stonden stukken in over mensen die geen familie zijn. In alle namen raakte de lezer de draad kwijt.
- **Wat het kostte:** niet gemeten. De eigenaar moest dit meer dan eens zeggen.
- **Hoe opgelost:** Overgangen zitten in de gebeurtenissen zelf. Niets twee keer uitleggen. Logische volgorde, klikbare namen en de stamboom naast het verhaal.
- **Wat het nu voorkomt:** `aankondiging` en `herhaling`. In de app staat de stamboom naast het verhaal.

### L34. De bron laat niet zien wat de zin zegt

- **Wat gebeurde er:** Een bronnummer opende een venster zonder het feit uit de zin, of een plaatje stond onder de verkeerde zin.
- **Wat het kostte:** Van 305 bronplekken klopten vijf zinnen niet; later bij 1.376 zinnen nog 20 verbeteringen.
- **Hoe opgelost:** Elk bronnummer aanklikken en lezen. Bij een boek of website opschrijven wat er over de familie staat, met bladzijde.
- **Wat het nu voorkomt:** `verhaal-bron`, `bron-noemt-niet`, `bron-jaar`.

### L35. Verhaal, levensteksten en akten spreken elkaar tegen

- **Wat gebeurde er:** Hetzelfde feit stond op meerdere plekken en werd maar op een plek verbeterd.
- **Wat het kostte:** Bij een vergelijking van verhaal en levensteksten 15 tegenspraken.
- **Hoe opgelost:** Na een wijziging alle teksten over die persoon nalopen.
- **Wat het nu voorkomt:** `tekst-jaar` en `bron-jaar`: elk jaartal moet bij een akte of bij iemand uit het gezin voorkomen. Andere tegenspraken moet je zelf lezen.

### L36. De tekst is stelliger dan het label

- **Wat gebeurde er:** Een stap stond op "waarschijnlijk", maar de tekst noemde het als feit.
- **Wat het kostte:** In een ronde 23 zinnen aangepast, vooral met "waarschijnlijk" erbij.
- **Hoe opgelost:** Is een stap niet bewezen, dan zegt de zin dat ook. Dat geldt voor iedereen erboven.
- **Wat het nu voorkomt:** `te-stellig` waarschuwt als de levenstekst de ouders als feit noemt bij een zwakker label.

### L37. Wat de eigenaar zelf zei, stond er toch als onzeker

- **Wat gebeurde er:** Gegevens die de eigenaar gaf, of een lijst die de familie zelf had gemaakt, kregen "waarschijnlijk".
- **Wat het kostte:** niet gemeten. De eigenaar moest het meer dan eens zeggen.
- **Hoe opgelost:** Wat de familie zegt, staat vast. Spreekt een akte het tegen, dan voorleggen en niet zelf wijzigen.
- **Wat het nu voorkomt:** Label `familie`, en `familie-twijfel` meldt twijfelwoorden daarbij.

### L38. Een vondst moet overal tegelijk verschijnen

- **Wat gebeurde er:** Nieuwe vondsten stonden in de lijst van akten, maar niet in verhaal, tijdlijn of kaart. De eigenaar vroeg daar steeds opnieuw naar.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Vaste lijst per ronde: persoon, akte, tijdlijn, kaart, boom en zoeken, verhaal, test.
- **Wat het nu voorkomt:** Schermen uit dezelfde gegevens, `plaats`, `datum`.

### L39. Het telefoonscherm pas laat bekeken

- **Wat gebeurde er:** Familie leest op de telefoon. Aan het eind was een deel alleen breed bekeken.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Elk scherm ook op 375 beeldpunten breed.
- **Wat het nu voorkomt:** `python doen.py test` (breed en 375).

### L40. Levende mensen in oude akten en familiepapieren

- **Wat gebeurde er:** Een akte kan iemand noemen die nog leeft. Brieven van familie bevatten adressen en telefoonnummers.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Van levenden alleen de naam. Akten jonger dan 100 jaar apart nakijken. Adressen op scans van familiepapieren afdekken en het origineel niet delen.
- **Wat het nu voorkomt:** `levend`, en `levend-akte`: ook bij een familiepapier moet iemand gekeken hebben naar levende mensen, adressen en telefoonnummers.

### L41. Gevoelige vondsten eerst voorleggen

- **Wat gebeurde er:** In archieven staan ook dingen waar familie pijn van kan hebben.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Eerst aan de eigenaar vragen. Alleen schrijven wat er staat, zonder oordeel, en niets invullen.
- **Wat het nu voorkomt:** Regel in `AFSPRAKEN.md` onder "Mensen".

### L42. Foto's: wie staat erop en mag het

- **Wat gebeurde er:** Van sommige foto's was de maker onbekend. Andere lieten herkenbare mensen zien die geen toestemming gaven.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Nooit iemand op het gezicht herkennen. Herkomst opschrijven. Foto niet gebruiken als er vreemden herkenbaar op staan.
- **Wat het nu voorkomt:** `portret`.

## Samenwerken met Claude

### L43. Een sessie die alles zelf doet, raakt de draad kwijt

- **Wat gebeurde er:** De hoofdsessie zocht, las en bouwde zelf. Scans bleven liggen en de eigenaar moest steeds herinneren aan wat voorging.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Lezers en een verwerker onder een hoofdsessie die verdeelt en nakijkt. De eigenaar praat met een sessie.
- **Wat het nu voorkomt:** Werkwijze met rollen in `WERKWIJZE.md`.

### L44. Vertrouw geen verslag zonder de akte

- **Wat gebeurde er:** Een helper en de hoofdsessie noemden een band bewezen, terwijl de genoemde akten dat niet zeiden. De verwerker hield het tegen.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** De verwerker mag weigeren. Wie een vondst goedkeurt, opent eerst zelf de scan.
- **Wat het nu voorkomt:** `bewijs`, `bewijs-scan`, `bewijs-nakijken`.

### L45. Het dure model voor simpel werk

- **Wat gebeurde er:** Verwerken en tellen liep op het zwaarste model. Het verbruik ging snel.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Klein model voor tellen, middelste voor duidelijk schrift en bouwen, zwaarste alleen voor moeilijk oud schrift en besluiten. Kijk welk model echt draait.
- **Wat het nu voorkomt:** Tabel "Welk model" in `WERKWIJZE.md`.

### L46. Te veel sessies tegelijk

- **Wat gebeurde er:** De laptop werd traag, het verbruik liep hard op en de hoofdsessie kon niet alles nakijken.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Begin met een lezer. Pas meer als alles nagekeken kan worden.
- **Wat het nu voorkomt:** Regel in `WERKWIJZE.md`: begin met een lezer tegelijk.

### L47. Klare of stilgevallen sessies bleven ongemerkt liggen

- **Wat gebeurde er:** Helpers waren klaar en niemand meldde het of gaf nieuw werk. Ook 's nachts viel werk stil, omdat niets de hoofdsessie wakker maakte. De eigenaar moest er steeds naar vragen.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Na elke klare helper meteen lezen, nakijken, melden en nieuw werk geven. Een lange wachtrij, een geplande wekker en een logboek met een regel per ronde.
- **Wat het nu voorkomt:** `python doen.py helpers` toont wie klaar is en wie al een half uur stil is. Iemand moet hem wel draaien.

### L48. Nieuwe wensen duwden de afspraak opzij

- **Wat gebeurde er:** Claude pakte het laatste verzoek eerst, voor de afgesproken lijst.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Nieuwe wensen achteraan en dat melden. Alleen de eigenaar geeft voorrang.
- **Wat het nu voorkomt:** `onderzoek/wachtrij.csv`; `python doen.py stand` toont de eerste drie.

### L49. Wat de eigenaar het belangrijkst vindt, zakte weg

- **Wat gebeurde er:** De eigenaar moest meerdere keren zeggen welke tak en welke vraag voorgaan.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Dat een keer vastleggen en elk overzicht ermee beginnen, ongevraagd.
- **Wat het nu voorkomt:** `voorrang` in `instellingen.json`, `midden`, regel in `CLAUDE.md`.

### L50. Oude en nieuwe regels naast elkaar, en steeds dezelfde vraag

- **Wat gebeurde er:** Grenzen en verboden stonden in meerdere bestanden met verschillende getallen. Claude verbood daardoor iets dat al mocht, en vroeg toestemming opnieuw die al gegeven was.
- **Wat het kostte:** De grens voor het verbruik veranderde steeds, onder meer 85, 60, 75 en 80 procent.
- **Hoe opgelost:** Een plek voor elke regel, elk antwoord met datum. Vervangt een regel een andere, haal de oude dan weg.
- **Wat het nu voorkomt:** `regel-dubbel` meldt een grens die ergens anders staat. `vraag-dubbel` meldt een vraag die al gesteld is.

### L51. Een gesprek raakt vol

- **Wat gebeurde er:** Lange gesprekken liepen tegen hun grens, en werk bleef half liggen. Het project moest ook een keer naar een andere computer en een ander account.
- **Wat het kostte:** Een lezer probeerde 69 half bekeken akten niet opnieuw.
- **Hoe opgelost:** Kleine pakketten in een verse sessie. Een overdracht van hoogstens twee bladzijden. Niets moet alleen in een gesprek staan.
- **Wat het nu voorkomt:** `STAND.md` en de overdracht in `handboek/sessies.md`.

### L52. "Alles gecontroleerd" zonder telling

- **Wat gebeurde er:** Er werd gezegd dat iets gelezen of af was, terwijl een groot deel alleen genoemd, deels of alleen op tekst was bekeken.
- **Wat het kostte:** Van 7.548 beelden waren er op dat moment 965 aantoonbaar helemaal gelezen.
- **Hoe opgelost:** Altijd "zoveel van zoveel" noemen en zeggen wat niet bekeken is.
- **Wat het nu voorkomt:** `python doen.py eindcontrole`: elke regel zegt "zoveel van zoveel".

### L53. Het verbruik liep vol

- **Wat gebeurde er:** Werk stopte midden in een ronde, of er bleven halve resultaten liggen.
- **Wat het kostte:** Een keer gepauzeerd op 90 procent.
- **Hoe opgelost:** Grens afspreken, meten voor elke start, en vlak ervoor niets nieuws beginnen. Lopend werk afmaken.
- **Wat het nu voorkomt:** `verbruik_week_stop_procent` in `instellingen.json`.

## Computer en veiligheid

### L54. Testbrowsers vulden de schijf en bleven draaien

- **Wat gebeurde er:** Elke test maakte een nieuw browserprofiel en een kopie van de browser en liet die staan. Vastgelopen testbrowsers maakten de computer traag.
- **Wat het kostte:** 507 testprofielen, samen 73 GB.
- **Hoe opgelost:** De test ruimt zijn eigen profiel op. Alleen eigen vastgelopen testbrowsers sluiten, hoogstens twee tests tegelijk.
- **Wat het nu voorkomt:** `python doen.py test` ruimt op; `python doen.py browsers` toont en sluit achtergebleven testbrowsers.

### L55. Gesprekken met plaatjes erin vullen de schijf

- **Wat gebeurde er:** Alles wat Claude bekijkt, blijft bij het gesprek op schijf staan. Een ophaalprogramma crashte ook toen het veel beelden in zijn gesprek laadde.
- **Wat het kostte:** 5,3 GB groei in 24 uur, waarvan 4,6 GB gesprekken.
- **Hoe opgelost:** Beelden bekijken op hoogstens ongeveer 1600 beeldpunten breed, niet twee keer hetzelfde blad, niet veel beelden in een gesprek.
- **Wat het nu voorkomt:** `opslag` (vrije ruimte). Gesprekken buiten de projectmap telt het niet mee.

### L56. Dezelfde scan meerdere keren bewaard

- **Wat gebeurde er:** Helpers maakten eigen kopieën en werkbeelden.
- **Wat het kostte:** 1.195 dubbele scans, samen 2,68 GB.
- **Hoe opgelost:** Alleen uitsneden van vondsten bewaren. Na elk pakket opruimen, pas na controle dat het origineel er is.
- **Wat het nu voorkomt:** `scan-dubbel`, `opslag`, en `python doen.py opruimen`, dat eerst toont en pas met `--wis` iets weghaalt.

### L57. Iets wissen of overschrijven dat van een ander was

- **Wat gebeurde er:** Een helper leegde door een typefout een tijdelijk bestand dat niet van hem was. Een andere overschreef eigen kladbestanden en plaatjes van een eerdere ronde.
- **Wat het kostte:** Een bestand onherstelbaar leeg.
- **Hoe opgelost:** Elke helper schrijft alleen in zijn eigen map. Nooit wissen wat je niet zelf maakte.
- **Wat het nu voorkomt:** Regel in `AFSPRAKEN.md` onder "Bestanden". `python doen.py opruimen` toont eerst wat weg kan, `python doen.py bewaar` maakt een reservekopie.

### L58. Na een weigering toch doorgaan

- **Wat gebeurde er:** Een script van een helper ging door nadat de site "te veel vragen" had geantwoord. Een helper sloeg zonder toestemming een bestand op.
- **Wat het kostte:** Ongeveer 24 pogingen na de weigering.
- **Hoe opgelost:** Bij weigering, inlog of robotcontrole meteen stoppen en opschrijven. Een script stopt bij de eerste weigering.
- **Wat het nu voorkomt:** Regel in `AFSPRAKEN.md`, uitkomst `geweigerd` in `zoeklog.csv`.

### L59. Bewaarvensters bij de eigenaar

- **Wat gebeurde er:** Downloaden via de browser van de eigenaar gaf steeds een venster dat die zelf moest wegklikken.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Geen downloads via de browser. Bladen bekijken, of met toestemming rechtstreeks ophalen.
- **Wat het nu voorkomt:** Regel in `archieven/LEESMIJ.md`.

### L60. Gratis online zetten heeft grenzen

- **Wat gebeurde er:** De gratis opslag liep bijna vol met scans. Voor het gratis plan moesten toch betaalgegevens worden ingevuld.
- **Wat het kostte:** Ongeveer 9,6 GB van de 10 GB gebruikt.
- **Hoe opgelost:** Alleen wat de app nodig heeft online, nieuwe scans lokaal. Niets betalen zonder een apart ja, en eerst het bedrag noemen.
- **Wat het nu voorkomt:** Regel "niets betalen" in `AFSPRAKEN.md`. `python doen.py opslag` noemt de grootte van de app.

### L61. Online zetten zonder te controleren of de site dicht is

- **Wat gebeurde er:** Een stamboom op internet moet achter een inlog. Dat moet na elke keer opnieuw bewezen worden.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Na elke plaatsing zonder inlog een aantal adressen openen, ook een scan. Alles moet weigeren.
- **Wat het nu voorkomt:** `ONLINE.md` en `python doen.py dicht <adres>`.

### L62. Van Mac naar Windows: letters en paden

- **Wat gebeurde er:** Na een verhuizing konden letters met tekens erop fout gelezen en geschreven worden. Oude losse programma's bevatten opdrachten die alleen op een Mac bestaan.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Overal UTF-8 opgeven, geen vaste paden, en na de verhuizing eerst opnieuw bouwen en de aantallen vergelijken.
- **Wat het nu voorkomt:** Het pakket leest en schrijft overal UTF-8. Op een Mac niet getest.

### L63. Een map die ongemerkt naar de cloud gaat

- **Wat gebeurde er:** Op Windows staat het bureaublad vaak in een synchroniserende cloudmap. Dan gaan alle scans daarheen.
- **Wat het kostte:** Het ging om 24 GB aan scans. Op tijd voorzien.
- **Hoe opgelost:** Projectmap en scans buiten een synchroniserende map zetten.
- **Wat het nu voorkomt:** `python doen.py opslag` waarschuwt als de map in een bekende cloudmap staat.

### L64. Twee computers, een website

- **Wat gebeurde er:** Wie vanaf de oude computer plaatst, zet een oudere versie over de nieuwe heen.
- **Wat het kostte:** niet gemeten. Vooraf voorkomen.
- **Hoe opgelost:** Een werkplek tegelijk.
- **Wat het nu voorkomt:** NOG NIETS. Regel in `ONLINE.md`: plaats altijd vanaf dezelfde computer.

## Wat goed werkte en moet blijven

### L65. Een label per stap

- **Wat gebeurde er:** Elke stap van kind naar ouder kreeg bewezen, waarschijnlijk, onzeker of "van de familie gehoord", met een reden.
- **Wat het kostte:** Kost een notitie per onzekere stap.
- **Hoe opgelost:** Twijfel lager in de lijn geldt ook voor iedereen erboven. Tegenbewijs blijft staan.
- **Wat het nu voorkomt:** `label`, `reden`, `bewijs`.

### L66. Een schrijver tegelijk

- **Wat gebeurde er:** Alleen de verwerker schreef in de app. Toen toch twee verwerkers aan dezelfde ronde begonnen, is de tweede op tijd gestopt.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Vondsten gebundeld naar een verwerker. Voor elke start alle sessies nakijken.
- **Wat het nu voorkomt:** Regel in `AFSPRAKEN.md` onder "Bestanden".

### L67. Kleine rondes met de hele test

- **Wat gebeurde er:** Na elk klein bundeltje vondsten draaide de hele test, met een vergelijking van oud en nieuw: wie is erbij, welk label veranderde.
- **Wat het kostte:** Testtijd per ronde. In het begin ongeveer twee minuten, later meer.
- **Hoe opgelost:** Pas plaatsen na een test met 0 fouten.
- **Wat het nu voorkomt:** `python doen.py controle` en `python doen.py test`.

### L68. Steekproef op de scan door een ander

- **Wat gebeurde er:** De hoofdsessie legde van elk pakket een paar bladen zelf naast de namenlijst. Dat vond gemiste peters en namen.
- **Wat het kostte:** Een paar bladen per pakket.
- **Hoe opgelost:** Is er iets overgeslagen terwijl er "heel" staat, dan gaat het pakket terug.
- **Wat het nu voorkomt:** `nagekeken`, `zelf-nagekeken`.

### L69. Afgewezen vondsten bewaren met reden

- **Wat gebeurde er:** Verleidelijke maar te zwakke kandidaten kwamen later weer langs.
- **Wat het kostte:** Een regel per afgewezen kandidaat.
- **Hoe opgelost:** Alleen een nieuw gegeven opent ze weer.
- **Wat het nu voorkomt:** `afgewezen`.

### L70. Een open plek met reden is een resultaat

- **Wat gebeurde er:** Aan het eind stond bij de open plekken of er gezocht was en niets gevonden, of dat er niet gezocht was.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Vanaf het begin per lijn een reden bijhouden. Achteraf is dat veel werk.
- **Wat het nu voorkomt:** `open-plek`, `onderzoek/open.csv`, `zoeklog`.

## Later geleerd

### L71. Klikplekken bestonden wel, maar lagen op de verkeerde regel

- **Wat gebeurde er:** Een klik op een regel zoomde in op de scan, maar soms op een andere regel. De test keek alleen of er ingezoomd werd.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Kijken op platen: de scan met de vakken erop en de woorden erbij. Een programma kan niet zien of de goede woorden in het vak staan.
- **Wat het nu voorkomt:** `python doen.py plek <akte>` maakt zo'n plaat. Na het kijken: `plek <akte> gezien <wie>`. `eindcontrole` telt hoeveel akten zo bekeken zijn, en `plek-gezien-verlopen` meldt het als er daarna iets verschoof.

### L72. De test zei "goed", maar in een deellijst stond een fout

- **Wat gebeurde er:** Een testprogramma met meer onderdelen meldde aan het eind dat alles goed was, terwijl een van de deellijsten nog een fout had.
- **Wat het kostte:** niet gemeten.
- **Hoe opgelost:** Elk deel telt mee in de einduitslag. Een deel dat niet gedraaid heeft, telt als mislukt.
- **Wat het nu voorkomt:** `python doen.py test` noemt elk mislukt of ontbrekend deel en mislukt dan zelf ook. `proef_scherm.py` in het pakket maakt in elk deel een fout en kijkt of de hele test faalt.

## Een nieuwe les toevoegen

Ging er iets mis dat een volgende keer weer kan gebeuren? Schrijf het meteen op:

`python doen.py les "wat ging er mis" "wat het kostte" "hoe opgelost" "naam van de controle"`

1. Zet alleen een getal neer als je het geteld hebt. Anders: "niet gemeten".
2. Kan een programma dit controleren? Bouw de controle in `gereedschap/extra.py` en bewijs dat hij de fout vindt. Zo nee, laat het laatste leeg: dan blijft de les open staan in `eindcontrole`.
3. Schrijf geen namen of plaatsen van je familie in de les. Dan kan hij ook in het pakket, voor de volgende stamboom.
