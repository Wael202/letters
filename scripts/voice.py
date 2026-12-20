#!/usr/bin/env python3
"""Make the app voice: one MP3 per text the app speaks, made once with a cloud text-to-speech service.

The app never calls the service. It plays the files in voice/ offline and falls back to the device voice
for any text without a file. Run this after changing words, stories or rules, then run scripts/build.py.

Usage:
  python3 scripts/voice.py --list                 count the texts and characters, write voice/lines.tsv
  python3 scripts/voice.py --samples              a few lines in each candidate voice -> voice-samples/index.html
  python3 scripts/voice.py [--voice NAME] [--rate 0.85] [--limit N] [--force] [--takes 3]
                                                  make the missing files in voice/ and update voice/manifest.json;
                                                  a file the teacher asked to remake gets 3 takes to choose from

Service: Gemini speech models (generativelanguage.googleapis.com, voice names such as Kore), the default;
or Google Cloud Text-to-Speech (texttospeech.googleapis.com, voice names starting with "ar-"), which needs a key
that API accepts. The API key is read from GOOGLE_TTS_KEY; in a cloud session the network proxy adds a saved key
instead, so the variable can stay unset. The free Gemini tier allows a few requests a minute: the script waits when
Google says so, and stops on a daily limit; run it again later and it continues where it stopped.
Gemini audio (WAV) is trimmed of silence and converted to MP3 with ffmpeg.
Every generated file needs a teacher's listening check before release (see docs/voice-plan.md).
"""
import json, os, sys, time, base64, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'harf-friends.html')
VDIR = os.path.join(ROOT, 'voice')
MAN = os.path.join(VDIR, 'manifest.json')
TAKES = os.path.join(ROOT, 'voice-samples', 'takes')  # extra takes of remade files, for the teacher to choose
API = 'https://texttospeech.googleapis.com/v1/text:synthesize'
GEMINI = 'https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent'
GEMINI_MODEL = 'gemini-3.8-flash-tts'
DEFAULT_VOICE = 'Kore'
CANDIDATES = ['Kore', 'Leda', 'Aoede', 'Zephyr']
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


FATHA, DAMMA, KASRA, SUKUN = '\u064e', '\u064f', '\u0650', '\u0652'
TANWEEN = {'\u064b': FATHA, '\u064c': DAMMA, '\u064d': KASRA}
HARAKAT = '\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652'


def spoken(t):
    """The spelling sent to the speech service, so that it reads the text the way a teacher would.
    The app and the file key keep the real text; only the audio request changes (teacher review, 20 Dec 2026):
    - a short syllable with tanween is read with a clear noon: بً -> بَنْ, جًا -> جَنْ
    - a single word ending in tanween keeps its noon: جَمِيلَةً -> جَمِيلَتَنْ
    - a sentence ends in the pause form: كَبِيرٌ -> كَبِيرْ, قِطَّةٌ -> قِطَّهْ, سَعِيدَةْ -> سَعِيدَهْ
    - a fragment that starts with al- starts with a clear a: السَّ -> أَسَّ, الْحَ -> أَلْحَ"""
    t = t.strip()
    words = t.split(' ')
    if len(words) == 1:
        w = t
        if w.startswith('ال') and len(w.rstrip(HARAKAT)) <= 4 and not any(c in w for c in '\u064f\u0650') and not w.endswith(('ٌ', 'ٍ')):
            # sun letter (shadda after al-): the lam is silent, so leave it out: السَّ -> أَسَّ
            w = 'أَ' + (w[2:] if '\u0651' in w[3:5] else w[1:])
        core = w[:-1] if w.endswith('ا') and len(w) > 1 and w[-2] == '\u064b' else w
        if core and core[-1] in TANWEEN:
            base = core[:-1]
            if base.endswith('ة'):
                base = base[:-1] + 'ت'
            w = base + TANWEEN[core[-1]] + 'نْ'
        elif w.endswith('ةْ'):
            w = w[:-2] + 'هْ'
        return w
    last = words[-1]
    if last.endswith('\u064bا'):
        last = last[:-2] + FATHA + 'ا'
    elif last[-1] in TANWEEN or last[-1] in (DAMMA, KASRA):
        last = last[:-1] + SUKUN
    if last.endswith('ة' + SUKUN):
        last = last[:-2] + 'هْ'
    return ' '.join(words[:-1] + [last])


class DailyLimit(Exception):
    pass


def wait_for(r, strikes):
    """On a 429, sleep for the delay Google asks for. A per-day limit that is still there after three
    waits stops the run (DailyLimit); run the script again later and it continues."""
    try:
        det = r.json()['error'].get('details', [])
    except Exception:
        det = []
    quotas = [v.get('quotaId', '') + '=' + str(v.get('quotaValue', '?')) for d in det for v in d.get('violations', [])]
    daily = any('perday' in q.lower() for q in quotas)
    if daily and strikes >= 3:
        raise DailyLimit(', '.join(quotas))
    delay = next((d['retryDelay'] for d in det if 'retryDelay' in d), '30s')
    if float(delay.rstrip('s') or 30) > 600:
        raise DailyLimit(', '.join(quotas) + ' (retry in %s)' % delay)
    print('  waiting %s (%s)' % (delay, ', '.join(quotas) or 'rate limit'), flush=True)
    time.sleep(float(delay.rstrip('s') or 30) + 2)
    return daily


def to_mp3(wav, rate):
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as t:
        a, b = os.path.join(t, 'a.wav'), os.path.join(t, 'b.mp3')
        open(a, 'wb').write(wav)
        trim = 'silenceremove=start_periods=1:start_threshold=-45dB'
        af = ','.join(x for x in [trim, 'areverse', trim, 'areverse', 'atempo=%g' % rate if rate != 1 else '', 'apad=pad_dur=0.12'] if x)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-af', af, '-ac', '1', '-ar', '24000', '-b:a', '48k', b], check=True)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', b],
                                   capture_output=True, text=True).stdout.strip() or 0)
        return open(b, 'rb').read(), dur


def synth_gemini(text, voice, rate):
    import requests
    key = os.environ.get('GOOGLE_TTS_KEY', 'set-by-proxy')
    body = {'contents': [{'parts': [{'text': text}]}], 'generationConfig': {'responseModalities': ['AUDIO'],
            'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    strikes = 0
    for attempt in range(12):
        r = requests.post(GEMINI % GEMINI_MODEL, json=body, headers={'x-goog-api-key': key}, timeout=120)
        if r.status_code == 200:
            part = r.json()['candidates'][0]['content']['parts'][0]['inlineData']
            return to_mp3(base64.b64decode(part['data']), rate)
        if r.status_code == 429:
            strikes += 1 if wait_for(r, strikes) else 0; continue
        if r.status_code in (500, 503):
            time.sleep(5 * (attempt + 1)); continue
        raise RuntimeError('Gemini speech error %d for %s: %s' % (r.status_code, voice, r.text[:300]))
    raise RuntimeError('Gemini speech kept failing; try again later')


def synth(text, voice, rate):
    """Return (mp3 bytes, seconds)."""
    if not voice.startswith('ar-'):
        return synth_gemini(text, voice, rate)
    import requests
    key = os.environ.get('GOOGLE_TTS_KEY', 'set-by-proxy')
    body = {'input': {'text': text}, 'voice': {'languageCode': voice[:5], 'name': voice},
            'audioConfig': {'audioEncoding': 'MP3', 'sampleRateHertz': 24000}}
    if 'Chirp' not in voice:
        body['audioConfig']['speakingRate'] = rate
    for attempt in range(4):
        r = requests.post(API, json=body, headers={'x-goog-api-key': key}, timeout=60)
        if r.status_code == 200:
            return base64.b64decode(r.json()['audioContent']), 0.0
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
    rate = float(arg('--rate', '1' if not arg('--voice', DEFAULT_VOICE).startswith('ar-') else '0.85'))
    if '--samples' in sys.argv:
        d = os.path.join(ROOT, 'voice-samples'); os.makedirs(d, exist_ok=True)
        rows = []
        for v in CANDIDATES:
            cells = []
            try:
                audio = [synth(t, v, rate)[0] for t in SAMPLE_TEXTS]
            except RuntimeError as e:
                print('skipped', v, '-', str(e)[:120]); continue
            print('sampled', v, flush=True)
            for t, data in zip(SAMPLE_TEXTS, audio):
                src = 'data:audio/mpeg;base64,' + base64.b64encode(data).decode()
                cells.append('<td><button onclick="new Audio(\'%s\').play()">%s</button></td>' % (src, t))
            rows.append('<tr><th>%s</th>%s</tr>' % (v, ''.join(cells)))
        open(os.path.join(d, 'index.html'), 'w', encoding='utf8').write(
            '<!DOCTYPE html><meta charset="utf-8"><title>Voice samples</title><style>body{font-family:sans-serif}'
            'button{font-size:24px;margin:2px;min-width:60px;min-height:44px}</style><h1>Voice samples</h1>'
            '<p>Tap to listen. Pick one voice for the app. Gemini speech model: '+GEMINI_MODEL+'.</p><table dir="rtl">%s</table>' % ''.join(rows))
        print('samples in voice-samples/index.html')
        return
    voice = arg('--voice', DEFAULT_VOICE); limit = int(arg('--limit', '0')) or None; takes = int(arg('--takes', '3'))
    man = json.load(open(MAN, encoding='utf8')) if os.path.exists(MAN) else {'voice': voice, 'rate': rate, 'files': {}}
    if man.get('voice') != voice or man.get('rate') != rate:
        if '--force' not in sys.argv and man['files']:
            raise SystemExit('voice/ was made with %s at %s; pass --force to remake every file' % (man.get('voice'), man.get('rate')))
        man = {'voice': voice, 'rate': rate, 'files': {}}
    keep = {x['k'] for x in all_lines}
    todo = [x for x in all_lines if x['k'] not in man['files'] or not os.path.exists(os.path.join(VDIR, x['k'] + '.mp3'))]
    todo = todo[:limit] if limit else todo
    stopped = None
    made = 0
    for i, x in enumerate(todo, 1):
        try:
            data, dur = synth(spoken(x['t']), voice, rate)
        except DailyLimit as e:
            stopped = str(e); break
        open(os.path.join(VDIR, x['k'] + '.mp3'), 'wb').write(data)
        # a reading far longer than the text suggests extra words were spoken: flag it for the listening check
        long_ = dur > 1.5 + 0.22 * len(x['t'])
        prev = man['files'].get(x['k'], {})
        man['files'][x['k']] = {'t': x['t'], 'sha1': hashlib.sha1(data).hexdigest()[:12], 'ok': False, 's': round(dur, 2)}
        if spoken(x['t']) != x['t']:
            man['files'][x['k']]['say'] = spoken(x['t'])
        if prev.get('redo'):
            # a remake for the teacher: keep the note, and make extra takes to choose from
            man['files'][x['k']]['redo'] = prev['redo']
            os.makedirs(TAKES, exist_ok=True)
            open(os.path.join(TAKES, '%s-1.mp3' % x['k']), 'wb').write(data)
            for n in range(2, takes + 1):
                try:
                    open(os.path.join(TAKES, '%s-%d.mp3' % (x['k'], n)), 'wb').write(synth(spoken(x['t']), voice, rate)[0])
                except DailyLimit as e:
                    stopped = str(e); break
        if long_:
            man['files'][x['k']]['check'] = 'too long'
        made += 1
        if i % 10 == 0:
            print('%d / %d' % (i, len(todo)), flush=True)
            json.dump(man, open(MAN, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
    gone = [k for k in man['files'] if k not in keep]
    for k in gone:
        man['files'].pop(k)
        try: os.remove(os.path.join(VDIR, k + '.mp3'))
        except FileNotFoundError: pass
    json.dump(man, open(MAN, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
    print('made %d, removed %d, %d of %d files in voice/ (%s)' % (made, len(gone), len(man['files']), len(keep), voice))
    if stopped:
        print('stopped at the daily limit (%s); run again tomorrow to continue' % stopped)


if __name__ == '__main__':
    main()
