#!/usr/bin/env python3
"""Build the installable web app and the iOS www folder from harf-friends.html.

Usage: python3 scripts/build.py [--zip]
- writes harf-friends-pwa/index.html (adds manifest, apple-touch-icon, service-worker registration)
- bumps the service-worker cache version in harf-friends-pwa/sw.js
- copies the result to harf-friends-ios/www/index.html
- with --zip, also writes dist/harf-friends-pwa.zip and dist/harf-friends-ios.zip
"""
import os, re, sys, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'harf-friends.html')
PWA = os.path.join(ROOT, 'harf-friends-pwa')
IOS = os.path.join(ROOT, 'harf-friends-ios')
HEAD = ['<link rel="manifest" href="manifest.webmanifest">',
        '<link rel="apple-touch-icon" sizes="180x180" href="icon-180.png">']
SW = '<script>if("serviceWorker" in navigator&&location.protocol==="https:"){addEventListener("load",()=>navigator.serviceWorker.register("sw.js").catch(()=>{}))}</script>'

def main():
    lines = open(SRC, encoding='utf8').read().split('\n')
    out = lines[:]
    body = max(i for i, l in enumerate(out) if '</body>' in l)
    out.insert(body, SW)
    head = next(i for i, l in enumerate(out) if '</head>' in l)
    out[head:head] = HEAD
    open(os.path.join(PWA, 'index.html'), 'w', encoding='utf8').write('\n'.join(out))
    swp = os.path.join(PWA, 'sw.js'); sw = open(swp, encoding='utf8').read()
    m = re.search(r"harf-friends-v(\d+)", sw); n = int(m.group(1)) + 1 if m else 1
    sw = re.sub(r"harf-friends-v\d+", 'harf-friends-v%d' % n, sw); open(swp, 'w', encoding='utf8').write(sw)
    os.makedirs(os.path.join(IOS, 'www'), exist_ok=True)
    shutil.copyfile(os.path.join(PWA, 'index.html'), os.path.join(IOS, 'www', 'index.html'))
    print('built; service-worker cache harf-friends-v%d' % n)
    if '--zip' in sys.argv:
        d = os.path.join(ROOT, 'dist'); os.makedirs(d, exist_ok=True)
        shutil.make_archive(os.path.join(d, 'harf-friends-pwa'), 'zip', PWA)
        shutil.make_archive(os.path.join(d, 'harf-friends-ios'), 'zip', ROOT, 'harf-friends-ios')
        print('zips in dist/')

if __name__ == '__main__':
    main()
