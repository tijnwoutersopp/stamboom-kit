"""Alles over scans: stempels, plekken van regels op de scan, en is het bestand wel een echt beeld?"""
import hashlib, json, re, html
from pathlib import Path


def _hash(d): return hashlib.sha256(json.dumps(d, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def stempel(a):
    """Vingerafdruk van wat de nakijker gezien heeft. Verandert er iets, dan geldt zijn ja niet meer."""
    return _hash({k: a.get(k) for k in ('soort', 'datum', 'gebeurtenis', 'plaats', 'vindplaats', 'rollen', 'kantlijn', 'tekst', 'uitleg', 'vergissingen', 'scans')})


def stempel_plek(map_, a):
    def bestand(f):
        p = Path(map_) / 'scans' / f
        if not p.is_file(): return ''
        b = p.read_bytes()                       # een svg is tekst: git mag de regeleinden veranderen zonder dat de scan verandert
        return hashlib.sha256(b.replace(b'\r\n', b'\n') if p.suffix.lower() == '.svg' else b).hexdigest()
    return _hash([a.get('tekst'), [bestand(f.get('bestand', '')) for f in a.get('scans') or []]])


def stempel_gezien(a): return _hash([a.get('plekken'), a.get('plekken_stempel')])


def regels(a):
    """[(nummer, regel)] zonder de lege regels. De tekst volgt de regels van de scan."""
    return [(n, r) for n, r in enumerate((a.get('tekst') or '').split('\n'), 1) if r.strip()]


def maat(b):
    """(breed, hoog) van een jpg of png, of None."""
    if b[:8] == b'\x89PNG\r\n\x1a\n': return int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big')
    i = 2
    while b[:2] == b'\xff\xd8' and i + 9 < len(b):
        if b[i] != 255: i += 1; continue
        m = b[i + 1]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC): return int.from_bytes(b[i + 7:i + 9], 'big'), int.from_bytes(b[i + 5:i + 7], 'big')
        i += 2 if m in (0xFF, 0x01) or 0xD0 <= m <= 0xD8 else 2 + int.from_bytes(b[i + 2:i + 4], 'big')


def keur(f):
    """Een site die weigert, geeft soms een foutpagina die als .jpg wordt bewaard. ('', '') is goed."""
    b, e = f.read_bytes(), f.suffix.lower()
    if not b: return 'scan-kapot', 'het bestand is leeg'
    if e not in ('.jpg', '.jpeg', '.png', '.svg', '.pdf', '.webp', '.gif', '.tif', '.tiff'): return '', ''
    echt = {'.jpg': b'\xff\xd8', '.jpeg': b'\xff\xd8', '.png': b'\x89PNG', '.pdf': b'%PDF', '.gif': b'GIF8', '.webp': b'RIFF'}.get(e)
    if echt and not b.startswith(echt): return 'scan-kapot', 'dit is geen beeld' + (', maar een webpagina: de site gaf een foutmelding' if b'<html' in b[:2000].lower() or b'<!doctype' in b[:200].lower() else '')
    if e in ('.jpg', '.jpeg') and b'\xff\xd9' not in b[-4096:]: return 'scan-kapot', 'het beeld is niet helemaal opgehaald'
    m = maat(b)
    if m and max(m) < 900: return 'scan-klein', f'{m[0]} bij {m[1]} beeldpunten: te klein om oud schrift zeker te lezen. Meld wat onleesbaar is, raad niet'
    return '', ''


def pagina(map_, aid, a):
    """Een hulpblad om de regels aan te wijzen: klik op het midden van elke regel, van boven naar beneden."""
    r = regels(a); pl = a.get('plekken') or []
    beelden = ''.join(f'<div class="s" data-scan="{n}"><img src="../../scans/{html.escape(f["bestand"])}">' + ''.join(f'<i style="top:{y}%"><b>{y}</b></i>' for y in range(0, 100, 5)) +
        ''.join(f'<u style="left:{q["x"]}%;top:{q["y"]}%;width:{q["b"]}%;height:{q["h"]}%">{q["regel"]}<em>{html.escape(dict(r).get(q["regel"], ""))}</em></u>' for q in pl if q['scan'] == n) + '</div>' for n, f in enumerate(a.get('scans') or [], 1))
    t = f'''<!doctype html><meta charset="utf-8"><title>{aid}</title><style>body{{font:15px sans-serif;margin:0;display:grid;grid-template-columns:3fr 2fr}}.s{{position:relative}}.s img{{width:100%;display:block}}.s i{{position:absolute;left:0;right:0;border-top:1px dashed #c006;pointer-events:none}}.s b{{font:11px sans-serif;background:#fffc}}.s em{{position:absolute;left:14px;top:100%;margin-top:-5px;background:#06c;color:#fff;font:11px sans-serif;padding:0 4px;white-space:nowrap;z-index:1}}.s:hover em{{opacity:.25}}.s u{{position:absolute;border:2px solid #06c;color:#06c;font-size:11px;pointer-events:none}}ol{{padding:16px 40px;position:sticky;top:0}}li.nu{{background:#fe9}}textarea{{width:100%;height:90px}}</style>
<div>{beelden}</div><ol>{''.join(f'<li value="{n}">{html.escape(x)}</li>' for n, x in r)}<p>Klik op het midden van de gele regel. Klaar? Voer dit uit:</p><textarea readonly></textarea></ol>
<script>const L=[...document.querySelectorAll('li')],k=[];const w=()=>{{L.forEach((l,i)=>l.className=i===k.length?'nu':'');document.querySelector('textarea').value='python doen.py plek {aid} '+k.map((q,i)=>L[i].value+':'+q).join(' ')}};w();
document.querySelectorAll('.s').forEach(s=>s.onclick=e=>{{if(k.length>=L.length)return;const r=s.getBoundingClientRect();k.push(s.dataset.scan+'@'+((e.clientY-r.top)/r.height*100).toFixed(1));w()}})</script>'''
    doel = Path(map_) / 'onderzoek/werk' / f'plek-{aid}.html'; doel.parent.mkdir(parents=True, exist_ok=True); doel.write_text(t, encoding='utf-8'); return doel
