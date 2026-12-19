#!/usr/bin/env python3
"""Make the app voice: one MP3 per text the app speaks, made once with a cloud text-to-speech service.

The app never calls the service. It plays the files in voice/ offline and falls back to the device voice
for any text without a file. Run this after changing words, stories or rules, then run scripts/build.py.

Usage:
  python3 scripts/voice.py --list                 count the texts and characters, write voice/lines.tsv
  python3 scripts/voice.py --samples              a few lines in each candidate voice -> voice-samples/index.html
  python3 scripts/voice.py [--voice NAME] [--rate 0.85] [--limit N] [--force]
                                                  make the missing files in voice/ and update voice/manifest.json

Service: Google Cloud Text-to-Speech (texttospeech.googleapis.com). The API key is read from GOOGLE_TTS_KEY;
in a cloud session the network proxy adds a saved key instead, so the variable can stay unset.
Every generated file needs a teacher's listening check before release (see docs/voice-plan.md).
"""
import json, os, sys, time, base64, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'harf-friends.html')
VDIR = os.path.join(ROOT, 'voice')
MAN = os.path.join(VDIR, 'manifest.json')
API = 'https://texttospeech.googleapis.com/v1/text:synthesize'
DEFAULT_VOICE = 'ar-XA-Wavenet-A'
CANDIDATES = ['ar-XA-Wavenet-A', 'ar-XA-Wavenet-D', 'ar-XA-Standard-A', 'ar-XA-Chirp3-HD-Aoede']
SAMPLE_TEXTS = ['باء', 'بَ', 'بِ', 'بُ', 'أَبْ', 'بَا', 'قِطَّةٌ', 'الشَّمْسُ', 'الْقَمَرُ', 'كِتَابًا']


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def lines():
    """Ask the app itself for every text it can speak, with the file key it will look for."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto('file://' + SRC); pg.wait_for_timeout(400)
        out = pg.evaluate('voiceLines()')
        keys = pg.evaluate('(ts)=>ts.map(vKey)', SAMPLE_TEXTS)
        b.close()
    return out, dict(zip(SAMPLE_TEXTS, keys))


def synth(text, voice, rate):
    import requests
    key = os.environ.get('GOOGLE_TTS_KEY', 'set-by-proxy')
    body = {'input': {'text': text}, 'voice': {'languageCode': voice[:5], 'name': voice},
            'audioConfig': {'audioEncoding': 'MP3', 'sampleRateHertz': 24000}}
    if 'Chirp' not in voice:
        body['audioConfig']['speakingRate'] = rate
    for attempt in range(4):
        r = requests.post(API, json=body, headers={'x-goog-api-key': key}, timeout=60)
        if r.status_code == 200:
            return base64.b64decode(r.json()['audioContent'])
        if r.status_code in (429, 500, 503):
            time.sleep(2 ** attempt); continue
        raise RuntimeError('text-to-speech error %d for %s: %s' % (r.status_code, voice, r.text[:300]))
    raise RuntimeError('text-to-speech kept failing; try again later')


def main():
    all_lines, sample_keys = lines()
    os.makedirs(VDIR, exist_ok=True)
    if '--list' in sys.argv:
        with open(os.path.join(VDIR, 'lines.tsv'), 'w', encoding='utf8') as f:
            f.write('key\ttext\n' + ''.join('%s\t%s\n' % (x['k'], x['t']) for x in all_lines))
        print('%d texts, %d characters -> voice/lines.tsv' % (len(all_lines), sum(len(x['t']) for x in all_lines)))
        return
    rate = float(arg('--rate', '0.85'))
    if '--samples' in sys.argv:
        d = os.path.join(ROOT, 'voice-samples'); os.makedirs(d, exist_ok=True)
        rows = []
        for v in CANDIDATES:
            cells = []
            try:
                audio = [synth(t, v, rate) for t in SAMPLE_TEXTS]
            except RuntimeError as e:
                print('skipped', v, '-', str(e)[:120]); continue
            for t, data in zip(SAMPLE_TEXTS, audio):
                fn = '%s-%s.mp3' % (v, sample_keys[t])
                open(os.path.join(d, fn), 'wb').write(data)
                cells.append('<td><button onclick="new Audio(\'%s\').play()">%s</button></td>' % (fn, t))
            rows.append('<tr><th>%s</th>%s</tr>' % (v, ''.join(cells)))
        open(os.path.join(d, 'index.html'), 'w', encoding='utf8').write(
            '<!DOCTYPE html><meta charset="utf-8"><title>Voice samples</title><style>body{font-family:sans-serif}'
            'button{font-size:24px;margin:2px;min-width:60px;min-height:44px}</style><h1>Voice samples</h1>'
            '<p>Tap to listen. Pick one voice for the app.</p><table dir="rtl">%s</table>' % ''.join(rows))
        print('samples in voice-samples/index.html')
        return
    voice = arg('--voice', DEFAULT_VOICE); limit = int(arg('--limit', '0')) or None
    man = json.load(open(MAN, encoding='utf8')) if os.path.exists(MAN) else {'voice': voice, 'rate': rate, 'files': {}}
    if man.get('voice') != voice or man.get('rate') != rate:
        if '--force' not in sys.argv and man['files']:
            raise SystemExit('voice/ was made with %s at %s; pass --force to remake every file' % (man.get('voice'), man.get('rate')))
        man = {'voice': voice, 'rate': rate, 'files': {}}
    keep = {x['k'] for x in all_lines}
    todo = [x for x in all_lines if x['k'] not in man['files'] or not os.path.exists(os.path.join(VDIR, x['k'] + '.mp3'))]
    todo = todo[:limit] if limit else todo
    for i, x in enumerate(todo, 1):
        data = synth(x['t'], voice, rate)
        open(os.path.join(VDIR, x['k'] + '.mp3'), 'wb').write(data)
        man['files'][x['k']] = {'t': x['t'], 'sha1': hashlib.sha1(data).hexdigest()[:12], 'ok': False}
        if i % 50 == 0:
            print('%d / %d' % (i, len(todo))); json.dump(man, open(MAN, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    gone = [k for k in man['files'] if k not in keep]
    for k in gone:
        man['files'].pop(k)
        try: os.remove(os.path.join(VDIR, k + '.mp3'))
        except FileNotFoundError: pass
    json.dump(man, open(MAN, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
    print('made %d, removed %d, %d files in voice/ (%s)' % (len(todo), len(gone), len(man['files']), voice))


if __name__ == '__main__':
    main()
