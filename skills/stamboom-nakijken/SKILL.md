---
name: stamboom-nakijken
description: Een gelezen akte of een voorgestelde voorouder nakijken naast de scan, voor een stamboom die met dit pakket is gemaakt. Gebruik dit voordat een stap "bewezen" wordt, en voor het blind nalezen van een moeilijk woord.
---

# Nakijken

De nakijker is nooit de lezer. Gebruik een verse sessie of subagent.

1. Open de scan zelf. Vertrouw het verslag niet.
2. Leg elk vak naast het blad: namen, rollen, leeftijden, datum. **De dag van de aangifte is niet de dag van de geboorte.** Staat er "niet genoemd", kijk dan of dat waar is. Kijk ook in de kantlijn.
3. Is de akte zelf fout, bijvoorbeeld een verkeerd jaar? Laat de tekst staan en gebruik `vergissingen`, met de reden.
4. Klopt de uitleg voor de familie met wat er staat?
5. Is dit zeker deze persoon? Kijk naar het hele gezin: stierf een kind, dan kreeg het volgende vaak dezelfde naam.
6. Goed: `python doen.py nagekeken <akte> <wie>`. Fout: herstel het niet stil, maar meld het met wat er wel staat.

**Blind nalezen.** Hangt een voorouder aan een slecht leesbaar woord? `python doen.py blind` maakt een blad met alleen de uitsnede. Geef een verse lezer alleen dat en de vraag "wat staat hier?", zonder namen of verwachting. Verschillen de lezingen, dan komen ze allebei in de notitie en gaat het label omlaag. Laat een scan nooit door een model "verbeteren"; bijsnijden, draaien en contrast mag.
