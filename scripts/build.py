#!/usr/bin/env python3
"""Build the installable web app and the iOS www folder from harf-friends.html.

Usage: python3 scripts/build.py [--zip]
- writes harf-friends-pwa/index.html (adds manifest, apple-touch-icon, service-worker registration)
- bumps the service-worker cache version in harf-friends-pwa/sw.js
- copies the result to harf-friends-ios/www/index.html
- app voice: lists the files in voice/manifest.json in the page (VKEYS), copies voice/*.mp3 to both apps
  and gives them their own service-worker cache, so an app update does not download them again
- with --zip, also writes dist/harf-friends-pwa.zip and dist/harf-friends-ios.zip
"""
import os, re, sys, shutil, json, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'harf-friends.html')
PWA = os.path.join(ROOT, 'harf-friends-pwa')
IOS = os.path.join(ROOT, 'harf-friends-ios')
HEAD = ['<link rel="manifest" href="manifest.webmanifest">',
        '<link rel="apple-touch-icon" sizes="180x180" href="icon-180.png">']
SW = '<script>if("serviceWorker" in navigator&&location.protocol==="https:"){addEventListener("load",()=>navigator.serviceWorker.register("sw.js").catch(()=>{}))}</script>'

VDIR = os.path.join(ROOT, 'voice')


def voice_keys():
    man = os.path.join(VDIR, 'manifest.json')
    if not os.path.exists(man):
        return []
    files = json.load(open(man, encoding='utf8')).get('files', {})
    return sorted(k for k in files if os.path.exists(os.path.join(VDIR, k + '.mp3')))


def copy_voice(keys, dest):
    d = os.path.join(dest, 'voice'); os.makedirs(d, exist_ok=True)
    want = {k + '.mp3' for k in keys}
    for f in os.listdir(d):
        if f not in want: os.remove(os.path.join(d, f))
    for f in want:
        t = os.path.join(d, f)
        if not os.path.exists(t): shutil.copyfile(os.path.join(VDIR, f), t)


def main():
    keys = voice_keys()
    src = open(SRC, encoding='utf8').read()
    assert src.count("''/*VKEYS*/") == 1, 'VKEYS marker missing in harf-friends.html'
    src = src.replace("''/*VKEYS*/", "'" + ' '.join(keys) + "'/*VKEYS*/")
    lines = src.split('\n')
    out = lines[:]
    body = max(i for i, l in enumerate(out) if '</body>' in l)
    out.insert(body, SW)
    head = next(i for i, l in enumerate(out) if '</head>' in l)
    out[head:head] = HEAD
    open(os.path.join(PWA, 'index.html'), 'w', encoding='utf8').write('\n'.join(out))
    swp = os.path.join(PWA, 'sw.js'); sw = open(swp, encoding='utf8').read()
    m = re.search(r"harf-friends-v(\d+)", sw); n = int(m.group(1)) + 1 if m else 1
    sw = re.sub(r"harf-friends-v\d+", 'harf-friends-v%d' % n, sw)
    vh = hashlib.sha1(' '.join(keys).encode()).hexdigest()[:8] if keys else 'none'
    sw = re.sub(r"const VCACHE='[^']*';", "const VCACHE='harf-voice-%s';" % vh, sw)
    sw = re.sub(r"const VFILES=\[[^\]]*\];", 'const VFILES=[' + ','.join("'./voice/%s.mp3'" % k for k in keys) + '];', sw)
    open(swp, 'w', encoding='utf8').write(sw)
    copy_voice(keys, PWA)
    os.makedirs(os.path.join(IOS, 'www'), exist_ok=True)
    shutil.copyfile(os.path.join(PWA, 'index.html'), os.path.join(IOS, 'www', 'index.html'))
    copy_voice(keys, os.path.join(IOS, 'www'))
    print('built; service-worker cache harf-friends-v%d; %d voice files' % (n, len(keys)))
    if '--zip' in sys.argv:
        d = os.path.join(ROOT, 'dist'); os.makedirs(d, exist_ok=True)
        shutil.make_archive(os.path.join(d, 'harf-friends-pwa'), 'zip', PWA)
        shutil.make_archive(os.path.join(d, 'harf-friends-ios'), 'zip', ROOT, 'harf-friends-ios')
        print('zips in dist/')

if __name__ == '__main__':
    main()
