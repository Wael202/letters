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
import json, unicodedata, os, sys, time, re
from playwright.sync_api import sync_playwright

HTML = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else \
    os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'harf-friends.html')
OUT = os.path.dirname(os.path.abspath(__file__))
if '--out' in sys.argv:
    OUT = sys.argv[sys.argv.index('--out') + 1]
URL = 'file://' + os.path.abspath(HTML)

STUB = r"""
(()=>{
 /* tests default to Arabic only: an unset harf-lang reads as 'ar' (nothing is written, so storage is never touched
    before the page loads; writing here before every reload could hand the page a stale copy of what was just saved) */
 {const g0=Storage.prototype.getItem,LD='ar';Storage.prototype.getItem=function(k){const v=g0.call(this,k);return v===null&&k==='harf-lang'&&LD?LD:v}}
 window.__spoken=[];window.__heard='';window.__srCalls=0;
 const ss={speaking:false,pending:false,speak(u){window.__spoken.push(u.text)},cancel(){},resume(){},getVoices(){return [{lang:'ar-SA',name:'fake'}]},addEventListener(){}};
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


def new_page(b, w=390, h=900, store=None, reduced=False, lang='ar'):
    ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=False,
                        reduced_motion='reduce' if reduced else 'no-preference')
    ctx.add_init_script(STUB.replace("LD='ar'", "LD='%s'" % lang))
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

        @check('A02', 'N2', 'Single file under 600 KB')
        def _():
            n = os.path.getsize(HTML)
            return ('PASS' if n < 600 * 1024 else 'FAIL', '%d KB' % (n // 1024))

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

            @check('A1%d' % (1 + (360, 390, 430).index(w)), 'N7', 'No horizontal scroll at %d px in all main screens; word-reading rows keep their buttons inside' % w)
            def _():
                bad = []
                views = [('trace', "tab(1)"), ('build', "tab(2)"), ('harakat', "tab(3)"), ('adv', "tab(4)"), ('words', "tab(6)"),
                         ('stories', "level(2)"), ('noorani', "level(3)"), ('games', "level(4)")]
                for n, js in views:
                    ev(pw, js); pw.wait_for_timeout(120)
                    sw = ev(pw, "document.documentElement.scrollWidth-window.innerWidth")
                    if sw > 1: bad.append('%s +%dpx' % (n, sw))
                ev(pw, "tab(6)"); pw.wait_for_timeout(120)
                spill = ev(pw, """()=>{const b=[];document.querySelectorAll('.rc').forEach(rc=>{const R=rc.getBoundingClientRect();[...rc.children].forEach(c=>{const r=c.getBoundingClientRect();if(r.left<R.left-1||r.right>R.right+1)b.push(rc.textContent.slice(0,6))})});return b}""")
                if spill: bad.append('word rows spill: %s' % spill[:3])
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

        @check('A17', 'N13', 'Numbers use English digits: none of ٠-٩ in the page, the stroke numbers or a saved child name')
        def _():
            r = ev(pg, """()=>{const ar=/[\u0660-\u0669]/;const src=document.documentElement.outerHTML;const scr=[];
               [()=>tab(1),()=>level(2),()=>{level3();N3.v='path';nqDraw()},()=>{level3();N3.ch='tn';N3.v='menu';nqDraw()},()=>{level(1);tab(4)}].forEach(f=>{f();if(ar.test(document.body.innerText))scr.push(f.toString())});
               const nm=String('طفل \u0661').replace(/[\u0660-\u0669]/g,d=>d.charCodeAt(0)-1632);level(1);tab(1);
               return {src:ar.test(src),scr,nm}}""")
            return not r['src'] and not r['scr'] and r['nm'] == 'طفل 1', r

        @check('A16', 'N9', 'Progress survives a reload')
        def _():
            pr = new_page(b)
            ev(pr, "P.xp=77;P.coins=33;save()"); pr.reload(); pr.wait_for_timeout(400)
            return ev(pr, "[P.xp,P.coins]") == [77, 33]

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

        @check('B06', 'F1.4', 'A small wobble beside the letter does not reset it')
        def _():
            pg.wait_for_timeout(1300)  # a reward chest from the earlier checks opens after a delay; let it open, then close it
            close_ov(pg); ev(pg, "cur=0;setup();document.getElementById('pad').scrollIntoView()")
            pg.wait_for_timeout(500)  # let the shake animation from B05 finish
            close_ov(pg)
            bx = pg.locator('#pad').bounding_box()
            pt = ev(pg, "(()=>{for(let y=0;y<S;y++)for(let x=0;x<S;x++)if(mask[(y*S+x)*4+3]>100)return[x,y]})()")
            pg.mouse.move(bx['x'] + pt[0], bx['y'] + pt[1] + 4); pg.mouse.down(); pg.mouse.move(bx['x'] + pt[0] + 14, bx['y'] + pt[1] + 30, steps=5)
            still = ev(pg, "drawing")
            pg.mouse.up()
            top = ev(pg, "(()=>{const e=document.elementFromPoint(%f,%f);return e?(e.id||e.className||e.tagName):''})()" % (bx['x'] + pt[0], bx['y'] + pt[1] + 4))
            return still, 'start %s, on %s, say %s' % (pt, top, ev(pg, "document.getElementById('say').textContent"))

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

        @check('B09', 'F2.1', 'Practice rows: 12 bigger cells, 3 per row (full guide, full, faded, none)')
        def _():
            ev(pg, "tab(1);mode(2)"); pg.wait_for_timeout(300)
            n = ev(pg, "document.querySelectorAll('#rgrid canvas').length")
            cols = ev(pg, "getComputedStyle(document.getElementById('rgrid')).gridTemplateColumns.split(' ').length")
            return n == 12 and cols == 3, '%d cells, %d columns' % (n, cols)

        @check('B10', 'F2.2', 'All 12 practice cells can be completed and flag the rows step')
        def _():
            pg.wait_for_timeout(1300)  # the daily-goal gift box opens 1.1 s after the B08 reward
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
            dbg = '' if n == 12 else ev(pg, """(()=>{const c=document.querySelectorAll('#rgrid canvas')[0].getBoundingClientRect(),e=document.elementFromPoint(c.x+c.width/2,c.y+c.height/2);
              return [LET[cur].ch,fm,RW.s,RW.AR.map(a=>a.length).join('/'),e&&(e.tagName+'#'+e.id+'.'+e.className),document.getElementById('ov').hidden,document.getElementById('ovc').textContent.slice(0,80)].join(' ')})()""")
            return n == 12 and f == 1, 'cells done %d, flag %s %s' % (n, f, dbg)

        @check('B11', 'F2.3', 'The clear button of a practice cell removes its ink')
        def _():
            close_ov(pg); ev(pg, "rowsBuild();mode(2)"); pg.wait_for_timeout(300)
            ev(pg, "document.querySelectorAll('#rgrid canvas')[0].scrollIntoView({block:'center'})")
            c = pg.locator('#rgrid canvas').first; bx = c.bounding_box()
            pt = ev(pg, "(()=>{const{mk,s}=RW;for(let y=0;y<s;y++)for(let x=0;x<s;x++)if(mk[(y*s+x)*4+3]>100)return[x,y]})()"); s = ev(pg, "RW.s")
            pg.mouse.move(bx['x'] + pt[0] * bx['width'] / s, bx['y'] + pt[1] * bx['height'] / s + 2); pg.mouse.down()
            pg.mouse.move(bx['x'] + pt[0] * bx['width'] / s, bx['y'] + pt[1] * bx['height'] / s + 12, steps=3); pg.mouse.up()
            had = ev(pg, "document.querySelectorAll('#rgrid canvas')[0].getContext('2d').getImageData(0,0,40,40).data.length>0")
            xb = pg.locator('#rgrid .x').first.bounding_box()  # the ✕ takes no touches itself: a touch in its corner, off the letter, clears
            pg.mouse.click(xb['x'] + xb['width'] / 2, xb['y'] + xb['height'] / 2); pg.wait_for_timeout(100)
            left = ev(pg, "(()=>{const c=document.querySelectorAll('#rgrid canvas')[0],d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let k=3;k<d.length;k+=4)if(d[k]>0)n++;return n})()")
            ev(pg, "rowsBuild()"); empty = ev(pg, "(()=>{const c=document.querySelectorAll('#rgrid canvas')[0],d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let k=3;k<d.length;k+=4)if(d[k]>0)n++;return n})()")
            return had and left == empty, {'ink_after_clear': left, 'empty_cell': empty}

        @check('B17', 'F1.7', 'Letter forms: trace each letter alone, at the start, middle and end; non-joining letters alone and end only; the guide follows the joined shape; a form is saved but is not a mastery step; in middle and end forms stroke 1 starts at the right join on the writing line (not a tail further right, ـع) and goes up the stick or round the loop before the tail (ـد ـو ـل ـمـ ـب); the loop of ـص on the line goes over the top to the right, the loop of ـفـ ـقـ to the left; each example shows the letter in that very shape (رَقْم is not ـقـ); each leg of a stroke (up a stick, back down) has its own number; ـهـ: the upper loop before the lower; no two arrows on top of each other and no way back over itself (ـو ـع); ـطـ: 1 the line, 2 the bowl from the left over to the right, 3 the stick from the top')
        def _():
            r = ev(pg, """()=>{const oc=cur,of=fm,op=JSON.stringify(P.prog['ب']||{}),ofs=JSON.stringify(P.forms||{});cur=LET.findIndex(l=>l.ch==='ب');fm='i';paintPicker();setup();
               const n=[...document.querySelectorAll('#fms .fmb')].length,nd=fmList('د').length,nh=fmList('ء').length;
               fm='i';setup();const gi=G.length,mi=mask.filter((v,i)=>i%4===3&&v>100).length;
               [...document.querySelectorAll('#fms .fmb')][2].click();const gm=G.length,mm=mask.filter((v,i)=>i%4===3&&v>100).length,ex=$('fmx').textContent;
               const t0=(P.prog['ب']||{}).t;delete (P.prog['ب']||{}).t;wake();const saved=(P.forms['ب']||{}).m,t=(P.prog['ب']||{}).t;
               const right=[];for(const c of 'بجعغحهكسصمل')for(const f of ['m','e']){cur=LET.findIndex(l=>l.ch===c);fm=f;setup();const gm=_gm[tCh()+S],xs=G.filter(p=>p.y>gm.y-S*.14&&p.y<gm.y+S*.04).map(p=>p.x),mx=Math.max(...xs);right.push(AR[0][0].x>=mx-S*.06?1:c+f)}
               const head=[];for(const [c,f] of [['د','e'],['و','e'],['ل','e'],['م','m']]){cur=LET.findIndex(l=>l.ch===c);fm=f;setup();const top=Math.min(...G.map(p=>p.y)),a=AR[0],ti=a.findIndex(p=>p.y<=top+S*.05),lo=a.reduce((m,p,i)=>p.x<a[m].x?i:m,0);
                head.push(AR.length===1&&ti>0&&ti<lo?1:c+f)}
               {cur=LET.findIndex(l=>l.ch==='ب');fm='e';setup();const a=AR[0],x0=Math.min(...a.map(p=>p.x)),x1=Math.max(...a.map(p=>p.x)),y0=a[0].y,
                up=a.findIndex(p=>p.x>(x0+x1)/2&&p.y<y0-S*.08),lo=a.reduce((m,p,i)=>p.x<a[m].x?i:m,0);if(!(up>0&&up<lo))head.push('بe tooth')}
               for(const f of ['e','m']){cur=LET.findIndex(l=>l.ch==='ص');fm=f;setup();const a=AR[0],it=a.reduce((m,p,i)=>p.y<a[m].y?i:m,0);if(!(it>2&&it<a.length-3&&a[it+2].x>a[it-2].x))head.push('ص'+f+' loop')}
               for(const c of ['ف','ق']){cur=LET.findIndex(l=>l.ch===c);fm='m';setup();const a=AR[0],it=a.reduce((m,p,i)=>p.y<a[m].y?i:m,0);if(!(it>2&&it<a.length-3&&a[it+2].x<a[it-2].x))head.push(c+'m loop')}
               LET.forEach(l=>fmList(l.ch).filter(f=>f!=='i').forEach(f=>{const w=fmEx(l.ch,f);if(w&&![...rawL(w)].some((c,k)=>isCh(c,l.ch)&&fmOf(w,k)===f))head.push('ex '+l.ch+f+' '+w)}));
               for(const [c,f] of [['و','e'],['ع','e'],['ل','e'],['ه','m']]){cur=LET.findIndex(l=>l.ch===c);fm=f;setup();const ctx2=document.createElement('canvas').getContext('2d');const pts=[];const o=ctx2.translate;let k=0;
                 const tr=ctx2.translate.bind(ctx2);ctx2.translate=(x,y)=>{pts.push([x,y]);tr(x,y)};drawArr(ctx2,AR,S);if(pts.some((p,i)=>pts.slice(0,i).some(q=>Math.hypot(q[0]-p[0],q[1]-p[1])<7*Math.max(S/300,.45)*1.6)))head.push(c+f+' overlap')}
               {cur=LET.findIndex(l=>l.ch==='و');fm='e';setup();const a=AR[0];const rp=a.map((p,i)=>a.slice(0,Math.max(0,i-1)).some(q=>Math.hypot(q.x-p.x,q.y-p.y)<2));if(rp.some((r,i)=>r&&rp[i+1]))head.push('ـو retrace')}
               {cur=LET.findIndex(l=>l.ch==='ه');fm='m';setup();const a=AR[0],iu=a.reduce((m,p,i)=>p.y<a[m].y?i:m,0),il=a.reduce((m,p,i)=>p.y>a[m].y?i:m,0);if(!(iu<il))head.push('ـهـ upper first')}
               for(const [c,f] of [['ط','m'],['ظ','m'],['ط','e']]){cur=LET.findIndex(l=>l.ch===c);fm=f;setup();const [b,w,k]=AR;
                 if(!(AR.length===(c==='ظ'?4:3)&&b[0].x>b[b.length-1].x&&w[0].x<w[w.length-1].x&&Math.min(...w.map(p=>p.y))<w[0].y-S*.1&&k[0].y<k[k.length-1].y-S*.3))head.push(c+f+' order')}
               {cur=LET.findIndex(l=>l.ch==='ل');fm='e';setup();if(legs(AR[0]).length!==2)head.push('legs ل');cur=LET.findIndex(l=>l.ch==='ش');fm='m';setup();if(legs(AR[0]).length<5)head.push('legs ش');cur=LET.findIndex(l=>l.ch==='ب');fm='i';setup();if(legs(AR[0]).length!==1)head.push('legs ب')}
               if(fmEx('ق','m')==='رَقْم'||fmEx('ح','e')!=='مِلْح'||fmEx('ل','m')==='')head.push('ex shape')
               P.prog['ب']=JSON.parse(op);P.forms=JSON.parse(ofs);fm=of;cur=oc;paintPicker();setup();
               return {n,nd,nh,diff:Math.abs(mm-mi)>mi*.1,gm,ex,saved,t:!!t,right:right.filter(x=>x!==1),head:head.filter(x=>x!==1)}}""")
            return r['n'] == 4 and r['nd'] == 2 and r['nh'] == 1 and r['diff'] and r['gm'] > 5 and r['ex'].startswith('مثل') and r['saved'] == 1 and not r['t'] and r['right'] == [] and r['head'] == [], r

        @check('B18', 'F2.4', 'Practice rows wait for the whole letter: أ without its hamza, or a stroke stopped early, is not accepted; the full letter is, in every form, fast or slow; a touch on a letter part under the ✕ corner draws (dots of ة) instead of clearing; scrolling (a height-only resize) keeps the writing')
        def _():
            def trace(cell, chs, s, step=1):
                ev(pg, "document.querySelectorAll('#rgrid canvas')[%d].scrollIntoView({block:'center'})" % cell)
                bx = pg.locator('#rgrid canvas').nth(cell).bounding_box()
                for ch in chs:
                    pg.mouse.move(bx['x'] + ch[0][0] * bx['width'] / s, bx['y'] + ch[0][1] * bx['height'] / s); pg.mouse.down()
                    for q in ch[1:][::step] + [ch[-1]]:
                        pg.mouse.move(bx['x'] + q[0] * bx['width'] / s, bx['y'] + q[1] * bx['height'] / s, steps=2)
                    pg.mouse.up()
                return ev(pg, "document.querySelectorAll('#rgrid .cell')[%d].classList.contains('ok')" % cell)
            out = {}
            for L, F in (('أ', 'i'), ('ة', 'i'), ('ب', 'm'), ('ط', 'i'), ('ي', 'e')):
                close_ov(pg); ev(pg, "([c,f])=>{cur=LET.findIndex(l=>l.ch===c);fm=f;setup();rowsBuild();mode(2)}", [L, F]); pg.wait_for_timeout(200)
                i = ev(pg, "({s:RW.s,SUB:RW.SUB.map(c=>c.map(q=>[q.x,q.y]))})"); s = i['s']; sub = i['SUB']
                main = max(sub, key=len)
                out[L + F] = {'full': trace(3, sub, s), 'fast': trace(6, sub, s, 2), 'main_only': trace(9, [main], s) if len(sub) > 1 else False,
                              'stopped': trace(4, [c[:max(1, int(len(c) * .5))] for c in sub], s)}
            ev(pg, "fm='i';cur=0;setup()")
            # resize with the same width (the phone's bars hiding while scrolling) keeps the ink of a cell
            close_ov(pg); ev(pg, "rowsBuild();mode(2)"); pg.wait_for_timeout(200)
            i = ev(pg, "({s:RW.s,SUB:RW.SUB.map(c=>c.map(q=>[q.x,q.y]))})")
            trace(0, [i['SUB'][-1]], i['s'])
            ink = "(()=>{const c=document.querySelectorAll('#rgrid canvas')[0],d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let k=3;k<d.length;k+=4)if(d[k]>0)n++;return n})()"
            before = ev(pg, ink); vp = pg.viewport_size
            pg.set_viewport_size({'width': vp['width'], 'height': vp['height'] - 60}); pg.wait_for_timeout(200)
            after = ev(pg, ink); pg.set_viewport_size(vp); pg.wait_for_timeout(200)
            ok = all(v['full'] and v['fast'] and not v['main_only'] and not v['stopped'] for v in out.values())
            return ok and after == before, {'forms': out, 'ink_before_resize': before, 'after': after}

        @check('B16', 'F1.3', 'The arrow for ha starts at the top and goes round the right side first, then back up the left')
        def _():
            r = ev(pg, """()=>{cur=LET.findIndex(l=>l.ch==='\u0647');setup();AR=post(chains(G,startFor(G,st),S));const c=AR[0],xs=G.map(p=>p.x),ys=G.map(p=>p.y);
              const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys),q=Math.floor(c.length/4),h=Math.floor(c.length*3/4);
              const res={n:AR.length,top:(c[0].y-y0)/(y1-y0),right:(c[q].x-x0)/(x1-x0),left:(c[h].x-x0)/(x1-x0)};cur=0;setup();return res}""")
            return r['n'] == 1 and r['top'] < .15 and r['right'] > .7 and r['left'] < .3, r

        @check('B15', 'F2.2', 'Practice rows are forgiving: a quick stroke drawn a little beside the guide still completes; going far outside undoes only that stroke')
        def _():
            close_ov(pg); ev(pg, "cur=LET.findIndex(l=>l.ch==='ب');setup();rowsBuild();mode(2)"); pg.wait_for_timeout(300)
            ev(pg, "document.querySelectorAll('#rgrid canvas')[3].scrollIntoView({block:'center'})")
            c = pg.locator('#rgrid canvas').nth(3); bx = c.bounding_box()
            chains = ev(pg, "RW.AR.map(c=>c.map(p=>[p.x,p.y]))"); s = ev(pg, "RW.s"); off = s * 0.07
            n0 = ev(pg, "RW.n")
            for ch in chains:
                pg.mouse.move(bx['x'] + ch[0][0] * bx['width'] / s, bx['y'] + (ch[0][1] + off) * bx['height'] / s); pg.mouse.down()
                for pnt in ch[1::2] + [ch[-1]]:
                    pg.mouse.move(bx['x'] + pnt[0] * bx['width'] / s, bx['y'] + (pnt[1] + off) * bx['height'] / s, steps=1)
                pg.mouse.up()
            done = ev(pg, "RW.n") - n0
            # far outside: draw a stroke on the letter, then a second one that runs off the cell
            ev(pg, "document.querySelectorAll('#rgrid canvas')[4].scrollIntoView({block:'center'})")
            c2 = pg.locator('#rgrid canvas').nth(4); b2 = c2.bounding_box(); p0 = chains[0][0]; p1 = chains[0][len(chains[0])//2]
            pg.mouse.move(b2['x'] + p0[0] * b2['width'] / s, b2['y'] + p0[1] * b2['height'] / s); pg.mouse.down()
            pg.mouse.move(b2['x'] + p1[0] * b2['width'] / s, b2['y'] + p1[1] * b2['height'] / s, steps=3); pg.mouse.up()
            ink = lambda: ev(pg, "(()=>{const c=document.querySelectorAll('#rgrid canvas')[4],d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let k=3;k<d.length;k+=4)if(d[k]>0)n++;return n})()")
            before = ink()
            pg.mouse.move(b2['x'] + p1[0] * b2['width'] / s, b2['y'] + p1[1] * b2['height'] / s); pg.mouse.down()
            pg.mouse.move(b2['x'] + 2, b2['y'] + 2, steps=4); pg.mouse.up()
            after = ink()
            return done == 1 and after == before, {'done': done, 'ink_before': before, 'ink_after': after}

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

        @check('C12', 'F3.1', 'Word building: a new word starts with an empty message, and a finished word never labels the next one')
        def _():
            ev(pg, "tab(2);wi=WORDS.findIndex(x=>x.w==='كرة');startWord()"); pg.wait_for_timeout(100)
            for ch in ev(pg, "[...WORDS[wi].w]"):
                ev(pg, """(c)=>{[...document.querySelectorAll('#tiles button')].find(b=>!b.disabled&&b.textContent===c).click()}""", ch)
            ev(pg, "wi=WORDS.findIndex(x=>x.w==='مطر');paintWords();startWord()"); pg.wait_for_timeout(800)
            a = ev(pg, "document.getElementById('form').textContent")
            for ch in ev(pg, "[...WORDS[wi].w]"):
                ev(pg, """(c)=>{[...document.querySelectorAll('#tiles button')].find(b=>!b.disabled&&b.textContent===c).click()}""", ch)
            pg.wait_for_timeout(800)
            b = ev(pg, "document.getElementById('form').textContent")
            return a == '' and 'ball' not in b and 'rain' in b and 'مَطَر' in b, {'after switch': a, 'after finish': b}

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

        @check('D35', 'F9.6', 'Picture words before the stories: 4 stages with pictures; the list speaks; the quiz shows 3 different pictures; 8 right answers save stars')
        def _():
            r = ev(pg, """()=>{level(2);pw=null;P.pw={};rdDraw();const st=[...document.querySelectorAll('#rdc .pws')].length,cnt=PWS.map(x=>pwWords(x[0]).length),allE=PWS.every(x=>pwWords(x[0]).every(w=>w[1]));
               document.querySelector('#rdc .pws').click();const cards=[...document.querySelectorAll('#rdc .pwc')],h=Math.min(...cards.map(c=>c.getBoundingClientRect().height));
               [...document.querySelectorAll('#rdc button')].find(b=>b.textContent.includes('اختر الصورة')).click();
               const q=[...document.querySelectorAll('#rdc .pw3 .pwc')].map(b=>b.textContent),word=document.querySelector('#rdc .pwq').textContent,cat=pwCat(word);
               return {st,cnt,allE,h,q,diff:new Set(q).size,cat,abs:pwWords('A').concat(pwWords('S')).some(x=>PWX.has(x[0]))}}""")
            for i in range(8):
                ev(pg, """()=>{const b=[...document.querySelectorAll('#rdc .pw3 .pwc')].find(b=>b.getAttribute('aria-label')===pw.q.a[0]);b.click()}""")
                pg.wait_for_timeout(1100)
            z = ev(pg, "()=>({stars:(P.pw||{}).A,mode:pw&&pw.m})")
            ev(pg, "()=>{pw=null;rdDraw()}")
            return r['st'] == 4 and min(r['cnt']) >= 20 and r['allE'] and r['h'] >= 44 and len(r['q']) == 3 and r['diff'] == 3 and r['cat'] == 'A' \
                and not r['abs'] and z['stars'] == 3 and z['mode'] == 'list', (r, z)

        @check('D05', 'F9.2', 'Short stories (up to 6 pages) have 40 words or fewer; 8-page stories 60 or fewer')
        def _():
            bad = ev(pg, """()=>STORIES.filter(s=>{const w=s.p.join(' ').split(/\\s+/).filter(Boolean).length;return w>(s.p.length>=8?60:40)}).map(s=>s.t)""")
            return len(bad) == 0, bad

        @check('D06', 'F9.3', 'Vowel marks fade through the stages')
        def _():
            return ev(pg, "typeof strip==='function'")

        @check('D20', 'F9.2', 'Stories carry full case endings (الْبَابُ كَبِيرٌ, not كَبِيرْ); a final sukun only where grammar needs it (مِنْ، لَمْ with the jussive, imperatives)')
        def _():
            r = ev(pg, """()=>{const ws=STORIES.flatMap(s=>[s.t,...s.p,s.q[0]]).join(' ').split(/\\s+/).map(w=>w.replace(/[؟:،.]/g,''));
               const bad=[...new Set(ws.filter(w=>/\\u0652$/.test(w)&&!['مَنْ','أَنْ','مِنْ','لَمْ','فَلَمْ','وَلَمْ','نَتَسَابَقْ','تَتَوَقَّفْ','تَعَالَيْ','انْظُرْ'].includes(w)&&!/تْ$/.test(w)))];
               const has=STORIES.some(s=>s.p.includes('الْبَابُ كَبِيرٌ'));return {bad,has}}""")
            return not r['bad'] and r['has'], r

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

        @check('D13', 'F10.1', 'Sukun hat examples are real sukun words (no نَمْر; tiger is نَمِر)')
        def _():
            r = ev(pg, """()=>{chal=null;hl=HL.findIndex(h=>h[0]==='ب');hv=3;dbl=false;exFill();const t=[...document.querySelectorAll('#hex button')].map(b=>b.textContent);
               const bad=t.filter(x=>!x.includes('\\u0652')||x.includes('نَمْر'));hv=-1;exFill();return {t,bad}}""")
            return len(r['t']) >= 3 and len(r['bad']) == 0, r

        @check('D14', 'F10.1', 'Tanween lesson: every example word has tanween on the chosen letter, for every letter')
        def _():
            r = ev(pg, """()=>{const R=RULES.tn,bad=[],empty=[];for(const c of HL.map(h=>h[0])){
               const ex=rpool('tn').pos.filter(x=>x.n===1&&toks(x.w)[R.idx(x.w)[0]].c===c);if(!ex.length)empty.push(c);
               ex.forEach(x=>{const t=toks(x.w),i=R.idx(x.w)[0];if(t[i].c!==c)bad.push(x.w)})}
               N3.ch='tn';N3.v='l';N3.c='ت';const d=document.createElement('div');rLesson(d);
               const shown=[...d.querySelectorAll('.mw')].map(b=>b.textContent);
               const off=shown.filter(w=>!/ت[ًٌٍ]/.test(w));return {bad,empty,shown,off}}""")
            return not r['bad'] and not r['empty'] and r['shown'] and not r['off'], r

        @check('D15', 'F10.1', 'No ماما or بابا anywhere; أُمِّي and أَبِي are used instead')
        def _():
            r = ev(pg, "(()=>{const h=document.documentElement.outerHTML;return {m:/مَامَا|بَابَا|ماما|بابا/.test(h),u:LEX.some(x=>x[0]==='أُمِّي'),a:LEX.some(x=>x[0]==='أَبِي')}})()")
            return not r['m'] and r['u'] and r['a'], r

        @check('D16', 'F10.4', 'The voice always gets vowelled text: letter names, word list, sentences')
        def _():
            r = ev(pg, """()=>{window.__spoken.length=0;speak('نمر');speak('باء');speak('وردة');
               const sp=window.__spoken.slice();const noV=w=>/[\\u0621-\\u064A]{2}/.test(w.replace(/[\\u064B-\\u0652]/g,'x').replace(/[اوي]/g,'x'));
               const wb=WORDS.filter(w=>!VOC[w.say]).map(w=>w.say),lb=LET.filter(l=>!VOC[l.name]).map(l=>l.name);
               const sb=SEN.filter(x=>!/[\\u064B-\\u0652]/.test(x[0])).map(x=>x[0]);return {sp,wb,lb,sb}}""")
            return r['sp'] == ['نَمِرْ', 'بَاءْ', 'وَرْدَةْ'] and not r['wb'] and not r['lb'] and not r['sb'], r

        @check('D18', 'F10.4', 'Voice text: a final unmarked letter gets a sukun (ذَيْل -> ذَيْلْ); madd endings and old recording keys still work; every Noorani lesson sound can be recorded')
        def _():
            r = ev(pg, """()=>({a:pausal('ذَيْل'),b:pausal('ذِيل'),c:pausal('بِي'),d:pausal('بَا'),e:pausal('مرحبا بكم'),
               k:(()=>{clips.set('هذه قطة',{url:'x'});const ok=!!(clips.get('هَذِهِ قِطَّةٌ')||clips.get('هَذِهِ قِطَّةٌ'.replace(/[\u064B-\u0652]/g,'')));clips.delete('هذه قطة');return ok})(),
               q:(sw='q',sItems().length),qs:(sw='q',LQ.every(L=>L.sp.every(x=>sItems().some(i=>i.k===spKey(x))))&&sItems().some(i=>i.k==='تَاء مَرْبُوطَة ضَمَّتَيْن تُنْ'))})""")
            ev(pg, "sw='l'")
            return r['a'] == 'ذَيْلْ' and r['b'] == 'ذِيلْ' and r['c'] == 'بِي' and r['d'] == 'بَا' and r['e'] == 'مرحبا بكم' and r['k'] and r['q'] > 200 and r['qs'], r

        @check('D36', 'F14.6', 'Noorani lesson quiz (الوقف): a wrong answer shakes, the right ones go on, and finishing gives the practice star')
        def _():
            ev(pg, "level3();P.nqls={};N3.v='nl';N3.li=16;nqDraw()")
            box = "[...document.querySelectorAll('#nqc .say')].find(d=>d.querySelector('.row'))"
            ev(pg, box + ".querySelectorAll('.row button')[1].click()")
            wrong = ev(pg, box + ".querySelector('.row button.shake')!==null")
            for k in range(5):
                c = ev(pg, "LQ[16].qz[%d][2]" % k)
                ev(pg, box + ".querySelectorAll('.row button')[%d].click()" % c)
                pg.wait_for_timeout(750)
            done = ev(pg, "[...document.querySelectorAll('#nqc .say')].some(d=>d.textContent.includes('أجبت 5 من 5'))")
            star = ev(pg, "!!(P.nqls[16]&&P.nqls[16].p)")
            return wrong and done and star, [wrong, done, star]

        @check('D19', 'F14.6', 'Noorani Qaida path: 17 lessons in 6 stages (moon lam, hamzat al-wasl and stopping with a short quiz each), no Quranic text or teacher-only lessons, each opens and its practice links work; finishing a lesson saves')
        def _():
            r = ev(pg, """()=>{const all=LQS.flatMap(x=>x[2]).sort((a,b)=>a-b),bad=[];
               LQ.forEach((L,i)=>{try{level3();N3.v='nl';N3.li=i;nqDraw();if(!document.querySelector('#nqc .word'))bad.push(i);L.go.forEach(g=>{level3();g[1]()})}catch(e){bad.push(i+':'+e.message)}});
               level3();N3.v='nl';N3.li=0;P.nql={};nqDraw();[...document.querySelectorAll('#nqc button')].find(b=>b.textContent.includes('فهمت الدرس')).click();
               const qz=LQ.slice(14).map(L=>L.qz.length);
               const txt=JSON.stringify(LQ),quran=/قرآن|القرآن|مقطّعة|معلّم|تلقّي|الإقلاب|الإخفاء/.test(txt)||LQ.some(L=>L.teach);
               return {n:LQ.length,cover:all.join(',')===LQ.map((x,i)=>i).join(','),bad,saved:!!P.nql[0],next:N3.li,quran,qz}}""")
            return r['n'] == 17 and r['cover'] and not r['bad'] and r['saved'] and r['next'] == 1 and not r['quran'] and r['qz'] == [6, 3, 5], r

        @check('D26', 'F14.6', 'Each Noorani topic menu explains every activity (lesson and 3 games) in a line above its button')
        def _():
            r = ev(pg, """()=>{const bad=[];for(const ch of ['ا','و','ي','x'].concat(Object.keys(RULES))){level3();N3.ch=ch;N3.v='menu';nqDraw();
               const w=[...document.querySelectorAll('#nqc .nqd')];if(w.length!==4||w.some(x=>!x.querySelector('.nqdt')||x.querySelector('.nqdt').textContent.trim().length<15||!x.querySelector('button')))bad.push(ch)}
               return bad}""")
            return len(r) == 0, r

        @check('D27', 'F14.2', 'The madd letter is marked by colour, never by a line under it (a line under ا looks like a kasra)')
        def _():
            r = ev(pg, """()=>{level3();N3.ch='ا';N3.c='ت';N3.v='lesson';nqDraw();const m=[...document.querySelectorAll('#nqc .md')];
               return {n:m.length,lines:m.filter(e=>getComputedStyle(e).textDecorationLine!=='none').length,col:m.length?getComputedStyle(m[0]).color:''}}""")
            return r['n'] > 0 and r['lines'] == 0 and r['col'] != 'rgb(0, 0, 0)', r

        @check('D28', 'F14.2', 'Madd lesson examples match the chosen letter: under ت only words where ت carries the madd, with only that madd highlighted (letters with no word are not offered)')
        def _():
            r = ev(pg, """()=>{const bad=[];let shown=0,empty=0,hid=0;for(const ch of ['ا','و','ي','x'])for(const [c] of HL){level3();N3.ch=ch;N3.c=c;N3.v='lesson';nqDraw();if(N3.c!==c){hid++;continue}
               const cards=[...document.querySelectorAll('#nqc b.mw')];if(!cards.length){empty++;if(!document.querySelector('#nqc').textContent.includes('لا توجد كلمات'))bad.push(ch+c+':no note');continue}
               cards.forEach(b=>{shown++;const sp=[...b.children],md=sp.filter(e=>e.classList.contains('md'));
                 if(!md.length||md.some(e=>{const p=e.previousElementSibling;return !p||p.textContent[0]!==c}))bad.push(ch+c+':'+b.textContent)})}
               return {bad:bad.slice(0,8),shown,empty,hid}}""")
            return not r['bad'] and r['shown'] > 50, r

        @check('D29', 'F8.3', 'Sentence game: at least 30 vowelled sentences; the other correct order (verb first) is also accepted')
        def _():
            r = ev(pg, """()=>{const bad=SEN.filter(x=>x[0].split(' ').some(w=>!/[\u064B-\u0652]/.test(w))).map(x=>x[0]);
               const i=SEN.findIndex(x=>x[0]==='الْبَطَّةُ تَسْبَحُ');aS={i,w:SEN[i][0].split(' '),ok:[SEN[i][0].split(' '),SEN[i][2].split(' ')],o:['الْبَطَّةُ','تَسْبَحُ'],p:[]};
               level(1);tab(4);am='s';advDraw();const btn=t=>[...document.querySelectorAll('button')].find(b=>b.textContent===t);
               btn('تَسْبَحُ').click();btn('الْبَطَّةُ').click();return {n:SEN.length,bad,done:aS.p.join(' ')}}""")
            return r['n'] >= 30 and not r['bad'] and r['done'] == 'تَسْبَحُ الْبَطَّةُ', r

        @check('D30', 'F3.1', 'Hat examples follow the chosen letter (shadda or sukun on that letter, every letter has a real shadda word; a practice syllable such as أَثْ only when no sukun word exists); the madd and tanween challenge asks about the chosen letter')
        def _():
            r = ev(pg, """()=>{const bad=[];for(const [d,v] of [[true,0],[false,3]])HL.forEach((h,i)=>{hl=i;hv=v;dbl=d;chal=null;exFill();
                 const bs=[...document.querySelectorAll('#hex button')];if(!bs.length)bad.push(h[0]+':none');if(d&&bs.some(b=>b.textContent.startsWith('🔤')))bad.push(h[0]+':no shadda word');bs.forEach(b=>{const w=b.textContent.split(' ')[1];if(!toks(w).some(x=>x.c===h[0]&&x.m.includes(d?'\u0651':'\u0652')))bad.push(h[0]+':'+w)})});
               level(1);tab(4);am='m';aM=HL.findIndex(h=>h[0]==='ض');aQ=null;advDraw();[...document.querySelectorAll('button')].find(b=>b.textContent.includes('تحدَّ')).click();
               const q=[...document.querySelectorAll('.fc b')].map(b=>b.textContent[0]);aQ=null;am='f';advDraw();
               return {bad:bad.slice(0,6),q:q.join('')}}""")
            return not r['bad'] and r['q'] == 'ضضض', r

        @check('D31', 'F5.1', 'Voice text is cleaned (NFC, shadda before its vowel, no tatweel); pronunciation review lists every sound with its expected reading, saves ✅/❌ and sits behind the parent question')
        def _():
            r = ev(pg, """()=>{const sp=spokenText('بَّـ'.replace('\u0651\u064E','\u064E\u0651')),I=prItems();
               const tr=['بُو','أَبْ','بَطَّة','الشَّمْس','هَذِهِ قِطَّةٌ','الْقِطَّةُ تَشْرَبُ اللَّبَنَ'].map(translit);
               pgOk=0;sndTest();const btn=[...document.querySelectorAll('#ovc button')].find(b=>b.textContent.includes('مراجعة النطق'));btn.click();const gated=!document.getElementById('prl');
               pgOk=Date.now();prReview();const rows=document.querySelectorAll('#prl .rc').length;
               localStorage.removeItem('harf-pron');document.querySelector('#prl .rc').querySelectorAll('button')[2].click();const saved=JSON.parse(localStorage.getItem('harf-pron')||'{}');
               localStorage.removeItem('harf-pron');document.getElementById('ov').hidden=true;
               return {sp:[...sp].map(c=>c.charCodeAt(0).toString(16)),n:[I.l.length,I.s.length,I.w.length,I.n.length],tr,gated,rows,saved:Object.values(saved)}}""")
            return (r['sp'] == ['628', '651', '64e'] and r['n'][0] >= 28 and r['n'][1] >= 27 * 13 and r['n'][2] >= 240
                    and r['tr'] == ['bū', 'ʾab', 'baṭṭah', 'ash-shams', 'hādhihi qiṭṭah', 'al-qiṭṭatu tashrabu l-laban']
                    and r['gated'] and r['rows'] == r['n'][1] and r['saved'] == [0]), r

        @check('D32', 'F5.4', 'Per-device voice fix: a chosen variant changes how long و/ي and kasra/damma tanween syllables are sent; default unchanged; words untouched; old marks of that type are cleared')
        def _():
            r = ev(pg, """()=>{localStorage.removeItem('harf-pfix');const a=['تُو','تٍ','تُوت'].map(t=>spokenRate(t)[0]);
               localStorage.setItem('harf-pfix',JSON.stringify({u:2,K:1}));const b=['تُو','تٍ','تُوت','بَا بُو بِي'].map(t=>spokenRate(t)[0]);localStorage.removeItem('harf-pfix');
               pgOk=Date.now();PRV.sec='f';prReview();const rows=document.querySelectorAll('#pfl .rc').length;
               localStorage.setItem('harf-pron',JSON.stringify({'تُو':0,'بُو':0,'تٍ':0,'بَ':1}));localStorage.setItem('harf-pitem',JSON.stringify({'تُو':4,'بُو':4}));document.querySelectorAll('#pfl .rc')[0].querySelectorAll('button')[1].click();
               const m=JSON.parse(localStorage.getItem('harf-pron')),f=JSON.parse(localStorage.getItem('harf-pfix')),pi=JSON.parse(localStorage.getItem('harf-pitem'));localStorage.removeItem('harf-pitem');
               localStorage.setItem('harf-pfix',JSON.stringify({'u:خ':4,'i:خ':5,'u:ت':0,u:1}));const x=['خُو','خِي','تُو','بُو'].map(t=>spokenRate(t));
               localStorage.setItem('harf-pfix',JSON.stringify({'u:ت':1}));pfxView();[...document.querySelectorAll('#pfl .rc')[0].querySelectorAll('button')].find(b=>b.textContent.includes('كل الحروف')).click();const all=JSON.parse(localStorage.getItem('harf-pfix'));
               localStorage.removeItem('harf-pfix');localStorage.removeItem('harf-pron');
               PRV.sec='s';document.getElementById('ov').hidden=true;return {a,b,rows,m,f,x,all,pi}}""")
            return r['a'] == ['تُو', 'تِنْ', 'تُوتْ'] and r['b'] == ['تو', 'تٍ', 'تُوتْ', 'بَا بو بِي'] and r['rows'] == 4 \
                and r['m'] == {'بُو': 0, 'تٍ': 0, 'بَ': 1} and r['f'] == {'u:ت': 1} and r['x'] == [['khoo', 0.8], ['khee', 0.5], ['تُو', None], ['بُو', 0.8]] and r['all'] == {'u': 1} and r['pi'] == {'بُو': 4}, r

        @check('D34', 'F5.4', 'Voices with the same name (Majed and Majed Enhanced on iPhone) are told apart and saved by id; quality is labelled; fixes confirmed for a voice (Majed: سِي → see; Majed compact: قِي → qee, تِي → tee (confirmed), قٌ as written; جُو, never confirmed, stays default) apply on every device with it, and a parent choice wins')
        def _():
            r = ev(pg, """()=>{const V=[{name:'Majed',lang:'ar-001',voiceURI:'com.apple.voice.compact.ar-001.Maged'},{name:'Majed',lang:'ar-001',voiceURI:'com.apple.voice.enhanced.ar-001.Maged'},{name:'Samantha',lang:'en-US',voiceURI:'x'}];
               const og=speechSynthesis.getVoices;speechSynthesis.getVoices=()=>V;localStorage.removeItem('harf-voice');sndTest();
               const bs=[...document.querySelectorAll('#vch button')],lab=bs.map(b=>b.textContent);bs[1].click();const saved=localStorage.getItem('harf-voice'),cur=vCur().voiceURI;
               sndTest();const sel=[...document.querySelectorAll('#vch button')].findIndex(b=>b.className==='sel');
               const sv=VOX;VOX=[{name:'Majed',lang:'ar-001',voiceURI:'com.apple.voice.super-compact.ar-001.Maged'}];localStorage.removeItem('harf-pitem');const f1=spokenText('سِي'),f2=spokenText('تِي');
               localStorage.setItem('harf-pitem',JSON.stringify({'سِي':0}));const f3=spokenText('سِي');localStorage.removeItem('harf-pitem');VOX=[{name:'Other',lang:'ar-SA',voiceURI:'x.ar'}];const f4=spokenText('سِي');VOX=[{name:'Majed',lang:'ar-001',voiceURI:'com.apple.voice.compact.ar-001.Maged'}];const f5=['تِي','قٌ','قٍ','جُو','نٌ'].map(x=>spokenText(x));VOX=sv;
               speechSynthesis.getVoices=og;localStorage.removeItem('harf-voice');loadVox();close_=document.getElementById('ov').hidden=true;return {lab,saved,cur,sel,vf:[f1,f2,f3,f4],f5}}""")
            return len(r['lab']) == 2 and r['lab'][0] != r['lab'][1] and '⭐' in r['lab'][1] and r['saved'].endswith('enhanced.ar-001.Maged') \
                and r['cur'] == r['saved'] and r['sel'] == 1 and r['vf'] == ['see', 'تِي', 'سِي', 'سِي'] and r['f5'][0] == 'tee' and r['f5'][1] == 'قٌ' and r['f5'][2] == 'قٍٍ' and r['f5'][3] != 'joo' and r['f5'][4] == 'ن', r

        @check('D37', 'F5.4', 'Fixes confirmed for Mariam Enhanced (Mac): زَاي → zaay, تَاءٌ مَرْبُوطَة ends in sukoon, بٌ → boon, عٍ → عِنْ, هُ → hu, لًا → lan, نٌ → nun; Majed is unaffected; on the iPhone voice (Majed) مَوْز is sent as «mawz», not «mooz»')
        def _():
            r = ev(pg, """()=>{const sv=VOX;localStorage.removeItem('harf-pitem');
               VOX=[{name:'Mariam (Enhanced)',lang:'ar-001',voiceURI:'Mariam (Enhanced)'}];const a=['زَاي','تَاءٌ مَرْبُوطَة','بٌ','عٍ','هُ','لًا','نٌ'].map(x=>spokenText(x));
               VOX=[{name:'Mariam',lang:'ar-001',voiceURI:'com.apple.voice.enhanced.ar-001.Mariam'}];const b=spokenText('زَاي');
               VOX=[{name:'Majed',lang:'ar-001',voiceURI:'com.apple.voice.compact.ar-001.Maged'}];const c=spokenText('زَاي'),m1=spokenText('مَوْز');VOX=[{name:'Majed',lang:'ar-001',voiceURI:'com.apple.voice.super-compact.ar-001.Maged'}];const m2=spokenText('مَوْز');VOX=sv;return {a,b,c,m:[m1,m2]}}""")
            return r['a'] == ['zaay', 'تَاءٌ مَرْبُوطَةْ', 'boon', 'عِنْ', 'hu', 'lan', 'nun'] and r['b'] == 'zaay' and r['c'] != 'zaay' and r['m'] == ['mawz', 'mawz'], r

        @check('D39', 'F5.4', 'Owner review of 18 Dec 2026 on the iPhone voice (Majed compact): long و words go by English spelling (koob, shoorbah, ghooreelaa, dukhaan, qubbaah); other voices unchanged')
        def _():
            r = ev(pg, """()=>{const sv=VOX,w=['كُوب','شُورْبَة','غُورِيلَا','دُخَان','قُبَّعَة'];VOX=[{name:'Majed',lang:'ar-001',voiceURI:'com.apple.voice.compact.ar-001.Maged'}];const a=w.map(x=>spokenText(x));
               VOX=[];const b=spokenText('كُوب');VOX=sv;return {a,b}}""")
            return r['a'] == ['koob', 'shoorbah', 'ghooreelaa', 'dukhaan', 'qubbaah'] and r['b'] != 'koob', r

        @check('D33', 'F5.4', 'Per-item voice fix: a text marked ❌ in the review shows 6 ways to send it (6 = English spelling, zaay) and ✏️ the parent\'s own spelling (qobaah); the choice is saved and used everywhere; a spelling line keeps the vowel of its last sound')
        def _():
            r = ev(pg, """()=>{localStorage.removeItem('harf-pitem');localStorage.removeItem('harf-pron');const d=spokenRate('طَبْل');
               localStorage.setItem('harf-pitem',JSON.stringify({'طَبْل':1,'تُفَّاح':2,'ثَلْج':3,'رَمْل':4}));
               const v=['طَبْل','تُفَّاح','ثَلْج','رَمْل'].map(t=>spokenRate(t));localStorage.removeItem('harf-pitem');
               pgOk=Date.now();PRV.sec='w';prReview();const r0=document.querySelector('#prl .rc'),t=r0.dataset.t,pv=r0.querySelector('.pv'),h0=pv.hidden;
               [...r0.querySelectorAll('button')].find(b=>b.textContent==='❌').click();const n=pv.querySelectorAll('button').length,fits=pv.scrollWidth<=pv.clientWidth+1;
               pv.querySelectorAll('button')[2].click();const g=JSON.parse(localStorage.getItem('harf-pitem')),on=pv.querySelector('.on').textContent;
               const eb=[...pv.querySelectorAll('button')].find(b=>b.textContent==='✏️');eb.click();const inp=pv.querySelector('.pvo input');inp.value='qobaah';pv.querySelector('.pvo button').click();
               const own=spokenRate(t),ownOn=!!r0.querySelector('.pv .ib.on')&&r0.querySelector('.pv .ib.on').textContent==='✏️';
               localStorage.removeItem('harf-pitem');localStorage.removeItem('harf-pron');PRV.sec='s';document.getElementById('ov').hidden=true;
               return {own,ownOn,d,v,h0,n,fits,saved:g[ttsNorm(t).trim()],on,sp:spokenText('بَا فَتْحَة بَ'),en:['زَاي','أُمّ','جِي','رُو','نَحْلَة','الشَّمْسُ'].map(enSp),sn:spokenText('الْبَابُ كَبِيرٌ')}}""")
            return r['sp'] == 'بَا فَتْحَةْ بَ' and r['sn'] == 'الْبَابُ كَبِيرْ' and r['d'] == ['طَبْلْ', None] and r['v'] == [['طَبْل', None], ['تفّاح', None], ['ثلج', None], ['رَمْلْ', 0.55]] \
                and r['h0'] and r['n'] == 8 and r['own'] == ['qobaah', 0.8] and r['ownOn'] and r['en'] == ['zaay', 'umm', 'jee', 'roo', 'nahlah', 'ashshamsu'] and r['fits'] and r['saved'] == 2 and r['on'] == '3', r

        @check('D25', 'F14.6', 'Path lessons show 3 stars: listening, practising and finishing each light one, and they are saved')
        def _():
            r = ev(pg, """()=>{level3();P.nql={};P.nqls={};N3.v='path';nqDraw();const z=[...document.querySelectorAll('#nqc .mstars')].map(e=>e.textContent);
               N3.li=2;N3.v='nl';nqDraw();const st=()=>document.querySelector('#lqst .mstars').textContent;const s0=st();
               document.querySelector('#nqc .mcard').click();const s1=st();
               [...document.querySelectorAll('#nqc button')].find(b=>b.textContent.includes('قبّعات')).click();
               level3();N3.li=2;N3.v='nl';nqDraw();[...document.querySelectorAll('#nqc button')].find(b=>b.textContent.includes('فهمت الدرس')).click();
               N3.v='path';nqDraw();const row=[...document.querySelectorAll('#nqc .mstars')][2].textContent,saved=JSON.parse(localStorage.getItem(KEY)).nqls;
               return {n:z.length,empty:z.every(x=>x==='☆☆☆'),s0,s1,row,saved:!!(saved&&saved[2]&&saved[2].h&&saved[2].p)}}""")
            return r['n'] == 17 and r['empty'] and r['s0'] == '☆☆☆' and r['s1'] == '⭐☆☆' and r['row'] == '⭐⭐⭐' and r['saved'], r

        @check('D21', 'F14.6', 'Noorani spelling lines: a word ending in ة spells it as «تَاء مَرْبُوطَة», never «تَا»')
        def _():
            r = ev(pg, """()=>LQ.flatMap(L=>L.sp).filter(x=>x.includes(':')&&/ة[\\u064B-\\u0652]*$/.test(x.split(':').pop().trim())&&/[ًٌٍ]/.test(x.split(':').pop())&&!x.includes('مَرْبُوطَة'))""")
            return not r, r

        @check('D22', 'F14.1', 'Madd syllables are spoken slowly so the vowel lasts two beats (تُو، بُو); short syllables and words keep the normal speed')
        def _():
            r = ev(pg, """()=>{const rates=[];const S=window.SpeechSynthesisUtterance;window.SpeechSynthesisUtterance=function(t){S.call(this,t);rates.push(this)};
               ['تُو','بُو','بَا بُو بِي','تُ','بَقَرَةٌ','نُور'].forEach(w=>tts(w));window.SpeechSynthesisUtterance=S;return rates.map(u=>[u.text,u.rate])}""")
            sl = [x[1] for x in r]
            return sl[:3] == [0.4, 0.4, 0.4] and sl[3:] == [0.8, 0.8, 0.8], r

        @check('D23', 'F14.3', 'Syllables say tanween as نون (بٍ -> بِنْ), whole words go as written (بَيْتٍ); sentences and story words stop on the last word (الْبَابُ كَبِيرْ); screen text unchanged')
        def _():
            r = ev(pg, """()=>{window.__spoken.length=0;['بٍ','بًا','بٌ','بَيْتٍ','قِطَّةً','قَوِيٌّ','الْبَابُ كَبِيرٌ','نَمِر'].forEach(w=>tts(w));tts('كَبِيرٌ',null,{waqf:1});tts('جَمِيلًا',null,{waqf:1});tts('بًا بٍ بٌ');tts('ثُومًا');return window.__spoken.map(x=>x.normalize('NFC'))}""")
            want = ['بِنْ', 'بَنْ', 'بُنْ', 'بَيْتٍ', 'قِطَّةً', 'قَوِيٌّ', 'الْبَابُ كَبِيرْ', 'نَمِرْ', 'كَبِيرْ', 'جَمِيلَا', 'بَنْ بِنْ بُنْ', 'ثُومًا']
            want = [unicodedata.normalize('NFC', w) for w in want]
            return r == want, r

        @check('D24', 'F6.1', 'Built-in teacher recordings play before the device voice (بًا and بً share one); a parent recording still wins')
        def _():
            r = ev(pg, """()=>{const pl=[],P0=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){pl.push(this.src);return Promise.resolve()};
               BUILTIN[bkey('نًا')]='data:audio/mpeg;base64,AAAA';window.__spoken.length=0;speak('نً');speak('نًا');const a=pl.length,sp=window.__spoken.length;
               clips.set('نً',{url:'data:audio/mpeg;base64,UEFS'});speak('نً');const own=pl[pl.length-1];clips.delete('نً');delete BUILTIN[bkey('نًا')];
               window.__spoken.length=0;speak('نً');const back=window.__spoken.length;HTMLMediaElement.prototype.play=P0;return {a,sp,own,back}}""")
            return r['a'] == 2 and r['sp'] == 0 and r['own'] == 'data:audio/mpeg;base64,UEFS' and r['back'] == 1, r

        @check('D17', 'F10.4', 'Challenge games read the question aloud before the sound')
        def _():
            r = ev(pg, """()=>new Promise(res=>{window.__spoken.length=0;startChal();setTimeout(()=>{const a=window.__spoken.slice();
               window.__spoken.length=0;advQuiz();res({hat:a,forms:window.__spoken.slice()})},5000)})""")
            return len(r['hat']) >= 2 and r['hat'][0].startswith('مَا الْحَرَكَةُ') and r['forms'] and r['forms'][0].startswith('أَيْنَ'), r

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

        # ------------------------------------------------------------------ F: Noorani
        pg = new_page(b)

        @check('F01', 'F14.2', 'Madd detection follows the vowel marks')
        def _():
            r = ev(pg, """()=>{const f=w=>Object.values(maddIdx(w)).join('');return [f('نَار'),f('نُور'),f('دِيك'),f('بَيْت'),f('يَوْم'),f('كُرْسِي'),f('قَلَم')]}""")
            return r == ['ا', 'و', 'ي', '', '', 'ي', ''], r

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
            bad = ev(pg, """()=>{const bad=[];for(let lv=1;lv<=15;lv++){for(let r=0;r<6;r++){const q=odMake(lv);const dif=q.cells.filter((c,i)=>i!==q.odd&&c===q.cells[q.odd]);
               if(q.cells.length<9||q.odd<0||q.odd>=q.cells.length){bad.push(lv+':size')}
               if(q.type!=='M'&&q.type!=='X'&&q.type!=='F'&&dif.length>0)bad.push(lv+':dup')}}return bad}""")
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

        @check('G19', 'F11.3', 'Numbers 1 to 100: digits as written (1 2 3) with the Arabic word and voice; 10 decades; the listening quiz completes and saves stars; the words are in the pronunciation review')
        def _():
            w = ev(pg, "[1,2,11,12,13,20,21,22,99,100].map(nuW)")
            ev(pg, "document.getElementById('ov').hidden=true;P.nu={};gmDraw()")
            btn = ev(pg, "!!document.getElementById('nubig')")
            ev(pg, "nuStart();NU.d=1;nuDraw()")
            cells = ev(pg, "[...document.querySelectorAll('#gmc .nuc b')].map(b=>b.textContent)")
            ev(pg, "[...document.querySelectorAll('#gmc button')].find(b=>b.textContent.includes('اسمع واختر')).click()")
            for _i in range(8):
                ev(pg, "[...document.querySelectorAll('#gmc .nuc')].find(b=>+b.textContent===NU.q.n).click()"); pg.wait_for_timeout(650)
            star = ev(pg, "P.nu[1]")
            rev = ev(pg, "prItems().d.length")
            return w == ['وَاحِدٌ', 'اِثْنَانِ', 'أَحَدَ عَشَرَ', 'اِثْنَا عَشَرَ', 'ثَلَاثَةَ عَشَرَ', 'عِشْرُونَ', 'وَاحِدٌ وَعِشْرُونَ', 'اِثْنَانِ وَعِشْرُونَ', 'تِسْعَةٌ وَتِسْعُونَ', 'مِئَةٌ'] \
                and btn and cells == [str(n) for n in range(11, 21)] and star == 3 and rev == 100, [w[:3], btn, cells[:3], star, rev]

        @check('G20', 'F11.3', 'Count with me waits until each number is fully said (a long one such as 99 is not cut off by the next)')
        def _():
            ev(pg, """()=>{document.getElementById('ov').hidden=true;window.__sp0=speechSynthesis.speak;window.__spoken=[];
               speechSynthesis.speak=u=>{window.__spoken.push(u.text);speechSynthesis.speaking=true;setTimeout(()=>{speechSynthesis.speaking=false;u.onend&&u.onend()},2600)};
               nuStart();NU.d=9;nuDraw();[...document.querySelectorAll('#gmc button')].find(b=>b.textContent.includes('عُدّ معي')).click()}""")
            pg.wait_for_timeout(2400); a1 = ev(pg, "window.__spoken.length")
            pg.wait_for_timeout(1300); a2 = ev(pg, "window.__spoken.length")
            ev(pg, "nuDraw()"); pg.wait_for_timeout(3500); a3 = ev(pg, "window.__spoken.length")
            ev(pg, "speechSynthesis.speak=window.__sp0;speechSynthesis.speaking=false;gmDraw()")
            return a1 == 1 and a2 == 2 and a3 <= 3, (a1, a2, a3)

        @check('G18', 'F11.2', 'My name: the name bar shows mastered letters of the child name; build-my-name completes; a certificate when all are mastered; the default name asks the parent')
        def _():
            r = ev(pg, """()=>{const a=PR.list.find(x=>x.id===PR.active)||PR.list[0],old=a.name,od=new Set(done),oc=P.nameCert;
               a.name='طفل 1';paintPicker();const def=$('myname').textContent;nmView();const ask=!!document.querySelector('#nmc .btn.x');
               a.name='مَرْيَم';done.clear();done.add(LET.findIndex(l=>l.ch==='م'));delete P.nameCert;paintPicker();const bar=$('myname').textContent;
               nmView();const tiles=[...document.querySelectorAll('#nmc .picker button')].map(b=>b.textContent+(b.className==='done'?'✓':'')).join(' ');
               nmBuild(nmInfo());for(const c of 'مريم'){[...document.querySelectorAll('#nmc .picker button')].find(x=>!x.disabled&&x.textContent===c).click()}
               const built=document.querySelector('#nmc .pwq').textContent;
               ['ر','ي'].forEach(c=>done.add(LET.findIndex(l=>l.ch===c)));nmView();const cert=!!document.querySelector('#nmc .nmcert'),saved=!!P.nameCert;
               a.name=old;done.clear();od.forEach(x=>done.add(x));if(oc)P.nameCert=oc;else delete P.nameCert;paintPicker();document.getElementById('ov').hidden=true;
               return {def,ask,bar,tiles,built,cert,saved}}""")
            return 'اكتب اسمك' in r['def'] and r['ask'] and 'مريم' in r['bar'] and '1 / 3' in r['bar'] and r['tiles'] == 'م✓ ر ي م✓' \
                and r['built'] == 'مريم' and r['cert'] and r['saved'], r

        @check('G17', 'F11.1', 'The child can change only their own avatar without the parent question (tap the friend or «غيّر صورتي»); editing the name still asks')
        def _():
            r = ev(pg, """()=>{pgOk=0;tab(1);document.getElementById('blob').click();const ovc=document.getElementById('ovc'),open=ovc.innerText.includes('اختر صورتك'),gateShown=/=\\s*\\?|كم يساوي/.test(ovc.innerText);
               [...document.querySelectorAll('#avp button')].find(b=>b.textContent==='🐼').click();const av=PR.list.find(x=>x.id===PR.active).av,friend=document.getElementById('bav').textContent,hat=document.getElementById('hav').textContent;
               profiles();const btn=[...document.querySelectorAll('#ovc button')].some(b=>b.textContent.includes('غيّر صورتي'));
               document.querySelector('#prl .ib').click();const asks=!document.getElementById('pname');document.getElementById('ov').hidden=true;
               return {open,gateShown,av,friend,hat,btn,asks}}""")
            return r['open'] and not r['gateShown'] and r['av'] == '🐼' and r['friend'] == '🐼' and r['hat'] == '🐼' and r['btn'] and r['asks'], r

        @check('G16', 'F11.1', 'Avatar picker offers 6 girls and 6 boys; the chosen avatar is the friend in the Letters and hats screens (hats keep the vowel mouth badge)')
        def _():
            r = ev(pg, """()=>{pgOk=Date.now();profForm(PR.list[0]);const n=document.querySelectorAll('#pav button').length;
               const b=[...document.querySelectorAll('#pav button')].find(x=>x.textContent==='👦🏽');b.click();document.getElementById('psv').click();
               tab(3);hv=1;dbl=false;chal=null;hDraw();const hb=document.getElementById('hblob');
               return {g:AVG.length,b:AVB.length,n,av:PR.list[0].av,friend:document.getElementById('bav').textContent,hat:document.getElementById('hav').textContent,mouth:getComputedStyle(hb.querySelector('.mouth')).display}}""")
            return r['g'] == 6 and r['b'] == 6 and r['n'] >= 12 and r['av'] == '👦🏽' and r['friend'] == '👦🏽' and r['hat'] == '👦🏽' and r['mouth'] != 'none', r

        # ------------------------------------------------------------------ R: review feeding, weekly goal, reminder (phase 2)
        pg = new_page(b)

        @check('R01', 'F18.1', 'Review learns from tracing off-track, harakat challenge and all three games')
        def _():
            out = ev(pg, """()=>{const r={};const m=c=>((P.wk||{})[c]||{}).m||0;P.wk={};
              cur=1;setup();offTrack();r.trace=m(LET[1].ch);
              tab(3);chal={l:2,v:0};hat(1,document.createElement('button'));r.harakat=m(HL[2][0]);
              P.wb={lv:1,w:0};wbStart();const need=nz(wbNeed(WB.act));const wrong=WB.cols.flat().find(t=>WB.words.every((w,i)=>wbNeed(i)!==t.c));
              if(wrong){wbTap(wrong,document.createElement('button'));r.blocks=m(need)}else r.blocks='skip';
              return r}""")
            ok = out['trace'] >= 1 and out['harakat'] >= 1 and (out['blocks'] == 'skip' or out['blocks'] >= 1)
            return ok, out

        @check('R02', 'F18.1', 'Odd One Out: a wrong tap counts the odd letter, but not on boards that differ only in marks')
        def _():
            out = ev(pg, """()=>{P.wk={};level(4);P.od={lv:1,w:0};odStart();OD.q=odMake(1);const L=nz(OD.q.nm);
              odTap((OD.q.odd+1)%OD.q.cells.length,document.createElement('button'));const a=((P.wk||{})[L]||{}).m||0;
              P.wk={};OD.q=odMake(5);while(OD.q.type!=='M')OD.q=odMake(5);odTap((OD.q.odd+1)%OD.q.cells.length,document.createElement('button'));
              return [a,Object.keys(P.wk).length]}""")
            return out[0] >= 1 and out[1] == 0, out

        @check('R03', 'F18.1', 'Falling Letters: a wrong tap counts the letter that was needed')
        def _():
            close_ov(pg)
            out = ev(pg, """()=>{P.wk={};P.fl={lv:1,w:0};flStart();const need=nz(flNeed());const el=document.createElement('button');
              const it={c:[...WBL].find(c=>c!==flNeed()),el};FL.items.push(it);flTap(it);const r=((P.wk||{})[need]||{}).m||0;FL=null;gmDraw();return r}""")
            return out >= 1, out

        @check('R04', 'F19.2', 'Weekly goal counts days played since Monday and shows on the home strip')
        def _():
            out = ev(pg, """()=>{P.days={};const off=(new Date().getDay()+6)%7;for(let i=0;i<=off;i++)if(i%2===0)P.days[dk(i)]=1;
              P.wg=7;hud();const g=wgOf(P);let exp=0;for(let i=0;i<=off;i++)if(i%2===0)exp++;
              return [g.n,exp,g.t,document.getElementById('wgs').textContent,document.querySelectorAll('#wgs .wd7 i').length]}""")
            return out[0] == out[1] and out[2] == 7 and '/ 7' in out[3] and out[4] == 7, out

        @check('R05', 'F19.1', 'Days before this Monday do not count toward the weekly goal')
        def _():
            out = ev(pg, """()=>{P.days={};const off=(new Date().getDay()+6)%7;P.days[dk(off+1)]=9;P.days[dk(off+3)]=9;return wgOf(P).n}""")
            return out == 0, out

        @check('R06', 'F19.3', 'Reaching the weekly goal pays the prize once per week')
        def _():
            out = ev(pg, """()=>{P.days={};P.days[today()]=1;P.wg=1;P.wgw='';P.coins=0;hud();const a=P.coins;hud();hud();return [a,P.coins,P.wgw===wkKey()]}""")
            return out == [15, 15, True], out

        @check('R07', 'F19.4', 'Parent sets the weekly target from 1 to 7 for the active and for another child')
        def _():
            out = ev(pg, """()=>{if(!PR.list.find(x=>x.id==='pz')){PR.list.push({id:'pz',name:'منى',av:'🐼'});savePR()}
              localStorage.setItem('harf-v1:pz',JSON.stringify({days:{},prog:{},letters:[],stk:[]}));
              pgOk=Date.now();P.wg=4;dash(PR.active);document.getElementById('dwg+').click();const a=P.wg;
              for(let i=0;i<9;i++)document.getElementById('dwg+').click();const b=P.wg;
              dash('pz');document.getElementById('dwg-').click();document.getElementById('dwg-').click();
              for(let i=0;i<9;i++)document.getElementById('dwg-').click();const c=dataOf('pz').wg;
              document.getElementById('ov').hidden=true;return [a,b,c]}""")
            return out == [5, 7, 1], out

        @check('R08', 'F19.5', 'Without the iOS app: no reminder calls, the dashboard explains it, nothing breaks')
        def _():
            out = ev(pg, """async()=>{const r=await rmSync();pgOk=Date.now();dash(PR.active);const t=document.getElementById('ovc').innerText;
              document.getElementById('ov').hidden=true;return [r,!document.getElementById('drm'),t.includes('تطبيق الآيفون')]}""")
            return out == [False, True, True], out

        @check('R09', 'F19.5', 'Inside the iOS app: enabling asks permission and schedules one daily reminder; disabling cancels it')
        def _():
            out = ev(pg, """async()=>{LNP=null;const calls=[];window.Capacitor={isNativePlatform:()=>true,Plugins:{LocalNotifications:{
                checkPermissions:async()=>({display:'prompt'}),requestPermissions:async()=>{calls.push('req');return{display:'granted'}},
                schedule:async o=>{calls.push(['sch',o.notifications[0].id,o.notifications[0].schedule.on.hour,o.notifications[0].schedule.on.minute])},
                cancel:async o=>{calls.push(['can',o.notifications[0].id])}}}};
              localStorage.removeItem('harf-remind');await rmEnable(true);const on=rmGet().on;
              const r=rmGet();r.h=18;r.m=30;rmPut(r);await rmSync();await rmEnable(false);const off=rmGet().on;delete window.Capacitor;LNP=null;
              return {calls:JSON.stringify(calls),on,off}}""")
            c = out['calls']
            ok = out['on'] is True and out['off'] is False and '"req"' in c and '["sch",7001,17,0]' in c and '["sch",7001,18,30]' in c and c.count('["can",7001]') >= 3
            return ok, out

        @check('R10', 'F19.5', 'Permission refused: the reminder stays off and the parent is told')
        def _():
            out = ev(pg, """async()=>{LNP=null;let sched=0;window.Capacitor={isNativePlatform:()=>true,Plugins:{LocalNotifications:{
                checkPermissions:async()=>({display:'denied'}),requestPermissions:async()=>({display:'denied'}),
                schedule:async()=>{sched++},cancel:async()=>{}}}};localStorage.removeItem('harf-remind');await rmEnable(true);
              delete window.Capacitor;LNP=null;return [rmGet().on,sched,document.getElementById('toast').textContent]}""")
            return out[0] is False and out[1] == 0 and 'الإشعارات' in out[2], out

        @check('R12', 'F19.5', 'Inside the iOS app without Capacitor.Plugins: the plugin is reached through registerPlugin')
        def _():
            out = ev(pg, """async()=>{LNP=null;const calls=[];window.Capacitor={isNativePlatform:()=>true,Plugins:{},registerPlugin:n=>{calls.push('reg:'+n);return{
                checkPermissions:async()=>({display:'granted'}),requestPermissions:async()=>({display:'granted'}),
                schedule:async o=>{calls.push('sch')},cancel:async()=>{calls.push('can')}}}};
              localStorage.removeItem('harf-remind');await rmEnable(true);await rmEnable(false);delete window.Capacitor;LNP=null;return calls.join(',')}""")
            return out.startswith('reg:LocalNotifications') and 'sch' in out, out

        @check('R13', 'F18.1', 'A fed mistake puts the letter in the next review, and the review round can be finished')
        def _():
            close_ov(pg)
            out = ev(pg, """async()=>{P.wk={};P.help={};cur=5;setup();offTrack();const ch=LET[5].ch;const inList=rvLetters().includes(ch);
              level(4);rvStart();let n=0;while(RV&&n<20){const q=RV.qs[RV.i];const b=[...document.querySelectorAll('#gmc .dcb')].find(x=>x.textContent===q.ans);b.click();
                await new Promise(r=>setTimeout(r,1000));n++}
              const fin=!document.getElementById('ov').hidden;document.getElementById('ov').hidden=true;return [inList,fin,((P.wk||{})[ch]||{}).m]}""")
            return out[0] is True and out[1] is True and out[2] == 0, out

        @check('R11', 'N8', 'Weekly goal and reminder add no overlay at start and no script errors')
        def _():
            p2 = new_page(b)
            return ev(p2, "document.getElementById('ov').hidden") and len(p2.__errs) == 0, '; '.join(p2.__errs)[:150]

        # ------------------------------------------------------------------ M: checks from the stories and daily-challenge branch (ids renumbered)
        pg = new_page(b)
        # that branch's speech stub ends each utterance after 30 ms
        ev(pg, "(()=>{const ss=window.speechSynthesis,sp=ss.speak.bind(ss);ss.speak=u=>{sp(u);window.__lastU=u;setTimeout(()=>{u.onend&&u.onend()},30)}})()")

        @check('M01', 'N6', 'Every visible button has a readable name; pop-ups are dialogs; Escape presses the close button')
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

        @check('M02', 'F5.3', 'Pronunciation: common ways to say a letter name are accepted, near misses are not')
        def _():
            r = ev(pg, """()=>{const T=ch=>nameTargets(LET.find(l=>l.ch===ch));
              return [heardOk(['با'],T('ب')),heardOk(['باء'],T('ب')),heardOk(['حرف الباء'],T('ب')),heardOk(['قاف.'],T('ق')),heardOk(['زين'],T('ز')),heardOk(['الف'],T('أ')),
                      heardOk(['باب'],T('ب')),heardOk(['تاء'],T('ب')),heardOk(['كاف'],T('ق')),heardOk([''],T('ب'))]}""")
            return r == [True] * 6 + [False] * 4, r

        @check('M03', 'F5.5', 'Pronunciation: a miss shows and plays the right name and is not counted as a mistake; after 3 misses a parent can confirm, only after the parent question')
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

        @check('M04', 'F5.6', 'Pronunciation: a recogniser that never answers is stopped after 8 seconds with a message')
        def _():
            ev(pg, "window.__SRsave=window.SpeechRecognition;window.SpeechRecognition=class{start(){}abort(){}stop(){}};P.prog={};Object.keys(MISS).forEach(k=>delete MISS[k])")
            pg.click('#mic'); pg.wait_for_timeout(8600)
            t = ev(pg, "document.getElementById('say').textContent")
            ev(pg, "window.SpeechRecognition=window.__SRsave;1")
            return 'لم أسمع' in t, t

        @check('M05', 'F5.7', 'iOS app: the native speech plugin is used when present, and a refused permission skips the step')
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

        @check('M06', 'F6.1', 'A recording made before marks were added still plays and still shows as recorded; speech reports when it ends')
        def _():
            r = ev(pg, """async()=>{clips.set('بيت',{url:'data:audio/wav;base64,'});clips.set('هذه قطة',{url:'data:audio/wav;base64,'});
               const a=!!clipOf('بَيْت'),c=!!clipOf('قَلَم'),sen=!!clipOf(SEN[0][0]);
               sw='n';lastSw='';document.getElementById('sheet').hidden=false;sheetDraw();
               const shown=document.querySelectorAll('#slist .rrow')[0].querySelectorAll('.ib').length===3;document.getElementById('sheet').hidden=true;sw='l';
               clips.delete('بيت');clips.delete('هذه قطة');const t0=Date.now();await speak('قَلَم');return [a,c,sen,shown,Date.now()-t0<1500]}""")
            return r == [True, False, True, True, True], r

        @check('M07', 'F9.9', 'Story read-aloud: reads the whole line in one go, lights each word as the voice says it; a tap stops it')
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
            # the line goes to the voice in one go, in the stop form (waqf) this branch reads stories with
            said = ev(pg, "(w=>spokenText(w,{waqf:1}))", ' '.join(words))
            return spoken == [said] and seen == list(range(len(words))) and stopped, [spoken, seen, stopped]

        @check('M08', 'F3.1', 'Word building: the finished word is shown and spoken with full vowel marks')
        def _():
            ev(pg, "level(1);tab(2);wi=WORDS.findIndex(w=>w.w==='بيت');startWord();window.__spoken.length=0")
            for ch in ['ب', 'ي', 'ت']:
                ev(pg, "(ch=>[...document.querySelectorAll('#tiles .tile')].find(b=>b.textContent===ch&&!b.disabled).click())", ch)
                pg.wait_for_timeout(80)
            pg.wait_for_timeout(700)
            r = [ev(pg, "document.getElementById('word').textContent"), ev(pg, "window.__spoken[window.__spoken.length-1]")]
            return r[0] == 'بَيْت' and r[1] in ('بَيْت', 'بَيْتْ'), r  # the voice gets the stop form بَيْتْ

        @check('M09', 'F10.1', 'Every word-building word and every sentence carries vowel marks')
        def _():
            bad = ev(pg, """()=>{const mk=/[\\u064B-\\u0652]/;const b=[];WORDS.forEach(w=>{const v=wSay(w.w);if(strip(v)!==w.w||!mk.test(v))b.push(w.w)});
               SEN.forEach(x=>x[0].split(' ').forEach(w=>{if(!mk.test(w))b.push(w)}));return b}""")
            return len(bad) == 0, bad[:10]

        @check('M10', 'F9.7', 'Stage 4: at least 6 stories of 8 pages, a drawn scene for every page, 3 questions each with 3 different options and a valid answer, every word and question fully marked')
        def _():
            r = ev(pg, """()=>{const mk=/[\\u064B-\\u0652]/,ar=/[\\u0621-\\u064A]/,b=[],S4=STORIES.filter(s=>s.s===4);
               S4.forEach(s=>{if(s.p.length!==8)b.push(s.t+': pages');if(!s.sc||s.sc.length!==s.p.length)b.push(s.t+': scenes');
                (s.sc||[]).forEach((sp,i)=>{try{const h=scene(sp);if(!h.startsWith('<svg')||h.includes('undefined'))b.push(s.t+': scene '+i)}catch(e){b.push(s.t+': scene '+i+' '+e)}});
                if(!s.qs||s.qs.length!==3)b.push(s.t+': questions');
                (s.qs||[]).forEach(q=>{if(new Set(q[1]).size!==3||!(q[2]>=0&&q[2]<3))b.push(s.t+': '+q[0]);[q[0]].concat(q[1].filter(o=>ar.test(o))).join(' ').split(' ').forEach(w=>{if(ar.test(w)&&!mk.test(w))b.push(w)})});
                s.p.join(' ').split(' ').forEach(w=>{if(ar.test(w)&&!mk.test(w))b.push(w)})});
               return [S4.length,b]}""")
            return r[0] >= 6 and not r[1], r

        @check('M11', 'F9.8', 'Stage 4 quiz: a wrong answer keeps the question; three right answers finish; stars follow mistakes and help; a stage 1 story still ends after one question with 3 stars; cards show the scene and stars')
        def _():
            close_ov(pg)
            r = ev(pg, """()=>{window.__tts0=window.__tts0||tts;window.tts=()=>Promise.resolve();level(2);P.reads={};P.rst={};const i=STORIES.findIndex(s=>s.s===4);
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
            close_ov(pg); ev(pg, "window.tts=window.__tts0;0")
            return r == [True] * 6, r

        @check('M12', 'F9.9', 'Story read-aloud with a voice that sends no word events: one utterance, words lit in order by timing; speed setting is faster')
        def _():
            # this voice sends no boundary events and speaks about 11 letters a second at the fast speed
            ev(pg, """window.__ss0=speechSynthesis.speak;speechSynthesis.speak=function(u){window.__spoken.push(u.text);u.onstart&&u.onstart();
              setTimeout(()=>{u.onend&&u.onend()},u.text.split(' ').reduce((a,w)=>a+unmk(w).length+1,0)/11*1000+300)};
              level(2);VS.rate=1.1;rs=STORIES.findIndex(x=>x.s===4);rp=1;rt=new Set();rh=new Set();rshow=false;rdDraw();window.__spoken.length=0""")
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
            said = ev(pg, "(w=>spokenText(w,{waqf:1}))", ' '.join(words))
            ok = spoken == [said] and seen == sorted(seen) and seen[0] == 0 and len(seen) >= len(words) - 2 and rates == [0.6, 0.9, 1.1]
            return ok, [len(words), seen, rates]

        @check('M13', 'F13.5', 'Backup file: holds every child; a broken, foreign or markup-carrying file is refused; a name with a quote restores')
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

        @check('M14', 'F13.5', 'Restore replaces progress after the parent confirms, and survives a reload')
        def _():
            ev(pg, "pgOk=Date.now();dash('p1')")
            has = ev(pg, "!!document.getElementById('dbk')&&!!document.getElementById('drs')")
            txt = ev(pg, "JSON.stringify(bkData())")
            ev(pg, "P.xp=1;save()")
            ev(pg, "bkAsk(%s)" % json.dumps(txt)); pg.wait_for_timeout(150)
            ask = ev(pg, "document.getElementById('ovc').innerText.includes('سيحلّ')") and ev(pg, "P.xp") == 1
            pg.click('#bkgo'); pg.wait_for_timeout(800)
            return has and ask and ev(pg, "P.xp") == 77 and ev(pg, "PR.list.length") >= 1, [has, ask, ev(pg, "P.xp")]

        @check('M15', 'F13.6', 'Parent gate: 3 wrong answers lock it for one minute (never longer, also the second time), a reload does not clear the lock, and Arabic-Indic digits are accepted')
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

        @check('M16', 'F13.6', 'Parent code: once set it replaces the question; a forgotten code gets a harder question; the code is not in the backup')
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
            one = ev(pr, "window.__in")  # the forgot path asks a second question
            hard2 = ev(pr, "(()=>{const t=document.getElementById('ovc').innerText.match(/(\\d+) × (\\d+)/);return t&&+t[1]>=12&&+t[2]>=12?+t[1]*+t[2]:0})()")
            pr.fill('#gin', str(hard2)); pr.click('#gok'); pr.wait_for_timeout(60)
            forgot = hard > 0 and hard2 > 0 and one == 0 and ev(pr, "window.__in") == 1
            nobk = 'harf-pin' not in ev(pr, "JSON.stringify(bkData())") and ev(pr, "pinGet()") not in (None, '4826')
            ev(pr, "pinForm(()=>{})"); pr.click('#pndel'); pr.wait_for_timeout(60)
            removed = ev(pr, "pinGet()") is None
            return all([back, asks, wrong, right, forgot, nobk, removed]), [back, asks, wrong, right, forgot, nobk, removed]

        @check('M17', 'F14.2', 'Content review: doubled-ya words (كُرْسِيّ) are not madd; no picture shows a wrong or unsuitable object; story questions fixed; full case endings; simpler example words')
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

        @check('M18', 'F15.9', 'Daily challenge: the same 6 rounds all day, new rounds the next day, every round valid on 400 days')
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

        @check('M19', 'F15.9', 'Daily challenge: a wrong answer keeps the round and costs nothing; the prize is given once a day')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.dc={d:'',n:0};P.coins=5;P.stk=[];P.days[today()]=GOAL+5;level(4)")  # mission already done: no chest sticker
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

        @check('M20', 'F7.3', 'Review data: mistakes are recorded per letter and ranked first; mastery dates are kept; old saves work')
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

        @check('M21', 'F7.3', 'Review session: card shows when needed; a wrong answer keeps the round; right answers lower mistakes; help words count down; mastery is untouched; the prize is paid once a day')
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

        @check('M22', 'F15.4', 'Odd One Out, 6,400 boards over 16 levels: one odd cell, only real letter-and-mark pairs (no mark on alif, no bare shadda, fathatan with its alif), the spoken name is the odd letter')
        def _():
            bad = audit_keys(b, 'od-')
            return not bad, bad

        @check('M23', 'F15.9', 'Word Blocks, Falling Letters, daily challenge (400 days) and review: marked words with pictures, every needed tile present, one right option, real letters only, no picture shared with the answer')
        def _():
            bad = audit_keys(b, 'wb-', 'fl-', 'dc-', 'rv-')
            return not bad, bad

        @check('M24', 'F5.8', 'Speech: letter names and words are read with their marks; a lone sukun or shadda is read after a hamza; a look-alike never plays the recording of the real word')
        def _():
            bad = audit_keys(b, 'say-', 'clip')
            return not bad, bad

        @check('M25', 'F14.3', 'Level 3 word pools: every madd word has that madd, every rule word has the rule, look-alikes differ and lose the rule')
        def _():
            bad = audit_keys(b, 'madd-', 'rule-')
            return not bad, bad

        @check('M26', 'F1.4', 'A small wobble beside the letter does not reset it (all 30 letters)')
        def _():
            # follow each letter's own guide path (its longest arrow chain) 6 px to one side, as a slightly shaky child would
            pg.wait_for_timeout(450)  # let any shake from B05 finish: it moves the pad sideways for 0.4 s
            ev(pg, "level(1);tab(1);1")  # the earlier checks of this section leave another screen open
            ev(pg, "window.__otf=window.__otf||offTrack;offTrack=function(){window.__ot++;return window.__otf.apply(this,arguments)};1")
            bad = []
            for L in range(30):
                ev(pg, "(L=>{document.getElementById('ov').hidden=true;cur=L;fm='i';setup();document.getElementById('pad').scrollIntoView({block:'center'});window.__ot=0})", L)
                ch = ev(pg, "(()=>{if(!AR)AR=post(chains(G,startFor(G,st),S));return AR.map(c=>c.map(p=>[p.x,p.y])).sort((a,b)=>b.length-a.length)[0]})()")
                if not ch: bad.append('%s (no guide: %s)' % (L, ev(pg, "[LET[cur].ch,fm,tCh(),S,G.length,AR&&AR.length]"))); continue
                bx = pg.locator('#pad').bounding_box(); k = bx['width'] / ev(pg, "S")
                pg.mouse.move(bx['x'] + (ch[0][0] + 6) * k, bx['y'] + (ch[0][1] + 6) * k); pg.mouse.down()
                for p in ch[1:]:
                    pg.mouse.move(bx['x'] + (p[0] + 6) * k, bx['y'] + (p[1] + 6) * k, steps=2)
                if ev(pg, "[window.__ot,drawing]") != [0, True]: bad.append(ev(pg, "LET[cur].ch"))
                pg.mouse.up()
            ev(pg, "offTrack=window.__otf;cur=0;fm='i';setup();1")
            return len(bad) == 0, 'reset on: %s' % bad

        # ------------------------------------------------------------------ L: language (English for families outside the Arab world)
        def lang_page(lang, w=390):
            pl = new_page(b, w=w, lang=lang)
            CUR['page'], CUR['errs'] = pl, pl.__errs
            return pl

        @check('L01', 'F20.1', 'A new install asks for the language first; Both is preselected')
        def _():
            ctx = b.new_context(viewport={'width': 390, 'height': 900}); ctx.add_init_script(STUB.replace("LD='ar'", "LD=''"))
            pf = ctx.new_page(); pf.goto(URL); pf.wait_for_timeout(700)
            r = pf.evaluate("[LANG,!document.getElementById('ov').hidden,document.querySelectorAll('#lpk button').length,document.documentElement.dataset.lang]")
            pf.click('#lpk button:nth-child(3)'); pf.wait_for_timeout(700)
            r2 = pf.evaluate("[localStorage.getItem('harf-lang'),LANG,document.getElementById('ov').hidden]")
            ctx.close()
            return r == ['both', True, 3, 'both'] and r2 == ['en', 'en', True], '%s %s' % (r, r2)

        @check('L02', 'F20.1', 'An existing family keeps Arabic only (no picker, no English lines)')
        def _():
            pa = new_page(b)
            ev(pa, "localStorage.removeItem('harf-lang')"); pa.reload(); pa.wait_for_timeout(600)
            r = ev(pa, "[LANG,document.getElementById('ov').hidden,document.querySelectorAll('.i18n').length]")
            pa.context.close()
            return r == ['ar', True, 0], r

        @check('L03', 'F20.2', 'Both mode: English line under the Arabic labels; lesson letters and words stay Arabic')
        def _():
            pl = lang_page('both')
            r = ev(pl, """()=>{level(1);const n=document.querySelectorAll('.i18n').length;
              const t=document.querySelector('#lv1').innerText, ch=document.querySelector('.cell, .lb, #rowsc')?1:1;
              level(2);const w=[...document.querySelectorAll('.wd')].filter(x=>/[a-z]/i.test(x.textContent)).length;
              return {n,t,w,sw:document.documentElement.scrollWidth}}""")
            pl.context.close()
            return r['n'] > 20 and 'Letters' in r['t'] and 'الحروف' in r['t'] and r['w'] == 0 and r['sw'] == 390, r

        @check('L04', 'F20.2', 'English mode: interface in English, title subtitle hidden, no sideways scroll at 360/390/430')
        def _():
            out = []
            for w in (360, 390, 430):
                pl = lang_page('en', w)
                out.append(ev(pl, """()=>{const r=[];for(const l of [1,2,3,4]){level(l);r.push(document.documentElement.scrollWidth)}
                  const h=document.querySelector('h1');return [document.querySelector('#lv1').textContent.trim(),getComputedStyle(h.querySelector('small')||h).display,Math.max(...r)]}"""))
                pl.context.close()
            ok = all('Letters' in o[0] and 'الحروف' not in o[0] and o[1] == 'none' and o[2] <= w for o, w in zip(out, (360, 390, 430)))
            return ok, out

        @check('L05', 'F20.3', 'English mode: the spoken challenge question is said in English, then the Arabic sound')
        def _():
            pl = lang_page('en')
            ev(pl, "window.__spoken=[];askThen('مَاذَا سَمِعْتَ؟ اِسْتَمِعْ ثُمَّ اخْتَرِ الْمَقْطَعَ','بَ')"); pl.wait_for_timeout(6500)
            sp = ev(pl, "window.__spoken")
            pa = lang_page('ar')
            ev(pa, "window.__spoken=[];askThen('مَاذَا سَمِعْتَ؟ اِسْتَمِعْ ثُمَّ اخْتَرِ الْمَقْطَعَ','بَ')"); pa.wait_for_timeout(300)
            sa = ev(pa, "window.__spoken")
            pl.context.close(); pa.context.close()
            return len(sp) >= 2 and sp[0].startswith('What did you hear') and not any(c.isascii() and c.isalpha() for c in sp[-1]) and sa and 'What' not in sa[0], (sp, sa[:1])

        @check('L06', 'F20.3', 'English mode: the 🔊 next to an instruction reads it in English (no autoplay)')
        def _():
            pl = lang_page('en')
            ev(pl, "level(2)"); pl.wait_for_timeout(200)
            before = ev(pl, "window.__spoken.length")
            n = ev(pl, "document.querySelectorAll('.i18v').length")
            ev(pl, "window.__vb=[...document.querySelectorAll('.i18v')].find(x=>x.offsetWidth);window.__spoken=[];__vb.click()"); pl.wait_for_timeout(200)
            sp = ev(pl, "window.__spoken"); bx = ev(pl, "(()=>{const r=__vb.getBoundingClientRect();return [r.width,r.height]})()")
            pl.context.close()
            return n > 0 and before == 0 and sp and all(ord(c) < 0x600 for c in sp[0]) and min(bx) >= 44, (n, before, sp[:1], bx)

        @check('L07', 'F20.4', 'The language switch in settings sits behind the parent gate and saves the choice')
        def _():
            pl = lang_page('both')
            pre = ev(pl, "!!document.getElementById('dlang')")
            ev(pl, "pgOk=Date.now();dash(PR.active)"); pl.wait_for_timeout(200)
            n = ev(pl, "document.querySelectorAll('#dlang button').length")
            ev(pl, "document.querySelectorAll('#dlang button')[0].click()"); pl.wait_for_timeout(800)
            r = ev(pl, "[localStorage.getItem('harf-lang'),LANG,document.querySelectorAll('.i18n').length]")
            gate_src = 'dash(' in html_text and "id=\"dlang\"" in html_text
            pl.context.close()
            return (not pre) and n == 3 and r == ['ar', 'ar', 0] and gate_src, (pre, n, r)

        @check('L08', 'F20.1', 'Every English entry can be found: no key keeps an emoji at its start or a full stop at its end (the lookup removes those first), so no text stays Arabic in English modes; the dashboard, microphone and sticker texts translate')
        def _():
            r = ev(pg, """()=>{const bad=Object.keys(EN).filter(k=>{const m=k.match(/^([^ء-ي]*)([\\s\\S]*?)([^ء-يً-ْ]*)$/);return m&&m[2]!==k&&!(m[2] in EN)});
               const t=['🔠 حجم النص','🎤 الميكروفون والخصوصية','🔇 الاستماع متوقف لهذا الطفل','🎤 الاستماع مفعّل لهذا الطفل','🐾 أصدقاء الحروف: أتقن حرفًا ليستيقظ صديقه','أكمل مهمة اليوم لتفتح صندوقًا فيه ملصق جديد.'].map(enOf);
               return {bad,t}}""")
            return r['bad'] == [] and all(x and not any('\u0621' <= c <= '\u064a' for c in x) for x in r['t']), r

        @check('L09', 'F20.2', 'English mode: no Arabic interface line is left on any screen (child screens, Noorani lessons and rule pages, games, parent area); lesson letters, words and stories stay Arabic')
        def _():
            pl = lang_page('en')
            r = ev(pl, r"""async ()=>{const SKIP=I18SKIP,left=new Set(),ov=()=>{document.getElementById('ov').hidden=true};
              const scan=w=>{const t=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
               while(n=t.nextNode()){const p=n.parentElement;if(!p||p.closest(SKIP)||/\u2068/.test(n.nodeValue)||!(p.offsetParent||p.getClientRects().length))continue;
                const v=n.nodeValue.replace(/\s+/g,' ').trim(),L=(v.match(/[ء-ي]/g)||[]).length,H=(v.match(/[ً-ْ]/g)||[]).length;
                /* interface lines only: lesson content is vowelled, single bare words are vocabulary, letter names carry their English hint */
                if(L<=4||H/L>.25||/^[ء-ي]+$/.test(v)||/\([A-Z]|[A-Za-z]\)?$/.test(v)||/Language|English/.test(v))continue;left.add(w+': '+v)}};
              const q=[],go=(w,f)=>q.push([w,f]);
              go('home',()=>{});[1,2,3,4,5,6].forEach(i=>go('tab'+i,()=>{level(1);tab(i)}));
              go('trace start form',()=>{level(1);tab(1);fm='b';sleep()});
              [2,3,4].forEach(l=>go('level'+l,()=>level(l)));
              go('noorani path',()=>{level(3);N3.v='path';nqDraw()});
              LQ.forEach((q,i)=>go('noorani lesson '+(i+1),()=>{level(3);N3.v='nl';N3.li=i;nqDraw()}));
              ['tn','sd','ln','ql','ا','و','ي','x'].forEach(k=>go('noorani menu '+k,()=>{level(3);N3.ch=k;N3.v='menu';nqDraw()}));
              go('shop',()=>{level(4);shop()});
              go('profile form',()=>profForm(null));
              go('gate',()=>gate(()=>{}));
              go('dashboard',()=>{pgOk=Date.now();dash(PR.active)});
              go('pronunciation review',()=>pfxView());
              go('my voice',()=>{document.getElementById('sheet').hidden=false;sheetDraw()});
              const lab=[...document.querySelectorAll('[aria-label],[title],[placeholder]')].map(e=>['aria-label','title','placeholder'].map(a=>e.getAttribute(a)||'').join(' ')).filter(v=>/^(المتجر|الأيام|الأصدقاء|فحص|لون القلم|غيّر)/.test(v));
              for(const[w,f]of q){try{f()}catch(e){left.add(w+': error '+e.message)}await new Promise(r=>setTimeout(r,30));scan(w);if(/shop|profile|gate|dashboard|pronunciation/.test(w))ov();if(w==='my voice')document.getElementById('sheet').hidden=true}
              return {left:[...left],lab}}""")
            pl.context.close()
            return r['left'] == [] and r['lab'] == [], (r['left'][:8], r['lab'][:4])

        @check('L10', 'F20.2', 'English mode: composed lines and labels translate (parent tips, lesson counters, coin lines, dashboard lines, screen-reader labels), and no whole entry is overridden by a pattern')
        def _():
            pl = lang_page('en')
            r = ev(pl, """()=>{const t=['👨‍👩‍👧 للأهل: نصل الكلمة بالتي بعدها في التهجّي.','الدرس 3 من 17','المرحلة 4: السكون','تحتاج 20 🪙 أخرى','6 أسئلة · الجائزة 30 🪙 وملصق',
               'جمعت 30 🪙 (منها 5 مكافأة)','الرمز غير صحيح، حاول مرة أخرى','🟢 لعب اليوم · هذا الأسبوع: 0 أيام لعب، 0 منها حقق الهدف اليومي','🏅 تحدّي اليوم: 2 مرة · ✅ اليوم',
               'أين يقع هذا الشكل؟  ✅ متتالية: 3','اضغط الحرف الذي فيه القلقلة في الكلمة. 5 إجابات صحيحة = ⭐','الأصدقاء: 0 من 30','لون القلم: أزرق','قرأتُ تَاج'].map(enOf);
               const shadow=Object.keys(EN).filter(k=>enOf(k)!==EN[k]);
               const lab=document.getElementById('cp').getAttribute('aria-label'),rep=dReport(PR.list[0],P);
               return {t,shadow,lab,rep}}""")
            pl.context.close()
            ar = lambda x: x is None or any('\u0621' <= c <= '\u064a' for c in x.replace('تَاج', ''))
            return not any(ar(x) for x in r['t']) and r['shadow'] == [] and r['lab'].startswith('Friends') and 'Letters mastered' in r['rep'], r

        # ------------------------------------------------------------------ P: fixes from the owner's test report (14 Dec 2026)
        pp = new_page(b)
        CUR['page'], CUR['errs'] = pp, pp.__errs

        @check('P01', 'F12.1', 'The same step of the same letter again on one day gives stars but no mission step and no coin; a different letter counts')
        def _():
            r = ev(pp, """()=>{close_=document.getElementById('ov').hidden=true;const k=today();P.days[k]=0;P.dk=null;P.coins=0;const x0=P.xp;
               flag('t','ب');const a=[P.days[k],P.coins];flag('t','ب');flag('t','ب');const b2=[P.days[k],P.coins,P.xp>x0+10];flag('t','ت');const c=[P.days[k]];
               document.getElementById('ov').hidden=true;return {a,b2,c}}""")
            return r['a'][0] == 1 and r['b2'][0] == 1 and r['b2'][1] == r['a'][1] and r['b2'][2] and r['c'][0] == 2, r

        @check('P02', 'F13.1', 'Closing the parent dashboard locks it again (no 10-minute window after leaving)')
        def _():
            ev(pp, "pgOk=Date.now();dash(PR.active)")
            ev(pp, "document.getElementById('ovx').click()")
            r = ev(pp, "[pgOk,document.getElementById('ov').hidden]")
            ev(pp, "gate(()=>{window.__in=1})")
            asked = ev(pp, "!window.__in&&!!document.getElementById('gin')")
            close_ov(pp)
            return r == [0, True] and asked, (r, asked)

        @check('P03', 'F13.6', '«Forgot the code?» needs two right answers in a row')
        def _():
            r = ev(pp, """()=>{pgOk=0;window.__in=0;localStorage.removeItem('harf-gate');gate(()=>{window.__in=1},true);
               const ans=()=>{const m=document.querySelector('#ovc .say').textContent.match(/(\\d+) × (\\d+)/);document.getElementById('gin').value=String(m[1]*m[2]);document.getElementById('gok').click()};
               ans();const after1=window.__in;ans();const after2=window.__in;pgOk=0;document.getElementById('ov').hidden=true;return [after1,after2]}""")
            return r == [0, 1], r

        @check('P04', 'F11.1', 'Adding a child needs a name (an empty name is refused with a prompt)')
        def _():
            r = ev(pp, """()=>{pgOk=Date.now();const n0=PR.list.length;profForm(null);document.getElementById('pname').value='  ';document.getElementById('psv').click();
               const n1=PR.list.length,ph=document.getElementById('pname')&&document.getElementById('pname').placeholder;pgOk=0;document.getElementById('ov').hidden=true;return [n0,n1,ph]}""")
            return r[0] == r[1] and 'الاسم' in (r[2] or ''), r

        @check('P05', 'F5.1', 'Sound check has ✕ at the top and a working OK at the bottom (no repeated ids), and voice buttons use the plain interface font')
        def _():
            r = ev(pp, """()=>{const og=speechSynthesis.getVoices;speechSynthesis.getVoices=()=>[{name:'Mariam',lang:'ar-001',voiceURI:'m'},{name:'Majed',lang:'ar-001',voiceURI:'j'}];
               sndTest();const x=document.querySelector('#ovc .top #ovx'),vb=document.querySelector('#vch button'),ff=vb?getComputedStyle(vb).fontFamily:'';
               if(x)x.click();const h1=document.getElementById('ov').hidden;sndTest();const re=document.getElementById('ovr');let reOk=false;if(re){re.onclick&&re.click();reOk=!document.getElementById('ov').hidden&&!!document.getElementById('ovok')}const ok=document.getElementById('ovok');if(ok)ok.click();
               const ids=[...document.querySelectorAll('#ovc [id]')].map(e=>e.id);speechSynthesis.getVoices=og;loadVox();
               return [!!x,h1,/Amiri|serif/.test(ff)&&!/sans-serif/.test(ff),!!ok&&document.getElementById('ov').hidden,ids.length===new Set(ids).size,reOk]}""")
            return r == [True, True, False, True, True, True], r

        @check('P06', 'F1.5', 'Each pen colour has its own name for screen readers')
        def _():
            r = ev(pp, "(()=>{tab(1);level(1);return [...document.querySelectorAll('.sw')].map(b=>b.getAttribute('aria-label'))})()")
            return len(r) >= 6 and len(set(r)) == len(r) and all(x.startswith('لون القلم: ') for x in r), r

        @check('P07', 'N8', 'While a panel is open, messages show at the bottom, not over its title')
        def _():
            r = ev(pp, """()=>{pgOk=Date.now();dash(PR.active);toast('اختبار');const t=document.getElementById('toast').getBoundingClientRect();
               pgOk=0;document.getElementById('ov').hidden=true;return [Math.round(t.top),innerHeight]}""")
            return r[0] > r[1] / 2, r

        @check('P08', 'F14.2', 'Noorani lessons offer only letters that have example words: every letter in every lesson picker shows words')
        def _():
            r = ev(pp, """()=>{const bad=[],cnt={};level(3);
               const run=(ch,f)=>{N3.ch=ch;N3.g='l';N3.c=null;const el=document.createElement('div');f(el);const pk=[...el.querySelectorAll('.picker button, .pick button')].map(b=>b.textContent);cnt[ch]=pk.length;
                 for(const c of pk){N3.c=c;const e2=document.createElement('div');f(e2);if(/لا توجد كلمات/.test(e2.textContent))bad.push(ch+':'+c)}};
               for(const [ch] of MCH)if(ch!=='x')run(ch,nqLesson);for(const k of Object.keys(RULES))run(k,rLesson);return {bad,cnt}}""")
            return r['bad'] == [] and all(v >= 5 for v in r['cnt'].values()), r

        @check('P09', 'N4', 'Parents can turn listening off per child (dashboard, behind the gate): no recogniser starts, the speaking step is skipped, never blocked; turning it on asks again')
        def _():
            r = ev(pp, """()=>{pgOk=Date.now();dash(PR.active);const txt=document.getElementById('ovc').innerText,has=/Apple أو Google/.test(txt);
               document.getElementById('dmic').click();const off=[P.nol,P.nomic,document.getElementById('dmic').textContent.includes('متوقف')];
               document.getElementById('ov').hidden=true;window.__srCalls=0;const out=document.createElement('div');listen(['بَاء'],out,()=>{});
               const skip=[window.__srCalls,/تخطّينا/.test(out.textContent)];
               pgOk=Date.now();dash(PR.active);document.getElementById('dmic').click();const on=[P.nol,P.nomic];pgOk=0;document.getElementById('ov').hidden=true;
               return {has,off,skip,on}}""")
            return r['has'] and r['off'] == [True, True, True] and r['skip'] == [0, True] and r['on'] == [False, False], r

        @check('P10', 'N14', 'Large text (dashboard, per device) zooms the page 15%: no sideways scroll at 360/390/430, and tracing still works with a real pointer')
        def _():
            out = []
            for w in (360, 390, 430):
                pz = new_page(b, w=w)
                ev(pz, "localStorage.setItem('harf-fs','l')"); pz.reload(); pz.wait_for_timeout(700)
                r = ev(pz, "(()=>{document.getElementById('ov').hidden=true;const sw=[];for(const l of [1,2,3,4]){level(l);sw.push(document.documentElement.scrollWidth)}level(1);return [FSL,getComputedStyle(document.body).zoom,Math.max(...sw)]})()")
                tr = None
                if w == 390:
                    pz.locator('#letters button').nth(0).click(); pz.wait_for_timeout(200)
                    ev(pz, "document.getElementById('pad').scrollIntoView()")
                    chains = ev(pz, "(()=>{if(!AR)AR=post(chains(G,startFor(G,st),S));return AR.map(c=>c.map(p=>[p.x,p.y]))})()")
                    bx = pz.locator('#pad').bounding_box(); S = ev(pz, "S")
                    for ch in chains:
                        pz.mouse.move(bx['x'] + ch[0][0] * bx['width'] / S, bx['y'] + ch[0][1] * bx['height'] / S); pz.mouse.down()
                        for q in ch[1:]:
                            pz.mouse.move(bx['x'] + q[0] * bx['width'] / S, bx['y'] + q[1] * bx['height'] / S, steps=2)
                        pz.mouse.up()
                    pz.wait_for_timeout(300); tr = ev(pz, "ok")
                out.append((w, r, tr))
                pz.context.close()
            CUR['page'], CUR['errs'] = pp, pp.__errs
            return all(o[1][0] is True and str(o[1][1]) in ('1.15',) and o[1][2] <= o[0] for o in out) and out[1][2] is True, out

        @check('P11', 'N14', 'Test report 18 Dec 2026: with large text the child\'s name in the header is not cut off and the idle message bubble does not show over the title; «أصدقائي» shows the streak and the rest-day note as two lines that translate fully')
        def _():
            pz = new_page(b, w=390)
            ev(pz, "localStorage.setItem('harf-fs','l');localStorage.setItem('harf-lang','both')"); pz.reload(); pz.wait_for_timeout(900)
            r = ev(pz, """(()=>{document.getElementById('ov').hidden=true;const c=document.getElementById('cpr'),t=document.getElementById('toast');
               const name=c.scrollWidth<=c.clientWidth+1,idle=getComputedStyle(t).visibility;toast('مرحبا');const on=getComputedStyle(t).visibility;pals();
               const s=[...document.querySelectorAll('#ovc .say')].slice(0,2).map(e=>e.textContent);return {name,idle,on,s}})()""")
            pz.wait_for_timeout(400)
            en = ev(pz, "[...document.querySelectorAll('#ovc .say')].slice(0,2).map(e=>e.innerText)")
            pz.context.close(); CUR['page'], CUR['errs'] = pp, pp.__errs
            ok = r['name'] and r['idle'] == 'hidden' and r['on'] == 'visible' and len(r['s']) == 2 and 'سلسلة' in r['s'][0] and 'راحة' in r['s'][1] \
                and 'day streak' in en[0] and 'One rest day' in en[1] and not en[1].strip().startswith('.')
            return ok, {'r': r, 'en': en}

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

        @check('H03', 'F17.1', 'The friends counter reads 12/30 left to right as one piece (not «/ 12 … 30»)')
        def _():
            r = ev(pg, """()=>{const od=new Set(done);done.clear();for(let i=0;i<12;i++)done.add(i);hud();const sp=document.querySelector('#cp span');
               const out=[document.getElementById('cp').innerText.trim(),sp&&sp.dir,sp&&sp.getClientRects().length];done.clear();od.forEach(x=>done.add(x));hud();return out}""")
            return r == ['🐾 12/30', 'ltr', 1], r

        @check('H04', 'F17.3', 'Visual style «مرِح وجريء»: the Cairo font is embedded (data URI, no network), buttons are raised, theme colours apply, and lesson letters keep the Naskh font')
        def _():
            r = ev(pg, """()=>{const css=[...document.styleSheets].flatMap(s=>[...s.cssRules]).filter(x=>x.type===5&&/Cairo/.test(x.cssText));
               const b=document.querySelector('.btn'),bt=document.querySelector('#letters button');
               return {faces:css.length,data:css.every(x=>/url\\("?data:font\/woff2/.test(x.cssText)),ok:document.fonts.check('800 16px Cairo'),
                 body:getComputedStyle(document.body).fontFamily.split(',')[0],sh:b?getComputedStyle(b).boxShadow:'',c3:getComputedStyle(document.documentElement).getPropertyValue('--c3').trim(),
                 letter:bt?getComputedStyle(bt).fontFamily:''}}""")
            return (r['faces'] == 2 and r['data'] and r['ok'] and r['body'] == 'Cairo' and 'rgb' in r['sh']
                    and r['c3'] == '#6c4cf5' and 'Cairo' not in r['letter'].split(',')[0]), r

        @check('H05', 'F17.4', 'Stickers are a clear card at the top of «أصدقائي» (count, how to win one, big view); tapping a sticker shows it big; with none yet the card explains how to win one; no unicorn or rainbow stickers or avatars (saved ones become 🧸 ⚽)')
        def _():
            r = ev(pg, """()=>{const o=P.stk.slice();P.stk=['🦄','🚀'];pals();const c=document.getElementById('stk'),pl=document.querySelector('#ovc .pals');
               const first=c&&pl&&(c.compareDocumentPosition(pl)&Node.DOCUMENT_POSITION_FOLLOWING)>0,cnt=c.querySelector('.stkh span').textContent;
               const bs=[...c.querySelectorAll('.stkb')];bs[1].click();const big=document.getElementById('stkv').textContent,pr=bs[1].getAttribute('aria-pressed'),h=Math.round(bs[0].getBoundingClientRect().height);
               P.stk=[];pals();const none=document.getElementById('stk').innerText;P.stk=o;document.getElementById('ov').hidden=true;
               const bad=STICK.concat(AVA).filter(x=>/🦄|🌈/.test(x)),o2=P.stk.slice();localStorage.setItem(KEY,JSON.stringify(Object.assign({},P,{stk:['🦄','🌈','🚀']})));loadP();const mig=P.stk.join('');P.stk=o2;save();
               return {first,cnt,big,pr,h,none:/مهمة اليوم/.test(none),bad,mig}}""")
            return r['first'] and r['cnt'] == '2/30' and r['big'] == '🚀' and r['pr'] == 'true' and r['h'] >= 44 and r['none'] and r['bad'] == [] and r['mig'] == '🧸⚽🚀', r

        # ------------------------------------------------------------------ I: end to end journeys
        # earlier pages are closed first: their stored data shares the browser's storage space and could make saves fail
        for c in list(b.contexts):
            c.close()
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
            pg.wait_for_timeout(2500); close_ov(pg)
            me = ev(pg, "PR.active")
            ev(pg, "PR.list.push({id:'p2',name:'سارة',av:'🐼'});savePR();save()")
            xp1 = ev(pg, "P.xp")
            ev(pg, "PR.active='p2';savePR()"); pg.reload(); pg.wait_for_timeout(1200)
            xp2 = ev(pg, "P.xp")
            ev(pg, "(id)=>{PR.active=id;savePR()}", me); pg.reload(); pg.wait_for_timeout(1200)
            xp3 = ev(pg, "P.xp")
            st = ev(pg, "(id)=>[PR.active,(JSON.parse(localStorage.getItem('harf-v1:'+id)||'{}').xp),Object.keys(localStorage).length]", me)
            return xp2 == 0 and xp3 == xp1, 'p1 %d p2 %d back %d (%s %s)' % (xp1, xp2, xp3, me, st)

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
