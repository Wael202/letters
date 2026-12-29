#!/usr/bin/env python3
"""Build the installable web app and the iOS www folder from harf-friends.html.

Usage: python3 scripts/build.py [--zip]
- writes harf-friends-pwa/index.html (adds manifest, apple-touch-icon, service-worker registration)
- bumps the service-worker cache version in harf-friends-pwa/sw.js
- copies the result to harf-friends-ios/www/index.html
- privacy page: turns docs/privacy-policy.ar.md and docs/privacy-policy.md into harf-friends-pwa/privacy.html
  (Arabic first, then English), published with the web app (docs/hosting-plan.md)
- app voice: lists the files in voice/manifest.json in the page (VKEYS), copies voice/*.mp3 to both apps
  and gives them their own service-worker cache, so an app update does not download them again
- with --artifact, also writes dist/artifact/: the page with VPACK on and the clips packed into 16 bundles
  (voice/p0.json to pf.json), for hosts that limit the number of files (the Claude link)
- with --zip, also writes dist/harf-friends-pwa.zip and dist/harf-friends-ios.zip
"""
import os, re, sys, shutil, json, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'harf-friends.html')
PWA = os.path.join(ROOT, 'harf-friends-pwa')
IOS = os.path.join(ROOT, 'harf-friends-ios')
HEAD = ['<link rel="manifest" href="manifest.webmanifest">',
        '<link rel="apple-touch-icon" sizes="180x180" href="icon-180.png">']
# The service worker serves the app from its cache first, so a new version arrives in the background. When it takes over within
# 20 seconds of opening (or of coming back to the app), the page reloads once so the child sees the new version straight away,
# not on the next launch. The first install (no controller yet) never reloads. Coming back to the app also checks for an update.
SW = ('<script>if("serviceWorker" in navigator&&location.protocol==="https:"){let t0=Date.now(),rl=0;const had=!!navigator.serviceWorker.controller;'
      'navigator.serviceWorker.addEventListener("controllerchange",()=>{if(had&&!rl&&Date.now()-t0<20000){rl=1;location.reload()}});'
      'addEventListener("load",()=>navigator.serviceWorker.register("sw.js").then(r=>{document.addEventListener("visibilitychange",()=>{'
      'if(document.visibilityState==="visible"){t0=Date.now();r.update().catch(()=>{})}})}).catch(()=>{}))}</script>')

VDIR = os.path.join(ROOT, 'voice')


def voice_keys():
    man = os.path.join(VDIR, 'manifest.json')
    if not os.path.exists(man):
        return []
    files = json.load(open(man, encoding='utf8')).get('files', {})
    return sorted(k for k in files if os.path.exists(os.path.join(VDIR, k + '.mp3')))


VREV = {}


def voice_ver(k):
    """Short fingerprint of a voice file's content, used in its address so a remade file is fetched again.
    A manifest entry with "rev" changes the address without a content change: builds 74 and 75 served old audio under
    the new fingerprint, and phones keep a voice address for good (immutable cache), so those files need a new one."""
    if not VREV:
        files = json.load(open(os.path.join(VDIR, 'manifest.json'), encoding='utf8')).get('files', {})
        VREV.update({x: f.get('rev', 1) for x, f in files.items()}); VREV.setdefault('', 1)
    data = open(os.path.join(VDIR, k + '.mp3'), 'rb').read()
    rev = VREV.get(k, 1)
    return hashlib.sha1(data if rev == 1 else data + b'rev%d' % rev).hexdigest()[:6]


def copy_voice(keys, dest):
    d = os.path.join(dest, 'voice'); os.makedirs(d, exist_ok=True)
    want = {k + '.mp3' for k in keys}
    for f in os.listdir(d):
        if f not in want: os.remove(os.path.join(d, f))
    for f in want:
        t = os.path.join(d, f)
        # copy when missing or changed: a remade file keeps its name, so an existence check alone ships the old audio
        src = os.path.join(VDIR, f)
        if not os.path.exists(t) or open(t, 'rb').read() != open(src, 'rb').read(): shutil.copyfile(src, t)


def md_html(md):
    """Small Markdown subset used by the privacy policy: headings, paragraphs, lists, tables, bold, comments."""
    import html as H
    md = re.sub(r'<!--.*?-->', '', md, flags=re.S)
    inline = lambda t: re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', H.escape(t.strip()))
    out, para, items, rows = [], [], [], []
    def flush():
        nonlocal para, items, rows
        if para: out.append('<p>' + inline(' '.join(para)) + '</p>')
        if items: out.append('<ul>' + ''.join('<li>' + inline(i) + '</li>' for i in items) + '</ul>')
        if rows:
            cells = [[c for c in r.strip().strip('|').split('|')] for r in rows if not re.match(r'^\|[\s|:-]+\|$', r.strip())]
            out.append('<table><tr>' + ''.join('<th>' + inline(c) + '</th>' for c in cells[0]) + '</tr>'
                       + ''.join('<tr>' + ''.join('<td>' + inline(c) + '</td>' for c in r) + '</tr>' for r in cells[1:]) + '</table>')
        para, items, rows = [], [], []
    for line in md.split('\n'):
        t = line.strip()
        if not t:
            flush(); continue
        m = re.match(r'^(#{1,3}) (.*)', t)
        if m:
            flush(); n = len(m.group(1)) + 1; out.append('<h%d>%s</h%d>' % (n, inline(m.group(2)), n)); continue
        if t.startswith('|'):
            if para or items: flush()
            rows.append(t); continue
        if t.startswith('- '):
            if para or rows: flush()
            items.append(t[2:]); continue
        if items and line.startswith('  '):
            items[-1] += ' ' + t; continue
        if items or rows: flush()
        para.append(t)
    flush()
    return '\n'.join(out)


def privacy_page():
    ar = open(os.path.join(ROOT, 'docs', 'privacy-policy.ar.md'), encoding='utf8').read()
    en = open(os.path.join(ROOT, 'docs', 'privacy-policy.md'), encoding='utf8').read()
    draft = '(draft)' in en.split('\n')[0]
    banner = ('<p class="draft">مسودة لم تُراجع قانونيًا بعد · Draft, not yet legally reviewed</p>' if draft else '')
    css = ('body{margin:0;background:#fff4dc;color:#2b2350;font:17px/1.7 system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif}'
           'main{max-width:760px;margin:0 auto;padding:16px}section{background:#fff;border-radius:18px;padding:8px 20px 16px;margin:16px 0;'
           'box-shadow:0 2px 0 #e9dcc0}nav{display:flex;gap:10px;justify-content:center;margin-top:12px}nav a{display:inline-block;'
           'min-width:44px;min-height:44px;line-height:44px;padding:0 16px;border-radius:14px;background:#7b5cff;color:#fff;text-decoration:none;'
           'font-weight:700}h2{font-size:24px;line-height:1.4}h3{font-size:19px;margin-top:22px}table{border-collapse:collapse;width:100%;'
           'font-size:15px}th,td{border:1px solid #e9dcc0;padding:6px 8px;vertical-align:top;text-align:start}th{background:#f6efe0}'
           '.draft{background:#ffe1e1;color:#8a1f1f;border-radius:12px;padding:8px 12px;text-align:center;font-weight:700}'
           '@media (prefers-color-scheme:dark){body{background:#1d1833;color:#eee}section{background:#2a2447;box-shadow:none}'
           'th{background:#352d59}th,td{border-color:#463c72}}')
    return ('<!DOCTYPE html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>سياسة الخصوصية · Privacy policy · أصدقاء الحروف</title><style>' + css + '</style></head><body><main>'
            '<nav aria-label="Language"><a href="#ar" hreflang="ar">العربية</a><a href="#en" hreflang="en" lang="en">English</a></nav>' + banner +
            '<section id="ar" lang="ar" dir="rtl">' + md_html(ar) + '</section>'
            '<section id="en" lang="en" dir="ltr">' + md_html(en) + '</section></main></body></html>\n')


def main():
    open(os.path.join(PWA, 'privacy.html'), 'w', encoding='utf8').write(privacy_page())
    keys = voice_keys()
    src = open(SRC, encoding='utf8').read()
    assert src.count("''/*VKEYS*/") == 1, 'VKEYS marker missing in harf-friends.html'
    vers = {k: voice_ver(k) for k in keys}
    src = src.replace("''/*VKEYS*/", "'" + ' '.join('%s.%s' % (k, vers[k]) for k in keys) + "'/*VKEYS*/")
    swp = os.path.join(PWA, 'sw.js'); sw = open(swp, encoding='utf8').read()
    m = re.search(r"harf-friends-v(\d+)", sw); n = int(m.group(1)) + 1 if m else 1
    assert src.count("''/*BUILD*/") == 2, 'BUILD marker missing in harf-friends.html'
    src = src.replace("''/*BUILD*/", "'%d'/*BUILD*/" % n)
    lines = src.split('\n')
    out = lines[:]
    body = max(i for i, l in enumerate(out) if '</body>' in l)
    out.insert(body, SW)
    head = next(i for i, l in enumerate(out) if '</head>' in l)
    out[head:head] = HEAD
    open(os.path.join(PWA, 'index.html'), 'w', encoding='utf8').write('\n'.join(out))
    sw = re.sub(r"harf-friends-v\d+", 'harf-friends-v%d' % n, sw)
    vh = hashlib.sha1(' '.join(k + vers[k] for k in keys).encode()).hexdigest()[:8] if keys else 'none'
    sw = re.sub(r"const VCACHE='[^']*';", "const VCACHE='harf-voice-%s';" % vh, sw)
    sw = re.sub(r"const VFILES=\[[^\]]*\];", 'const VFILES=[' + ','.join("'./voice/%s.mp3?v=%s'" % (k, vers[k]) for k in keys) + '];', sw)
    open(swp, 'w', encoding='utf8').write(sw)
    copy_voice(keys, PWA)
    os.makedirs(os.path.join(IOS, 'www'), exist_ok=True)
    shutil.copyfile(os.path.join(PWA, 'index.html'), os.path.join(IOS, 'www', 'index.html'))
    copy_voice(keys, os.path.join(IOS, 'www'))
    print('built; service-worker cache harf-friends-v%d; %d voice files' % (n, len(keys)))
    if '--artifact' in sys.argv:
        d = os.path.join(ROOT, 'dist', 'artifact'); shutil.rmtree(d, ignore_errors=True); os.makedirs(os.path.join(d, 'voice'))
        assert src.count('VPACK=false/*VPACK*/') == 1, 'VPACK marker missing in harf-friends.html'
        open(os.path.join(d, 'index.html'), 'w', encoding='utf8').write(src.replace('VPACK=false/*VPACK*/', 'VPACK=true/*VPACK*/'))
        import base64
        packs = {}
        for k in keys:
            packs.setdefault(k[0], {})[k] = base64.b64encode(open(os.path.join(VDIR, k + '.mp3'), 'rb').read()).decode()
        for c, o in packs.items():
            json.dump(o, open(os.path.join(d, 'voice', 'p%s.json' % c), 'w'), separators=(',', ':'))
        print('artifact build in dist/artifact/: %d bundles' % len(packs))
    if '--zip' in sys.argv:
        d = os.path.join(ROOT, 'dist'); os.makedirs(d, exist_ok=True)
        shutil.make_archive(os.path.join(d, 'harf-friends-pwa'), 'zip', PWA)
        shutil.make_archive(os.path.join(d, 'harf-friends-ios'), 'zip', ROOT, 'harf-friends-ios')
        print('zips in dist/')

if __name__ == '__main__':
    main()
