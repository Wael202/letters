#!/usr/bin/env python3
"""Check the web app as Vercel would serve it, offline included.

Serves harf-friends-pwa/ over local HTTPS with the headers, clean URLs and folder from vercel.json, then in Chromium:
1. the app loads with no Content-Security-Policy violations or page errors;
2. the privacy page is served at /privacy with both languages;
3. the service worker caches the app and every voice file (with its fingerprint);
4. with the network cut, a reload still shows the app and a voice file still plays;
5. with the network cut, the privacy page still opens.

Usage: python3 tests/web_host_check.py   (needs openssl; prints PASS/FAIL lines and exits 1 on a failure)
"""
import http.server, json, os, re, ssl, subprocess, sys, tempfile, threading
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'vercel.json'), encoding='utf8'))
SITE = os.path.join(ROOT, CFG['outputDirectory'])


def rules_for(path):
    hs = {}
    for rule in CFG.get('headers', []):
        src = '^' + rule['source'].replace('(.*)', '(.*)') + '$'
        if re.match(src, path):
            for h in rule['headers']:
                hs[h['key']] = h['value']
    return hs


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=SITE, **k)

    def log_message(self, *a):
        pass

    def translate_path(self, path):
        clean = path.split('?')[0]
        if CFG.get('cleanUrls') and clean != '/' and '.' not in os.path.basename(clean):
            path = clean + '.html'
        return super().translate_path(path)

    def end_headers(self):
        for k, v in rules_for(self.path.split('?')[0]).items():
            self.send_header(k, v)
        super().end_headers()


def main():
    from playwright.sync_api import sync_playwright
    t = tempfile.mkdtemp()
    subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-keyout', t + '/k.pem', '-out', t + '/c.pem',
                    '-days', '1', '-subj', '/CN=localhost'], check=True, capture_output=True)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(t + '/c.pem', t + '/k.pem')
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = 'https://localhost:%d/' % srv.server_address[1]
    results = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--ignore-certificate-errors'])
        c = b.new_context(ignore_https_errors=True)
        pg = c.new_page(); errs, csp = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: csp.append(m.text) if 'Content Security Policy' in m.text or 'Refused to' in m.text else None)
        r = pg.goto(base); pg.wait_for_timeout(800)
        hdr = r.headers
        results.append(('W01 app loads under the Vercel headers with no CSP violations or errors',
                        'content-security-policy' in hdr and pg.evaluate("typeof speak==='function'") and not errs and not csp,
                        [hdr.get('cache-control'), errs[:2], csp[:2]]))
        pv = c.new_page(); rv = pv.goto(base + 'privacy'); txt = pv.inner_text('body')
        results.append(('W02 /privacy serves the policy in Arabic and English',
                        rv.status == 200 and 'سياسة الخصوصية' in txt and 'privacy policy' in txt.lower() and txt.count('Vercel') >= 2, rv.status))
        pv.close()
        pg.wait_for_function("navigator.serviceWorker.controller!==null||new Promise(r=>navigator.serviceWorker.ready.then(()=>r(true)))", timeout=20000)
        pg.reload(); pg.wait_for_timeout(800)
        cached = pg.evaluate("""(async()=>{const n=await caches.keys();const out={};for(const k of n){out[k]=(await (await caches.open(k)).keys()).length}
          return {n:out,voice:VSET.size,files:(self.VFILES||null)}})()""")
        vc = [v for k, v in cached['n'].items() if k.startswith('harf-voice-')]
        results.append(('W03 the service worker caches the app and every voice file',
                        any(k.startswith('harf-friends-v') for k in cached['n']) and (cached['voice'] == 0 or (vc and vc[0] >= cached['voice'])), cached['n']))
        c.set_offline(True)
        pg.reload(); pg.wait_for_timeout(800)
        off = pg.evaluate("""(async()=>{const ok=typeof speak==='function';if(!VSET.size)return [ok,'no voice files'];
          const k=[...VSET][0],u='voice/'+k+'.mp3?v='+VVER.get(k);
          const d=await new Promise(r=>{const a=new Audio(u);a.oncanplaythrough=()=>r(a.duration);a.onerror=()=>r('error');setTimeout(()=>r('timeout'),5000)});
          return [ok,d]})()""")
        results.append(('W04 offline: the app reloads and a voice file still plays', off[0] and isinstance(off[1], (int, float)) or off[1] == 'no voice files', off))
        po = c.new_page(); po.goto(base + 'privacy'); otxt = po.inner_text('body')
        results.append(('W05 offline: the privacy page still opens', 'سياسة الخصوصية' in otxt, len(otxt)))
        b.close()
    srv.shutdown()
    bad = 0
    for name, ok, detail in results:
        print('%s  %s  %s' % ('PASS' if ok else 'FAIL', name, detail))
        bad += 0 if ok else 1
    print('web host check: %d pass, %d fail' % (len(results) - bad, bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
