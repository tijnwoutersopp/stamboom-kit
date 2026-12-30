"""De vaste eindcontrole. Elke regel zegt: gedaan van totaal. "Alles gecontroleerd" zonder telling bestaat niet."""
from kern import *
import controle, werk, beeld


def eindcontrole(map_):
    s = Stamboom(map_); P, A = s.personen, s.akten; uit = controle.controleer(s); open_ = 0
    dood = [i for i in P if P[i].get('leeft') == 'nee']; boom = set(s.plekken().values())
    def regel(deel, wat, goed, tot, hulp=''):
        nonlocal open_; klaar = goed >= tot; open_ += not klaar
        print(f'{"[x]" if klaar else "[ ]"} {deel:12}{wat}: {goed} van {tot}' + ('' if klaar or not hulp else f'   -> {hulp}'))
    st = [(i, *x) for i in P for x in s.ouders(i)]; bew = [x for x in st if x[3] == 'bewezen']; zwak = [x for x in st if x[3] in ('waarschijnlijk', 'onzeker')]
    plek = [(i, r) for i in dood if i in boom for r in ('vader', 'moeder') if r not in {x[0] for x in s.ouders(i)}]; reden = {(r.get('kind'), r.get('ouder')) for r in s.open if r.get('reden')}
    lees = werk._leesstand(s); gaten = werk._gaten(s); uitleg = lambda i: s.notities.get(i, '').lower()
    akt = list(A.values()); mist = lambda a, k: k in (a.get('ontbreekt') or {})
    print('Eindcontrole\n')
    regel('Onderzoek', 'open plekken met een reden', sum(x in reden for x in plek), len(plek), 'onderzoek/open.csv')
    regel('Onderzoek', 'scans gelezen of met reden overgeslagen', sum(v in ('heel', 'leeg', 'overgeslagen', 'onleesbaar', 'deels', 'portret') for v in lees.values()), len(lees), 'python doen.py leesstand')
    regel('Onderzoek', 'akten gevonden of uitgelegd (doop, trouwen, sterven)', sum('ontbreekt' in uitleg(i) for i, _ in gaten), len(gaten), 'python doen.py gaten; schrijf in de notitie "ontbreekt: ..."')
    regel('Onderzoek', 'zoekvragen met een duidelijk einde', sum(r.get('uitkomst') in ('gevonden', 'niet gevonden', 'geweigerd') for r in s.zoeklog), len(s.zoeklog), 'storing, deels en uitgesteld nog afmaken')
    regel('Bewijs', 'bewezen stappen op de scan gezien en nagekeken', sum(any(a in A and s.bewijst(A[a], x[0], x[2]) and A[a].get('gezien') == 'scan' and A[a].get('nagekeken') for a in x[4]) for x in bew), len(bew))
    regel('Bewijs', 'zwakkere stappen met een reden', sum(x[2] in s.notities.get(x[0], '') for x in zwak), len(zwak), 'onderzoek/notities/')
    regel('Akten', 'nagekeken door een ander, en daarna niet veranderd', sum(bool(a.get('nagekeken')) and a['nagekeken'].get('stempel') == beeld.stempel(a) for a in akt), len(akt), 'python doen.py nagekeken')
    regel('Akten', 'met scan, of een reden', sum(bool(a.get('scans')) or mist(a, 'scan') for a in akt), len(akt))
    regel('Akten', 'met letterlijke tekst, of een reden', sum(bool(a.get('tekst')) or mist(a, 'tekst') for a in akt), len(akt))
    regel('Akten', 'met klikplekken, of een reden', sum(not (a.get('scans') and a.get('tekst')) or bool(a.get('plekken')) or mist(a, 'plek') for a in akt), len(akt), 'python doen.py plek')
    mp = [a for a in akt if a.get('plekken')]
    regel('Akten', 'klikplekken met eigen ogen bekeken op de plaat', sum((a.get('plekken_gezien') or {}).get('stempel') == beeld.stempel_gezien(a) for a in mp), len(mp), 'python doen.py plek <akte>, kijken, dan: plek <akte> gezien <wie>')
    regel('Akten', 'met datum en plaats, of een reden', sum(all(a.get(k) or mist(a, k) for k in ('datum', 'plaats')) for a in akt), len(akt))
    regel('Familie', 'mensen van wie we weten of ze leven', sum(p.get('leeft') in ('ja', 'nee') for p in P.values()), len(P), 'vraag het de eigenaar')
    regel('Familie', 'vragen beantwoord', sum(bool(r.get('antwoord')) for r in s.vragen), len(s.vragen), 'python doen.py vraag')
    regel('Familie', 'levensverhaal bij wie overleden is', sum(bool(P[i].get('leven')) for i in dood), len(dood))
    in_v = {m[3] for t in s.verhaal.values() for m in __import__('verhaal').STUK.finditer(t) if m[3]}
    regel('Verhaal', 'overleden voorouders die in het verhaal voorkomen', sum(i in in_v for i in dood if i in boom), sum(i in boom for i in dood))
    regel('Archieven', 'archieven met een vastgelegde afspraak', *_afspraken(s), 'archieven/goedkeuringen.md, "Voor deze stamboom"')
    regel('Lessen', 'lessen met een controle', sum(bool(r.get('controle')) for r in s.lessen), len(s.lessen), 'python doen.py les')
    f, l = (sum(u[0] == z for u in uit) for z in ('FOUT', 'LET OP'))
    print(f'\nControle: {f} fouten, {l} keer let op, {sum(u[0] == "BEKEND" for u in uit)} bekende uitzonderingen.')
    print('Met de hand: hele verhaal in een keer gelezen; elk scherm bekeken, breed en op een telefoon; python doen.py test zonder fouten;\n  staat hij online: python doen.py dicht <adres>; python doen.py opslag, browsers en opruimen.')
    print(f'\n{open_} regels staan nog open.' if open_ or f else '\nAlles heeft een antwoord. Klaar, na de punten met de hand.'); return 1 if open_ or f else 0


def _afspraken(s):
    try: t = (s.map / 'archieven/goedkeuringen.md').read_text(encoding='utf-8').split('Voor deze stamboom')[-1]
    except OSError: t = ''
    n = {(a.get('vindplaats') or {}).get('archief') for a in s.akten.values()} | {r.get('archief') for r in s.zoeklog}; n -= {None, ''}
    return sum(kaal(x) in kaal(t) for x in n), len(n)
