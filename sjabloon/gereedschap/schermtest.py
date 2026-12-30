"""Laat Chrome of Edge de app doorklikken, breed en smal. Ruimt het eigen testprofiel altijd op."""
import http.server, threading, subprocess, shutil, tempfile, json, os, time
from pathlib import Path


def browser():
    for n in ('google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge'):
        if shutil.which(n): return shutil.which(n)
    pf = [os.environ.get(k, '') for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
    for p in [f'{d}/{x}' for x in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe') for d in pf] + \
            ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']:
        if Path(p).is_file(): return p


def test(map_, seconden=300):
    b = browser()
    if not b: print('Geen Chrome of Edge gevonden. De schermtest is NIET gedaan; klik de app zelf door.'); return 1
    uitslag, klaar = {}, threading.Event()
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a): super().__init__(*a, directory=str(Path(map_) / 'site'))
        def translate_path(self, p): return str(Path(__file__).with_suffix('.html')) if p == '/schermtest.html' else super().translate_path(p)
        def log_message(self, *a): pass
        def do_POST(self):
            uitslag.update(json.loads(self.rfile.read(int(self.headers['Content-Length'])))); self.send_response(204); self.end_headers(); klaar.set()
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    profiel = tempfile.mkdtemp(prefix='stamboomtest-')
    p = subprocess.Popen([b, '--headless=new', f'--user-data-dir={profiel}', '--no-first-run', '--use-mock-keychain', '--disable-features=MacAppCodeSignClone',
        '--disable-background-timer-throttling', '--disable-ipc-flooding-protection', '--window-size=1400,900', f'http://127.0.0.1:{srv.server_port}/schermtest.html'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try: klaar.wait(seconden)
    finally:
        if os.name == 'nt': subprocess.run(['taskkill', '/F', '/T', '/PID', str(p.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else: p.terminate()
        try: p.wait(10)
        except subprocess.TimeoutExpired: p.kill()
        srv.shutdown()
        for _ in range(20):
            shutil.rmtree(profiel, ignore_errors=True)
            if not os.path.exists(profiel): break
            time.sleep(.3)
    if os.path.exists(profiel): print(f'LET OP: het testprofiel {profiel} kon niet weg.')
    if not klaar.is_set(): print(f'De schermtest gaf na {seconden} seconden geen antwoord. Dat telt als mislukt.'); return 1
    for f in uitslag['fouten']: print('FOUT ', f)
    print(f'Schermtest: {uitslag["n"]} controles, {len(uitslag["fouten"])} fouten (breed en smal).')
    if sum(uitslag['tijden'].values()) > 20000: print('Tijd per deel: ' + ', '.join(f'{k} {v / 1000:.0f} s' for k, v in uitslag['tijden'].items()))
    return 1 if uitslag['fouten'] or not uitslag['n'] else 0
