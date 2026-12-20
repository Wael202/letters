#!/usr/bin/env python3
"""Teacher listening check for the app voice (I21).

  python3 scripts/voice_review.py              write voice-samples/review.html: every file in voice/, grouped,
                                               with a play button, ✓ good / ✗ remake and a note; the page keeps
                                               the marks in the browser and saves them as voice-review.json
  python3 scripts/voice_review.py --remade     the same page with only the files not yet approved (remade or new); a remade file has its
                                               takes (voice-samples/takes/) to choose from, and the teacher's earlier note
  python3 scripts/voice_review.py --apply F    read a saved voice-review.json: files marked good get "ok": true in
                                               voice/manifest.json; files marked remake are deleted, with the note
                                               kept under "redo", so the next `scripts/voice.py` run makes them again

The page is one self-contained file (the audio is inside it), so it can be sent to a teacher and opened offline.
"""
import base64, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice

ROOT = voice.ROOT
VDIR = voice.VDIR
MARKS = '\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0670'


def group(t, names):
    if t in names:
        return 0
    if ' ' in t or '،' in t:
        return 3
    return 1 if len([c for c in t if c not in MARKS]) <= 2 else 2


GROUPS = ['أسماء الحروف', 'مقاطع وحركات', 'كلمات', 'جمل وعبارات']


def page(remade=False):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto('file://' + voice.SRC); pg.wait_for_timeout(400)
        order = pg.evaluate('voiceLines()'); glyph = dict(pg.evaluate('LET.map(l=>[l.name,l.ch])')); names = set(glyph)
        b.close()
    man = json.load(open(voice.MAN, encoding='utf8'))
    rows, audio = [], {}
    for x in order:
        f = man['files'].get(x['k'])
        mp3 = os.path.join(VDIR, x['k'] + '.mp3')
        if not f or not os.path.exists(mp3) or (remade and f.get('ok')):
            continue
        n = 1
        if remade:
            while os.path.exists(os.path.join(voice.TAKES, '%s-%d.mp3' % (x['k'], n + 1))):
                n += 1
                audio['%s#%d' % (x['k'], n)] = base64.b64encode(open(os.path.join(voice.TAKES, '%s-%d.mp3' % (x['k'], n)), 'rb').read()).decode()
        rows.append({'k': x['k'], 't': x['t'], 'g': group(x['t'], names), 'ok': f.get('ok', False),
                     'flag': f.get('check', ''), 'ch': glyph.get(x['t'], ''), 'takes': n, 'was': f.get('redo', '') if remade else ''})
        audio[x['k']] = base64.b64encode(open(mp3, 'rb').read()).decode()
    rows.sort(key=lambda r: r['g'])  # stable: keeps the app's order inside each group
    html = TEMPLATE.replace('/*ROWS*/[]', json.dumps(rows, ensure_ascii=False)) \
        .replace('/*AUDIO*/{}', json.dumps(audio)).replace('/*GROUPS*/[]', json.dumps(GROUPS, ensure_ascii=False)) \
        .replace('%VOICE%', man.get('voice', '') + (' (remade)' if remade else '')).replace('%N%', str(len(rows)))
    d = os.path.join(ROOT, 'voice-samples'); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, 'review-remade.html' if remade else 'review.html')
    open(out, 'w', encoding='utf8').write(html)
    print('%d files -> %s (%.1f MB)' % (len(rows), os.path.relpath(out, ROOT), os.path.getsize(out) / 1e6))


def apply(path):
    marks = json.load(open(path, encoding='utf8'))['marks']
    man = json.load(open(voice.MAN, encoding='utf8'))
    good = redo = 0
    for k, m in marks.items():
        f = man['files'].get(k)
        if not f:
            continue
        if m.get('v') == 'good':
            take = int(m.get('take') or 1)
            if take > 1:
                # the teacher chose another take: it becomes the app's file
                src = os.path.join(voice.TAKES, '%s-%d.mp3' % (k, take))
                data = open(src, 'rb').read()
                open(os.path.join(VDIR, k + '.mp3'), 'wb').write(data)
                f['sha1'] = hashlib.sha1(data).hexdigest()[:12]
            if f.get('redo'):
                f['was'] = f.pop('redo')
            f['ok'] = True; good += 1
        elif m.get('v') == 'redo':
            f['ok'] = False; f['redo'] = m.get('note') or 'teacher asked'; redo += 1
            try: os.remove(os.path.join(VDIR, k + '.mp3'))
            except FileNotFoundError: pass
            print('remake:', f['t'], '-', f['redo'])
    json.dump(man, open(voice.MAN, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
    total = len(man['files'])
    print('%d good, %d to remake; %d of %d files approved' % (good, redo, sum(1 for f in man['files'].values() if f.get('ok')), total))
    if redo:
        print('next: python3 scripts/voice.py --voice %s, then python3 scripts/voice_review.py' % man.get('voice'))


TEMPLATE = r'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>مراجعة صوت التطبيق</title>
<style>
body{font-family:system-ui,sans-serif;margin:0;background:#fffaf0;color:#222}
header{position:sticky;top:0;background:#fff;box-shadow:0 1px 4px #0002;padding:10px 12px;z-index:2}
h1{font-size:18px;margin:0 0 6px}main{max-width:720px;margin:0 auto;padding:0 10px 80px}
h2{font-size:17px;margin:22px 4px 6px}.bar{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
button,select{font:inherit;min-height:44px;min-width:44px;border-radius:10px;border:1px solid #ccc;background:#fff;padding:0 10px;cursor:pointer}
.r{display:flex;align-items:center;gap:8px;padding:6px 8px;margin:5px 0;background:#fff;border-radius:12px;box-shadow:0 1px 2px #0002;flex-wrap:wrap}
.r.good{background:#eaf8ea}.r.redo{background:#fdeaea}.r.now{outline:3px solid #f5a623}
.t{font-size:24px;flex:1;min-width:120px}.ch{font-size:34px;color:#7a4b00;margin-inline-start:10px}
.tk{display:flex;gap:4px;align-items:center;border:1px solid #ddd;border-radius:10px;padding:2px}.tk button.on{background:#2e9e4f;color:#fff}
.was{flex-basis:100%;font-size:13px;color:#a33}.flag{font-size:12px;color:#b45}
.r button.on.g{background:#2e9e4f;color:#fff}.r button.on.x{background:#d33;color:#fff}
.note{flex-basis:100%;font:inherit;padding:8px;border-radius:8px;border:1px solid #d99}
.p{font-size:14px;color:#555}.help{font-size:14px;line-height:1.7;background:#fff;padding:10px;border-radius:12px;margin-top:10px}
</style></head><body>
<header><h1>مراجعة صوت التطبيق — الصوت %VOICE% — %N% ملفًا</h1>
<div class="bar"><button id="next">▶ التالي غير المراجَع</button><button id="again">🔁 أعد</button>
<button id="okb">✓ جيد</button><button id="xb">✗ يُعاد</button>
<select id="flt"><option value="all">الكل</option><option value="todo">غير المراجَع</option><option value="redo">يُعاد</option><option value="good">جيد</option></select>
<button id="save">💾 حفظ النتائج</button><span class="p" id="prog"></span></div></header>
<main><div class="help">استمعوا إلى كل ملف وتأكدوا (إن كان للملف عدة تسجيلات ▶1 ▶2 ▶3 فاختاروا أفضلها بزر ✓ بجانبه) من صحة النطق والحركات. اضغطوا <b>✓</b> إن كان صحيحًا، أو <b>✗</b> إن كان يحتاج إلى إعادة واكتبوا السبب (مثل: «الشدة غير واضحة»).
زر «▶ التالي» يشغّل الملف التالي الذي لم يُراجَع. تُحفظ العلامات في هذا المتصفح؛ وفي النهاية اضغطوا «💾 حفظ النتائج» وأرسلوا الملف <b>voice-review.json</b>.<br>
<span dir="ltr">Listen to each file. ✓ = correct, ✗ = remake (add a note). Marks stay in this browser; press 💾 and send voice-review.json.</span></div>
<div id="list"></div></main>
<script>
const ROWS=/*ROWS*/[],AUDIO=/*AUDIO*/{},GROUPS=/*GROUPS*/[],KEY='voice-review:%VOICE%';
let M={};try{M=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
ROWS.forEach(r=>{if(r.ok&&!M[r.k])M[r.k]={v:'good'}});
const $=id=>document.getElementById(id);let cur=null,au=null;
function store(){try{localStorage.setItem(KEY,JSON.stringify(M))}catch(e){}prog()}
function prog(){const g=ROWS.filter(r=>M[r.k]&&M[r.k].v==='good').length,x=ROWS.filter(r=>M[r.k]&&M[r.k].v==='redo').length;
 $('prog').textContent='✓ '+g+' · ✗ '+x+' · بقي '+(ROWS.length-g-x)}
function play(k,n){n=n||1;lastTake[k]=n;if(au)au.pause();au=new Audio('data:audio/mpeg;base64,'+AUDIO[n>1?k+'#'+n:k]);au.play().catch(()=>{});
 if(cur)cur.classList.remove('now');cur=document.querySelector('[data-k="'+k+'"]');if(cur){cur.classList.add('now');cur.scrollIntoView({block:'center',behavior:'smooth'})}}
function mark(k,v,take){const el=document.querySelector('[data-k="'+k+'"]');M[k]=Object.assign(M[k]||{},{v});if(v==='good'){delete M[k].note;M[k].take=take||1}else delete M[k].take;store();paint(el,k)}
let lastTake={};
function paint(el,k){const m=M[k]||{};el.className='r'+(m.v?' '+m.v:'')+(el===cur?' now':'');
 el.querySelector('.g').classList.toggle('on',m.v==='good');el.querySelectorAll('.tk').forEach(t=>t.querySelector('.pick').classList.toggle('on',m.v==='good'&&(m.take||1)==t.dataset.n));el.querySelector('.x').classList.toggle('on',m.v==='redo');
 let n=el.querySelector('.note');if(m.v==='redo'&&!n){n=document.createElement('input');n.className='note';n.placeholder='ما المشكلة؟ / what is wrong?';
  n.value=m.note||'';n.oninput=()=>{M[k].note=n.value;store()};el.appendChild(n)}if(m.v!=='redo'&&n)n.remove();
 const f=$('flt').value;el.hidden=f==='all'?false:f==='todo'?!!m.v:m.v!==f}
function draw(){const L=$('list');L.innerHTML='';let g=-1;
 ROWS.forEach(r=>{if(r.g!==g){g=r.g;const h=document.createElement('h2');h.textContent=GROUPS[g]+' ('+ROWS.filter(x=>x.g===g).length+')';L.appendChild(h)}
  const el=document.createElement('div');el.dataset.k=r.k;
  el.innerHTML='<button class="pl" aria-label="استمع">▶</button><span class="t"></span><button class="g" aria-label="جيد">✓</button><button class="x" aria-label="يُعاد">✗</button>';
  el.querySelector('.t').textContent=r.t;if(r.ch){const c=document.createElement('span');c.className='ch';c.textContent=r.ch;el.querySelector('.t').appendChild(c)}
  if(r.takes>1){el.querySelector('.pl').remove();el.querySelector('.g').hidden=true;for(let n=r.takes;n>=1;n--){const t=document.createElement('span');t.className='tk';t.dataset.n=n;
   t.innerHTML='<button class="tp" aria-label="استمع">▶ '+n+'</button><button class="pick" aria-label="اختر">✓</button>';
   t.querySelector('.tp').onclick=()=>play(r.k,n);t.querySelector('.pick').onclick=()=>mark(r.k,'good',n);el.insertBefore(t,el.querySelector('.x'))}}
  if(r.was){const w=document.createElement('div');w.className='was';w.textContent='ملاحظة سابقة / earlier note: '+r.was;el.appendChild(w)}if(r.flag){const s=document.createElement('span');s.className='flag';s.textContent='⚠ '+r.flag;el.querySelector('.t').appendChild(s)}
  if(el.querySelector('.pl'))el.querySelector('.pl').onclick=()=>play(r.k);el.querySelector('.g').onclick=()=>mark(r.k,'good');el.querySelector('.x').onclick=()=>mark(r.k,'redo');
  L.appendChild(el);paint(el,r.k)});prog()}
$('flt').onchange=()=>document.querySelectorAll('.r').forEach(el=>paint(el,el.dataset.k));
$('next').onclick=()=>{const i=cur?ROWS.findIndex(r=>r.k===cur.dataset.k):-1;
 const r=ROWS.slice(i+1).concat(ROWS.slice(0,i+1)).find(r=>!M[r.k]);if(r)play(r.k);else alert('تمت مراجعة كل الملفات ✓')};
$('again').onclick=()=>{if(cur)play(cur.dataset.k)};
$('okb').onclick=()=>{if(cur){mark(cur.dataset.k,'good',lastTake[cur.dataset.k]);$('next').click()}};
$('xb').onclick=()=>{if(cur){mark(cur.dataset.k,'redo');const n=cur.querySelector('.note');if(n)n.focus()}};
$('save').onclick=()=>{const out={voice:'%VOICE%',saved:new Date().toISOString(),marks:{}};
 ROWS.forEach(r=>{if(M[r.k])out.marks[r.k]=Object.assign({t:r.t},M[r.k])});
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:'application/json'}));
 a.download='voice-review.json';document.body.appendChild(a);a.click();a.remove()};
draw();
</script></body></html>'''

if __name__ == '__main__':
    if '--apply' in sys.argv:
        apply(sys.argv[sys.argv.index('--apply') + 1])
    else:
        page('--remade' in sys.argv)
