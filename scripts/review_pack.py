#!/usr/bin/env python3
"""Build the teacher review pack: every piece of Arabic teaching content in the app, on printable pages.

The content is read from the running app (harf-friends.html, loaded in a headless browser), so the pack always
matches what a child sees, including the marked forms and the words the app picks for each letter and rule.

    python3 scripts/review_pack.py                  # writes docs/teacher-review.html and docs/teacher-review.pdf
    python3 scripts/review_pack.py app.html out.html  (the PDF goes next to out.html)

Each item has an ID (L01, W001 ...) so a teacher's notes can be traced back to the app. The "check" column holds
automatic hints, not verdicts: a teacher decides.
"""
import html
import json
import os
import sys
from datetime import date

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'harf-friends.html')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'docs', 'teacher-review.html')

EXTRACT = r"""()=>{
 const pairs=x=>typeof x==='string'?x.trim().split(/\s+/).map(s=>s.split('|')):x;
 const words=a=>a.map(o=>({w:o.w,e:o.e}));
 const R={};
 Object.entries(RULES).forEach(([k,r])=>{const p=rpool(k);
  R[k]={n:r.n,sm:r.sm,rule:r.rule,hint:r.hint,lab:r.lab,cmp:r.cmp('ب').map(c=>c.slice(0,4)),
   letters:r.letters,pos:p.pos.map(o=>({w:o.w,e:o.e,v:r.vr(o.w)})),neg:p.neg.length}});
 const mp=mpool();
 return {
  letters:LET.map(l=>{const r=rw(l.ch);return{ch:l.ch,name:l.name,hint:l.hint,said:nameTargets(l),
    i:words(r.i),m:words(r.m),f:words(r.f)}}),
  words:WORDS.map(w=>({w:w.w,e:w.e,en:w.en,l:w.l,m:wSay(w.w),src:VW0[w.w]?'hand':(wSay(w.w)!==w.w?'lex':'none')})),
  lex:pairs(LEX).map(([w,e])=>({w,e})),
  sen:SEN.map(([s,e])=>({s,e})),
  stg:STG,
  stories:STORIES.map(s=>({s:s.s,e:s.e,t:s.t,p:s.p,qs:(s.qs||(s.q?[s.q]:[])).map(q=>({t:q[0],o:q[1],a:q[2]}))})),
  harakat:{letters:HL.map(h=>h[0]),marks:HV.map(v=>({n:v.n,m:v.m}))},
  madd:MCH.map(([ch,n,d,v])=>({ch,n,d,ex:(mp[ch]||[]).map(o=>({w:o.w,e:o.e}))})),
  maddHard:words(mp.hard),
  rules:R,
  sample:VSAMPLE}}"""

MARK = set(chr(c) for c in range(0x064B, 0x0660)) | {'ٰ'}
SUKUN, SHADDA, FATHA, DAMMA, KASRA, FATHATAN = 'ْ', 'ّ', 'َ', 'ُ', 'ِ', 'ً'
SUN = set('تثدذرزسشصضطظلن')


def toks(w):
    out = []
    for c in w:
        if c in MARK and out:
            out[-1][1] += c
        else:
            out.append([c, ''])
    return out


def hints(w, pausal_ok=True):
    """Automatic hints for a marked word or phrase. They point the teacher at something to look at."""
    out = []
    for word in w.split():
        t = [x for x in toks(word) if x[0] not in '؟?!.،,']
        if not t:
            continue
        if not any(m for _, m in t):
            out.append('بلا حركات · no marks')
            continue
        bare = []
        for i, (c, m) in enumerate(t):
            if m or not ('ء' <= c <= 'ي'):
                continue
            p = t[i - 1][1] if i else ''
            last = i == len(t) - 1
            if c == 'ا' and (FATHA in p or FATHATAN in p or i == 0 or (i == 1 and t[0][0] in 'وفبك')):
                continue                                            # madd alif, alif after fathatan, hamzat wasl of ال
            if c == 'و' and DAMMA in p or c == 'ي' and KASRA in p or c == 'ى':
                continue                                            # madd waw / ya, alif maqsura
            if c == 'ل' and i and t[i - 1][0] == 'ا' and i + 1 < len(t) and SHADDA in t[i + 1][1] and t[i + 1][0] in SUN:
                continue                                            # lam shamsiyya before a shadda
            if last and pausal_ok:
                continue                                            # a pausal last letter may be left bare
            bare.append(c)
        if bare:
            out.append('حرف بلا حركة: ' + ' '.join(bare) + ' · letter without a mark')
        for i, (c, m) in enumerate(t):
            if FATHATAN in m and c not in 'ةء' and not (i + 1 < len(t) and t[i + 1][0] == 'ا'):
                out.append('تنوين فتح بلا ألف · fathatan without alif')
    return '؛ '.join(dict.fromkeys(out))


E = html.escape


def ar(s, cls='ar'):
    return '<span class="%s">%s</span>' % (cls, E(s))


def table(head, rows):
    h = ''.join('<th>%s</th>' % c for c in head)
    body = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % c for c in r) for r in rows)
    return '<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (h, body)


def chips(prefix, items):
    c = ''.join('<span class="chip"><small>%s%02d</small> %s %s <span class="tick">☐</span></span>' % (prefix, n, ar(o['w'], 'big'), o['e'])
                for n, o in enumerate(items, 1))
    return '<div class="chips">%s</div><p class="lines">ملاحظات · Notes:</p>' % c


BOX = '<span class="box">☐ صحيح</span><span class="box">☐ خطأ</span>'
NOTE = '<span class="note"></span>'
REV = ['مراجعة<small>Verdict</small>', 'التصحيح<small>Correction</small>']


def section(id_, title, en, intro, body):
    return '<section id="%s"><h2>%s <small>%s</small></h2><p class="intro">%s</p>%s</section>' % (id_, title, en, intro, body)


def build(d):
    S = []
    # 1 letters
    rows = []
    for n, l in enumerate(d['letters'], 1):
        ex = []
        for k, lab in (('i', 'أول'), ('m', 'وسط'), ('f', 'آخر')):
            if l[k]:
                ex.append('<b>%s:</b> %s' % (lab, '، '.join('%s %s' % (ar(o['w']), o['e']) for o in l[k])))
        rows.append(['L%02d' % n, ar(l['ch'], 'big'), ar(l['name']) + '<br><small>%s</small>' % E(l['hint']),
                     '، '.join(E(x) for x in l['said']), '<br>'.join(ex) or '<i>لا أمثلة</i>', BOX, NOTE])
    S.append(section('letters', '١. الحروف وأسماؤها', 'Letters, names and example words',
        'اسم الحرف كما يُعرض ويُنطق، والصيغ التي يقبلها التطبيق عندما يقول الطفل اسم الحرف، والكلمات التي يختارها التطبيق مثالًا للحرف في أول الكلمة ووسطها وآخرها. '
        'The accepted spoken forms are what the speech check counts as right. Example words come from the word list (section 3).',
        table(['رقم', 'الحرف', 'الاسم', 'صيغ مقبولة عند النطق<small>Accepted when said</small>', 'كلمات المثال<small>Example words</small>'] + REV, rows)))
    # 2 word building
    src = {'hand': 'وُضعت يدويًا · hand-marked', 'lex': 'من قائمة الكلمات · from the word list', 'none': 'بلا حركات · NO MARKS'}
    rows = []
    for n, w in enumerate(d['words'], 1):
        rows.append(['W%03d' % n, ar(w['m'], 'big'), w['e'], E(w['en']), ar(w['l']), E(src[w['src']]),
                     E(hints(w['m'])), BOX, NOTE])
    S.append(section('words', '٢. بناء الكلمات', 'Word building',
        'يبني الطفل الكلمة من حروفها، ثم يراها ويسمعها بالحركات كما في العمود الثاني. الكلمات التي وُضعت حركاتها يدويًا تحتاج انتباهًا خاصًا. '
        'The child builds the word from letter tiles, then sees and hears the marked form shown here.',
        table(['رقم', 'الكلمة', 'صورة', 'English', 'حرف الدرس', 'مصدر الحركات<small>Marks from</small>', 'تنبيه آلي<small>Auto hint</small>'] + REV, rows)))
    # 3 lexicon
    rows = [['X%03d' % n, ar(x['w'], 'big'), x['e'], E(hints(x['w'])), BOX, NOTE] for n, x in enumerate(d['lex'], 1)]
    S.append(section('lexicon', '٣. قائمة الكلمات', 'Word list (lexicon)',
        'هذه القائمة مصدر كلمات القراءة وأمثلة الحروف وألعاب القاعدة النورانية. تأكّد من الحركات ومن أن الصورة تطابق الكلمة. '
        'This list feeds word reading, letter examples and the Noorani games. Check the marks, and that the picture matches the word.',
        table(['رقم', 'الكلمة', 'صورة', 'تنبيه آلي<small>Auto hint</small>'] + REV, rows)))
    # 4 sentences
    rows = [['N%02d' % n, ar(x['s'], 'big'), x['e'], E(hints(x['s'])), BOX, NOTE] for n, x in enumerate(d['sen'], 1)]
    S.append(section('sentences', '٤. الجمل', 'Sentences',
        'جمل قصيرة للقراءة. الكلمة الأخيرة مكتوبة بالوقف (سكون) كما في القصص. '
        'Short reading sentences; the last word is written in pause form (sukun), as in the stories.',
        table(['رقم', 'الجملة', 'صورة', 'تنبيه آلي<small>Auto hint</small>'] + REV, rows)))
    # 5 stories
    rows = []
    for n, s in enumerate(d['stories'], 1):
        sid = 'S%02d' % n
        rows.append(['<b>%s</b>' % sid, '<b>%s %s</b><br><small>%s</small>' % (ar(s['t'], 'big'), s['e'], E(d['stg'][s['s']] if s['s'] < len(d['stg']) else '')),
                     E(hints(s['t'])), BOX, NOTE])
        for i, line in enumerate(s['p'], 1):
            rows.append(['%s.%d' % (sid, i), ar(line, 'big'), E(hints(line)), BOX, NOTE])
        for j, q in enumerate(s['qs'], 1):
            opts = ' · '.join(('<u>%s</u>' if k == q['a'] else '%s') % (ar(o) if any('\u0621' <= c <= '\u064A' for c in o) else E(o)) for k, o in enumerate(q['o']))
            rows.append(['%s.Q%s' % (sid, j if len(s['qs']) > 1 else ''), '%s<br><small>الخيارات (الصحيح تحته خط):</small> %s' % (ar(q['t'], 'big'), opts),
                         E('؛ '.join(x for x in [hints(q['t'], False)] + [hints(o, False) for o in q['o'] if any('\u0621' <= c <= '\u064A' for c in o)] if x)), BOX, NOTE])
    S.append(section('stories', '٥. القصص', 'Stories',
        'عنوان كل قصة، ثم سطورها، ثم سؤال الفهم والإجابة الصحيحة (تحتها خط). '
        'Each story: title, lines in order, then its comprehension questions (three in stage 4) with the right answer underlined.',
        table(['رقم', 'النص<small>Text</small>', 'تنبيه آلي<small>Auto hint</small>'] + REV, rows)))
    # 6 harakat
    h = d['harakat']
    rows = [['H%02d' % n, ar(c, 'big'), ' '.join(ar(c + m['m'], 'big') for m in h['marks']), BOX, NOTE] for n, c in enumerate(h['letters'], 1)]
    S.append(section('harakat', '٦. الحركات', 'Short vowels',
        'الحروف المستخدمة في درس الحركات، كل حرف مع: %s. ' % '، '.join(E(m['n']) for m in h['marks']) +
        'Letters used in the short-vowel lesson, each with fatha, kasra, damma and sukun. The app speaks these syllables with a synthetic voice.',
        table(['رقم', 'الحرف', 'المقاطع<small>Syllables</small>'] + REV, rows)))
    # 7 noorani
    parts = ['<p class="warn">⚠️ محتوى القاعدة النورانية يحتاج مراجعة معلّم قرآن مؤهّل قبل الإصدار. '
             'Level 3 is Quran-reading preparation and needs a qualified Quran teacher before release.</p>']
    parts.append('<h3>المدّ <small>Madd: the words the app uses as examples (the madd letter is highlighted in the game). '
                 'Tick ☐ next to any word that is wrong and write the fix in the notes.</small></h3>')
    for n, m in enumerate(d['madd'], 1):
        parts.append(table(['رقم', 'نص الدرس<small>Lesson text</small>'] + REV,
                           [['M%d' % n, '<b>%s</b>: %s' % (ar(m['n']), ar(m['d'])), BOX, NOTE]]))
        parts.append(chips('M%d.' % n, m['ex']))
    if d['maddHard']:
        parts.append('<p>كلمات فيها و أو ي ليست مدًّا (لا يستعملها التطبيق مثالًا للمدّ): %s</p>'
                     % '، '.join(ar(o['w']) for o in d['maddHard']))
    for k, r in d['rules'].items():
        parts.append('<h3>%s <small>%s</small></h3>' % (E(r['n']), E(r['sm'])))
        cmp = '<br>'.join('%s (%s) ⟵ %s (%s)' % (ar(c[0], 'big'), E(c[2]), ar(c[1], 'big'), E(c[3])) for c in r['cmp'])
        meta = [['%s.1' % k.upper(), '<b>القاعدة:</b> ' + ar(r['rule']), BOX, NOTE],
                ['%s.2' % k.upper(), '<b>التلميح:</b> ' + ar(r['hint']), BOX, NOTE],
                ['%s.3' % k.upper(), '<b>المقارنة (مثال بحرف ب):</b><br>' + cmp, BOX, NOTE]]
        if r['letters']:
            meta.append(['%s.4' % k.upper(), '<b>الحروف:</b> ' + ar(' '.join(r['letters']), 'big'), BOX, NOTE])
        parts.append(table(['رقم', 'نص الدرس<small>Lesson text</small>'] + REV, meta))
        rows = [['%s%02d' % (k.upper(), n), ar(o['w'], 'big'), o['e'], ar(o['v'], 'big'), BOX, NOTE] for n, o in enumerate(r['pos'], 1)]
        parts.append(table(['رقم', 'كلمة فيها القاعدة<small>Word with the rule</small>', 'صورة',
                            'الصيغة المشابهة في «اسمع واختر»<small>Look-alike in listen-and-choose</small>'] + REV, rows))
        parts.append('<p><small>%d كلمة أخرى من القائمة يعدّها التطبيق خالية من هذه القاعدة (تُستعمل في لعبة الفرز). '
                     '%d other words from the list are treated as not having this rule (used in the sorting game).</small></p>' % (r['neg'], r['neg']))
    S.append(section('noorani', '٧. القاعدة النورانية', 'Level 3: Noorani Qaida',
        'نص كل درس، والكلمات التي يختارها التطبيق آليًا لكل قاعدة. تحقّق أن كل كلمة فيها القاعدة فعلًا، وأن الصيغة المشابهة صحيحة. '
        'The lesson text and the words the app picks automatically for each rule. Check every word really has the rule, and that the look-alike form is right.',
        ''.join(parts)))
    # 8 other
    S.append(section('other', '٨. نص تجربة الصوت', 'Voice sample',
        'الجملة التي يُسمعها التطبيق عند اختيار الصوت. The sentence played in the parents\' voice check.',
        table(['رقم', 'النص'] + REV, [['V1', ar(d['sample'], 'big'), BOX, NOTE]])))
    return S


CSS = """
@page{size:A4;margin:14mm 12mm}
body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:#222;margin:0 auto;max-width:1000px;padding:16px;line-height:1.5;font-size:14px}
h1{font-size:26px;margin:0 0 4px}h2{font-size:21px;margin:28px 0 6px;border-bottom:3px solid #3bb6a5;padding-bottom:4px}
h3{font-size:17px;margin:18px 0 6px}small{font-weight:400;color:#555;font-size:12px}th small,h2 small,h3 small{display:block}
.ar,.big{font-family:Amiri,"Noto Naskh Arabic","Geeza Pro","Traditional Arabic",serif}.big{font-size:24px;line-height:1.7}
table{width:100%;border-collapse:collapse;margin:6px 0 10px}th,td{border:1px solid #bbb;padding:4px 6px;vertical-align:top;text-align:start}
th{background:#eef7f5;font-size:13px}tr{break-inside:avoid}thead{display:table-header-group}
td:first-child{white-space:nowrap;font-size:12px;color:#555;direction:ltr;text-align:center}
.box{display:block;white-space:nowrap}.note{display:block;min-width:120px;min-height:34px}
.chips{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0}.chip{border:1px solid #bbb;border-radius:8px;padding:0 6px;white-space:nowrap;break-inside:avoid}.chip small{direction:ltr;display:inline-block}.tick{font-size:16px}.lines{min-height:60px;border-bottom:1px dashed #999}
.intro{color:#333}.warn{background:#fff3cd;border:1px solid #e0c36a;padding:8px;border-radius:6px}
.meta{border:1px solid #bbb;border-radius:8px;padding:10px 14px;margin:12px 0}.meta td,.meta th{border:0}
nav a{margin-inline-end:12px}section{break-before:page}section:first-of-type{break-before:auto}
@media print{nav{display:none}}
"""


def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + os.path.abspath(SRC))
        pg.wait_for_timeout(400)
        d = pg.evaluate(EXTRACT)
        b.close()
    if errs:
        sys.exit('app errors while loading: %s' % errs)
    secs = build(d)
    counts = {'الحروف letters': len(d['letters']), 'كلمات البناء word building': len(d['words']),
              'قائمة الكلمات word list': len(d['lex']), 'الجمل sentences': len(d['sen']), 'القصص stories': len(d['stories']),
              'سطور القصص story lines': sum(len(s['p']) for s in d['stories'])}
    nhint = sum(1 for w in d['words'] if hints(w['m'])) + sum(1 for x in d['lex'] if hints(x['w'])) + \
        sum(1 for x in d['sen'] if hints(x['s'])) + sum(1 for s in d['stories'] for l in s['p'] if hints(l))
    nav = ' '.join('<a href="#%s">%s</a>' % (i, t) for i, t in [('letters', 'الحروف'), ('words', 'بناء الكلمات'), ('lexicon', 'قائمة الكلمات'),
        ('sentences', 'الجمل'), ('stories', 'القصص'), ('harakat', 'الحركات'), ('noorani', 'النورانية'), ('other', 'أخرى')])
    head = """<h1>مراجعة المحتوى العربي — أصدقاء الحروف</h1>
<p dir="ltr"><b>Letter Friends: Arabic content review for a teacher</b> · %s</p><p>%s</p>
<div class="meta">
<p>شكرًا لمساعدتك. كُتب هذا المحتوى بمساعدة الذكاء الاصطناعي ولم يراجعه معلّم بعد. نرجو التأكّد من كل كلمة وحركة وقاعدة،
ووضع علامة «صحيح» أو «خطأ»، وكتابة التصحيح بجانب أي خطأ. لكل سطر رقم (مثل W012) حتى نجد الموضع في التطبيق.
عمود «تنبيه آلي» يشير إلى مواضع قد تحتاج نظرًا، وليس حكمًا.</p>
<p>Thank you for helping. This content was written with AI help and has not yet been reviewed by a teacher.
Please check every word, mark and rule, tick right or wrong, and write the correction next to anything wrong.
Each row has an ID (such as W012) so the fix can be found in the app. The auto-hint column points at things worth a look; it is not a verdict.</p>
<table><tr>%s</tr></table>
<p>المراجِع: ____________________ &nbsp; التاريخ: ____________ &nbsp; التوقيع: ____________</p>
<p>مراجِع القاعدة النورانية (معلّم قرآن): ____________________ &nbsp; التوقيع: ____________</p>
</div><nav>%s</nav>""" % (date.today().isoformat(), 'عدد التنبيهات الآلية: %d' % nhint,
        ''.join('<td><b>%d</b><br><small>%s</small></td>' % (v, E(k)) for k, v in counts.items()), nav)
    page = ('<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>مراجعة المحتوى العربي — أصدقاء الحروف</title><style>%s</style></head><body>%s%s</body></html>') % (CSS, head, ''.join(secs))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(page)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto('file://' + os.path.abspath(OUT))
        pg.pdf(path=os.path.splitext(OUT)[0] + '.pdf', format='A4', print_background=True,
               margin={'top': '12mm', 'bottom': '14mm', 'left': '10mm', 'right': '10mm'},
               display_header_footer=True, header_template='<span></span>',
               footer_template='<div style="font-size:9px;width:100%;text-align:center"><span class="pageNumber"></span> / <span class="totalPages"></span></div>')
        b.close()
    print('wrote %s · %s · %d auto hints' % (os.path.relpath(OUT, ROOT), json.dumps(counts, ensure_ascii=False), nhint))


if __name__ == '__main__':
    main()
