#!/usr/bin/env python3
"""Build a teacher's recordings into harf-friends.html, so every device plays them offline.

Usage: python3 scripts/import_recordings.py <folder> [--dry-run]

The folder holds one audio file per letter (any format ffmpeg reads: m4a from Voice Memos, mp3, wav...).
Name each file by its letter, e.g. ب.m4a, or by its number in docs/recording-script.md, e.g. 03.m4a.
Each file has the 12 sounds of that letter, in this order, with about one second of silence between them:

    بَ بِ بُ | بًا بٍ بٌ | بَا بِي بُو | أَبْ | بَوْ بَيْ

The script cuts each file at the silences, checks it found exactly 12 sounds, trims and compresses each
sound (mono MP3, 32 kbps) and writes them between the BUILTIN-CLIPS markers in harf-friends.html.
Short file (only the sounds the iPhone voice gets wrong): 4 sounds, in this order:

    بُو بِي بٍ بٌ

List file: any audio file with a text file of the same name next to it (e.g. extra.m4a + extra.txt) is cut into
the sounds written in the text file, one per line, in that order (docs/recording-script.md, «أصوات إضافية»).

A file with 4 sounds is read as a short file, one with 12 as a full file; any other count is reported and
skipped, and nothing else is changed for that letter.
After importing, run python3 scripts/build.py and the tests.
"""
import base64, json, os, re, subprocess, sys, tempfile, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.environ.get('HARF_HTML') or os.path.join(ROOT, 'harf-friends.html')
# HL letters in the app's order (ORD); keep in step with HL in harf-friends.html
ORD = 'أابتثجحخدذرزسشصضطظعغفقكلمنهويةء'
LETTERS = sorted('قطبتمنرلسكثجحخدذزشصضظعغفهوي', key=ORD.index)
F, D, K, S = 'َ', 'ُ', 'ِ', 'ْ'


def sounds(c):
    """The 12 sounds for letter c, in recording order, as the app speaks them."""
    return [c + F, c + K, c + D,
            c + 'ًا', c + 'ٍ', c + 'ٌ',
            c + F + 'ا', c + K + 'ي', c + D + 'و',
            'أ' + F + c + S,
            c + F + 'و' + S, c + F + 'ي' + S]


def short_sounds(c):
    """The 4 sounds of a short file: long u, long i, kasra tanween, damma tanween."""
    return [c + D + 'و', c + K + 'ي', c + 'ٍ', c + 'ٌ']


def bkey(t):
    """Same as bkey() in harf-friends.html."""
    t = unicodedata.normalize('NFC', t).strip()
    return re.sub('ًا$', 'ً', t)


def speech_spans(path, noise='-35dB', gap=0.45):
    """Return [(start, end)] of the sounds in an audio file, split at silences of at least `gap` seconds."""
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af',
                          'silencedetect=noise=%s:d=%s' % (noise, gap), '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    dur = float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', out).groups()[2]) + \
        60 * float(re.search(r'Duration: (\d+):(\d+)', out).group(2)) + \
        3600 * float(re.search(r'Duration: (\d+)', out).group(1))
    starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]
    ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
    spans, cur = [], 0.0
    for a, b in zip(starts, ends + [dur] * (len(starts) - len(ends))):
        if a - cur > 0.08:
            spans.append((cur, a))
        cur = b
    if dur - cur > 0.08:
        spans.append((cur, dur))
    return spans


def clip(path, a, b):
    """Cut [a, b] with a little padding and return it as a base64 MP3 data URI."""
    a, b = max(0.0, a - 0.06), b + 0.08
    with tempfile.TemporaryDirectory() as d:
        o = os.path.join(d, 'c.mp3')
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', path, '-ss', '%.3f' % a,
                        '-to', '%.3f' % b, '-ac', '1', '-ar', '22050', '-b:a', '32k', '-af',
                        'afade=t=in:d=0.02,areverse,afade=t=in:d=0.03,areverse', o], check=True)
        return 'data:audio/mpeg;base64,' + base64.b64encode(open(o, 'rb').read()).decode()


def letter_of(name):
    stem = os.path.splitext(os.path.basename(name))[0].strip()
    if stem in LETTERS:
        return stem
    if stem.isdigit() and 1 <= int(stem) <= len(LETTERS):
        return LETTERS[int(stem) - 1]
    return None


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    folder, dry = sys.argv[1], '--dry-run' in sys.argv
    html = open(HTML, encoding='utf8').read()
    m = re.search(r'/\* BUILTIN-CLIPS-START \*/const BUILTIN=(\{.*?\});/\* BUILTIN-CLIPS-END \*/', html, re.S)
    if not m:
        sys.exit('BUILTIN-CLIPS markers not found in harf-friends.html')
    have = json.loads(m.group(1))
    ok, bad = [], []
    for f in sorted(os.listdir(folder)):
        if f.endswith('.txt'):
            continue
        lst = os.path.join(folder, os.path.splitext(f)[0] + '.txt')
        if os.path.exists(lst):
            items = [x.strip() for x in open(lst, encoding='utf8') if x.strip()]
            spans = speech_spans(os.path.join(folder, f))
            if len(spans) != len(items):
                bad.append('%s: found %d sounds, the list has %d' % (f, len(spans), len(items)))
                continue
            for t, (a, b) in zip(items, spans):
                have[bkey(t)] = clip(os.path.join(folder, f), a, b)
            ok.append(os.path.splitext(f)[0])
            continue
        c = letter_of(f)
        if not c:
            bad.append('%s: name is not a letter or its number' % f)
            continue
        spans = speech_spans(os.path.join(folder, f))
        if len(spans) not in (12, 4):
            bad.append('%s (%s): found %d sounds, expected 4 (short) or 12 (full) - leave about one second '
                       'between sounds' % (f, c, len(spans)))
            continue
        for t, (a, b) in zip(sounds(c) if len(spans) == 12 else short_sounds(c), spans):
            have[bkey(t)] = clip(os.path.join(folder, f), a, b)
        ok.append(c)
    new = '/* BUILTIN-CLIPS-START */const BUILTIN=' + json.dumps(have, ensure_ascii=False, sort_keys=True) + \
        ';/* BUILTIN-CLIPS-END */'
    if not dry:
        html = html[:m.start()] + new + html[m.end():]
        open(HTML, 'w', encoding='utf8').write(html)
    print('imported letters: %s' % (' '.join(ok) or 'none'))
    print('sounds now built in: %d, size %d KB' % (len(have), len(new) // 1024))
    for b in bad:
        print('SKIPPED ' + b)


if __name__ == '__main__':
    main()
