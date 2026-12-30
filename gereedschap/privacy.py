"""Zoekt of er per ongeluk echte gegevens in het pakket zitten.
  python privacy.py [--woorden bestand.txt]     een naam of woord per regel; bewaar dat bestand BUITEN het pakket
Uitkomst 0 = schoon. Zonder woordenlijst zoekt hij alleen op algemene kenmerken, en dat zegt hij erbij."""
import sys, re
from pathlib import Path
PAKKET = Path(__file__).resolve().parent.parent
for f in (sys.stdout, sys.stderr): f.reconfigure(encoding='utf-8')
ALGEMEEN = {
    'e-mailadres': r'[\w.+-]+@[\w-]+\.[a-z]{2,}', 'pad met gebruikersnaam': r'(?:[A-Z]:[\\/]+Users[\\/]+|/Users/|/home/|/c/Users/)\w+',
    'eigen website': r'[\w-]+\.(?:workers|pages)\.dev', 'telefoonnummer': r'(?<![\d.])(?:\+31|0031|06)[ -]?\d(?:[ -]?\d){7,8}(?![\d.])',
    'postcode': r'(?<![\w#])[1-9]\d{3} ?[A-Z]{2}(?!\w)', 'sleutel of wachtwoord': r'(?i)(?:api[_-]?key|secret|password|wachtwoord)\s*[:=]\s*["\']?\w{8,}',
}

SCHERMBEELD = 'voorbeeld/schermbeeld.png'      # het enige plaatje dat mag: de verzonnen familie, voor de README


def schoon_png(p):
    """Een png zonder verborgen tekst, plaats of andere gegevens."""
    b = p.read_bytes(); n = 8
    if b[:8] != b'\x89PNG\r\n\x1a\n': return False
    while n < len(b):
        lang, soort = int.from_bytes(b[n:n + 4], 'big'), b[n + 4:n + 8]; n += lang + 12
        if soort in (b'tEXt', b'zTXt', b'iTXt', b'eXIf', b'tIME'): return False
    return True


def main(a):
    woorden = []
    if '--woorden' in a:
        w = Path(a[a.index('--woorden') + 1]).resolve()
        if PAKKET in w.parents: print('De woordenlijst staat in het pakket zelf. Zet hem ergens anders.'); return 2
        woorden = [r.strip() for r in w.read_text(encoding='utf-8').splitlines() if r.strip()]
    zoek = [(k, re.compile(v)) for k, v in ALGEMEEN.items()] + ([('eigen woord', re.compile(r'(?<!\w)(?:' + '|'.join(map(re.escape, woorden)) + r')(?!\w)', re.I))] if woorden else [])
    mis = n = 0
    for p in sorted(PAKKET.rglob('*')):
        if not p.is_file() or {'.git', '__pycache__'} & set(p.parts): continue
        rel = p.relative_to(PAKKET).as_posix(); n += 1; regels = [('naam', rel)]
        try: regels += list(enumerate(p.read_text(encoding='utf-8').splitlines(), 1))
        except UnicodeDecodeError:
            if rel == SCHERMBEELD and schoon_png(p): continue
            print(f'FOUT  {rel}: geen tekst; plaatjes en scans horen niet in het pakket'); mis += 1
        for nr, r in regels:
            for soort, pat in zoek:
                for m in pat.finditer(r): print(f'FOUT  {rel}:{nr}  {soort}: {m[0][:60]}'); mis += 1
    print(f'{n} bestanden bekeken' + (f', {len(woorden)} eigen woorden' if woorden else ', ZONDER eigen woordenlijst') + f': {mis} treffers.')
    return 1 if mis else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
