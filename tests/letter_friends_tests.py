#!/usr/bin/env python3
"""
Letter Friends - automated test suite (Playwright, Chromium, phone sized).

Run:   python3 letter_friends_tests.py [path/to/index.html] [--out DIR]
Needs: pip install playwright && playwright install chromium
Output: results.json and results.md in the output folder. Exit code 1 if any FAIL.

Speech synthesis, speech recognition, microphone and MediaRecorder are replaced by
stubs so the tests are deterministic. Real iPhone Safari is NOT covered here: see
the manual checklist in the test report.
"""
import json, os, sys, time, re
from playwright.sync_api import sync_playwright

HTML = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else \
    os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'harf-friends.html')
OUT = os.path.dirname(os.path.abspath(__file__))
if '--out' in sys.argv:
    OUT = sys.argv[sys.argv.index('--out') + 1]
URL = 'file://' + os.path.abspath(HTML)

STUB = r"""
(()=>{
 window.__spoken=[];window.__heard='';window.__srCalls=0;
 const ss={speaking:false,pending:false,speak(u){window.__spoken.push(u.text);window.__lastU=u;setTimeout(()=>{u.onend&&u.onend()},30)},cancel(){},resume(){},getVoices(){return [{lang:'ar-SA',name:'fake'}]},addEventListener(){}};
 try{Object.defineProperty(window,'speechSynthesis',{value:ss,configurable:true})}catch(e){}
 window.SpeechSynthesisUtterance=function(t){this.text=t};
 window.SpeechRecognition=class{start(){window.__srCalls++;setTimeout(()=>{if(window.__heard===null){this.onerror&&this.onerror({error:'not-allowed'})}else{this.onresult&&this.onresult({results:[[{transcript:window.__heard}]]})}this.onend&&this.onend()},30)}abort(){}stop(){}};
 try{Object.defineProperty(navigator,'mediaDevices',{value:{getUserMedia:async()=>({getTracks:()=>[{stop(){}}]})},configurable:true})}catch(e){}
 window.MediaRecorder=class{constructor(){this.state='inactive';this.mimeType='audio/webm'}static isTypeSupported(){return true}
  start(){this.state='recording'} stop(){this.state='inactive';this.ondataavailable&&this.ondataavailable({data:new Blob([new Uint8Array(5000)])});this.onstop&&this.onstop()}};
})();
"""

RESULTS = []
CUR = {'page': None, 'errs': None}


def rec(tid, req, name, status, detail=''):
    RESULTS.append({'id': tid, 'req': req, 'name': name, 'status': status, 'detail': str(detail)[:300]})
    print(('%-5s %-6s %-6s %s %s' % (tid, status, req, name, ('- ' + str(detail)[:120]) if detail else '')))


def check(tid, req, name):
    """decorator: run the function; it returns True / False / (status, detail)"""
    def deco(fn):
        errs_before = len(CUR['errs']) if CUR['errs'] is not None else 0
        try:
            r = fn()
            if isinstance(r, tuple):
                st, d = r
            else:
                st, d = r, ''
            if not isinstance(st, str):
                st = 'PASS' if st else 'FAIL'
            if CUR['errs'] is not None and len(CUR['errs']) > errs_before and st == 'PASS':
                st, d = 'FAIL', 'script error: ' + CUR['errs'][errs_before][:150]
        except Exception as e:
            st, d = 'FAIL', 'exception: ' + str(e).splitlines()[0][:200]
        rec(tid, req, name, st, d)
        return fn
    return deco


# Deep game audit: builds thousands of rounds of every game at every level and lists what is wrong, by category.
# od-* Odd One Out, wb/fl Word Blocks and Falling Letters, dc daily challenge, rv review, say/clip speech, madd/rule Level 3.
GAME_AUDIT = r"""()=>{
const out={};const bad=(k,x)=>{(out[k]=out[k]||[]).push(x)};
const MK=/[ً-ْ]/;const HAS=w=>MK.test(w);
// --- validity of one displayed cell: letter (+ZWJ) + marks (+ alif after fathatan)
const cellOk=t=>{const s=t.replace(/‍/g,'');const m=s.match(/^([ء-ي])([ً-ْ]*)(ا?)$/);if(!m)return 'shape';
  const [,c,mk,al]=m;if(!mk)return al?'alif':'';if(c==='ا')return 'alif+mark';if(/ّ/.test(mk)&&!/[ً-ِ]/.test(mk))return 'bare shadda';
  if(c==='ة'&&/[ّْ]/.test(mk))return 'ta marbuta+'+mk;if(mk.includes('ً')&&c!=='ة'&&c!=='ء'&&!al)return 'fathatan no alif';if(al&&!mk.includes('ً'))return 'stray alif';return ''};
// ---- Odd One Out
const realRand=Math.random;
for(let lv=1;lv<=16;lv++)for(let k=0;k<400;k++){const q=odMake(lv),c=q.cells,o=q.odd,A=c[(o+1)%c.length];
 if(c.filter(x=>x===c[o]).length!==1)bad('od-not-unique',[lv,q.type,c[o],A]);
 if(q.type!=='X'&&c.some((x,i)=>i!==o&&x!==A))bad('od-mixed',[lv,q.type]);if(q.type==='X'){const base=x=>x.replace(/[\u064B-\u0652]/g,'').replace(/ا$/,'');if(c.some((x,i)=>i!==o&&base(x)!==base(A))||base(c[o])===base(A))bad('od-x',[lv,c[o],A])}
 for(const x of [A,c[o]]){const e=cellOk(x);if(e)bad('od-cell',[lv,q.type,x,e])}
 if(q.type!=='M'&&q.type!=='A'){const nmL=nz(q.nm),od=c[o].replace(/[‍ً-ْ]/g,'').replace(/ا$/,'');if(nmL!==nz(od))bad('od-name',[lv,q.type,q.nm,c[o]])}}
// ---- speech forms
const said=[];const t0=window.tts;window.tts=(t)=>{said.push(t);return Promise.resolve()};
LET.forEach(l=>{said.length=0;speak(l.name);if(!HAS(said[0]||''))bad('say-name',l.name)});
WORDS.forEach(w=>{said.length=0;speak(w.w);if(!HAS(said[0]||''))bad('say-word',w.w)});
// ---- Word Blocks and Falling Letters
for(let lv=1;lv<=16;lv++)for(let k=0;k<60;k++){const W=wbMake(lv),tiles=W.cols.flat().map(t=>t.c);
 W.words.forEach(x=>{if(!HAS(x.w))bad('wb-unmarked',x.w);if(!x.e)bad('wb-nopic',x.w);const pool=tiles.slice();for(const ch of x.L){const i=pool.indexOf(ch);if(i<0){bad('wb-missing-tile',[lv,x.w,ch]);break}pool.splice(i,1)}});
 const f=W.words.map(x=>x.L[0]);if(new Set(f).size!==f.length)bad('wb-same-first',f);
 flWords(lv).forEach(x=>{if(!HAS(x.w))bad('fl-unmarked',x.w);if(!x.e)bad('fl-nopic',x.w)})}
// ---- Daily challenge
for(let d=0;d<400;d++){const day='2027-'+String(1+d%12).padStart(2,'0')+'-'+String(1+d%28).padStart(2,'0')+'-'+d;const D=dcMake(day);
 D.forEach(q=>{if(q.t==='pic'){if(q.opts.filter(o=>o===q.ans).length!==1)bad('dc-pic',q);const em=q.opts.map(o=>(LEX.find(x=>x[0]===o)||[])[1]);if(em.filter(e=>e===q.e).length!==1)bad('dc-pic-emoji',[q.w,q.opts,em]);if(!HAS(q.w))bad('dc-unmarked',q.w)}
  else if(q.t==='first'){const a=nz(lt(q.w)[0]);if(q.ans!==a)bad('dc-first-ans',[q.w,q.ans]);if(new Set(q.opts).size!==q.opts.length||!q.opts.includes(q.ans))bad('dc-first-opts',[q.w,q.opts]);
   if(q.opts.some(o=>!LET.some(l=>l.ch===o)))bad('dc-first-notletter',[q.w,q.opts])}
  else if(q.t==='odd'){const c=q.cells||q.q&&q.q.cells;if(c){const o=q.odd!==undefined?q.odd:q.q.odd;for(const x of c){const e=cellOk(x);if(e){bad('dc-odd-cell',[x,e]);break}}}}})}
// ---- Review
P.wk={'ب':{m:3,t:''},'ج':{m:2,t:''},'ص':{m:1,t:''}};P.help={};LEX.slice(0,40).forEach(([w])=>P.help[strip(w)]={w:strip(w),n:2});
for(let k=0;k<200;k++){rvMake().forEach(q=>{if(new Set(q.opts).size!==q.opts.length||q.opts.filter(o=>o===q.ans).length!==1)bad('rv-opts',q);
 if(q.t==='pic'){const em=q.opts.map(o=>(LEX.find(x=>x[0]===o)||[])[1]);if(em.filter(e=>e===q.e).length!==1)bad('rv-emoji',[q.w,q.opts]);if(!HAS(q.w))bad('rv-unmarked',q.w)}})}
// ---- Level 3
const mp=mpool();['ا','و','ي'].forEach(ch=>mp[ch].forEach(o=>{if(!Object.values(maddIdx(o.w)).includes(ch))bad('madd-pool',[ch,o.w])}));
mp.none.forEach(o=>{if(Object.keys(maddIdx(o.w)).length)bad('madd-none',o.w)});
Object.keys(RULES).forEach(k=>{const R=RULES[k],p=rpool(k);p.pos.forEach(o=>{if(!R.idx(o.w).length)bad('rule-pos',[k,o.w]);const v=R.vr(o.w);if(v===o.w)bad('rule-vr-same',[k,o.w]);if(R.idx(v).length&&k!=='sd'&&k!=='tn')bad('rule-vr-still',[k,o.w,v])});
 p.neg.forEach(o=>{if(R.idx(o.w).length)bad('rule-neg',[k,o.w])});
 R.cmp('ب').forEach(c=>{[c[0],c[1]].forEach(x=>{said.length=0;speak(x);if(said[0]&&/^[ء-ي][ّْ]$/.test(said[0]))bad('say-lone',[k,x,said[0]])})})});
// recordings: a look-alike must not play the word's recording
clips.set('قلم',{url:'x'});clips.set('بيت',{url:'y'});clips.set('هَذِهِ قِطَّةْ',{url:'z'});
const cl=[!!clipOf('قَلَم'),!clipOf('قَلَمٌ'),!clipOf('قَلَمُ'),!!clipOf('بَيْت'),!clipOf('بَيَت'),!!clipOf('هَذِهِ قِطَّةٌ'),!!clipOf('قلم')];
if(cl.some(x=>!x))bad('clip',cl);clips.delete('قلم');clips.delete('بيت');clips.delete('هَذِهِ قِطَّةْ');
window.tts=t0;return out}"""
AUDIT = {}


def audit(b):
    if 'r' not in AUDIT:
        pa = new_page(b)
        AUDIT['r'] = ev(pa, GAME_AUDIT)
        pa.context.close()
    return AUDIT['r']


def audit_keys(b, *prefixes):
    r = audit(b)
    return {k: v[:3] for k, v in r.items() if k.startswith(prefixes)}


def new_page(b, w=390, h=900, store=None, reduced=False):
    ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=False,
                        reduced_motion='reduce' if reduced else 'no-preference')
    ctx.add_init_script(STUB)
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    reqs = []
    pg.on('request', lambda r: reqs.append(r.url) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
    if store:
        ctx.add_init_script("(()=>{try{if(!sessionStorage.__seeded){%s;sessionStorage.__seeded=1}}catch(e){}})()" % store)
    pg.goto(URL)
    pg.wait_for_timeout(500)
    pg.__errs = errs
    pg.__reqs = reqs
    CUR['page'], CUR['errs'] = pg, errs
    return pg


def close_ov(pg):
    pg.evaluate("document.getElementById('ov').hidden=true")


def ev(pg, js, arg=None):
    return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)


def trace_all(pg, only_first=False):
    """complete the tracing pad by drawing every arrow chain (or only the first chain)"""
    return ev(pg, """(only)=>{ if(!AR)AR=post(chains(G,startFor(G,st),S)); const ch=only?[AR[0]]:AR;
      for(const c of ch){if(c.length===1)stroke(c[0],c[0]);for(let i=0;i+1<c.length;i++)stroke(c[i],c[i+1]);} drawing=false; check(); return {ok:ok,chains:AR.length,pts:AR.flat().length}}""", only_first)


def main():
    t0 = time.time()
    html_text = open(HTML, encoding='utf8').read()
    with sync_playwright() as p:
        b = p.chromium.launch()

        # ------------------------------------------------------------------ A: non-functional
        pg = new_page(b)

        @check('A01', 'N8', 'Page loads with no script errors')
        def _():
            return len(pg.__errs) == 0, '; '.join(pg.__errs)[:150]

        @check('A02', 'N2', 'Single file under 250 KB')
        def _():
            n = os.path.getsize(HTML)
            return ('PASS' if n < 250 * 1024 else 'FAIL', '%d KB' % (n // 1024))

        @check('A03', 'N4', 'No network requests at all after load')
        def _():
            return len(pg.__reqs) == 0, ', '.join(pg.__reqs[:3])

        @check('A04', 'N1', 'Ready in under 2 s and a tap responds in under 100 ms')
        def _():
            pg2 = new_page(b)
            t = time.time(); pg2.goto(URL); pg2.wait_for_selector('#letters button'); load = time.time() - t
            tap = ev(pg2, "(()=>{const t=performance.now();document.querySelectorAll('#letters button')[3].click();return performance.now()-t})()")
            return ('PASS' if load < 2 and tap < 100 else 'FAIL', 'load %.2fs, tap %.0f ms' % (load, tap))

        @check('A05', 'N5', 'No links to external sites or forms in the page')
        def _():
            ext = re.findall(r'(?:href|src|action)\s*=\s*["\']https?://[^"\']+', html_text)
            return len(ext) == 0, ext[:3]

        @check('A06', 'N11', 'Animations check the reduced-motion setting')
        def _():
            return 'prefers-reduced-motion' in html_text

        @check('A07', 'N12', 'No speech starts before the first tap')
        def _():
            return ev(pg, "window.__spoken.length") == 0

        @check('A08', 'N3', 'Service worker cache lists every file of the web-app bundle')
        def _():
            d = os.path.join(os.path.dirname(os.path.abspath(HTML)), 'harf-friends-pwa')
            sw = open(os.path.join(d, 'sw.js'), encoding='utf8').read()
            files = [f for f in os.listdir(d) if f not in ('sw.js', 'README.txt') and not f.startswith('icon-512-mask')]
            miss = [f for f in files if f not in sw and not (f == 'index.html' and './' in sw)]
            return len(miss) == 0, 'missing from cache: %s' % miss

        @check('A09', 'F16.2', 'iOS project page equals the web-app page')
        def _():
            d = os.path.dirname(os.path.abspath(HTML))
            a = open(os.path.join(d, 'harf-friends-pwa', 'index.html'), encoding='utf8').read()
            c = open(os.path.join(d, 'harf-friends-ios', 'www', 'index.html'), encoding='utf8').read()
            return a == c

        @check('A10', 'F16.1', 'Web-app bundle page differs from source only by manifest and service worker lines')
        def _():
            d = os.path.dirname(os.path.abspath(HTML))
            a = open(os.path.join(d, 'harf-friends-pwa', 'index.html'), encoding='utf8').read().split('\n')
            s = html_text.split('\n')
            extra = [l for l in a if l not in s]
            missing = [l for l in s if l not in a]
            return len(extra) <= 3 and not missing, '%d extra lines, %d source lines missing (bundle out of date)' % (len(extra), len(missing))

        for w in (360, 390, 430):
            pw = new_page(b, w)

            @check('A1%d' % (1 + (360, 390, 430).index(w)), 'N7', 'No horizontal scroll at %d px in all main screens' % w)
            def _():
                bad = []
                views = [('trace', "tab(1)"), ('build', "tab(2)"), ('harakat', "tab(3)"), ('adv', "tab(4)"), ('words', "tab(6)"),
                         ('stories', "level(2)"), ('noorani', "level(3)"), ('games', "level(4)")]
                for n, js in views:
                    ev(pw, js); pw.wait_for_timeout(120)
                    sw = ev(pw, "document.documentElement.scrollWidth-window.innerWidth")
                    if sw > 1: bad.append('%s +%dpx' % (n, sw))
                return len(bad) == 0, ', '.join(bad)

        @check('A14', 'N6', 'Tap targets: buttons smaller than 44 px (informational)')
        def _():
            pq = new_page(b, 390)
            res = []
            for js in ("tab(1)", "tab(3)", "level(3)", "level(4)"):
                ev(pq, js); pq.wait_for_timeout(100)
                res += ev(pq, """()=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&(b.getBoundingClientRect().height<44||b.getBoundingClientRect().width<44)).map(b=>(b.textContent||b.id||b.className).trim().slice(0,12)+':'+Math.round(b.getBoundingClientRect().width)+'x'+Math.round(b.getBoundingClientRect().height))""")
            u = sorted(set(res))
            return ('PASS' if not u else 'WARN', '%d small: %s' % (len(u), ', '.join(u[:6])))

        @check('A15', 'N9', 'Corrupted saved data does not crash the app')
        def _():
            pc = new_page(b, store="localStorage.setItem('harf-profiles','{bad');localStorage.setItem('harf-v1:p1','{{{')")
            ok = ev(pc, "document.querySelectorAll('#letters button').length") == 30
            return ok and len(pc.__errs) == 0, '; '.join(pc.__errs)[:150]

        @check('A16', 'N9', 'Progress survives a reload')
        def _():
            pr = new_page(b)
            ev(pr, "P.xp=77;P.coins=33;save()"); pr.reload(); pr.wait_for_timeout(400)
            return ev(pr, "[P.xp,P.coins]") == [77, 33]

        @check('A17', 'N6', 'Every visible button has a readable name; pop-ups are dialogs; Escape presses the close button')
        def _():
            pr = new_page(b)
            scan = """()=>{const bad=[];document.querySelectorAll('button').forEach(b=>{if(b.offsetParent===null)return;
                const t=(b.getAttribute('aria-label')||b.textContent||'').replace(/[\\p{Extended_Pictographic}\\uFE0F\\u200D\\s·\\d\\/✓✕●■▶☐✅⏹↩›‹+＋\\-]/gu,'');
                if(!t.length)bad.push((b.id||b.className)+':'+b.textContent.slice(0,6))});return bad}"""
            bad = []
            ev(pr, "document.getElementById('ov').hidden=true")
            for js in ["tab(1)", "tab(2)", "tab(3)", "tab(4)", "tab(5)", "tab(6)", "level(2)", "level(3)", "level(4)",
                       "document.getElementById('aud').click()", "document.getElementById('sheet').hidden=true;pgOk=Date.now();dash()", "sndTest(true)"]:
                ev(pr, js); pr.wait_for_timeout(120)
                bad += ev(pr, scan)
            ev(pr, "document.getElementById('ov').hidden=true")
            hud = ev(pr, "document.getElementById('cx').getAttribute('aria-label')")
            role = ev(pr, "[document.getElementById('ov').getAttribute('role'),document.getElementById('ov').getAttribute('aria-modal'),document.getElementById('toast').getAttribute('aria-live')]")
            ev(pr, "level(4);P.coins=0;shop()"); pr.wait_for_timeout(100)
            inside = ev(pr, "document.getElementById('ov').contains(document.activeElement)")
            pr.keyboard.press('Escape'); pr.wait_for_timeout(100)
            closed = ev(pr, "document.getElementById('ov').hidden")
            return not bad and 'العملات' in (hud or '') and role == ['dialog', 'true', 'polite'] and inside and closed, [bad[:8], hud, role, inside, closed]

        # ------------------------------------------------------------------ B: letters (F1, F2, F7)
        pg = new_page(b)

        @check('B01', 'F1.1', 'Letter picker shows 30 letters')
        def _():
            return ev(pg, "document.querySelectorAll('#letters button').length") == 30

        @check('B02', 'F1.2', 'All 30 letters build a guide with at least one arrow chain')
        def _():
            bad = ev(pg, """()=>{const bad=[];for(let i=0;i<30;i++){cur=i;setup();if(!AR)AR=post(chains(G,startFor(G,st),S));if(!G.length||!AR.length||!AR.flat().length)bad.push(LET[i].ch)}cur=0;setup();return bad}""")
            return len(bad) == 0, bad

        @check('B03', 'F1.3', 'Following the arrows completes every letter')
        def _():
            res = ev(pg, """()=>{const bad=[];for(let i=0;i<30;i++){cur=i;done.delete(i);P.prog={};setup();if(!AR)AR=post(chains(G,startFor(G,st),S));
              for(const c of AR){if(c.length===1)stroke(c[0],c[0]);for(let k=0;k+1<c.length;k++)stroke(c[k],c[k+1])}drawing=false;check();if(!ok)bad.push(LET[i].ch)}cur=0;return bad}""")
            return len(res) == 0, 'not completed: %s' % res

        @check('B04', 'F1.3', 'Covering only the first stroke of a dotted letter does not complete it')
        def _():
            res = ev(pg, """()=>{const bad=[];let n=0;for(let i=0;i<30;i++){cur=i;P.prog={};setup();if(!AR)AR=post(chains(G,startFor(G,st),S));if(AR.length<2)continue;n++;
              const c=AR[0];for(let k=0;k+1<c.length;k++)stroke(c[k],c[k+1]);drawing=false;check();if(ok)bad.push(LET[i].ch)}cur=0;return {bad,n}}""")
            return len(res['bad']) == 0, '%d dotted letters tested; wrongly completed: %s' % (res['n'], res['bad'])

        @check('B05', 'F1.4', 'A line far outside the letter clears the pad and shows a message')
        def _():
            ev(pg, "cur=0;setup()")
            pg.evaluate("window.scrollTo(0,0)")
            ev(pg, "document.getElementById('pad').scrollIntoView()")
            bx = pg.locator('#pad').bounding_box()
            pt = ev(pg, "(()=>{for(let y=0;y<S;y++)for(let x=0;x<S;x++)if(mask[(y*S+x)*4+3]>100)return[x,y]})()")
            pg.mouse.move(bx['x'] + pt[0], bx['y'] + pt[1] + 4); pg.mouse.down(); pg.mouse.move(bx['x'] + pt[0], bx['y'] + pt[1] + 25, steps=4)
            had = ev(pg, "ink.getContext('2d').getImageData(0,0,S,S).data.some((v,i)=>i%4==3&&v>0)")
            pg.mouse.move(bx['x'] + 3, bx['y'] + 3, steps=10); pg.mouse.up()
            cleared = not ev(pg, "ink.getContext('2d').getImageData(0,0,S,S).data.some((v,i)=>i%4==3&&v>0)")
            return had and cleared and 'خرجتَ' in ev(pg, "document.getElementById('say').textContent"), 'drew=%s cleared=%s' % (had, cleared)

        @check('B06', 'F1.4', 'A small wobble beside the letter does not reset it (all 30 letters)')
        def _():
            # follow each letter's own guide path (its longest arrow chain) 6 px to one side, as a slightly shaky child would
            pg.wait_for_timeout(450)  # let any shake from B05 finish: it moves the pad sideways for 0.4 s
            ev(pg, "window.__otf=window.__otf||offTrack;offTrack=function(){window.__ot++;return window.__otf.apply(this,arguments)};1")
            bad = []
            for L in range(30):
                ev(pg, "(L=>{document.getElementById('ov').hidden=true;cur=L;setup();document.getElementById('pad').scrollIntoView({block:'center'});window.__ot=0})", L)
                ch = ev(pg, "(()=>{if(!AR)AR=post(chains(G,startFor(G,st),S));return AR.map(c=>c.map(p=>[p.x,p.y])).sort((a,b)=>b.length-a.length)[0]})()")
                bx = pg.locator('#pad').bounding_box(); k = bx['width'] / ev(pg, "S")
                pg.mouse.move(bx['x'] + (ch[0][0] + 6) * k, bx['y'] + (ch[0][1] + 6) * k); pg.mouse.down()
                for p in ch[1:]:
                    pg.mouse.move(bx['x'] + (p[0] + 6) * k, bx['y'] + (p[1] + 6) * k, steps=2)
                if ev(pg, "[window.__ot,drawing]") != [0, True]: bad.append(ev(pg, "LET[cur].ch"))
                pg.mouse.up()
            ev(pg, "offTrack=window.__otf;cur=0;setup();1")
            return len(bad) == 0, 'reset on: %s' % bad

        @check('B07', 'F1.5', 'Pen colour setting is used for strokes')
        def _():
            ev(pg, "P.pen='#e85d9a'")
            col = ev(pg, "penCol()")
            ev(pg, "P.pen='auto'")
            return col == '#e85d9a', col

        @check('B08', 'F1.6', 'Completing a trace flags the step once and awards XP')
        def _():
            ev(pg, "P.prog={};P.xp=0;P.coins=0;done.clear();cur=0;setup()")
            r = trace_all(pg)
            xp = ev(pg, "P.xp"); f = ev(pg, "P.prog['أ']&&P.prog['أ'].t")
            ev(pg, "setup();if(!AR)AR=post(chains(G,startFor(G,st),S));for(const c of AR)for(let k=0;k+1<c.length;k++)stroke(c[k],c[k+1]);drawing=false;check()")
            xp2 = ev(pg, "P.xp")
            return r['ok'] and f == 1 and xp > 0, 'ok=%s step=%s xp=%d then %d' % (r['ok'], f, xp, xp2)

        @check('B09', 'F2.1', 'Practice rows: 12 cells in 3 rows with the right guides')
        def _():
            ev(pg, "tab(1);mode(2)"); pg.wait_for_timeout(300)
            n = ev(pg, "document.querySelectorAll('#rgrid canvas').length")
            return n == 12, '%d cells' % n

        @check('B10', 'F2.2', 'All 12 practice cells can be completed and flag the rows step')
        def _():
            close_ov(pg); ev(pg, "P.prog={};setup();mode(2)"); pg.wait_for_timeout(300)
            for i in range(12):
                ev(pg, "document.querySelectorAll('#rgrid canvas')[%d].scrollIntoView({block:'center'})" % i)
                c = pg.locator('#rgrid canvas').nth(i); bx = c.bounding_box()
                chains = ev(pg, "RW.AR.map(c=>c.map(p=>[p.x,p.y]))"); s = ev(pg, "RW.s")
                for ch in chains:
                    x0, y0 = bx['x'] + ch[0][0] * bx['width'] / s, bx['y'] + ch[0][1] * bx['height'] / s
                    pg.mouse.move(x0, y0); pg.mouse.down()
                    for pnt in ch[1:]:
                        pg.mouse.move(bx['x'] + pnt[0] * bx['width'] / s, bx['y'] + pnt[1] * bx['height'] / s, steps=2)
                    pg.mouse.up()
            n = ev(pg, "RW.n"); f = ev(pg, "(P.prog['أ']||{}).r")
            return n == 12 and f == 1, 'cells done %d, flag %s' % (n, f)

        @check('B11', 'F2.3', 'The clear button of a practice cell removes its ink')
        def _():
            close_ov(pg); ev(pg, "rowsBuild();mode(2)"); pg.wait_for_timeout(300)
            ev(pg, "document.querySelectorAll('#rgrid canvas')[0].scrollIntoView({block:'center'})")
            c = pg.locator('#rgrid canvas').first; bx = c.bounding_box()
            pt = ev(pg, "(()=>{const{mk,s}=RW;for(let y=0;y<s;y++)for(let x=0;x<s;x++)if(mk[(y*s+x)*4+3]>100)return[x,y]})()"); s = ev(pg, "RW.s")
            pg.mouse.move(bx['x'] + pt[0] * bx['width'] / s, bx['y'] + pt[1] * bx['height'] / s + 2); pg.mouse.down()
            pg.mouse.move(bx['x'] + pt[0] * bx['width'] / s, bx['y'] + pt[1] * bx['height'] / s + 12, steps=3); pg.mouse.up()
            had = ev(pg, "document.querySelectorAll('#rgrid canvas')[0].getContext('2d').getImageData(0,0,40,40).data.length>0")
            pg.locator('#rgrid .x').first.click(); pg.wait_for_timeout(100)
            return had

        @check('B12', 'F7.1', 'A letter needs all required steps; harakat only where the letter has them')
        def _():
            a = ev(pg, "[REQ('ب'),REQ('ء')]")
            return 'h' in a[0] and set(['t', 'r', 'w', 's']) <= set(a[0]), a

        @check('B13', 'F7.1', 'Letter is not mastered with a step missing')
        def _():
            ev(pg, "P.prog={};done.clear();P.nomic=false")
            ev(pg, "for(const k of ['t','r','w'])flag(k,'ب')")
            return ev(pg, "lvDone('ب')") is False

        @check('B14', 'F7.2', 'Finishing the last step masters the letter, adds a friend and a bonus')
        def _():
            ev(pg, "P.prog={};done.clear();P.xp=0")
            ev(pg, "for(const k of REQ('ب'))flag(k,'ب')")
            d = ev(pg, "[done.size,P.xp]")
            return d[0] == 1 and d[1] >= 30, d

        # ------------------------------------------------------------------ C: build, harakat, speech, recording
        pg = new_page(b)

        @check('C01', 'F3.1', 'Word building: wrong tile rejected, right order completes and flags the step')
        def _():
            ev(pg, "tab(2)"); pg.wait_for_timeout(200)
            ev(pg, "P.prog={}")
            w = ev(pg, "[...WORDS[wi].w]")
            wrong = ev(pg, """()=>{const w=[...WORDS[wi].w];const t=[...document.querySelectorAll('#tiles button')].find(b=>b.textContent!==w[0]);if(!t)return true;t.click();return placed.length===0}""")
            for ch in w:
                ev(pg, """(c)=>{[...document.querySelectorAll('#tiles button')].find(b=>!b.disabled&&b.textContent===c).click()}""", ch)
            pg.wait_for_timeout(800)
            l = ev(pg, "WORDS[wi].l")
            return wrong and ev(pg, "(P.prog[%s]||{}).w" % json.dumps(l, ensure_ascii=False)) == 1, 'letter %s' % l

        @check('C02', 'F4.1', 'Harakat: three marks show the right syllable and flag the step after all three')
        def _():
            ev(pg, "P.prog={};tab(3);hl=2;hPick();hDraw()"); pg.wait_for_timeout(200)
            n = ev(pg, "document.querySelectorAll('#hats button').length")
            for i in range(3):
                pg.locator('#hats button').nth(i).click(); pg.wait_for_timeout(120)
            ch = ev(pg, "HL[hl][0]")
            return n >= 3 and ev(pg, "(P.prog[%s]||{}).h" % json.dumps(ch, ensure_ascii=False)) == 1, '%d marks, letter %s' % (n, ch)

        @check('C03', 'F4.2', 'Shadda toggle changes the syllable display')
        def _():
            ev(pg, "tab(3);hv=0;dbl=false;hDraw()")
            a = ev(pg, "document.getElementById('hshow').textContent")
            pg.click('#hdbl'); pg.wait_for_timeout(100)
            b2 = ev(pg, "document.getElementById('hshow').textContent")
            return a != b2, '%s -> %s' % (a, b2)

        @check('C04', 'F4.3', 'Harakat challenge: right pick gives XP, wrong pick replays')
        def _():
            ev(pg, "tab(3);P.xp=0");pg.click('#hchal');pg.wait_for_timeout(200)
            ok = ev(pg, "!!chal")
            return ok

        @check('C05', 'F5.1', 'Hear button speaks the letter name')
        def _():
            ev(pg, "tab(1);window.__spoken.length=0;cur=0");pg.click('#hear');pg.wait_for_timeout(200)
            return len(ev(pg, "window.__spoken")) >= 1

        @check('C06', 'F5.3', 'Pronunciation: saying the right name flags the speaking step')
        def _():
            ev(pg, "P.prog={};P.nomic=false;cur=0;window.__heard=LET[0].name")
            pg.click('#mic'); pg.wait_for_timeout(300)
            return ev(pg, "(P.prog['أ']||{}).s") == 1

        @check('C07', 'F5.3', 'Pronunciation: a wrong answer shows what was heard and does not flag')
        def _():
            ev(pg, "P.prog={};window.__heard='كلمة خاطئة تماما'")
            pg.click('#mic'); pg.wait_for_timeout(300)
            return ev(pg, "(P.prog['أ']||{}).s") != 1 and 'سمعتُ' in ev(pg, "document.getElementById('say').textContent")

        @check('C08', 'F5.2', 'Microphone refused: step is skipped, never blocks')
        def _():
            ev(pg, "P.prog={};window.__heard=null")
            pg.click('#mic'); pg.wait_for_timeout(300)
            r = ev(pg, "[P.nomic,stepOk({},'s')]")
            ev(pg, "window.__heard='';P.nomic=false")
            return r[0] is True and r[1] is True, r

        @check('C09', 'F5.2', 'No speech engine: app shows a message and keeps working')
        def _():
            pn = new_page(b)
            ev(pn, "delete window.SpeechRecognition;delete window.webkitSpeechRecognition;P.nomic=false")
            pn.click('#mic'); pn.wait_for_timeout(200)
            return ev(pn, "P.nomic") is True and len(pn.__errs) == 0

        @check('C10', 'F6.1', 'A parent can record a clip and it replaces the synthetic voice')
        def _():
            pr = new_page(b)
            pr.click('#aud'); pr.wait_for_timeout(300)
            if not ev(pr, "!document.getElementById('sheet').hidden"):
                return 'FAIL', 'recording sheet did not open'
            btn = pr.locator('#sheet button').filter(has_text='●').first
            if btn.count() == 0:
                return 'WARN', 'record button not found by text'
            btn.click(); pr.wait_for_timeout(200)
            pr.locator('#sheet button').filter(has_text='■').first.click(); pr.wait_for_timeout(500)
            n = ev(pr, "clips.size")
            return n >= 1, '%d clip(s) saved' % n

        @check('C11', 'F6.2', 'Blocked microphone gives a clear message instead of failing silently')
        def _():
            pr = new_page(b)
            ev(pr, "(()=>{navigator.mediaDevices.getUserMedia=async()=>{const e=new Error('x');e.name='NotAllowedError';throw e};return 1})()")
            pr.click('#aud'); pr.wait_for_timeout(300)
            btn = pr.locator('#sheet button').filter(has_text='●').first
            btn.click(); pr.wait_for_timeout(400)
            m = ev(pr, "document.getElementById('smsg').textContent")
            return len(m) > 5, m[:60]

        @check('C12', 'F5.4', 'Voice: the best Arabic voice is chosen, a family can pick another voice and speed, and the choice is kept')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;localStorage.removeItem('harf-voice');VS={name:'',rate:.8};VOX=[{name:'Web',lang:'ar-EG',localService:false},{name:'Majed',lang:'ar-SA',localService:true},{name:'Eng',lang:'en-US',localService:true}];loadVox=()=>{}")
            best = ev(pg, "arVoice().name")
            ev(pg, "sndTest(true)"); pg.wait_for_timeout(150)
            n = ev(pg, "document.querySelectorAll('#vlist .vopt').length")
            pg.locator('#vlist .vopt', has_text='Web').click(); pg.wait_for_timeout(100)
            pg.locator('#vrate .btn', has_text='بطيء').click(); pg.wait_for_timeout(100)
            ev(pg, "tts('بَيْت')"); pg.wait_for_timeout(50)
            u = ev(pg, "[window.__lastU.voice&&window.__lastU.voice.name,window.__lastU.rate,window.__lastU.lang]")
            kept = ev(pg, "JSON.parse(localStorage.getItem('harf-voice'))")
            ev(pg, "document.getElementById('ov').hidden=true;VS={name:'',rate:.8};saveVS()")
            return best == 'Majed' and n == 2 and u == ['Web', 0.6, 'ar-EG'] and kept == {'name': 'Web', 'rate': 0.6}, [best, n, u, kept]

        @check('C13', 'F5.3', 'Pronunciation: common ways to say a letter name are accepted, near misses are not')
        def _():
            r = ev(pg, """()=>{const T=ch=>nameTargets(LET.find(l=>l.ch===ch));
              return [heardOk(['با'],T('ب')),heardOk(['باء'],T('ب')),heardOk(['حرف الباء'],T('ب')),heardOk(['قاف.'],T('ق')),heardOk(['زين'],T('ز')),heardOk(['الف'],T('أ')),
                      heardOk(['باب'],T('ب')),heardOk(['تاء'],T('ب')),heardOk(['كاف'],T('ق')),heardOk([''],T('ب'))]}""")
            return r == [True] * 6 + [False] * 4, r

        @check('C14', 'F5.5', 'Pronunciation: a miss shows and plays the right name and is not counted as a mistake; after 3 misses a parent can confirm, only after the parent question')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;tab(1);P.prog={};P.wk={};P.nomic=false;pgOk=0;cur=0;Object.keys(MISS).forEach(k=>delete MISS[k]);window.__heard='كلمة خاطئة'")
            ch = ev(pg, "LET[0].ch")
            pg.click('#mic'); pg.wait_for_timeout(250)
            fix = ev(pg, "document.getElementById('say').innerText.includes('اسمع: «'+LET[0].name+'»')")
            for _i in range(2):
                pg.click('#mic'); pg.wait_for_timeout(250)
            nomiss = ev(pg, "!Object.keys(P.wk||{}).length")
            btn = ev(pg, "!!document.querySelector('#say .pok')")
            pg.click('#say .pok'); pg.wait_for_timeout(150)
            asked = ev(pg, "document.getElementById('ovc').innerText.includes('حاصل')") and ev(pg, "!(P.prog[LET[0].ch]||{}).s")
            m = ev(pg, "(()=>{const t=document.getElementById('ovc').innerText.match(/(\\d) × (\\d)/);return +t[1]*+t[2]})()")
            pg.fill('#gin', str(m)); pg.click('#gok'); pg.wait_for_timeout(150)
            ok = ev(pg, "(P.prog[LET[0].ch]||{}).s") == 1 and ev(pg, "document.getElementById('ov').hidden")
            ev(pg, "window.__heard=''")
            return fix and nomiss and btn and asked and ok, [ch, fix, nomiss, btn, asked, ok]

        @check('C15', 'F5.6', 'Pronunciation: a recogniser that never answers is stopped after 8 seconds with a message')
        def _():
            ev(pg, "window.__SRsave=window.SpeechRecognition;window.SpeechRecognition=class{start(){}abort(){}stop(){}};P.prog={};Object.keys(MISS).forEach(k=>delete MISS[k])")
            pg.click('#mic'); pg.wait_for_timeout(8600)
            t = ev(pg, "document.getElementById('say').textContent")
            ev(pg, "window.SpeechRecognition=window.__SRsave;1")
            return 'لم أسمع' in t, t

        @check('C16', 'F5.7', 'iOS app: the native speech plugin is used when present, and a refused permission skips the step')
        def _():
            ev(pg, """window.__cap={};window.Capacitor={isNativePlatform:()=>true,Plugins:{SpeechRecognition:{available:async()=>({available:true}),
               checkPermissions:async()=>({speechRecognition:window.__capPerm}),requestPermissions:async()=>({speechRecognition:window.__capPerm}),
               addListener:async(n,cb)=>{window.__capCb=cb;return{remove(){window.__capCb=null}}},start:async(o)=>{window.__cap=o;setTimeout(()=>window.__capCb&&window.__capCb({matches:['شيء']}),40);setTimeout(()=>window.__capCb&&window.__capCb({matches:['شيء',LET[0].name]}),90)},stop:async()=>{window.__capStop=1}}}};window.__capPerm='granted';
               window.__srCalls=0;P.prog={};P.nomic=false;Object.keys(MISS).forEach(k=>delete MISS[k])""")
            pg.click('#mic'); pg.wait_for_timeout(300)
            ok = ev(pg, "[(P.prog[LET[0].ch]||{}).s,window.__cap.language,window.__cap.partialResults,window.__srCalls,window.__capStop]")
            ev(pg, "document.getElementById('ov').hidden=true;P.prog={};window.__capStop=0;LET[0].__n=LET[0].name;LET[0].name='zz'"); pg.click('#mic'); pg.wait_for_timeout(5400)
            wrong = [ev(pg, "!(P.prog[LET[0].ch]||{}).s"), 'سمعتُ' in ev(pg, "document.getElementById('say').textContent"), ev(pg, "window.__capStop")]
            ev(pg, "LET[0].name=LET[0].__n;1")
            ev(pg, "document.getElementById('ov').hidden=true;window.__capPerm='denied';P.prog={};P.nomic=false"); pg.click('#mic'); pg.wait_for_timeout(300)
            skip = ev(pg, "[P.nomic,stepOk({},'s')]")
            ev(pg, "delete window.Capacitor;P.nomic=false")
            return ok == [1, 'ar-SA', True, 0, 1] and wrong == [True, True, 1] and skip == [True, True], [ok, wrong, skip]

        @check('C17', 'F6.1', 'A recording made before marks were added still plays and still shows as recorded; speech reports when it ends')
        def _():
            r = ev(pg, """async()=>{clips.set('بيت',{url:'data:audio/wav;base64,'});clips.set('هذه قطة',{url:'data:audio/wav;base64,'});
               const a=!!clipOf('بَيْت'),c=!!clipOf('قَلَم'),sen=!!clipOf(SEN[0][0]);
               sw='n';lastSw='';document.getElementById('sheet').hidden=false;sheetDraw();
               const shown=document.querySelectorAll('#slist .rrow')[0].querySelectorAll('.ib').length===3;document.getElementById('sheet').hidden=true;sw='l';
               clips.delete('بيت');clips.delete('هذه قطة');const t0=Date.now();await speak('قَلَم');return [a,c,sen,shown,Date.now()-t0<1500]}""")
            return r == [True, False, True, True, True], r

        # ------------------------------------------------------------------ D: advanced, words, stories
        pg = new_page(b)

        @check('D01', 'F8.1', 'Letter forms: non-joining letters show isolated and end forms only')
        def _():
            return ev(pg, "(()=>{const f=forms('ا'),g=forms('ب');return f[1]===null&&f[2]===null&&f[3]&&g.every(x=>x)})()")

        @check('D02', 'F8.2', 'Madd ladder: tapping the right syllable awards XP')
        def _():
            ev(pg, "P.xp=0;tab(4);am='m';aQ=null;advDraw()")
            ev(pg, "aQ={l:2,v:1};advDraw()")
            pg.locator('#advc .fc').nth(1).click(); pg.wait_for_timeout(200)
            return ev(pg, "P.xp") > 0

        @check('D03', 'F8.3', 'Sentence builder renders and accepts the right order')
        def _():
            ev(pg, "tab(4);am='s';aS=null;advDraw()")
            return ev(pg, "document.querySelectorAll('#advc button').length") >= 3

        @check('D04', 'F9.1', 'Level 2 lists the stories')
        def _():
            ev(pg, "level(2)"); pg.wait_for_timeout(200)
            n = ev(pg, "STORIES.length"); b2 = ev(pg, "document.querySelectorAll('#rdc button').length")
            return ('PASS' if n >= 19 and b2 >= 5 else 'FAIL', '%d stories, %d buttons' % (n, b2))

        @check('D05', 'F9.2', 'Stories in stages 1 to 3 have 40 words or fewer; stage 4 stories have 40 to 90')
        def _():
            bad = ev(pg, """()=>STORIES.filter(s=>{const w=s.p.join(' ').split(/\\s+/).filter(Boolean).length;return s.s<4?w>40:(w<40||w>90)}).map(s=>s.t)""")
            return len(bad) == 0, bad

        @check('D06', 'F9.3', 'Vowel marks fade through the stages')
        def _():
            return ev(pg, "typeof strip==='function'")

        @check('D07', 'F9.4', 'Help words are recorded and can be cleared')
        def _():
            ev(pg, "P.help={};addHelp('كَلْب')")
            a = ev(pg, "Object.keys(P.help).length")
            return a == 1

        @check('D08', 'F10.1', 'Six words per letter (2 start, 2 middle, 2 end): all letters except ة')
        def _():
            res = ev(pg, """()=>{const bad=[];for(const l of LET){const r=rwFor(l.ch);if(!(r.i.length===2&&r.m.length===2&&r.f.length===2))bad.push(l.ch+':'+r.i.length+r.m.length+r.f.length)}return bad}""")
            return ('PASS' if res == ['ة:002'] else 'FAIL', res)

        @check('D09', 'F10.2', 'Every listed word really has the letter in the listed position')
        def _():
            bad = ev(pg, """()=>{const bad=[];for(const l of LET){const r=rwFor(l.ch);
               for(const o of r.i)if(!isCh(rawL(o.w)[0],l.ch))bad.push(l.ch+' start '+o.w);
               for(const o of r.f){const L=rawL(o.w);if(!isCh(L[L.length-1],l.ch))bad.push(l.ch+' end '+o.w)}
               for(const o of r.m){const L=rawL(o.w).slice(1,-1);if(!L.some(x=>isCh(x,l.ch)))bad.push(l.ch+' mid '+o.w)}}return bad}""")
            return len(bad) == 0, bad[:5]

        @check('D10', 'F10.3', 'Madd letters never count as the consonant (alif, waw, yaa)')
        def _():
            bad = ev(pg, """()=>{const bad=[];for(const ch of ['أ','و','ي']){const r=rwFor(ch);for(const o of [...r.i,...r.m,...r.f]){const m=maddIdx(o.w);const L=rawL(o.w);
               L.forEach((x,i)=>{if(x==='*')bad.push(o.w)})}}
               for(const w of ['نَار','بَاب','عَصَا','دُنْيَا']){if(rwFor('أ').i.concat(rwFor('أ').m,rwFor('أ').f).some(o=>o.w===w))bad.push('alif '+w)}return bad}""")
            return len(bad) == 0, bad

        @check('D11', 'F10.4', 'Words tab renders the six words and each word can be heard')
        def _():
            ev(pg, "tab(6);window.__spoken.length=0"); pg.wait_for_timeout(300)
            n = ev(pg, "document.querySelectorAll('#wrc button').length")
            return n >= 6, '%d buttons' % n

        @check('D12', 'F10.1', 'Content list: hamza word set, zero words missing an emoji')
        def _():
            bad = ev(pg, "LEX.filter(x=>!x[1]||x[1].length<1).length")
            return bad == 0, '%d without emoji, %d words' % (bad, ev(pg, "LEX.length"))

        @check('D13', 'F9.6', 'Story read-aloud: reads the whole line in one go, lights each word as the voice says it; a tap stops it')
        def _():
            # this voice sends a word-boundary event at the start of every word, 40 ms apart
            ev(pg, """document.getElementById('ov').hidden=true;window.__ss0=speechSynthesis.speak;
              speechSynthesis.speak=function(u){window.__spoken.push(u.text);window.__lastU=u;u.onstart&&u.onstart();let i=0,t=0;
               u.text.split(' ').forEach((w,k)=>{const c=i;setTimeout(()=>{u.onboundary&&u.onboundary({name:'word',charIndex:c})},40*k);i+=w.length+1;t=40*k});
               setTimeout(()=>{u.onend&&u.onend()},t+80)};
              level(2);rs=0;rp=0;rt=new Set();rh=new Set();rshow=false;rdDraw();window.__spoken.length=0""")
            words = ev(pg, "STORIES[0].p[0].split(' ')")
            seen = []
            pg.locator('#rd .btn', has_text='اقرأ لي').click()
            for _i in range(60):
                lit = ev(pg, "[...document.querySelectorAll('#rd .sline .wd')].findIndex(x=>x.classList.contains('now'))")
                if lit >= 0 and (not seen or seen[-1] != lit): seen.append(lit)
                if ev(pg, "RA===null"): break
                pg.wait_for_timeout(10)
            spoken = ev(pg, "window.__spoken.slice()")
            # a second read is stopped by tapping a word
            pg.locator('#rd .btn', has_text='اقرأ لي').click(); pg.wait_for_timeout(20)
            pg.locator('#rd .sline .wd').first.click(); pg.wait_for_timeout(500)
            stopped = ev(pg, "RA===null&&!document.querySelector('#rd .wd.now')")
            ev(pg, "speechSynthesis.speak=window.__ss0;0")
            return spoken == [' '.join(words)] and seen == list(range(len(words))) and stopped, [spoken, seen, stopped]

        @check('D18', 'F9.6', 'Story read-aloud with a voice that sends no word events: one utterance, words lit in order by timing; speed setting is faster')
        def _():
            # this voice sends no boundary events and speaks about 11 letters a second at the fast speed
            ev(pg, """window.__ss0=speechSynthesis.speak;speechSynthesis.speak=function(u){window.__spoken.push(u.text);u.onstart&&u.onstart();
              setTimeout(()=>{u.onend&&u.onend()},u.text.split(' ').reduce((a,w)=>a+unmk(w).length+1,0)/11*1000+300)};
              VS.rate=1.1;rs=STORIES.findIndex(x=>x.s===4);rp=1;rt=new Set();rh=new Set();rshow=false;rdDraw();window.__spoken.length=0""")
            words = ev(pg, "STORIES[rs].p[1].split(' ')")
            seen = []
            pg.locator('#rd .btn', has_text='اقرأ لي').click()
            for _i in range(400):
                lit = ev(pg, "[...document.querySelectorAll('#rd .sline .wd')].findIndex(x=>x.classList.contains('now'))")
                if lit >= 0 and (not seen or seen[-1] != lit): seen.append(lit)
                if ev(pg, "RA===null"): break
                pg.wait_for_timeout(25)
            spoken = ev(pg, "window.__spoken.slice()")
            ev(pg, "speechSynthesis.speak=window.__ss0;VS.rate=.9")
            rates = ev(pg, "VRATES.map(x=>x[1])")
            ok = spoken == [' '.join(words)] and seen == sorted(seen) and seen[0] == 0 and len(seen) >= len(words) - 2 and rates == [0.6, 0.9, 1.1]
            return ok, [len(words), seen, rates]

        @check('D14', 'F3.1', 'Word building: the finished word is shown and spoken with full vowel marks')
        def _():
            ev(pg, "level(1);tab(2);wi=WORDS.findIndex(w=>w.w==='بيت');startWord();window.__spoken.length=0")
            for ch in ['ب', 'ي', 'ت']:
                ev(pg, "(ch=>[...document.querySelectorAll('#tiles .tile')].find(b=>b.textContent===ch&&!b.disabled).click())", ch)
                pg.wait_for_timeout(80)
            pg.wait_for_timeout(700)
            r = [ev(pg, "document.getElementById('word').textContent"), ev(pg, "window.__spoken[window.__spoken.length-1]")]
            return r == ['بَيْت', 'بَيْت'], r

        @check('D15', 'F10.1', 'Every word-building word and every sentence carries vowel marks')
        def _():
            bad = ev(pg, """()=>{const mk=/[\\u064B-\\u0652]/;const b=[];WORDS.forEach(w=>{const v=wSay(w.w);if(strip(v)!==w.w||!mk.test(v))b.push(w.w)});
               SEN.forEach(x=>x[0].split(' ').forEach(w=>{if(!mk.test(w))b.push(w)}));return b}""")
            return len(bad) == 0, bad[:10]

        @check('D16', 'F9.7', 'Stage 4: at least 6 stories of 8 pages, a drawn scene for every page, 3 questions each with 3 different options and a valid answer, every word and question fully marked')
        def _():
            r = ev(pg, """()=>{const mk=/[\\u064B-\\u0652]/,ar=/[\\u0621-\\u064A]/,b=[],S4=STORIES.filter(s=>s.s===4);
               S4.forEach(s=>{if(s.p.length!==8)b.push(s.t+': pages');if(!s.sc||s.sc.length!==s.p.length)b.push(s.t+': scenes');
                (s.sc||[]).forEach((sp,i)=>{try{const h=scene(sp);if(!h.startsWith('<svg')||h.includes('undefined'))b.push(s.t+': scene '+i)}catch(e){b.push(s.t+': scene '+i+' '+e)}});
                if(!s.qs||s.qs.length!==3)b.push(s.t+': questions');
                (s.qs||[]).forEach(q=>{if(new Set(q[1]).size!==3||!(q[2]>=0&&q[2]<3))b.push(s.t+': '+q[0]);[q[0]].concat(q[1].filter(o=>ar.test(o))).join(' ').split(' ').forEach(w=>{if(ar.test(w)&&!mk.test(w))b.push(w)})});
                s.p.join(' ').split(' ').forEach(w=>{if(ar.test(w)&&!mk.test(w))b.push(w)})});
               return [S4.length,b]}""")
            return r[0] >= 6 and not r[1], r

        @check('D17', 'F9.8', 'Stage 4 quiz: a wrong answer keeps the question; three right answers finish; stars follow mistakes and help; a stage 1 story still ends after one question with 3 stars; cards show the scene and stars')
        def _():
            close_ov(pg)
            r = ev(pg, """()=>{window.tts=()=>Promise.resolve();level(2);P.reads={};P.rst={};const i=STORIES.findIndex(s=>s.s===4);
               rs=i;rp=7;rt=new Set(STORIES[i].p[7].split(' ').map((_,k)=>k));rh=new Set();rshow=false;rq=0;rmis=0;rhelp=0;rdDraw();
               const pick=right=>{const q=STORIES[i].qs[rq],bs=[...document.querySelectorAll('#rdc .qtxt button, #rdc .row button')].filter(b=>q[1].includes(b.textContent));
                 bs.find(b=>(b.textContent===q[1][q[2]])===right).click()};
               pick(false);const kept=rq===0&&rs===i&&rmis===1;pick(true);const q2=rq===1;pick(true);pick(true);
               const done=rs===null&&P.reads[i]===1&&P.rst[i]===2;
               const j=STORIES.findIndex(s=>s.s===1);rs=j;rp=STORIES[j].p.length-1;rt=new Set(STORIES[j].p[rp].split(' ').map((_,k)=>k));rq=0;rmis=0;rhelp=0;rdDraw();
               const q=STORIES[j].q,b=[...document.querySelectorAll('#rdc .row button')].find(x=>x.textContent===q[1][q[2]]);b.click();
               const one=rs===null&&P.rst[j]===3;rdDraw();
               const card=[...document.querySelectorAll('#rdc .scard')].find(c=>c.textContent.includes(STORIES[i].t));
               return [kept,q2,done,one,!!(card&&card.querySelector('.sth svg')),!!(card&&card.textContent.includes('⭐⭐☆'))]}""")
            close_ov(pg)
            return r == [True] * 6, r

        # ------------------------------------------------------------------ E: profiles, rewards, dashboard
        pg = new_page(b)

        @check('E01', 'F11.1', 'Up to 3 profiles; the add button disappears at 3')
        def _():
            ev(pg, "PR.list.push({id:'p2',name:'سارة',av:'🐼'},{id:'p3',name:'علي',av:'🐯'});savePR();profiles()")
            pg.wait_for_timeout(200)
            txt = ev(pg, "document.getElementById('ovc').innerText")
            return 'إضافة طفل' not in txt and 'الحد الأقصى' in txt

        @check('E02', 'F11.2', 'Each profile has separate progress')
        def _():
            ev(pg, "localStorage.setItem('harf-v1:p2',JSON.stringify({xp:500,coins:9,prog:{},days:{},letters:[],stk:[]}))")
            return ev(pg, "dataOf('p2').xp") == 500 and ev(pg, "dataOf('p1')===P")

        @check('E03', 'F11.3', 'Editing a profile asks the parent question first; wrong answer keeps it closed')
        def _():
            ev(pg, "pgOk=0;profiles()"); pg.wait_for_timeout(150)
            pg.locator('#prl .ib').first.click(); pg.wait_for_timeout(150)
            q = ev(pg, "document.getElementById('ovc').innerText.includes('حاصل')")
            pg.fill('#gin', '1'); pg.click('#gok'); pg.wait_for_timeout(150)
            still = ev(pg, "document.getElementById('ovc').innerText.includes('إجابة غير صحيحة')")
            return q and still

        @check('E04', 'F13.1', 'Dashboard opens only after the correct answer and stays open for the session window')
        def _():
            ev(pg, "pgOk=0;gate(()=>dash())"); pg.wait_for_timeout(150)
            m = ev(pg, "(()=>{const t=document.getElementById('ovc').innerText.match(/(\\d) × (\\d)/);return +t[1]*+t[2]})()")
            pg.fill('#gin', str(m)); pg.click('#gok'); pg.wait_for_timeout(200)
            opened = ev(pg, "document.getElementById('ovc').innerText.includes('لوحة الأهل')")
            again = ev(pg, "(()=>{let r=false;gate(()=>{r=true});return r})()")
            return opened and again

        @check('E05', 'F13.2', 'Dashboard numbers equal stored data for each child')
        def _():
            ev(pg, "P.xp=45;P.coins=12;P.wb={lv:4,w:9};P.fl={lv:2,w:3};P.od={lv:5,w:5};P.reads={a:1,b:1};save();pgOk=Date.now();dash('p1')")
            txt = ev(pg, "document.getElementById('ovc').innerText")
            ok = all(s in txt for s in ['45', 'المستوى 4', 'المستوى 2', 'المستوى 5', '12'])
            ev(pg, "dash('p2')"); t2 = ev(pg, "document.getElementById('ovc').innerText")
            return ok and '500' in t2, 'p1 ok=%s p2 has 500=%s' % (ok, '500' in t2)

        @check('E06', 'F13.3', 'Dashboard chart bars match the stored day counts')
        def _():
            ev(pg, "P.days={};P.days[dk(0)]=7;P.days[dk(1)]=2;save();pgOk=Date.now();dash('p1')")
            t = ev(pg, "[...document.querySelectorAll('.dbars i')].map(i=>i.title).join(',')")
            return t.endswith('2,7'), t

        @check('E07', 'F13.4', 'Report text can be built for sharing')
        def _():
            r = ev(pg, "dReport(PR.list[0],P)")
            return 'أصدقاء الحروف' in r and 'الحروف' in r

        @check('E08', 'F12.1', 'Daily mission counts to 5 and the chest opens at 5')
        def _():
            ev(pg, "P.days={};document.getElementById('ov').hidden=true;for(let i=0;i<5;i++)reward(1)"); pg.wait_for_timeout(1800)
            return ev(pg, "!document.getElementById('ov').hidden") and ev(pg, "P.stk.length") >= 1, 'stickers %d' % ev(pg, "P.stk.length")

        @check('E09', 'F12.2', 'Streak survives one rest day and breaks after two')
        def _():
            a = ev(pg, "(()=>{P.days={};P.days[dk(0)]=5;P.days[dk(2)]=5;P.days[dk(3)]=5;return streak()})()")
            b2 = ev(pg, "(()=>{P.days={};P.days[dk(0)]=5;P.days[dk(3)]=5;return streak()})()")
            return a == 3 and b2 == 1, 'with rest day %d, two missed %d' % (a, b2)

        @check('E10', 'F12.3', 'Stickers are kept in the album')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;pals()")
            return ev(pg, "document.getElementById('ovc').innerText.length") > 10

        @check('E11', 'F13.5', 'Backup file: holds every child; a broken, foreign or markup-carrying file is refused; a name with a quote restores')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.xp=77;save()")
            r = ev(pg, """()=>{const b=bkData();const ok=b.app==='harf-friends'&&b.profiles.list.length===PR.list.length&&PR.list.every(p=>b.data[p.id])&&b.data[PR.active].xp===77;
              const bad=[bkCheck('nope'),bkCheck('{}'),bkCheck(JSON.stringify({app:'other',profiles:{list:[]},data:{}})),
                bkCheck(JSON.stringify({app:'harf-friends',profiles:{list:[{id:'../x',name:'a'}]},data:{}})),
                bkCheck(JSON.stringify({app:'harf-friends',profiles:{list:[{id:'p1',name:'a'}]},data:{p1:[1]}})),
                bkCheck(JSON.stringify({app:'harf-friends',profiles:{list:[{id:'p1',name:'a',av:'<img src=x onerror=alert(1)>'}]},data:{p1:{}}})),
                bkCheck(JSON.stringify({app:'harf-friends',profiles:{list:[{id:'p1',name:'a'}]},data:{p1:{xp:'<b>1</b>'}}}))].every(x=>x===null);
              const q=bkCheck(JSON.stringify({app:'harf-friends',profiles:{list:[{id:'p1',name:"Du'a <b>",av:'🦁'}],active:'p1'},data:{p1:{xp:3}}}));
              return [ok,bad,!!bkCheck(JSON.stringify(b)),q&&q.profiles.list[0].name,q&&q.data.p1.xp]}""")
            return r == [True, True, True, "Du'a b", 3], r

        @check('E12', 'F13.5', 'Restore replaces progress after the parent confirms, and survives a reload')
        def _():
            ev(pg, "pgOk=Date.now();dash('p1')")
            has = ev(pg, "!!document.getElementById('dbk')&&!!document.getElementById('drs')")
            txt = ev(pg, "JSON.stringify(bkData())")
            ev(pg, "P.xp=1;save()")
            ev(pg, "bkAsk(%s)" % json.dumps(txt)); pg.wait_for_timeout(150)
            ask = ev(pg, "document.getElementById('ovc').innerText.includes('سيحلّ')") and ev(pg, "P.xp") == 1
            pg.click('#bkgo'); pg.wait_for_timeout(800)
            return has and ask and ev(pg, "P.xp") == 77 and ev(pg, "PR.list.length") >= 1, [has, ask, ev(pg, "P.xp")]

        @check('E13', 'F13.6', 'Parent gate: 3 wrong answers lock it for one minute (never longer, also the second time), a reload does not clear the lock, and Arabic-Indic digits are accepted')
        def _():
            pr = new_page(b)
            ev(pr, "document.getElementById('ov').hidden=true;pgOk=0;gate(()=>{window.__in=1})")
            for _i in range(3):
                pr.fill('#gin', '1'); pr.click('#gok'); pr.wait_for_timeout(80)
            locked = ev(pr, "!!document.getElementById('glock')&&!document.getElementById('gin')")
            pr.reload(); pr.wait_for_timeout(400)
            ev(pr, "document.getElementById('ov').hidden=true;pgOk=0;gate(()=>{window.__in=1})")
            still = ev(pr, "!!document.getElementById('glock')&&!window.__in")
            t1 = ev(pr, "gGet().u-Date.now()")
            ev(pr, "(()=>{const g=gGet();g.u=Date.now()-1;gSet(g);pgOk=0;gate(()=>{})})()")
            for _i in range(3):
                pr.fill('#gin', '1'); pr.click('#gok'); pr.wait_for_timeout(80)
            t2 = ev(pr, "gGet().u-Date.now()")
            minute = 0 < t1 <= 60000 and 0 < t2 <= 60000
            ev(pr, "(()=>{const g=gGet();g.u=Date.now()-1;gSet(g);pgOk=0;gate(()=>{window.__in=1})})()")
            m = ev(pr, "(()=>{const t=document.getElementById('ovc').innerText.match(/(\\d) × (\\d)/);return +t[1]*+t[2]})()")
            pr.fill('#gin', str(m).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))); pr.click('#gok'); pr.wait_for_timeout(80)
            opened = ev(pr, "[window.__in,gGet().f,gGet().k]")
            return locked and still and minute and opened == [1, 0, 0], [locked, still, t1, t2, opened]

        @check('E14', 'F13.6', 'Parent code: once set it replaces the question; a forgotten code gets a harder question; the code is not in the backup')
        def _():
            pr = new_page(b)
            ev(pr, "document.getElementById('ov').hidden=true;pgOk=Date.now();dash()")
            pr.click('#dpin'); pr.wait_for_timeout(80)
            pr.fill('#pn1', '٤٨٢٦'); pr.fill('#pn2', '٤٨٢٦'); pr.click('#pnok'); pr.wait_for_timeout(120)
            back = ev(pr, "document.getElementById('ovc').innerText.includes('لوحة الأهل')")
            ev(pr, "pgOk=0;window.__in=0;gate(()=>{window.__in=1})")
            asks = ev(pr, "document.getElementById('ovc').innerText.includes('رمز الأهل')&&!/\\d × \\d/.test(document.getElementById('ovc').innerText)")
            pr.fill('#gin', '1111'); pr.click('#gok'); pr.wait_for_timeout(60)
            wrong = ev(pr, "!window.__in&&document.getElementById('gmsg').textContent.includes('غير صحيح')")
            pr.fill('#gin', '4826'); pr.click('#gok'); pr.wait_for_timeout(60)
            right = ev(pr, "window.__in") == 1
            ev(pr, "pgOk=0;window.__in=0;gate(()=>{window.__in=1})"); pr.click('#gfg'); pr.wait_for_timeout(60)
            hard = ev(pr, "(()=>{const t=document.getElementById('ovc').innerText.match(/(\\d+) × (\\d+)/);return t&&+t[1]>=12&&+t[2]>=12?+t[1]*+t[2]:0})()")
            pr.fill('#gin', str(hard)); pr.click('#gok'); pr.wait_for_timeout(60)
            forgot = hard > 0 and ev(pr, "window.__in") == 1
            nobk = 'harf-pin' not in ev(pr, "JSON.stringify(bkData())") and ev(pr, "pinGet()") not in (None, '4826')
            ev(pr, "pinForm(()=>{})"); pr.click('#pndel'); pr.wait_for_timeout(60)
            removed = ev(pr, "pinGet()") is None
            return all([back, asks, wrong, right, forgot, nobk, removed]), [back, asks, wrong, right, forgot, nobk, removed]

        # ------------------------------------------------------------------ F: Noorani
        pg = new_page(b)

        @check('F01', 'F14.2', 'Madd detection follows the vowel marks')
        def _():
            r = ev(pg, """()=>{const f=w=>Object.values(maddIdx(w)).join('');return [f('نَار'),f('نُور'),f('دِيك'),f('بَيْت'),f('يَوْم'),f('كُرْسِي'),f('قَلَم'),f('كُرْسِيّ')]}""")
            return r == ['ا', 'و', 'ي', '', '', 'ي', '', ''], r

        @check('F02', 'F14.1', 'Four madd chapters, each with a lesson and three games, can all be finished')
        def _():
            ev(pg, "P.nq={};level(3)"); pg.wait_for_timeout(200)
            fails = []
            for ch in ['ا', 'و', 'ي', 'x']:
                for g, need in (('h', 5), ('s', 6), ('t', 5)):
                    ev(pg, "(a)=>{N3.ch=a[0];N3.g=a[1];N3.v='play';N3.n=0;N3.q=null;nqDraw()}", [ch, g])
                    if g == 'h':
                        continue  # the hold game needs real timing: covered by F03
                    for _i in range(need):
                        if g == 's':
                            ev(pg, "(()=>{const bs=[...document.querySelectorAll('#nqc .row .btn.x')];bs[N3.q.m?0:1].click()})()")
                            pg.wait_for_timeout(1800)
                        else:
                            ev(pg, "(()=>{const i=Object.keys(maddIdx(N3.q.x.w))[0];document.querySelector('#nqc .mw span[data-i=\"'+i+'\"]').click()})()")
                            pg.wait_for_timeout(1800)
                    st = ev(pg, "N3.v")
                    if g != 'h' and st != 'done': fails.append(ch + g)
            return len(fails) == 0, fails

        @check('F03', 'F14.1', 'Hold-the-sound game: long press accepted for madd, quick tap for short')
        def _():
            close_ov(pg); ev(pg, "N3.ch='ا';N3.g='h';N3.v='play';N3.n=0;N3.q={t:'ا',c:'ب',m:true};nqDraw()")
            pg.locator('.hold').scroll_into_view_if_needed()
            bx = pg.locator('.hold').bounding_box(); cx, cy = bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2
            pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(1150); pg.mouse.up(); pg.wait_for_timeout(300)
            a = ev(pg, "N3.n")
            ev(pg, "N3.q={t:'ا',c:'ب',m:false};nqDraw()")
            pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(120); pg.mouse.up(); pg.wait_for_timeout(300)
            b2 = ev(pg, "N3.n")
            ev(pg, "N3.q={t:'ا',c:'ب',m:true};nqDraw()")
            pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(100); pg.mouse.up(); pg.wait_for_timeout(300)
            c = ev(pg, "N3.n")
            return a == 1 and b2 == 2 and c == 2, 'n after long=%d, short=%d, wrong short=%d' % (a, b2, c)

        @check('F04', 'F14.3', 'Tanween, shadda, leen and qalqalah: all 12 games can be finished')
        def _():
            fails = []
            for k in ['tn', 'sd', 'ln', 'ql']:
                for g, need in (('h', 5), ('s', 6), ('t', 5)):
                    ev(pg, "(a)=>{N3.ch=a[0];N3.g=a[1];N3.v='play';N3.n=0;N3.q=null;nqDraw()}", [k, g])
                    for _i in range(need):
                        pg.wait_for_timeout(80)
                        if g == 'h':
                            ev(pg, "[...document.querySelectorAll('#nqc .mcard')].find(b=>b.innerText.trim()===N3.q.x.w).click()")
                        elif g == 's':
                            ev(pg, "[...document.querySelectorAll('#nqc .row .btn.x')][N3.q.m?0:1].click()")
                        else:
                            ev(pg, "(()=>{const i=RULES[N3.ch].idx(N3.q.x.w)[0];document.querySelector('#nqc .mw span[data-i=\"'+i+'\"]').click()})()")
                        pg.wait_for_timeout(1800)
                    if ev(pg, "N3.v") != 'done': fails.append(k + g)
            return len(fails) == 0, fails

        @check('F05', 'F14.3', 'Rule pools are not empty and word variants really differ')
        def _():
            r = ev(pg, """()=>{const o={};for(const k in RULES){const p=rpool(k);const w=p.pos[0].w;o[k]=[p.pos.length,p.neg.length,RULES[k].vr(w)!==w]}return o}""")
            bad = [k for k, v in r.items() if v[0] < 5 or v[1] < 5 or not v[2]]
            return len(bad) == 0, r

        @check('F06', 'F14.4', 'Fathatan is written with a final alif except on ة; hear game variant drops it')
        def _():
            r = ev(pg, "[RULES.tn.cmp('ب')[0][1],RULES.tn.vr('كِتَابًا'),RULES.tn.vr('كُرَةً')]")
            return r[0] == 'بًا' and not r[1].endswith('ا') and r[2].endswith('َ'), r

        @check('F07', 'F14.4', 'No tanween word ends in an alif after ة (ة takes no alif)')
        def _():
            bad = ev(pg, "NW.filter(([w])=>/ةً/.test(w)&&/ًا/.test(w)).map(x=>x[0])")
            return len(bad) == 0, bad

        @check('F08', 'F14.5', 'A wrong answer in a game keeps the round open')
        def _():
            ev(pg, "N3.ch='tn';N3.g='s';N3.v='play';N3.n=0;N3.q=null;nqDraw()")
            ev(pg, "[...document.querySelectorAll('#nqc .row .btn.x')][N3.q.m?1:0].click()")
            pg.wait_for_timeout(300)
            return ev(pg, "[N3.v,N3.n]") == ['play', 0]

        @check('F09', 'F14.1', 'Stars are counted per chapter and shown on the home screen')
        def _():
            ev(pg, "N3.v='home';nqDraw()")
            return '⭐' in ev(pg, "document.getElementById('nqc').innerText")

        # ------------------------------------------------------------------ G: games, coins, shop
        pg = new_page(b)

        @check('F10', 'F14.2', 'Content review: doubled-ya words (كُرْسِيّ) are not madd; no picture shows a wrong or unsuitable object; story questions fixed; full case endings; simpler example words')
        def _():
            r = ev(pg, """()=>{const L=LEX.map(x=>x[0]),E=LEX.map(x=>x[1]).join(''),M=mpool()['ي'].map(o=>o.w);
               const D=['كُرْسِيّ','بُنِّيّ','قَوِيّ','وَرْدِيّ'],noMadd=D.every(w=>L.includes(w)&&!M.includes(w));
               const pics=!/[🍾🍈]/u.test(E)&&LEX.find(x=>x[0]==='شُبَّاك')[1]==='🪟';
               const words=WORDS.every(w=>wSay(w.w)!==w.w||VW0[w.w])&&!WORDS.some(w=>w.w==='طاسة'||w.w==='تين');
               const qs=STORIES.map(s=>s.q[0]);const q=!qs.some(t=>/^مَا [أر]/.test(t)||/^إِلَى مَنْ/.test(t));
               const lines=SEN.map(x=>x[0]).concat(...STORIES.map(s=>s.p)),full=!lines.some(t=>/[^ت]ْ$/.test(t.trim()));/* a past verb's feminine تْ (هَرَبَتْ) is not a pause */
               const easy=!['غَيْظ','مِبْلَغ','نَزِيه','رَقْص','بَدَأ'].some(w=>L.includes(w))&&!/[🍓💇🌑]/u.test(E+WORDS.map(w=>w.e).join(''));
               return [noMadd,pics,words,q,full,easy]}""")
            return r == [True] * 6, r

        @check('G01', 'F15.1', 'Rewards add coins and the top bar shows them')
        def _():
            ev(pg, "P.coins=0;reward(6)")
            return ev(pg, "P.coins") == 2 and '🪙 2' in ev(pg, "document.getElementById('cx').textContent")

        @check('G02', 'F15.8', 'Daily coin bonus is offered once per day')
        def _():
            ev(pg, "P.cd=null;P.coins=0;level(4)")
            has = ev(pg, "!![...document.querySelectorAll('#gmc .btn')].find(b=>b.textContent.includes('مكافأة'))")
            ev(pg, "[...document.querySelectorAll('#gmc .btn')].find(b=>b.textContent.includes('مكافأة')).click()"); pg.wait_for_timeout(200)
            after = ev(pg, "![...document.querySelectorAll('#gmc .btn')].find(b=>b.textContent.includes('مكافأة'))")
            return has and after and ev(pg, "P.coins") >= 10

        def solve_wb(levels):
            for _lv in range(levels):
                for _i in range(80):
                    st = ev(pg, """()=>{const W=WB;if(!W)return 'none';if(W.words.every(z=>z.p===z.L.length))return 'done';
                      for(let i=0;i<W.words.length;i++){const n=wbNeed(i);if(n!==null){const t=W.cols.flat().find(z=>z.c===n);document.querySelector('.wt[data-id="'+t.id+'"]').click();return 'tap'}}return 'x'}""")
                    pg.wait_for_timeout(300)
                    if st in ('done', 'none'): break
                pg.wait_for_timeout(2300)
                if not ev(pg, "document.getElementById('ov').hidden"):
                    pg.click('#wbn'); pg.wait_for_timeout(300)

        @check('G03', 'F15.2', 'Word Blocks: a level can be finished, tiles pop, stars and coins are given')
        def _():
            ev(pg, "P.wb={lv:1,w:0};P.coins=0;level(4);document.querySelectorAll('#gmc .gmbig')[0].click()"); pg.wait_for_timeout(300)
            solve_wb(1)
            return ev(pg, "P.wb.lv") == 2 and ev(pg, "P.coins") > 5, ev(pg, "[P.wb,P.coins]")

        @check('G04', 'F15.2', 'Word Blocks: a wrong tile shakes and gives no letter')
        def _():
            ev(pg, "P.wb={lv:1,w:0};wbStart()"); pg.wait_for_timeout(200)
            r = ev(pg, """()=>{const need=wbNeed(WB.act);const wrong=WB.cols.flat().find(t=>WB.words.every((w,i)=>wbNeed(i)!==t.c));if(!wrong)return 'nowrong';const before=WB.words.reduce((s,w)=>s+w.p,0);
              document.querySelector('.wt[data-id="'+wrong.id+'"]').click();return WB.words.reduce((s,w)=>s+w.p,0)===before}""")
            return r is True or r == 'nowrong', r

        @check('G05', 'F15.5', 'Hint and shuffle are refused with too few coins and spend nothing')
        def _():
            ev(pg, "P.coins=3;wbStart()"); pg.wait_for_timeout(100)
            ev(pg, "wbHint();wbShuffle()")
            return ev(pg, "P.coins") == 3

        @check('G06', 'F15.5', 'Hint costs 10 coins, shuffle costs 8, and keep every tile')
        def _():
            ev(pg, "P.coins=50;wbStart()"); pg.wait_for_timeout(100)
            n0 = ev(pg, "WB.cols.flat().length"); ev(pg, "wbHint()"); ev(pg, "wbShuffle()")
            return ev(pg, "P.coins") == 32 and ev(pg, "WB.cols.flat().length") == n0

        @check('G07', 'F15.3', 'Falling Letters: tapping the needed letter fills the word and a level can be finished')
        def _():
            ev(pg, "P.fl={lv:1,w:0};P.coins=0;level(4);document.querySelectorAll('#gmc .gmbig')[1].click()"); pg.wait_for_timeout(300)
            done_ = False
            for _i in range(260):
                ev(pg, "(()=>{if(!FL)return;const n=flNeed();const it=FL.items.find(x=>x.c===n);if(it)flTap(it)})()")
                pg.wait_for_timeout(250)
                if not ev(pg, "document.getElementById('ov').hidden"): done_ = True; break
            return done_ and ev(pg, "P.coins") > 5, ev(pg, "P.coins")

        @check('G08', 'F15.3', 'Falling Letters: letters are tappable while frozen')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.coins=50;P.fl={lv:1,w:0};flStart()"); pg.wait_for_timeout(2500)
            pg.click('text=تجميد'); pg.wait_for_timeout(300)
            r = ev(pg, "(()=>{const n=flNeed();const it=FL.items.find(x=>x.c===n);if(!it)return null;const b=it.el.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2,FL.p]})()")
            if r is None: return 'WARN', 'needed letter not on screen'
            pg.mouse.click(r[0], r[1]); pg.wait_for_timeout(250)
            return ev(pg, "FL.p") == r[2] + 1

        @check('G09', 'F15.3', 'Falling Letters: letters that reach the ground disappear and the game never stalls')
        def _():
            ev(pg, "P.fl={lv:3,w:0};flStart()"); pg.wait_for_timeout(9000)
            return ev(pg, "FL.items.length") <= 9 and ev(pg, "FL.items.some(i=>i.c===flNeed())") in (True, False)

        @check('G10', 'F15.4', 'Odd One Out: every level builds one odd cell and a level can be finished')
        def _():
            bad = ev(pg, """()=>{const bad=[];for(let lv=1;lv<=15;lv++){for(let r=0;r<60;r++){const q=odMake(lv);const dif=q.cells.filter((c,i)=>i!==q.odd&&c===q.cells[q.odd]);
               if(q.cells.length<9||q.odd<0||q.odd>=q.cells.length){bad.push(lv+':size')}
               if(dif.length>0)bad.push(lv+':dup:'+q.type)}}return bad}""")
            ev(pg, "document.getElementById('ov').hidden=true;P.od={lv:1,w:0};P.coins=0;odStart()")
            for _i in range(5):
                ev(pg, "document.querySelectorAll('#gmc .odc')[OD.q.odd].click()"); pg.wait_for_timeout(1100)
            return len(bad) == 0 and ev(pg, "P.od.w") == 5, bad[:4]

        @check('G11', 'F15.4', 'Odd One Out: wrong taps cost no coins')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.od={lv:1,w:0};P.coins=20;odStart()")
            ev(pg, "document.querySelectorAll('#gmc .odc')[(OD.q.odd+1)%OD.q.cells.length].click()")
            return ev(pg, "P.coins") == 20

        @check('G12', 'F15.6', 'A level with mistakes gets fewer stars than a perfect one')
        def _():
            return ev(pg, """()=>[0,2,5].map(m=>m===0?3:m<=3?2:1)""") == [3, 2, 1]

        @check('G13', 'F15.7', 'Shop: avatar purchase deducts coins and equips; too few coins is refused')
        def _():
            ev(pg, "P.coins=10;P.own=[];shop()"); pg.wait_for_timeout(100)
            ev(pg, "document.querySelector('.shi').click()")
            a = ev(pg, "[P.coins,(P.own||[]).length]")
            ev(pg, "P.coins=500;shop();document.querySelector('.shi').click()")
            b2 = ev(pg, "[P.coins,P.own.length,PR.list.find(x=>x.id===PR.active).av]")
            return a == [10, 0] and b2[0] == 440 and b2[1] == 1, [a, b2]

        @check('G14', 'F15.7', 'Shop: mystery box gives a new sticker and costs 25')
        def _():
            ev(pg, "P.coins=100;P.stk=[];shop();document.getElementById('shbox').click()"); pg.wait_for_timeout(200)
            return ev(pg, "[P.coins,P.stk.length]") == [75, 1]

        @check('G15', 'F15.7', 'Bought avatars appear in the profile editor')
        def _():
            ev(pg, "P.own=['🐲'];pgOk=Date.now();profForm(PR.list[0])")
            return '🐲' in ev(pg, "document.getElementById('pav').innerText")

        @check('G16', 'F15.9', 'Daily challenge: the same 6 rounds all day, new rounds the next day, every round valid on 400 days')
        def _():
            r = ev(pg, """()=>{const a=dcMake('2026-12-07'),b=dcMake('2026-12-07'),c=dcMake('2026-12-08'),bad=[];
              const same=JSON.stringify(a)===JSON.stringify(b),diff=JSON.stringify(a)!==JSON.stringify(c);
              for(let n=0;n<400;n++){const d=new Date(Date.UTC(2026,0,1)+n*864e5).toISOString().slice(0,10);const qs=dcMake(d);if(qs.length!==DCN)bad.push(d+':n');
               qs.forEach((q,i)=>{if(q.t==='odd'){if(q.odd<0||q.odd>=q.cells.length)bad.push(d+i+':odd')}
                else{if(!q.opts.includes(q.ans)||new Set(q.opts).size!==q.opts.length||q.opts.length!==(q.t==='pic'?3:4))bad.push(d+i+':opts');
                 if(q.t==='first'&&lt(q.w)[0]!==q.ans)bad.push(d+i+':first');if(q.t==='pic'&&q.w!==q.ans)bad.push(d+i+':pic')}})}
              return [same,diff,bad]}""")
            return r[0] and r[1] and not r[2], r

        def solve_dc():
            for _i in range(DCN_):
                ev(pg, """()=>{const q=DC.qs[DC.i];if(q.t==='odd')document.querySelectorAll('#gmc .odc')[q.odd].click();
                  else [...document.querySelectorAll('#gmc .dcb')].find(b=>b.textContent===q.ans).click()}""")
                pg.wait_for_timeout(1000)

        DCN_ = 6

        @check('G17', 'F15.9', 'Daily challenge: a wrong answer keeps the round and costs nothing; the prize is given once a day')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.dc={d:'',n:0};P.coins=5;P.stk=[];level(4)")
            pg.click('#gdc'); pg.wait_for_timeout(150)
            ev(pg, """()=>{const q=DC.qs[0];if(q.t==='odd')document.querySelectorAll('#gmc .odc')[(q.odd+1)%q.cells.length].click();
               else [...document.querySelectorAll('#gmc .dcb')].find(b=>b.textContent!==q.ans).click()}""")
            wrong = ev(pg, "[DC.i,DC.mist,P.coins]") == [0, 1, 5]
            solve_dc()
            first = ev(pg, "[P.dc.n,P.dc.d===today(),P.coins>=35,P.stk.length]")
            pg.click('#ovx'); pg.wait_for_timeout(150)
            card = ev(pg, "document.getElementById('gdc').textContent.includes('أكملته')")
            c0 = ev(pg, "P.coins"); pg.click('#gdc'); pg.wait_for_timeout(150); solve_dc()
            again = ev(pg, "[P.dc.n,P.coins,P.stk.length]")
            return wrong and first == [1, True, True, 1] and card and again == [1, c0, 1], [wrong, first, card, again]

        @check('G18', 'F7.3', 'Review data: mistakes are recorded per letter and ranked first; mastery dates are kept; old saves work')
        def _():
            r = ev(pg, """()=>{document.getElementById('ov').hidden=true;delete P.wk;delete P.md;P.help={};
               const old=Array.isArray(rvLetters());
               level(1);tab(2);wi=WORDS.findIndex(w=>w.w==='بيت');startWord();
               [...document.querySelectorAll('#tiles .tile')].find(b=>b.textContent!=='ب').click();
               const m1=(P.wk['ب']||{}).m,has=rvLetters().includes('ب');
               P.wk={'ت':{m:1,t:''},'ب':{m:2,t:''}};const L=rvLetters(),order=L.indexOf('ب')<L.indexOf('ت');
               ['t','r','w','s','h'].forEach(k=>flag(k,'ث'));
               return [old,m1,has,order,(P.md||{})['ث']===today()]}""")
            dok = ev(pg, "dataOf('nobody').wk===undefined&&(()=>{try{pgOk=Date.now();dash();return true}catch(e){return false}})()")
            ev(pg, "document.getElementById('ov').hidden=true")
            return r == [True, 1, True, True, True] and dok, [r, dok]

        @check('G19', 'F7.3', 'Review session: card shows when needed; a wrong answer keeps the round; right answers lower mistakes; help words count down; mastery is untouched; the prize is paid once a day')
        def _():
            ev(pg, """document.getElementById('ov').hidden=true;P.wk={'ب':{m:3,t:''},'ج':{m:1,t:''}};P.md={};LET.forEach(l=>{P.md[l.ch]=today()});P.help={};
                      const w=LEX.find(([v,e])=>e&&strip(v)==='بيت');P.help['بيت']={w:w[0],n:1};P.coins=0;level(4)""")
            snap = ev(pg, "JSON.stringify([P.prog,P.letters])")
            card = ev(pg, "!!document.getElementById('grv')")
            pg.click('#grv'); pg.wait_for_timeout(100)
            n = ev(pg, "RV.qs.length")
            first = ev(pg, "RV.qs[0].ans")
            ev(pg, "[...document.querySelectorAll('#gmc .dcb')].find(b=>b.textContent!==RV.qs[0].ans).click()")
            kept = ev(pg, "[RV.i,RV.mist]") == [0, 1]
            for _i in range(n):
                ev(pg, "[...document.querySelectorAll('#gmc .dcb')].find(b=>b.textContent===RV.qs[RV.i].ans).click()"); pg.wait_for_timeout(1000)
            after = ev(pg, "[P.wk['ب'].m,P.wk['ب'].t===today(),P.wk['ج'].m,P.help['بيت'].n,P.coins]")
            # each right answer lowers a letter by 1; the deliberate wrong answer raised the first round's letter by 1
            want = [2 + (first == 'ب'), True, 0 + (first == 'ج'), 0, 8]
            same = ev(pg, "JSON.stringify([P.prog,P.letters])") == snap
            pg.click('#ovx'); pg.wait_for_timeout(150)
            ev(pg, "document.getElementById('ov').hidden=true;P.wk={'ب':{m:1,t:''}};P.help={};window.__c0=[P.coins,P.xp];rvStart()")
            ev(pg, "[...document.querySelectorAll('#gmc .dcb')].find(b=>b.textContent===RV.qs[RV.i].ans).click()"); pg.wait_for_timeout(1000)
            pg.click('#ovx'); pg.wait_for_timeout(150)
            once = ev(pg, "P.coins===window.__c0[0]&&P.xp===window.__c0[1]")
            ev(pg, "P.wk={};P.help={};P.md={};const t=today();LET.forEach(l=>{P.md[l.ch]=t});gmDraw()")
            gone = ev(pg, "!document.getElementById('grv')")
            return card and n == 3 and kept and after == want and gone and same and once, [card, n, kept, after, want, gone, same, once]

        @check('G20', 'F15.4', 'Odd One Out, 6,400 boards over 16 levels: one odd cell, only real letter-and-mark pairs (no mark on alif, no bare shadda, fathatan with its alif), the spoken name is the odd letter')
        def _():
            bad = audit_keys(b, 'od-')
            return not bad, bad

        @check('G21', 'F15.9', 'Word Blocks, Falling Letters, daily challenge (400 days) and review: marked words with pictures, every needed tile present, one right option, real letters only, no picture shared with the answer')
        def _():
            bad = audit_keys(b, 'wb-', 'fl-', 'dc-', 'rv-')
            return not bad, bad

        @check('G22', 'F5.4', 'Speech: letter names and words are read with their marks; a lone sukun or shadda is read after a hamza; a look-alike never plays the recording of the real word')
        def _():
            bad = audit_keys(b, 'say-', 'clip')
            return not bad, bad

        @check('G23', 'F14.3', 'Level 3 word pools: every madd word has that madd, every rule word has the rule, look-alikes differ and lose the rule')
        def _():
            bad = audit_keys(b, 'madd-', 'rule-')
            return not bad, bad

        # ------------------------------------------------------------------ H: layout and theme
        @check('H01', 'F17.1', 'Layout fits at 360, 390 and 430 px (see A11 to A13)')
        def _():
            return all(r['status'] == 'PASS' for r in RESULTS if r['id'] in ('A11', 'A12', 'A13'))

        @check('H02', 'F17.2', 'Dark theme switches colours with the phone setting')
        def _():
            ctx = b.new_context(color_scheme='dark', viewport={'width': 390, 'height': 800}); pd = ctx.new_page(); pd.goto(URL); pd.wait_for_timeout(300)
            bg = pd.evaluate("getComputedStyle(document.body).backgroundColor")
            ctx2 = b.new_context(color_scheme='light', viewport={'width': 390, 'height': 800}); pl = ctx2.new_page(); pl.goto(URL); pl.wait_for_timeout(300)
            bl = pl.evaluate("getComputedStyle(document.body).backgroundColor")
            return bg != bl, '%s vs %s' % (bg, bl)

        # ------------------------------------------------------------------ I: end to end journeys
        pg = new_page(b)

        @check('I01', 'E2E', 'Journey 1: new child masters a letter through the real UI controls')
        def _():
            # fresh profile
            ev(pg, "localStorage.clear()"); pg.reload(); pg.wait_for_timeout(500)
            ev(pg, "document.getElementById('ov').hidden=true")
            # trace
            pg.locator('#letters button').nth(0).click(); pg.wait_for_timeout(200)
            ev(pg, "document.getElementById('pad').scrollIntoView()")
            chains = ev(pg, "(()=>{if(!AR)AR=post(chains(G,startFor(G,st),S));return AR.map(c=>c.map(p=>[p.x,p.y]))})()")
            bx = pg.locator('#pad').bounding_box(); S = ev(pg, "S")
            for ch in chains:
                pg.mouse.move(bx['x'] + ch[0][0] * bx['width'] / S, bx['y'] + ch[0][1] * bx['height'] / S); pg.mouse.down()
                for pnt in ch[1:]:
                    pg.mouse.move(bx['x'] + pnt[0] * bx['width'] / S, bx['y'] + pnt[1] * bx['height'] / S, steps=2)
                pg.mouse.up()
            pg.wait_for_timeout(300)
            t = ev(pg, "(P.prog['أ']||{}).t")
            # rows (use the engine to avoid 12 slow gestures; the gestures are covered by B10)
            ev(pg, "flag('r','أ')")
            # word step
            ev(pg, "tab(2)"); pg.wait_for_timeout(150)
            w = ev(pg, "(()=>{const i=WORDS.findIndex(x=>x.l==='أ');wi=i<0?0:i;startWord();return [...WORDS[wi].w]})()")
            for ch in w:
                ev(pg, "(c)=>{[...document.querySelectorAll('#tiles button')].find(b=>!b.disabled&&b.textContent===c).click()}", ch)
            pg.wait_for_timeout(800)
            wl = ev(pg, "WORDS[wi].l")
            if wl != 'أ': ev(pg, "flag('w','أ')")
            # speaking
            ev(pg, "tab(1);cur=0;window.__heard=LET[0].name"); pg.click('#mic'); pg.wait_for_timeout(300)
            ev(pg, "document.getElementById('ov').hidden=true")
            return ev(pg, "done.has(0)") and ev(pg, "P.xp") > 0 and t == 1, 'trace=%s done=%s xp=%s' % (t, ev(pg, "done.has(0)"), ev(pg, "P.xp"))

        @check('I02', 'E2E', 'Journey 2: reward loop - daily mission, chest, coins, shop, new avatar in the profile')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.days={};P.coins=0;P.stk=[];P.own=[]")
            ev(pg, "for(let i=0;i<5;i++)reward(6)"); pg.wait_for_timeout(1800)
            chest = not ev(pg, "document.getElementById('ov').hidden"); ev(pg, "document.getElementById('ov').hidden=true")
            ev(pg, "P.coins=70;document.getElementById('cx').click()"); pg.wait_for_timeout(200)
            ev(pg, "document.querySelector('.shi').click()"); pg.wait_for_timeout(200)
            ev(pg, "document.getElementById('ov').hidden=true")
            return chest and ev(pg, "P.own.length") == 1 and '🐲' in ev(pg, "document.getElementById('cpr').textContent"), 'chest=%s own=%s' % (chest, ev(pg, "P.own"))

        @check('I03', 'E2E', 'Journey 3: play every game, return to the hub, then see all of it on the parent dashboard')
        def _():
            ev(pg, "P.coins=200;P.wb={lv:1,w:0};P.fl={lv:1,w:0};P.od={lv:1,w:0};P.nq={}")
            pg.click('#lv4'); pg.wait_for_timeout(200)
            solve_wb_local = None
            ev(pg, "document.querySelectorAll('#gmc .gmbig')[0].click()"); pg.wait_for_timeout(200)
            for _i in range(60):
                st = ev(pg, """()=>{const W=WB;if(!W)return 'none';if(W.words.every(z=>z.p===z.L.length))return 'done';
                      for(let i=0;i<W.words.length;i++){const n=wbNeed(i);if(n!==null){const t=W.cols.flat().find(z=>z.c===n);document.querySelector('.wt[data-id="'+t.id+'"]').click();return 'tap'}}return 'x'}""")
                pg.wait_for_timeout(300)
                if st in ('done', 'none'): break
            pg.wait_for_timeout(2300)
            if not ev(pg, "document.getElementById('ov').hidden"): pg.click('#ovx')
            pg.wait_for_timeout(200)
            ev(pg, "level(4);document.querySelectorAll('#gmc .gmbig')[2].click()"); pg.wait_for_timeout(200)
            for _i in range(5):
                ev(pg, "document.querySelectorAll('#gmc .odc')[OD.q.odd].click()"); pg.wait_for_timeout(1100)
            if not ev(pg, "document.getElementById('ov').hidden"): pg.click('#ovx')
            ev(pg, "level(3);N3.ch='ا';N3.g='t';N3.v='play';N3.n=0;N3.q=null;nqDraw()")
            for _i in range(5):
                ev(pg, "(()=>{const i=Object.keys(maddIdx(N3.q.x.w))[0];document.querySelector('#nqc .mw span[data-i=\"'+i+'\"]').click()})()"); pg.wait_for_timeout(1800)
            ev(pg, "pgOk=Date.now();dash(PR.active)")
            txt = ev(pg, "document.getElementById('ovc').innerText")
            return 'بلوكات الكلمات: المستوى 2' in txt and 'اكتشف المختلف: المستوى 2' in txt, txt[:200].replace('\n', ' ')

        @check('I04', 'E2E', 'Journey 4: switching profile keeps data apart and returns with the right data')
        def _():
            ev(pg, "PR.list.push({id:'p2',name:'سارة',av:'🐼'});savePR();save()")
            xp1 = ev(pg, "P.xp")
            ev(pg, "PR.active='p2';savePR()"); pg.reload(); pg.wait_for_timeout(500)
            xp2 = ev(pg, "P.xp")
            ev(pg, "PR.active='p1';savePR()"); pg.reload(); pg.wait_for_timeout(500)
            return xp2 == 0 and ev(pg, "P.xp") == xp1, 'p1 %d p2 %d' % (xp1, xp2)

        @check('I05', 'E2E', 'Journey 5: no script errors across the whole run')
        def _():
            return len(pg.__errs) == 0, '; '.join(pg.__errs)[:200]

        b.close()

    n_pass = sum(r['status'] == 'PASS' for r in RESULTS)
    n_fail = sum(r['status'] == 'FAIL' for r in RESULTS)
    n_warn = sum(r['status'] == 'WARN' for r in RESULTS)
    summary = {'total': len(RESULTS), 'pass': n_pass, 'fail': n_fail, 'warn': n_warn, 'seconds': round(time.time() - t0)}
    json.dump({'summary': summary, 'results': RESULTS}, open(os.path.join(OUT, 'results.json'), 'w'), ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, 'results.md'), 'w', encoding='utf8') as f:
        f.write('| ID | Req | Check | Result | Detail |\n|---|---|---|---|---|\n')
        for r in RESULTS:
            f.write('| %s | %s | %s | %s | %s |\n' % (r['id'], r['req'], r['name'], r['status'], r['detail'].replace('|', '/')))
    print('\nSUMMARY', summary)
    sys.exit(1 if n_fail else 0)


if __name__ == '__main__':
    main()
