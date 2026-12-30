"""Leest een hoofdstuk. Schrijfwijze:
# Titel
periode: 1870-1901

Een alinea met [Hendrik](p0004) en een bron.[[a0003]]

> Toen: achtergrond uit de tijd zelf, zonder bron over de familie.

~ Dit vertelde de familie zelf.

![Onderschrift](a0003)"""
import re
STUK = re.compile(r'\[\[(a\w+)\]\]|\[([^\]]+)\]\((p\w+)\)')


def stukken(t):
    uit, i = [], 0
    for m in STUK.finditer(t):
        if m.start() > i: uit.append(t[i:m.start()])
        uit.append({'a': m[1]} if m[1] else {'p': m[3], 't': m[2]})
        i = m.end()
    if t[i:]: uit.append(t[i:])
    return uit


def lees(tekst):
    h = {'titel': '', 'periode': '', 'delen': []}
    for blok in re.split(r'\n\s*\n', tekst.replace('\r', '').strip()):
        blok = blok.strip()
        if not blok: continue
        kop = [r for r in blok.split('\n')]
        if kop[0].startswith('# '):
            h['titel'] = kop[0][2:].strip()
            for r in kop[1:]:
                if r.startswith('periode:'): h['periode'] = r[8:].strip()
            continue
        m = re.fullmatch(r'!\[([^\]]*)\]\((a\w+)\)', blok)
        if m: h['delen'].append({'soort': 'beeld', 'akte': m[2], 'tekst': m[1]}); continue
        soort = 'toen' if blok.startswith('>') else 'familie' if blok.startswith('~') else 'gewoon'
        plat = re.sub(r'^\s*[>~]\s*(?:Toen:\s*)?', '', blok).replace('\n', ' ')
        plat = plat[:1].upper() + plat[1:]
        h['delen'].append({'soort': soort, 'plat': plat, 'stukken': stukken(plat)})
    return h


def zinnen(plat):
    """Zinnen, waarbij een bron na de punt bij de zin ervoor hoort."""
    return [z for z in re.split(r'(?<=[.!?])(?=\s)|(?<=[.!?]\]\])(?=\s)|(?<=\]\])(?=\s+[A-Z])', plat) if z.strip()]
