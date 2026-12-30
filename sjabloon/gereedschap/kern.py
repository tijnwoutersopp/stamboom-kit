"""Leest de gegevens van de stamboom. Alle andere programma's gebruiken dit bestand.
Het formaat staat uitgelegd in GEGEVENS.md."""
import json, os, re, csv, unicodedata, datetime
from pathlib import Path

LABELS = {'bewezen', 'waarschijnlijk', 'onzeker', 'familie'}
NIET = {'niet genoemd', 'onleesbaar'}          # het enige dat een rol zonder namen mag zeggen
_OUDERS_PAAR = ['bruidegom', 'bruid', 'vader_bruidegom', 'moeder_bruidegom', 'vader_bruid', 'moeder_bruid', 'getuigen']
# Elke soort akte heeft vaste vakken. Elk vak moet ingevuld zijn, of zeggen waarom er niets staat.
ROLLEN = {
    'geboorte': ['kind', 'vader', 'moeder', 'aangever', 'getuigen'],
    'doop': ['kind', 'vader', 'moeder', 'peters_en_meters'],
    'huwelijk': _OUDERS_PAAR, 'ondertrouw': _OUDERS_PAAR,
    'overlijden': ['overledene', 'vader', 'moeder', 'partner', 'aangevers'],
    'begraven': ['overledene', 'vader', 'moeder', 'partner'],
    'bevolkingsregister': ['bewoners'],
    'notarieel': ['partijen', 'erfgenamen', 'getuigen'],
    'krant': ['genoemden'], 'foto': ['genoemden'], 'overig': ['genoemden'],
}
# Uit welke vakken blijkt wie de ouders van iemand zijn.
OUDERVAK = {'kind': ('vader', 'moeder'), 'overledene': ('vader', 'moeder'),
            'bruidegom': ('vader_bruidegom', 'moeder_bruidegom'), 'bruid': ('vader_bruid', 'moeder_bruid')}
DATUM = re.compile(r'(?:(?:rond|voor|na) )?\d{4}(?:-\d{2}(?:-\d{2})?)?$')


def jaar(d):
    m = re.search(r'\d{4}', d or '')
    return int(m[0]) if m else None


def precies(d):
    return bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', d or ''))


def datum_goed(d):
    if d == '': return True
    if not isinstance(d, str) or not DATUM.match(d): return False
    if precies(d):
        try: datetime.date.fromisoformat(d)
        except ValueError: return False
    return True


def kaal(t):
    """Zonder accenten en met oude spellingen gelijkgetrokken, om namen te vergelijken."""
    t = ''.join(c for c in unicodedata.normalize('NFD', (t or '').lower()) if not unicodedata.combining(c))
    for a, b in (('ij', 'y'), ('ck', 'k'), ('gh', 'g'), ('ae', 'a'), ('ph', 'f'), ('th', 't'), ('c', 'k'), ('z', 's')):
        t = t.replace(a, b)
    return ' '.join(re.sub(r'[^a-z ]', '', re.sub(r'[\s-]+', ' ', t)).split())


def volle_naam(p):
    n = p.get('naam') or {}
    return ' '.join(x for x in (n.get('voornamen'), n.get('tussenvoegsel'), n.get('achternaam')) if x) or 'Naam onbekend'


def lees_csv(pad):
    if not Path(pad).exists(): return []
    with open(pad, encoding='utf-8-sig', newline='') as f:
        return [{k: (v or '').strip() for k, v in r.items() if k} for r in csv.DictReader(f, delimiter=';')]


class Stamboom:
    def __init__(self, map_):
        self.map = Path(map_)
        self.leesfouten = []            # (code, plek, uitleg)
        self.inst = self._json(self.map / 'instellingen.json') or {}
        self.plaatsen = self._json(self.map / 'gegevens/plaatsen.json') or {}
        w = self.map / 'gegevens/wereld.json'
        self.wereld = (self._json(w) or {}).get('gebeurtenissen', []) if w.exists() else []
        self.personen = self._map('personen')
        self.akten = self._map('akten')
        self.verhaal = {p.stem: p.read_text(encoding='utf-8') for p in sorted((self.map / 'gegevens/verhaal').glob('*.md'))}
        o = self.map / 'onderzoek'
        self.notities = {p.stem: p.read_text(encoding='utf-8') for p in (o / 'notities').glob('*.md')}
        self.zoeklog, self.afgewezen, self.open = (lees_csv(o / f) for f in ('zoeklog.csv', 'afgewezen.csv', 'open.csv'))
        self.uitzonderingen, self.vragen, self.lessen, self.wachtrij = (lees_csv(o / f) for f in ('uitzonderingen.csv', 'vragen.csv', 'lessen.csv', 'wachtrij.csv'))
        self.leeslog, self.namen = lees_csv(o / 'leeswerk/leeslog.csv'), lees_csv(o / 'leeswerk/namen.csv')

    def _json(self, pad):
        def dubbel(paren):
            d = {}
            for k, v in paren:
                if k in d: raise ValueError(f'het vak "{k}" staat er twee keer in')
                d[k] = v
            return d
        try:
            d = json.loads(Path(pad).read_text(encoding='utf-8'), object_pairs_hook=dubbel)
            if not isinstance(d, dict): raise ValueError('het bestand moet met { beginnen')
            return d
        except (OSError, ValueError) as e:
            self.leesfouten.append(('bestand', Path(pad).name, f'kan niet gelezen worden: {e}'))

    def _map(self, soort):
        uit = {}
        for pad in sorted((self.map / 'gegevens' / soort).glob('*.json')):
            d = self._json(pad)
            if d is None: continue
            if d.get('id') != pad.stem:
                self.leesfouten.append(('bestand', pad.name, f'de id in het bestand is "{d.get("id")}", maar moet gelijk zijn aan de bestandsnaam'))
            if soort == 'personen' and not isinstance(d.get('naam'), dict):
                self.leesfouten.append(('naam', pad.stem, 'de naam ontbreekt')); d['naam'] = {}
            uit[pad.stem] = d
        return uit

    # --- afgeleide gegevens: die schrijven we nergens op, zodat ze nooit kunnen botsen ---
    def ouders(self, pid):
        """[(rol, id, label, akten)]"""
        o = self.personen.get(pid, {}).get('ouders') or {}
        return [(r, o[r].get('id'), o[r].get('label'), o[r].get('akten') or []) for r in ('vader', 'moeder') if isinstance(o.get(r), dict)]

    def kinderen(self):
        k = {}
        for pid in self.personen:
            for _, oid, _, _ in self.ouders(pid): k.setdefault(oid, []).append(pid)
        return k

    def plekken(self, diep=24):
        """Kwartiernummer -> persoon. Wie op twee plekken hoort, krijgt vanzelf twee nummers."""
        midden = (self.inst.get('midden') or [None])[0]
        uit, rij = {}, [(1, midden)] if midden in self.personen else []
        while rij:
            n, pid = rij.pop(0)
            uit[n] = pid
            if n.bit_length() > diep: continue
            for rol, oid, _, _ in self.ouders(pid):
                if oid in self.personen: rij.append((2 * n + (rol == 'moeder'), oid))
        return uit

    def telt_als_levend(self, pid):
        """Bij twijfel leeft iemand: dan toont de app alleen de naam."""
        return self.personen.get(pid, {}).get('leeft') != 'nee'

    @staticmethod
    def namen_in(akte):
        """(vak, regel) voor elke naam in de akte."""
        for vak, r in (akte.get('rollen') or {}).items():
            if isinstance(r, list):
                for x in r:
                    if isinstance(x, dict): yield vak, x

    def bewijst(self, akte, kind, ouder):
        """Noemt deze akte kind en ouder samen, in de goede vakken?"""
        rollen = akte.get('rollen') or {}
        wie = lambda vak: {x.get('persoon') for x in rollen.get(vak, []) if isinstance(x, dict)} if isinstance(rollen.get(vak), list) else set()
        for vak, oudervakken in OUDERVAK.items():
            if kind in wie(vak) and any(ouder in wie(v) for v in oudervakken): return True
        return any(x.get('persoon') == kind and ouder in (x.get('kind_van') or []) for _, x in self.namen_in(akte)) \
            and any(x.get('persoon') == ouder for _, x in self.namen_in(akte))

    def getoond(self, akte):
        """Een akte met een levende persoon erin komt nooit in de app."""
        return not akte.get('verborgen') and not any(x.get('persoon') and self.telt_als_levend(x['persoon']) for _, x in self.namen_in(akte))
