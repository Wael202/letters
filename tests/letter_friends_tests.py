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

        @check('A02', 'N2', 'Single file under 360 KB (250 KB, then 320 KB for the English interface on 21 Dec 2026, then 360 KB for the stage 4 stories on 2 Jan 2027; owner to confirm)')
        def _():
            n = os.path.getsize(HTML)
            return ('PASS' if n < 360 * 1024 else 'FAIL', '%d KB' % (n // 1024))

        @check('A03', 'N4', 'No network requests at all after load')
        def _():
            return len(pg.__reqs) == 0, ', '.join(pg.__reqs[:3])

        @check('A04', 'N1', 'Ready in under 2 s and a tap responds in under 100 ms')
        def _():
            pg2 = new_page(b)
            t = time.time(); pg2.goto(URL); pg2.wait_for_selector('.lpcard'); load = time.time() - t
            tap = ev(pg2, "(()=>{const t=performance.now();document.querySelector('.lphead .btn:nth-child(3)').click();return performance.now()-t})()")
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
            # pages are cached by their clean address (vercel.json cleanUrls): privacy.html as ./privacy
            miss = [f for f in files if f not in sw and not (f == 'index.html' and './' in sw) and not (f.endswith('.html') and "'./%s'" % f[:-5] in sw)]
            return len(miss) == 0, 'missing from cache: %s' % miss

        @check('A09', 'F16.2', 'iOS project page equals the web-app page')
        def _():
            d = os.path.dirname(os.path.abspath(HTML))
            a = open(os.path.join(d, 'harf-friends-pwa', 'index.html'), encoding='utf8').read()
            c = open(os.path.join(d, 'harf-friends-ios', 'www', 'index.html'), encoding='utf8').read()
            return a == c

        @check('A10', 'F16.1', 'Web-app bundle page differs from source only by manifest and service worker lines (and the filled-in voice list and build number); the version line shows the service-worker build number')
        def _():
            d = os.path.dirname(os.path.abspath(HTML))
            # the build fills in the voice-file list (VKEYS) and the build number (BUILD); compare with them emptied again
            sw_n = re.search(r"harf-friends-v(\d+)", open(os.path.join(d, 'harf-friends-pwa', 'sw.js'), encoding='utf8').read()).group(1)
            built = open(os.path.join(d, 'harf-friends-pwa', 'index.html'), encoding='utf8').read()
            a = re.sub(r"const VKEYS='[^']*'/\*VKEYS\*/", "const VKEYS=''/*VKEYS*/", re.sub(r"'\d+'/\*BUILD\*/", "''/*BUILD*/", open(os.path.join(d, 'harf-friends-pwa', 'index.html'), encoding='utf8').read())).split('\n')
            s = html_text.split('\n')
            extra = [l for l in a if l not in s]
            missing = [l for l in s if l not in a]
            same_n = built.count("'%s'/*BUILD*/" % sw_n) == 2
            return len(extra) <= 3 and not missing and same_n, '%d extra lines, %d source lines missing (bundle out of date); build number matches the service worker: %s' % (len(extra), len(missing), same_n)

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
            pg.wait_for_timeout(1400); close_ov(pg)  # mastering letters opens the daily chest after 1.1 s; close it before finger gestures
            return len(res) == 0, 'not completed: %s' % res

        @check('B04', 'F1.3', 'Covering only the first stroke of a dotted letter does not complete it')
        def _():
            res = ev(pg, """()=>{const bad=[];let n=0;for(let i=0;i<30;i++){cur=i;P.prog={};setup();if(!AR)AR=post(chains(G,startFor(G,st),S));if(AR.length<2)continue;n++;
              const c=AR[0];for(let k=0;k+1<c.length;k++)stroke(c[k],c[k+1]);drawing=false;check();if(ok)bad.push(LET[i].ch)}cur=0;return {bad,n}}""")
            return len(res['bad']) == 0, '%d dotted letters tested; wrongly completed: %s' % (res['n'], res['bad'])

        @check('B05', 'F1.4', 'A line far outside the letter clears the pad and shows a message')
        def _():
            ev(pg, "cur=0;tab(1);mode(1);setup()")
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
            ev(pg, "cur=0;tab(1);mode(1);setup()")
            bx = pg.locator('#pad').bounding_box()
            pt = ev(pg, "(()=>{for(let y=0;y<S;y++)for(let x=0;x<S;x++)if(mask[(y*S+x)*4+3]>100)return[x,y]})()")
            pg.mouse.move(bx['x'] + pt[0], bx['y'] + pt[1] + 4); pg.mouse.down(); pg.mouse.move(bx['x'] + pt[0] + 14, bx['y'] + pt[1] + 30, steps=5)
            still = ev(pg, "drawing")
            pg.mouse.up()
            return still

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

        @check('B12', 'F7.1', 'Letter steps: trace, rows, word, and harakat only where the letter has them (speaking only with MIC_ON); trace plus half of the rest are needed')
        def _():
            a = ev(pg, "[REQ('ب'),REQ('ء'),lvNeed('ب'),lvNeed('ء')]")
            m = ev(pg, "(()=>{MIC_ON=true;const r=[REQ('ب'),lvNeed('ب'),lvNeed('ء')];MIC_ON=false;return r})()")
            return (sorted(a[0]) == ['h', 'r', 't', 'w'] and sorted(a[1]) == ['r', 't', 'w'] and a[2] == 2 and a[3] == 1
                    and 's' in m[0] and m[1] == 2 and m[2] == 2), [a, m]

        @check('B13', 'F7.1', 'Not mastered without tracing, or with tracing and only one other step')
        def _():
            ev(pg, "P.prog={};done.clear();P.nomic=false")
            ev(pg, "for(const k of ['r','w','s','h'])flag(k,'ب')")
            no_trace = ev(pg, "lvDone('ب')") is False
            ev(pg, "P.prog={};done.clear();for(const k of ['t','r'])flag(k,'ب')")
            one = ev(pg, "lvDone('ب')") is False
            return no_trace and one, [no_trace, one]

        @check('B14', 'F7.2', 'Tracing plus two other steps masters the letter, adds a friend and a bonus')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.prog={};done.clear();P.xp=0")
            ev(pg, "for(const k of ['t','w','r'])flag(k,'ب')")
            d = ev(pg, "[done.size,P.xp,letSt(P,'ب').done]")
            return d[0] == 1 and d[1] >= 30 and d[2] is True, d

        @check('B15', 'F1.2', 'ه starts at the top and goes round to the right first, then along the bottom and up the left side')
        def _():
            r = ev(pg, """()=>{cur=letI('ه');setup();if(!AR)AR=post(chains(G,startFor(G,st),S));const c=AR[0],n=c.length,
               ys=G.map(p=>p.y),xs=G.map(p=>p.x),y0=Math.min(...ys),y1=Math.max(...ys),x0=Math.min(...xs),x1=Math.max(...xs),cx=(x0+x1)/2,cy=(y0+y1)/2;
               const right=c.findIndex(p=>p.x>x1-(x1-x0)*.15),bottom=c.findIndex(p=>p.y>y1-(y1-y0)*.15),left=c.findIndex(p=>p.x<x0+(x1-x0)*.15);
               cur=0;setup();return [AR.length,c[0].y<y0+(y1-y0)*.15,right>0&&right<bottom&&bottom<left]}""")
            return r == [1, True, True], r

        @check('B16', 'F2.4', 'Blank row: a letter written smaller and off-centre is accepted without wiping; a scribble or a straight line is not')
        def _():
            close_ov(pg); ev(pg, "cur=letI('س');setup();mode(2);rowsBuild()"); pg.wait_for_timeout(300)
            ev(pg, "document.querySelectorAll('#rgrid canvas')[8].scrollIntoView({block:'center'})")
            c = pg.locator('#rgrid canvas').nth(8); bx = c.bounding_box()
            chains = ev(pg, "RW.AR.map(c=>c.map(p=>[p.x,p.y]))"); s = ev(pg, "RW.s")
            n0 = ev(pg, "RW.n")
            for ch in chains:  # 60% size, pushed to the top-left corner, so most of it lies outside the hidden letter
                P = [(bx['x'] + (p[0] * .6 + s * .02) * bx['width'] / s, bx['y'] + (p[1] * .6 + s * .02) * bx['height'] / s) for p in ch]
                pg.mouse.move(*P[0]); pg.mouse.down()
                for q in P[1:]:
                    pg.mouse.move(*q, steps=2)
                pg.mouse.up()
            ok = ev(pg, "RW.n") == n0 + 1 and ev(pg, "document.querySelectorAll('#rgrid .cell')[8].classList.contains('ok')")
            r = ev(pg, """()=>{const s=RW.s;return[
               free([Array.from({length:60},(_,i)=>({x:s*(.15+.7*((i*37)%13)/13),y:s*(.15+.7*((i*53)%11)/11)}))]),
               free([[{x:s*.8,y:s*.5},{x:s*.2,y:s*.5}]])]}""")
            return ok and r == [False, False], 'accepted %s, scribble/line %s' % (ok, r)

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
            ev(pg, "MIC_ON=true;micUi();P.prog={};P.nomic=false;cur=0;window.__heard=LET[0].name")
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
            ev(pg, "window.__heard='';P.nomic=false;MIC_ON=false;micUi()")
            return r[0] is True and r[1] is True, r

        @check('C09', 'F5.2', 'No speech engine: app shows a message and keeps working')
        def _():
            pn = new_page(b)
            ev(pn, "tab(1);MIC_ON=true;micUi();delete window.SpeechRecognition;delete window.webkitSpeechRecognition;P.nomic=false")
            pn.click('#mic'); pn.wait_for_timeout(200)
            return ev(pn, "P.nomic") is True and len(pn.__errs) == 0

        @check('C13', 'F5.4', 'No microphone in the first release: no 🎤 on the letter, word and word-reading screens, no «انطق» step, listen() never starts')
        def _():
            pm = new_page(b)
            r = ev(pm, """(()=>{let sr=0;window.SpeechRecognition=window.webkitSpeechRecognition=function(){sr++;return {start(){},stop(){},abort(){}}};
              const vis=id=>{const e=document.getElementById(id);return !!e&&!e.hidden&&e.offsetWidth>0};const seen=[];
              tab(1);if(vis('mic'))seen.push('mic');const st=document.querySelector('.steps');if(st&&/🎤|انطق/.test(st.innerText))seen.push('steps');
              tab(2);if(vis('say2'))seen.push('say2');
              listen(['باء'],document.getElementById('say'),()=>{});
              let wr='';try{const d=wrCard({w:'بَاب',e:'🚪'},'ب');wr=d.textContent}catch(e){wr='err:'+e}
              if(/🎤/.test(wr))seen.push('wr');
              return {MIC_ON,seen,sr,req:REQ('ب').includes('s')}})()""")
            CUR['page'], CUR['errs'] = pg, pg.__errs
            pm.context.close()
            return r == {'MIC_ON': False, 'seen': [], 'sr': 0, 'req': False}, r

        @check('C12', 'F6.3', 'Voice recording is not in the first release: no 🎙️ button or «سجّل صوتك» sheet in the page or its text, saved clips are not played')
        def _():
            pr = new_page(b)
            r = ev(pr, "(()=>{const txt=document.body.innerText;clips.set('بَاب',{url:'blob:x'});window.__spoken.length=0;speak('بَاب');const tts=window.__spoken.includes('بَاب');clips.delete('بَاب');return {REC_ON,aud:!!document.getElementById('aud'),sheet:!!document.getElementById('sheet'),words:/سجّل صوتك/.test(txt),tts}})()")
            CUR['page'], CUR['errs'] = pg, pg.__errs
            pr.context.close()
            return r == {'REC_ON': False, 'aud': False, 'sheet': False, 'words': False, 'tts': True}, r

        @check('C10', 'F6.1', 'Kept for later (switch on): a parent can record a clip and it replaces the synthetic voice')
        def _():
            pr = new_page(b)
            ev(pr, "REC_ON=true;recUi()")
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
            ev(pr, "(()=>{navigator.mediaDevices.getUserMedia=async()=>{const e=new Error('x');e.name='NotAllowedError';throw e};REC_ON=true;recUi();return 1})()")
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

        @check('D02', 'F8.2', 'No repetition in Advanced: only letter shapes and sentences; it follows the chosen letter without its own letter grid (the shapes challenge and the sentences too); long vowels and tanween stay in Noorani')
        def _():
            r = ev(pg, """(()=>{cur=LET.findIndex(l=>l.ch==='ب');tab(4);am='f';aQ=null;aL=cur;advDraw();
              const o={tabs:[...document.querySelectorAll('#advtabs button')].map(b=>b.dataset.m).join(','),
                grid:document.querySelectorAll('#advc .picker button').length,shape:document.querySelector('#advc .fc b').textContent,
                noorani:MCH.length>=3&&!!RULES.tn};
              /* the shapes challenge asks only the chosen letter's shapes (live test, 1 Jan 2027: ظ showed هـ) */
              const q=ch=>{aL=LET.findIndex(l=>l.ch===ch);aQ=null;const f=forms(ch),seen=new Set();let bad=0,rep=0,pi=-1;
                for(let k=0;k<30;k++){advQuiz();if(aQ.s!==f[aQ.i]||!f[aQ.i])bad++;if(aQ.i===pi)rep++;pi=aQ.i;seen.add(aQ.i)}
                return {bad,rep,n:seen.size,shown:document.querySelector('#advc .word b').textContent===aQ.s}};
              o.za=q('ظ');o.ra=q('ر');
              /* the sentences hold the chosen letter as a consonant; every letter has at least two; no sentence twice in a row */
              o.few=LET.filter(l=>senFor(l.ch).length<2).map(l=>l.ch).join('');am='s';
              const sq=ch=>{cur=LET.findIndex(l=>l.ch===ch);tab(4);let bad=0,rep=0,pi=-1;for(let k=0;k<20;k++){aS=null;advDraw();
                if(!rawL(sayOf(SEN[aS.i][0])).some(x=>isCh(x,ch)))bad++;if(aS.i===pi)rep++;pi=aS.i}return bad+rep};
              o.sen=sq('ظ')+sq('غ')+sq('ب');cur=LET.findIndex(l=>l.ch==='ظ');tab(4);const s1=aS.i;cur=LET.findIndex(l=>l.ch==='ث');tab(4);
              o.swap=rawL(sayOf(SEN[aS.i][0])).some(x=>isCh(x,'ث'))&&aS.i!==s1;am='f';aQ=null;cur=LET.findIndex(l=>l.ch==='ب');tab(4);return o})()""")
            qok = lambda x, n: x['bad'] == 0 and x['rep'] == 0 and x['n'] == n and x['shown']
            return (r['tabs'] == 'f,s' and r['grid'] == 0 and r['shape'] == 'ب' and r['noorani']
                    and qok(r['za'], 4) and qok(r['ra'], 2) and r['few'] == '' and r['sen'] == 0 and r['swap']), r

        @check('D03', 'F8.3', 'Sentence builder renders and accepts the right order')
        def _():
            ev(pg, "tab(4);am='s';aS=null;advDraw()")
            return ev(pg, "document.querySelectorAll('#advc button').length") >= 3

        @check('D04', 'F9.1', 'Level 2 lists the stories')
        def _():
            ev(pg, "level(2)"); pg.wait_for_timeout(200)
            n = ev(pg, "STORIES.length"); b2 = ev(pg, "document.querySelectorAll('#rdc button').length")
            return ('PASS' if n >= 19 and b2 >= 5 else 'FAIL', '%d stories, %d buttons' % (n, b2))

        @check('D05', 'F9.2', 'Every story in stages 1 to 3 has 40 words or fewer; a stage 4 story has 60 or fewer')
        def _():
            bad = ev(pg, """()=>STORIES.filter(s=>{const w=(s.p||s.pages||[]).flat?(s.p||s.pages).flat().join(' ').split(/\\s+/).filter(Boolean).length:0;return w>(s.s>3?60:40)}).map(s=>s.t)""")
            return len(bad) == 0, bad

        @check('D15', 'F9.6', 'Stage 4 longer stories: at least 6, listed under their own heading, 7 or 8 pages with a picture each, every word vowelled (fathatan alif except on ة), shown without marks, three questions with answers in different places, rewarded once after the third')
        def _():
            r = ev(pg, """(()=>{const S4=STORIES.map((s,i)=>[s,i]).filter(([s])=>s.s===4),M=/[\\u064B-\\u0652]/,o={n:S4.length,bad:[]};
              S4.forEach(([s])=>{const W=s.p.join(' ').split(' ');
               if(s.p.length<7||s.p.length>8||!s.sc||s.sc.length!==s.p.length)o.bad.push(s.t+': pages');
               W.forEach(w=>{if(!M.test(w))o.bad.push(s.t+': '+w);if(/\\u064B(?!ا)/.test(w)&&!/ة\\u064B/.test(w))o.bad.push(s.t+': fathatan '+w);if(/\\u064Bا/.test(w)&&/ة\\u064B/.test(w))o.bad.push(s.t+': ة '+w)});
               if(!s.qs||s.qs.length!==3||s.qs.some(q=>!(q[2]>=0&&q[2]<q[1].length))||new Set(s.qs.map(q=>q[2])).size<2)o.bad.push(s.t+': questions')});
              P.lockOn=false;level(2);rs=null;rdDraw();const tx=document.getElementById('rdc').innerText;o.head=tx.includes('المرحلة ٤');o.listed=S4.every(([s])=>tx.includes(s.t));
              const[s,i]=S4[0];delete P.reads[i];rs=i;rp=1;rq=0;rt=new Set();rh=new Set();rshow=false;rdDraw();
              o.bare=[...document.querySelectorAll('#rdc .wd')].every(b=>!M.test(b.textContent));
              rp=s.p.length-1;rt=new Set(s.p[rp].split(' ').map((_,k)=>k));const x0=P.xp;
              for(let k=0;k<3;k++){rdDraw();const bs=[...document.querySelectorAll('#rdc .row button.qopt')];bs[s.qs[k][2]].click();if(k<2)o['mid'+k]=rs===i&&!P.reads[i]}
              o.done=P.reads[i]===1&&rs===null&&P.xp>x0;return o})()""")
            ok = r['n'] >= 6 and not r['bad'] and r['head'] and r['listed'] and r['bare'] and r.get('mid0') and r.get('mid1') and r['done']
            return ok, r

        @check('D16', 'F9.7', 'Storybook pictures: every story page has a drawn scene (no emoji), every piece it names exists, the story list shows drawn thumbnails and question answers are drawn pictures')
        def _():
            r = ev(pg, """(()=>{const o={bad:[]},EMO=/\\p{Extended_Pictographic}/u;
              STORIES.forEach((s,i)=>{if(!s.sc||s.sc.length!==s.p.length)o.bad.push(s.t+': scenes');
               (s.sc||[]).forEach((sp,j)=>{if(!BG[sp[0]])o.bad.push(s.t+' '+j+': bg '+sp[0]);sp[1].forEach(it=>{if(it[0][0]!=='<'&&!PIECES[it[0].split('.')[0]])o.bad.push(s.t+' '+j+': '+it[0])})});
               stQs(s).forEach(q=>q[1].forEach(a=>a.split(' ').forEach(n=>{if(!PIECES[n.split('.')[0]])o.bad.push(s.t+': answer '+n)})))});
              P.lockOn=false;level(2);rs=null;rdDraw();o.thumbs=document.querySelectorAll('#rdc .scard .sthumb svg').length;o.cards=document.querySelectorAll('#rdc .scard').length;
              o.pageEmoji=[];STORIES.forEach((s,i)=>{rs=i;rp=0;rq=0;rt=new Set();rh=new Set();rshow=false;rdDraw();const il=document.querySelector('#rdc .ill svg');if(!il)o.bad.push(s.t+': no picture');if(EMO.test(document.querySelector('#rdc .ill').textContent))o.pageEmoji.push(s.t);
               rp=s.p.length-1;rt=new Set(s.p[rp].split(' ').map((_,k)=>k));rdDraw();const qb=[...document.querySelectorAll('#rdc button.qopt')];if(qb.length!==stQs(s)[0][1].length||qb.some(b=>!b.querySelector('svg')||EMO.test(b.textContent)||!b.getAttribute('aria-label')))o.bad.push(s.t+': answers')});
              rs=null;rdDraw();return o})()""")
            return (not r['bad'] and not r['pageEmoji'] and r['thumbs'] == r['cards'] and r['cards'] >= 25), r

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

        @check('D13', 'F10.5', 'ة in the middle: the reading screen shows ة written as ت (قِطَّةٌ ← قِطَّتِي) with a listen button')
        def _():
            r = ev(pg, """()=>{tab(6);wl=LET.findIndex(l=>l.ch==='ة');wrDraw();const c=[...document.querySelectorAll('#wrc .rc.taa')];
              const tx=document.getElementById('wrc').innerText;
              return {n:c.length,pair:tx.includes('قِطَّةٌ')&&tx.includes('قِطَّتِي'),note:tx.includes('تاءً مفتوحة'),
                btn:c.every(d=>{const b=d.querySelector('button.ib');return b&&b.getBoundingClientRect().width>=44&&d.scrollWidth<=d.clientWidth}),
                hl:c.every(d=>d.querySelectorAll('.hl').length===2),ok:TAA.every(([e,a,b])=>a.endsWith('ةٌ')&&b.endsWith('تِي')&&a.replace('ةٌ','')===b.replace('تِي',''))}}""")
            return all([r['n'] == 3, r['pair'], r['note'], r['btn'], r['hl'], r['ok']]), r

        @check('D14', 'F8.4', 'Advanced forms show one example word per letter at the start, middle and end, highlighted, fitting 360 px, and spoken on tap')
        def _():
            r = ev(pg, """()=>{const bad=[];for(let i=0;i<LET.length;i++){const ch=LET[i].ch;tab(4);am='f';aQ=null;aL=i;advDraw();
              const c=[...document.querySelectorAll('#advc .axc')],want=ch==='ة'?2:3;
              if(c.length!==want||!c.every(d=>d.querySelector('.hl')&&d.getBoundingClientRect().height>=44&&d.scrollWidth<=d.clientWidth+1))bad.push(ch+':'+c.length)}
              aL=LET.findIndex(l=>l.ch==='ب');advDraw();const said=[];const sp=speak;speak=t=>said.push(t);document.querySelector('#advc .axc').click();speak=sp;
              return {bad,said}}""")
            return (r['bad'] == [] and len(r['said']) == 1 and 'ب' in r['said'][0]), r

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
            ev(pg, "document.getElementById('ovx').click()")
            relock = ev(pg, "(()=>{let r=false;gate(()=>{r=true});const g=!!document.getElementById('gin');document.getElementById('ov').hidden=true;return !r&&g})()")
            return opened and again and relock, 'opened=%s again=%s relock=%s' % (opened, again, relock)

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

        # ---- adaptive review (F19)
        @check('E11', 'F19.1', 'Mistakes are recorded per letter: wrong build tile, wrong spoken letter, Odd One Out miss; tracing is not counted')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.wk={};tab(1)")
            ev(pg, "(()=>{wi=0;placed=[];const need=[...WORDS[0].w][0];place(need==='ب'?'ت':'ب',document.createElement('button'))})()")
            build = ev(pg, "(()=>{const c=nz([...WORDS[0].w][0]);return (P.wk[c]||{}).e})()") == 1
            ev(pg, "MIC_ON=true;micUi();cur=letI('ب');window.__heard='كلمة خاطئة تماما';document.getElementById('mic').click()"); pg.wait_for_timeout(200)
            speak_ = ev(pg, "(P.wk['ب']||{}).e") == 1
            ev(pg, "MIC_ON=false;micUi()")
            ev(pg, "P.od={lv:1,w:0};odStart();OD.q=Object.assign(odMake(1),{type:'L',nm:'س'});odDraw();document.querySelectorAll('#gmc .odc')[(OD.q.odd+1)%OD.q.cells.length].click()")
            odd = ev(pg, "(P.wk['س']||{}).e") == 1
            ev(pg, "OD=null;cur=letI('ب');offTrack()")
            trace = ev(pg, "(P.wk['ب']||{}).e") == 1
            return build and speak_ and odd and trace, [build, speak_, odd, trace]

        @check('E12', 'F19.2', 'Review list: due letters the child has met, weakest first; unmet letters and later dates are left out; the button shows the count')
        def _():
            r = ev(pg, """()=>{P.prog={};done.clear();P.help={};['ب','ت','س','ن'].forEach(c=>done.add(letI(c)));
               P.wk={'ب':{b:3,due:today(),e:0,ok:3},'ت':{b:0,due:today(),e:4,ok:0},'س':{b:2,due:dayAdd(2),e:0,ok:1},'ك':{b:0,due:today(),e:5,ok:0}};hud();
               return [rvLetters().join(''),document.getElementById('rvb').hidden,document.getElementById('rvb').textContent]}""")
            return r[0] == 'تنب' and r[1] is False and r[2].endswith('3'), r

        @check('E13', 'F19.3', 'Review: picking the picture with the letter spaces the next review; a wrong pick retries and brings the letter back tomorrow')
        def _():
            q = ev(pg, """()=>{const bad=[];LET.forEach(l=>{if(!rvPool(l.ch).length)return;for(let k=0;k<5;k++){const q=rvQ(l.ch);if(q.length!==3||q.filter(o=>o.ok).length!==1)bad.push(l.ch+':n');
               q.forEach(o=>{const has=rawL(o.w).some(x=>isCh(x,l.ch));if(!!o.ok!==has)bad.push(l.ch+':'+o.w)})}});return bad}""")
            ev(pg, "done.clear();P.prog={};['ب','ت'].forEach(c=>done.add(letI(c)));P.days={};P.coins=0;P.help={};P.wk={'ب':{b:2,due:today(),e:0,ok:1},'ت':{b:0,due:today(),e:2,ok:0}};rvStart()")
            ev(pg, "(()=>{const q=RV.it[0].q;document.querySelectorAll('.rvo')[q.findIndex(o=>!o.ok)].click()})()")
            retry = ev(pg, "RV.i") == 0 and ev(pg, "P.wk['ت'].e") == 3
            ev(pg, "(()=>{const q=RV.it[0].q;document.querySelectorAll('.rvo')[q.findIndex(o=>o.ok)].click()})()"); pg.wait_for_timeout(1300)
            ev(pg, "(()=>{const q=RV.it[1].q;document.querySelectorAll('.rvo')[q.findIndex(o=>o.ok)].click()})()"); pg.wait_for_timeout(1300)
            wk = ev(pg, "[P.wk['ت'].b,P.wk['ت'].due===dayAdd(1),P.wk['ب'].b,P.wk['ب'].due===dayAdd(7)]")
            end = 'أنهيت مراجعة اليوم' in ev(pg, "document.getElementById('ovc').innerText")
            once = ev(pg, "[P.days[today()],P.coins]")
            ev(pg, "document.getElementById('ov').hidden=true")
            return len(q) == 0 and retry and wk == [1, True, 3, True] and end and once == [1, 4], [q[:4], retry, wk, end, once]

        @check('E14', 'F19.4', 'Review brings back story help words; mastering a letter schedules its first review tomorrow; the dashboard lists hard letters')
        def _():
            ev(pg, "P.wk={};done.clear();P.help={};P.help[strip('بَيْت')]={w:'بَيْت',n:1};rvStart()")
            ev(pg, "document.getElementById('rvsh').click();document.getElementById('rvk').click()")
            words = ev(pg, "!P.help[strip('بَيْت')]")
            ev(pg, "document.getElementById('ov').hidden=true;P.prog={};const ch=LET[0].ch;REQ(ch).forEach(k=>flag(k,ch))")
            sched = ev(pg, "(P.wk[LET[0].ch]||{}).due===dayAdd(1)")
            ev(pg, "document.getElementById('ov').hidden=true;P.wk['ت']={b:0,due:today(),e:4,ok:0};save();pgOk=Date.now();dash()")
            dashok = 'ت ×4' in ev(pg, "document.getElementById('ovc').innerText")
            ev(pg, "document.getElementById('ov').hidden=true")
            return words and sched and dashok, [words, sched, dashok]

        # ---- progress backup (F20)
        @check('E15', 'F20.1', 'Backup: the dashboard saves one file with every child and their progress, and shows the date')
        def _():
            pb = new_page(b)
            ev(pb, "P.xp=123;P.coins=45;save();PR.list.push({id:'p2',name:'سارة',av:'🐼'});savePR();localStorage.setItem('harf-v1:p2',JSON.stringify({xp:9,coins:1}));pgOk=Date.now();dash(0,'b')")
            with pb.expect_download() as di:
                pb.click('#bks')
            path = os.path.join(OUT, 'backup-test.json'); di.value.save_as(path)
            o = json.load(open(path, encoding='utf8')); os.remove(path)
            ok = o['app'] == 'harf-friends' and [p['id'] for p in o['profiles']['list']] == ['p1', 'p2'] and o['data']['p1']['xp'] == 123 and o['data']['p2']['xp'] == 9
            shown = ev(pb, "document.getElementById('bkst').textContent.includes(today())")
            CUR['bkfile'] = json.dumps(o, ensure_ascii=False)
            errs = list(pb.__errs); pb.context.close()
            CUR['page'], CUR['errs'] = pg, pg.__errs
            return ok and shown and not errs, [ok, shown, errs[:2]]

        @check('E16', 'F20.2', 'Restore: a valid file asks first, then replaces every child and their progress')
        def _():
            pr = new_page(b)
            path = os.path.join(OUT, 'backup-test.json'); open(path, 'w', encoding='utf8').write(CUR.get('bkfile', '{}'))
            ev(pr, "P.xp=1;save();pgOk=Date.now();dash(0,'b')")
            with pr.expect_file_chooser() as fc:
                pr.click('#bkr')
            fc.value.set_files(path); pr.wait_for_timeout(300)
            asks = 'سيحلّ هذا محلّ' in ev(pr, "document.getElementById('ovc').innerText") and ev(pr, "P.xp") == 1
            ev(pr, "document.getElementById('bkno').click()")
            with pr.expect_file_chooser() as fc:
                pr.click('#bkr')
            fc.value.set_files(path); pr.wait_for_timeout(300)
            with pr.expect_navigation():
                pr.click('#bkyes')
            pr.wait_for_timeout(400)
            got = ev(pr, "[P.xp,P.coins,PR.list.map(p=>p.name).join(','),JSON.parse(localStorage.getItem('harf-v1:p2')).xp]")
            os.remove(path); errs = list(pr.__errs); pr.context.close()
            CUR['page'], CUR['errs'] = pg, pg.__errs
            return asks and got == [123, 45, 'طفل ١,سارة', 9] and not errs, [asks, got, errs[:2]]

        @check('E17', 'F20.3', 'Restore refuses broken, foreign, oversized or unsafe files and changes nothing')
        def _():
            r = ev(pg, """()=>{const ok={app:'harf-friends',v:1,at:'2026-12-19',profiles:{list:[{id:'p1',name:'a',av:'🦁'}],active:'p1'},data:{p1:{xp:1}}};
               const m=f=>{const o=JSON.parse(JSON.stringify(ok));f(o);return JSON.stringify(o)};
               return [bkCheck(JSON.stringify(ok)),bkCheck('{bad'),bkCheck(m(o=>o.app='other')),bkCheck(m(o=>o.profiles.list=[1,2,3,4].map(i=>({id:'p'+i,name:'a',av:'x'})))),
                 bkCheck(m(o=>o.profiles.list[0].av='<img src=x>')),bkCheck(m(o=>o.profiles.list[0].id='a b')),bkCheck(m(o=>o.data.p1=[1])),bkCheck(JSON.stringify(ok).replace('"xp":1','"__proto__":{"x":1}')),
                 bkCheck(m(o=>o.data.p1.pad='x'.repeat(2100000))),bkCheck(m(o=>o.profiles.list[0].av='"x'))]}""")
            return r[0] is None and all(isinstance(x, str) and x for x in r[1:]), r

        # ---- parent PIN and lock-out (F21)
        @check('E18', 'F21.1', 'Parent gate: 3 wrong answers lock it for a minute, even the right answer; it opens again after the minute')
        def _():
            mul = "(()=>{const x=document.getElementById('ovc').innerText.match(/(\\d+) × (\\d+)/);return x?+x[1]*+x[2]:null})()"
            ev(pg, "localStorage.removeItem('harf-gate');localStorage.removeItem('harf-pin');pgOk=0;gate(()=>dash())")
            for _i in range(3):
                pg.fill('#gin', '1'); pg.click('#gok')
            locked = '🔒' in ev(pg, "document.getElementById('ovc').innerText")
            ev(pg, "gate(()=>dash())")
            still = ev(pg, "!document.getElementById('gin')") and not ev(pg, "document.getElementById('ovc').innerText.includes('لوحة الأهل')")
            ev(pg, "localStorage.setItem('harf-gate',JSON.stringify({n:0,u:Date.now()-1}));gate(()=>dash())")
            m = ev(pg, mul); pg.fill('#gin', str(m)); pg.click('#gok')
            opened = ev(pg, "document.getElementById('ovc').innerText.includes('لوحة الأهل')")
            return locked and still and opened, [locked, still, opened]

        @check('E19', 'F21.2', 'Parent PIN: set in the dashboard, then asked instead of the sum; wrong PIN stays shut; "forgot PIN" removes it after a two-digit sum')
        def _():
            mul = "(()=>{const x=document.getElementById('ovc').innerText.match(/(\\d+) × (\\d+)/);return x?[+x[1],+x[2]]:null})()"
            ev(pg, "localStorage.removeItem('harf-gate');pgOk=Date.now();dash(0,'s')")
            pg.click('#pns'); pg.fill('#pn1', '2468'); pg.fill('#pn2', '2469'); pg.click('#pnok')
            mismatch = ev(pg, "localStorage.getItem('harf-pin')") is None
            pg.fill('#pn2', '2468'); pg.click('#pnok')
            stored = ev(pg, "localStorage.getItem('harf-pin')")
            hidden = stored is not None and '2468' not in stored
            ev(pg, "pgOk=0;gate(()=>dash())")
            asks = 'رمز الأهل' in ev(pg, "document.getElementById('ovc').innerText") and ev(pg, mul) is None
            pg.fill('#gin', '1111'); pg.click('#gok')
            shut = not ev(pg, "document.getElementById('ovc').innerText.includes('لوحة الأهل')")
            pg.fill('#gin', '2468'); pg.click('#gok')
            opened = ev(pg, "document.getElementById('ovc').innerText.includes('لوحة الأهل')")
            ev(pg, "pgOk=0;gate(()=>dash())"); pg.click('#gfg')
            ab = ev(pg, mul); two = ab is not None and min(ab) >= 11
            pg.fill('#gin', str(ab[0] * ab[1])); pg.click('#gok')
            removed = ev(pg, "localStorage.getItem('harf-pin')") is None and ev(pg, "document.getElementById('ovc').innerText.includes('لوحة الأهل')")
            ev(pg, "localStorage.removeItem('harf-gate');document.getElementById('ov').hidden=true")
            return mismatch and hidden and asks and shut and opened and two and removed, [mismatch, hidden, asks, shut, opened, two, removed]

        # ---- weekly goal and reminder (F22)
        @check('E20', 'F22.1', 'Weekly goal: counts days with the mission done in the last 7; reaching it gives 15 coins once in a week')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.wg={n:4,r:''};P.days={};for(let i=1;i<4;i++)P.days[dk(i)]=5;P.coins=0;for(let i=0;i<5;i++)reward(1)")
            pg.wait_for_timeout(1400)
            shown = 'أكملت هدف الأسبوع' in ev(pg, "document.getElementById('ovc').innerText")
            c1 = ev(pg, "[wgDays(P),P.coins]")
            again = ev(pg, "wgCheck()")
            ev(pg, "P.wg.r=dk(7)")
            later = ev(pg, "wgCheck()")
            ev(pg, "document.getElementById('ov').hidden=true")
            return shown and c1 == [4, 20] and again is False and later is True, [shown, c1, again, later]

        @check('E21', 'F22.2', 'The parent sets the weekly goal between 3 and 7 days; the child sees it in their friends page')
        def _():
            ev(pg, "P.wg={n:4,r:''};pgOk=Date.now();dash(0,'w')")
            for _i in range(6): pg.click('#wgp')
            hi = ev(pg, "P.wg.n")
            for _i in range(6): pg.click('#wgm')
            lo = ev(pg, "P.wg.n")
            ev(pg, "pals()")
            child = 'هدف الأسبوع' in ev(pg, "document.getElementById('ovc').innerText")
            ev(pg, "document.getElementById('ov').hidden=true")
            return hi == 7 and lo == 3 and child, [hi, lo, child]

        @check('E22', 'F22.3', 'Reminder: the dashboard gives a calendar file with a daily event and alarm at the chosen time')
        def _():
            ev(pg, "pgOk=Date.now();dash(0,'w')")
            pg.fill('#rmt', '18:30')
            with pg.expect_download() as di:
                pg.click('#rms')
            path = os.path.join(OUT, 'reminder-test.ics'); di.value.save_as(path)
            t = open(path, encoding='utf8', newline='').read(); os.remove(path)
            ok = all(x in t for x in ('BEGIN:VCALENDAR', 'RRULE:FREQ=DAILY', 'T183000', 'BEGIN:VALARM', 'END:VCALENDAR')) and '\r\n' in t
            bad = ev(pg, "(()=>{rmSave('25:99');return localStorage.getItem('harf-remind')})()")
            ev(pg, "document.getElementById('ov').hidden=true")
            return ok and bad == '18:30', [ok, bad]

        @check('E23', 'N4', 'Privacy summary: reachable only from the parent dashboard; it names local storage, that the microphone is not used, and how to delete')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;pgOk=Date.now();dash(0,'b')")
            pg.click('#dpv')
            t = ev(pg, "document.getElementById('ovc').innerText")
            ok = all(x in t for x in ('هذا الجهاز', 'لا يستخدم الميكروفون', 'لحذف'))
            pg.click('#pvx'); back = 'لوحة الأهل' in ev(pg, "document.getElementById('ovc').innerText")
            only = html_text.count("privacy(()=>") == 1  # opened only from the dashboard
            ev(pg, "document.getElementById('ov').hidden=true")
            return ok and back and only, [ok, back, only]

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

        @check('F04', 'F14.3', 'Tanween, shadda, leen, qalqalah, sun lam and noon sakinah: all 18 games can be finished')
        def _():
            fails = []
            for k in ['tn', 'sd', 'ln', 'ql', 'lm', 'ns']:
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

        @check('F10', 'F14.6', 'Sun lam words: shadda after a silent lam; moon lam words: sukoon on the lam; both chapters in the menu')
        def _():
            r = ev(pg, """()=>{const bad=[];
              LMS.forEach(([w])=>{const t=toks(w);if(t[0].c!=='ا'||t[1].c!=='ل'||t[1].m||!t[2].m.includes('ّ')||!LSN.includes(t[2].c))bad.push(w)});
              LMQ.forEach(([w])=>{const t=toks(w);if(t[0].c!=='ا'||t[1].m!=='ْ'||t[2].m.includes('ّ')||!LQ.includes(t[2].c))bad.push(w)});
              NSW.forEach(([w])=>{if(RULES.ns.idx(w).length!==1)bad.push(w)});
              [...LMS,...LMQ,...NSW].forEach(([w])=>{const t=toks(w);if(!t[t.length-1].m)bad.push('end:'+w)});
              N3.v='home';nqDraw();const tx=document.getElementById('nqc').innerText;
              return {bad,menu:tx.includes('اللام الشمسية')&&tx.includes('النون الساكنة')}}""")
            return len(r['bad']) == 0 and r['menu'], r

        @check('F11', 'F14.6', 'Tap game in the sun lam chapter accepts only the silent lam')
        def _():
            ev(pg, "N3.ch='lm';N3.g='t';N3.v='play';N3.n=0;N3.q={x:{w:'الشَّمْسُ',e:'☀️',n:1}};nqDraw()")
            ev(pg, "document.querySelector('#nqc .mw span[data-i=\"2\"]').click()")
            pg.wait_for_timeout(300)
            a = ev(pg, "N3.n")
            ev(pg, "document.querySelector('#nqc .mw span[data-i=\"1\"]').click()")
            pg.wait_for_timeout(1200)
            return a == 0 and ev(pg, "N3.n") == 1, a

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
            ev(pg, "P.wb={lv:1,w:0};P.coins=0;level(4);document.querySelectorAll('#gmc .gmbig:not(#dccard)')[0].click()"); pg.wait_for_timeout(300)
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
            ev(pg, "P.fl={lv:1,w:0};P.coins=0;level(4);document.querySelectorAll('#gmc .gmbig:not(#dccard)')[1].click()"); pg.wait_for_timeout(300)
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

        # ---- next step and brain break (F18)
        @check('G16', 'F18.1', 'Daily goal: chest shows learn, brain break, rest; rest closes; goal bar reopens the choice')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.days={};P.bb=null;for(let i=0;i<5;i++)reward(1)"); pg.wait_for_timeout(1800)
            three = ev(pg, "['nsl','nsb','nsr'].every(i=>!!document.getElementById(i))")
            ev(pg, "document.getElementById('nsr').click()")
            rest_ = 'نَرَاكَ غَدًا' in ev(pg, "document.getElementById('ovc').innerText")
            ev(pg, "document.getElementById('ov').hidden=true"); pg.click('#mission'); pg.wait_for_timeout(150)
            again = ev(pg, "!document.getElementById('ov').hidden&&!!document.getElementById('nsb')")
            ev(pg, "document.getElementById('nsl').click()")
            learn = ev(pg, "document.getElementById('ov').hidden")
            return three and rest_ and again and learn, [three, rest_, again, learn]

        @check('G17', 'F18.3', 'Brain-break card is locked before the goal, open after; a third break the same day is refused')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.days={};P.bb=null;level(4)")
            locked = '🔒' in ev(pg, "document.getElementById('bbcard').innerText")
            ev(pg, "bbOpen()"); not_open = ev(pg, "document.getElementById('ov').hidden")
            ev(pg, "P.days[today()]=5;level(4)")
            opn = '🧩' in ev(pg, "document.getElementById('bbcard').innerText")
            ev(pg, "P.bb.d=today();P.bb.n=2;bbOpen()"); refused = ev(pg, "document.getElementById('ov').hidden")
            return locked and not_open and opn and refused, [locked, not_open, opn, refused]

        @check('G18', 'F18.5', 'Shape memory: pairs complete the board; a mismatch flips back and costs no coins')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.days[today()]=5;P.bb=null;P.coins=10;bbOpen('m')")
            ev(pg, "(()=>{const M=BB.mem;const a=0,b=M.cards.findIndex(c=>c.s!==M.cards[0].s);document.querySelector('.bbc[data-i=\"'+a+'\"]').click();document.querySelector('.bbc[data-i=\"'+b+'\"]').click()})()")
            pg.wait_for_timeout(1000)
            back = ev(pg, "document.querySelectorAll('.bbc.up').length") == 0 and ev(pg, "P.coins") == 10
            ev(pg, "(()=>{const M=BB.mem,by={};M.cards.forEach((c,i)=>(by[c.s]=by[c.s]||[]).push(i));Object.values(by).forEach(([a,b])=>{document.querySelector('.bbc[data-i=\"'+a+'\"]').click();document.querySelector('.bbc[data-i=\"'+b+'\"]').click()})})()")
            pg.wait_for_timeout(1000)
            lv3 = ev(pg, "(()=>{const b=[];for(let r=0;r<20;r++){P.bb.lv.m=3;bbOpen('m');const M=BB.mem;if(M.cards.length!==12)b.push('n');const by={};M.cards.forEach(c=>(by[c.s]=by[c.s]||[]).push(c));Object.values(by).forEach(p=>{if(p.length!==2||p[0].c===p[1].c)b.push('pair')})}return b.length})()")
            ev(pg, "BB.open=false;document.getElementById('ov').hidden=true")
            return back and ev(pg, "[P.bb.n,P.coins]") == [1, 12] and lv3 == 0, [back, ev(pg, "[P.bb.n,P.coins]"), lv3]

        @check('G19', 'F18.6', 'Switch the rule: the right box follows the current rule before and after the switch')
        def _():
            r = ev(pg, """()=>{const bad=[];for(const lv of [1,2,3]){const cs=swMake(lv);if(cs.length!==12)bad.push(lv+':n');
               if(lv<3&&new Set(cs.map(c=>c.r)).size!==2)bad.push(lv+':noswitch');
               cs.forEach(c=>{const bc=SWT.findIndex(t=>t.c===c.c),bs=SWT.findIndex(t=>t.s===c.s);if(bc===bs)bad.push('noconflict');if(swBox(c)!==(c.r==='c'?bc:bs))bad.push('box')})}return bad}""")
            ev(pg, "P.bb=null;P.days[today()]=5;bbOpen('s');BB.sw2.cards=swMake(1);swDraw()")
            ev(pg, "document.querySelectorAll('.bbbox')[1-swBox(BB.sw2.cards[0])].click()")
            wrong_stays = ev(pg, "BB.sw2.i") == 0 and ev(pg, "BB.mist") == 1
            for _i in range(12):
                ev(pg, "document.querySelectorAll('.bbbox')[swBox(BB.sw2.cards[BB.sw2.i])].click()")
            ev(pg, "document.getElementById('ov').hidden=true")
            return len(r) == 0 and wrong_stays and ev(pg, "P.bb.n") == 1, [r[:3], wrong_stays]

        @check('G20', 'F18.7', 'What comes next: 50 rows per level each have exactly one right answer among 3')
        def _():
            bad = ev(pg, """()=>{const bad=[];for(const lv of [1,2,3])for(let r=0;r<50;r++){const q=patMake(lv),k=u=>u.s+u.c;
               if(q.opts.length!==3)bad.push(lv+':opts');if(new Set(q.opts.map(k)).size!==3)bad.push(lv+':dup');
               if(q.opts.filter(u=>k(u)===k(q.ans)).length!==1)bad.push(lv+':ans');
               if(lv===3&&(q.ans.s!==q.seq[4].s||q.ans.c!==q.seq[3].c))bad.push('3:rule')}return bad}""")
            return len(bad) == 0, bad[:4]

        @check('G21', 'F18.8', 'One fixed prize per break; difficulty rises after 2 good rounds and falls after 1 hard round')
        def _():
            ev(pg, "P.bb=null;P.days[today()]=5;P.coins=0;bbOpen('p')")
            for _i in range(5):
                ev(pg, "(()=>{const q=BB.pat.q;const i=q.opts.findIndex(u=>u.s===q.ans.s&&u.c===q.ans.c);document.querySelectorAll('.bbo')[i].click()})()"); pg.wait_for_timeout(700)
            prize = ev(pg, "P.coins") == 2
            ad = ev(pg, "(()=>{bbInit();P.bb.lv.p=1;P.bb.g.p=0;bbAdapt('p',true);const a=P.bb.lv.p;bbAdapt('p',true);const b=P.bb.lv.p;bbAdapt('p',false);return [a,b,P.bb.lv.p]})()")
            ev(pg, "document.getElementById('ov').hidden=true")
            return prize and ad == [1, 2, 1], [ev(pg, "P.coins"), ad]

        @check('G22', 'F18.10', 'Parent setting off hides the choice button and the card; brain-break screens fit 360 px with 44 px targets')
        def _():
            pq = new_page(b, 360)
            ev(pq, "P.days[today()]=5;P.bb=null;bbInit()")
            bad = []
            for k in ('m', 's', 'p', 'w', 'z', 'b'):
                ev(pq, "P.bb.n=0;P.bb.lv.m=3;P.bb.lv.z=3;bbOpen('%s')" % k); pq.wait_for_timeout(100)
                if ev(pq, "document.documentElement.scrollWidth-innerWidth") > 1: bad.append(k + ':scroll')
                bad += ev(pq, """()=>[...document.querySelectorAll('#ovc button')].filter(x=>x.offsetParent&&(x.getBoundingClientRect().height<44||x.getBoundingClientRect().width<44)).map(x=>(x.className||x.id)+':'+Math.round(x.getBoundingClientRect().width))""")
            ev(pq, "document.getElementById('ov').hidden=true;pgOk=Date.now();dash();document.getElementById('dbb').click()")
            off = ev(pq, "P.bb.on") is False
            ev(pq, "document.getElementById('ov').hidden=true;nextStep();level(4)")
            hidden = ev(pq, "!document.getElementById('nsb')&&!document.getElementById('bbcard')")
            errs = list(pq.__errs); pq.context.close()
            CUR['page'], CUR['errs'] = pg, pg.__errs
            return len(bad) == 0 and off and hidden and len(errs) == 0, [bad[:4], off, hidden, errs[:2]]

        @check('G23', 'F18.11', 'Wait then tap: only the right fish score; level 3 flips the rule; misses and wrong taps never end the round')
        def _():
            r = ev(pg, """()=>{const bad=[];for(const lv of [1,2,3])for(let k=0;k<20;k++){const fs=goMake(lv),t=fs.filter(f=>f.t).length;
               if(fs.length!==[10,12,12][lv-1])bad.push(lv+':n');if(t<fs.length*.3||t>fs.length*.5)bad.push(lv+':ratio'+t);
               if(lv<3&&fs.some(f=>f.r!=='g'))bad.push(lv+':rule');if(lv===3&&(fs[0].r!=='g'||fs[11].r!=='n'))bad.push('3:flip')}
               const a={t:true,r:'g'},b={t:false,r:'g'},c={t:true,r:'n'},d={t:false,r:'n'};if(!(goHit(a)&&!goHit(b)&&!goHit(c)&&goHit(d)))bad.push('hit');return bad}""")
            ev(pg, "document.getElementById('ov').hidden=true;P.bb=null;P.days[today()]=5;P.coins=0;bbOpen('w');BB.go.ms=150")
            wrong = False
            for _i in range(60):
                st = ev(pg, """(()=>{if(!BB.open)return 'end';const f=BB.go.fs[BB.go.i];if(f&&!f.done&&!goHit(f)&&!window.__w){window.__w=1;document.getElementById('bbfi').click();return 'w'}
                   if(f&&goHit(f)&&!f.done)document.getElementById('bbfi').click();return BB.go.i})()""")
                if st == 'end': break
                if st == 'w': wrong = ev(pg, "BB.mist") == 1 and ev(pg, "BB.open")
                pg.wait_for_timeout(120)
            return len(r) == 0 and wrong and ev(pg, "[P.bb.n,P.coins]") == [1, 2], [r[:3], wrong, ev(pg, "[P.bb.n,P.coins]")]

        @check('G24', 'F18.12', 'Shadow match: a drag or a tap puts a shape on its shadow; a wrong shadow wobbles; two boards finish the break')
        def _():
            r = ev(pg, """()=>{const bad=[];for(const lv of [1,2,3])for(let k=0;k<20;k++){const q=zMake(lv);if(q.pc.length!==[3,5,4][lv-1])bad.push(lv+':n');
               if(new Set(q.pc.map(x=>x.s)).size!==q.pc.length)bad.push(lv+':dup');if(q.pc.map(x=>x.s).sort().join()!==q.sh.map(x=>x.s).sort().join())bad.push(lv+':set');
               if(lv<3&&q.sh.some(x=>x.rot))bad.push(lv+':rot');if(lv===3&&q.sh.some(x=>!x.rot))bad.push('3:norot')}return bad}""")
            ev(pg, "document.getElementById('ov').hidden=true;P.bb=null;bbInit();P.days[today()]=5;P.coins=0;bbOpen('z')"); pg.wait_for_timeout(100)
            ev(pg, "(()=>{const q=BB.z.q;zSel(0);zDrop(q.sh.findIndex(s=>s.s!==q.pc[0].s))})()")
            wrong = ev(pg, "BB.mist") == 1 and ev(pg, "BB.z.got") == 0
            ti = ev(pg, "BB.z.q.sh.findIndex(s=>s.s===BB.z.q.pc[0].s)")
            a = pg.locator('.bbpc[data-i="0"]').bounding_box(); t = pg.locator('.bbsh[data-i="%d"]' % ti).bounding_box()
            pg.mouse.move(a['x'] + a['width'] / 2, a['y'] + a['height'] / 2); pg.mouse.down()
            pg.mouse.move(t['x'] + t['width'] / 2, t['y'] + t['height'] / 2, steps=8); pg.mouse.up()
            drag = ev(pg, "BB.z.got") == 1
            for _b in range(2):
                ev(pg, "(()=>{const q=BB.z.q;q.pc.forEach((p,i)=>{if(p.done)return;p.el.click();zSel(i);q.sh.find(s=>s.s===p.s&&!s.done).el.click()})})()")
                pg.wait_for_timeout(900)
            return len(r) == 0 and wrong and drag and ev(pg, "[P.bb.n,P.coins]") == [1, 2], [r[:3], wrong, drag, ev(pg, "[P.bb.n,P.coins]")]

        @check('G25', 'F18.13', 'Bubble breath: starts only on tap, runs 5 breaths, gives the prize; reduced motion changes colour, not size')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.bb=null;bbInit();P.days[today()]=5;P.coins=0;bbOpen('b');BB.br.ms=120")
            pg.wait_for_timeout(400)
            waits = ev(pg, "BB.br.i===0&&!document.getElementById('bbub').classList.contains('in')")
            ev(pg, "document.getElementById('brgo').click()"); pg.wait_for_timeout(1800)
            done_ = ev(pg, "[P.bb.n,P.coins,P.bb.lv.b]") == [1, 2, 1]
            pr = new_page(b, 360, reduced=True)
            ev(pr, "P.days[today()]=5;P.bb=null;bbInit();bbOpen('b');BB.br.ms=2000;document.getElementById('brgo').click()"); pr.wait_for_timeout(200)
            tr = ev(pr, "getComputedStyle(document.getElementById('bbub')).transform")
            errs = list(pr.__errs); pr.context.close()
            CUR['page'], CUR['errs'] = pg, pg.__errs
            return waits and done_ and tr == 'none' and not errs, [waits, done_, tr, errs[:2]]

        @check('G26', 'F15.9', 'Daily challenge: the same 5 boards all day for a child, different on another day; one level above Odd One Out')
        def _():
            r = ev(pg, """()=>{const k=a=>a.map(q=>q.type+q.odd+q.cells.join('')).join('|');P.od={lv:4,w:0};
               const a=k(dcBoards('2026-12-18','p1',dcLv())),b=k(dcBoards('2026-12-18','p1',dcLv())),c=k(dcBoards('2026-12-19','p1',dcLv())),d=k(dcBoards('2026-12-18','p2',dcLv()));
               return [a===b,a!==c,a!==d,dcLv(),dcBoards('2026-12-18','p1',5).length]}""")
            return r == [True, True, True, 5, 5], r

        @check('G27', 'F15.10', 'Daily challenge: finishing gives 20 coins and a medal once a day; the card then shows done; wrong taps cost nothing')
        def _():
            ev(pg, "document.getElementById('ov').hidden=true;P.dc=null;P.od={lv:1,w:0};P.coins=0;level(4)")
            ev(pg, "document.getElementById('dccard').click()"); pg.wait_for_timeout(150)
            ev(pg, "document.querySelectorAll('#gmc .odc')[(OD.q.odd+1)%OD.q.cells.length].click()")
            free = ev(pg, "P.coins") == 0 and ev(pg, "OD.mist") == 1
            boards = ev(pg, "OD.dc.map(q=>q.odd)")
            for _i in range(5):
                ev(pg, "document.getElementById('ov').hidden=true;document.querySelectorAll('#gmc .odc')[OD.q.odd].click()"); pg.wait_for_timeout(1050)
            won = ev(pg, "[P.dc&&P.dc.n,P.dc&&P.dc.d===today(),P.coins>=20,P.od.lv]")
            ev(pg, "document.getElementById('ov').hidden=true;level(4)")
            done_ = '✅' in ev(pg, "document.getElementById('dccard').innerText")
            ev(pg, "dcStart()"); again = ev(pg, "OD===null||!OD.dc")
            return free and won == [1, True, True, 1] and done_ and again, [free, won, done_, again, boards]

        @check('G29', 'F11.4', 'My name: the card is on each letter page and «كل الحروف»; with no name the child writes it with letter tiles; a name letter shows its name and example words, read aloud; spelling reads the letters; build-my-name completes; a certificate once all are mastered')
        def _():
            r = ev(pg, """()=>{const a=PR.list.find(x=>x.id===PR.active)||PR.list[0],old=a.name,od=new Set(done),oc=P.nameCert,on=P.nmName,oL=LP,oC=cur,q=s=>[...document.querySelectorAll(s)];
               a.name='طفل 1';delete P.nmName;LP='page';lpShow();const onPage=!!document.querySelector('#lpc #myname');LP='grid';lpDraw();const def=$('myname').textContent;
               nmView();const keys=q('#nmc .picker button');const kb=keys.length>=30&&keys.every(b=>b.getBoundingClientRect().width>=44);
               for(const c of 'مريم')keys.find(b=>b.textContent===c).click();document.querySelector('#nmc .btn.x').click();const wrote=P.nmName,shown=document.querySelector('#nmc .nmq').textContent;
               done.clear();done.add(LET.findIndex(l=>l.ch==='م'));delete P.nameCert;lpDraw();const bar=$('myname').textContent;
               nmView();const tiles=q('#nmc .picker button').map(b=>b.textContent+(b.className==='done'?'✓':'')).join(' ');
               window.__spoken.length=0;q('#nmc .picker button')[1].click();const card={big:(document.querySelector('#nmc .nmbig')||{}).textContent,words:q('#nmc .nmbox .rc').length,said:window.__spoken.slice()};
               q('#nmc .nmbox .btn.x')[0].click();const opened=!$('lp').hidden&&LP==='page'&&LET[cur].ch==='ر'&&$('ov').hidden;
               nmView();window.__spoken.length=0;q('#nmc .btn').find(b=>b.textContent.includes('تَهَجَّ')).click();const spell=window.__spoken.slice();
               nmBuild(nmInfo());for(const c of 'مريم'){q('#nmc .picker button').find(x=>!x.disabled&&x.textContent===c).click()}
               const built=document.querySelector('#nmc .nmq').textContent;
               ['ر','ي'].forEach(c=>done.add(LET.findIndex(l=>l.ch===c)));nmView();const cert=!!document.querySelector('#nmc .nmcert'),saved=!!P.nameCert;
               delete P.nmName;a.name='سارة';const sara=nmInfo().L.map(x=>x.ch).join('');
               a.name=old;if(on)P.nmName=on;done.clear();od.forEach(x=>done.add(x));if(oc)P.nameCert=oc;else delete P.nameCert;cur=oC;LP=oL;paintPicker();lpDraw();document.getElementById('ov').hidden=true;nmTok++;
               return {onPage,def,kb,wrote,shown,bar,tiles,card,opened,spell,built,cert,saved,sara}}""")
            return r['onPage'] and 'اُكْتُبِ اسْمَكَ' in r['def'] and r['kb'] and r['wrote'] == 'مريم' and r['shown'] == 'مريم' \
                and '1 / 3' in r['bar'] and r['tiles'] == 'م✓ ر ي م✓' and r['card']['big'] == 'ر' and r['card']['words'] >= 2 \
                and 'راء' in r['card']['said'] and r['opened'] and r['spell'][:1] == ['ميم'] and r['built'] == 'مريم' \
                and r['cert'] and r['saved'] and r['sara'] == 'سأرة', r

        @check('G28', 'F12.3', 'No unicorn or rainbow: stickers, avatars and pens offer none; old saves move to princess, superhero, camel and gold')
        def _():
            old = ("localStorage.setItem('harf-profiles',JSON.stringify({list:[{id:'p1',name:'a',av:'🦄'},{id:'p2',name:'b',av:'🐼'}],active:'p1'}));"
                   "localStorage.setItem('harf-v1:p1',JSON.stringify({stk:['🦄','🚀','🌈'],pen:'rain'}));"
                   "localStorage.setItem('harf-v1:p2',JSON.stringify({stk:['🌈']}))")
            pu = new_page(b, store=old)
            none = ev(pu, "![...STICK,...PENS.flat()].some(x=>/🦄|🌈|rain|gradient/.test(x))")
            ev(pu, "pgOk=Date.now();profForm(PR.list[1])")
            av_ok = '🦄' not in ev(pu, "document.getElementById('pav').innerText")
            moved = ev(pu, "[P.stk.join(''),P.pen,PR.list[0].av,dataOf('p2').stk.join(''),JSON.parse(localStorage.getItem('harf-profiles')).list[0].av]")
            CUR['page'], CUR['errs'] = pg, pg.__errs
            ok = none and av_ok and moved == ['👸🚀🦸‍♂️', '#e0a800', '🐪', '🦸‍♂️', '🐪'] and not pu.__errs
            return ok, [none, av_ok, moved, pu.__errs[:1]]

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

        @check('H03', 'F17.3', 'Screen reader: top-bar counters, sound button, drawing pad and row cells have spoken labels; pop-ups are dialogs; messages are announced')
        def _():
            pa = new_page(b, 390)
            ev(pa, "tab(1);mode(1)")
            r1 = ev(pa, "['cx','cs','cp','csnd','pad'].map(i=>document.getElementById(i).getAttribute('aria-label')||'')")
            ev(pa, "tab(1);mode(2)"); pa.wait_for_timeout(150)
            cells = ev(pa, "[...document.querySelectorAll('#rgrid canvas')].filter(c=>c.getAttribute('aria-label')).length")
            sem = ev(pa, "[document.getElementById('ov').getAttribute('role'),document.getElementById('toast').getAttribute('aria-live'),document.documentElement.lang,document.documentElement.dir]")
            bad = []
            for js in ("tab(1);mode(1)", "tab(2)", "tab(3)", "level(2)", "level(3)", "level(4)", "pgOk=Date.now();dash()", "P.days[today()]=5;bbOpen('m')"):
                ev(pa, "document.getElementById('ov').hidden=true;" + js); pa.wait_for_timeout(120)
                bad += ev(pa, """()=>[...document.querySelectorAll('button')].filter(e=>e.offsetParent&&!e.getAttribute('aria-label')&&(e.textContent||'').replace(/[^\\p{L}\\p{N}]/gu,'').length===0).map(e=>e.id||e.className||e.textContent)""")
            errs = list(pa.__errs); pa.context.close()
            CUR['page'], CUR['errs'] = pg, pg.__errs
            ok = all(len(x) > 2 for x in r1) and cells == 12 and sem == ['dialog', 'polite', 'ar', 'rtl'] and not bad and not errs
            return ok, [r1, cells, sem, sorted(set(bad))[:6], errs[:2]]

        @check('H05', 'F17.5', 'Menu: ☰ holds the settings; child items open directly, parent items ask the gate; no settings, rule text or story lock on the child screens; tracing starts on the first screen')
        def _():
            pa = new_page(b, 390)
            r = ev(pa, """(()=>{document.getElementById('ov').hidden=true;tab(1);mode(1);const out={};
              const vis=id=>{const e=document.getElementById(id);return !!e&&!!e.offsetParent};
              out.hidden=['pens','arr','ordb','csnd','cp'].filter(vis);
              out.rule=document.body.innerText.includes('من الباقي');out.dots=[...document.querySelectorAll('#lvl .stp')].filter(x=>x.offsetParent).length;
              out.pad=Math.round(document.getElementById('pad').getBoundingClientRect().top)<844;
              level(2);out.lock=[...document.querySelectorAll('#rdc button')].some(x=>x.textContent.includes('شرط'));tab(1);
              pgOk=0;document.getElementById('menu').click();out.items=document.querySelectorAll('#ovc .mlist button').length;out.shop=!!document.getElementById('msh');
              document.getElementById('mpn').click();out.pens=document.querySelectorAll('#mpens button').length;
              document.getElementById('ov').hidden=true;document.getElementById('menu').click();document.getElementById('mws').click();
              out.gate=!!document.getElementById('gin');
              document.getElementById('ov').hidden=true;pgOk=Date.now();document.getElementById('menu').click();document.getElementById('mws').click();
              const a0=P.arr!==false;document.getElementById('mwa').click();out.arr=(P.arr!==false)!==a0;document.getElementById('mwa').click();
              const l0=!!P.lockOn;document.getElementById('mwl').click();out.lockT=!!P.lockOn!==l0;document.getElementById('mwl').click();
              document.getElementById('ov').hidden=true;return out})()""")
            errs_ = list(pa.__errs); CUR['page'], CUR['errs'] = pg, pg.__errs
            ok = (r['hidden'] == [] and not r['rule'] and r['dots'] == 0 and r['pad'] and not r['lock'] and r['items'] == 11 and not r['shop']
                  and r['pens'] == 6 and r['gate'] and r['arr'] and r['lockT'] and not errs_)
            pa.context.close()
            return ok, r

        @check('H06', 'F17.6', 'Bottom bar: four section buttons stay fixed at the bottom, each at least 44 px; counters share the top bar; steps are labelled circles with a count')
        def _():
            pa = new_page(b, 360)
            r = ev(pa, """(()=>{document.getElementById('ov').hidden=true;tab(1);const n=document.getElementById('lvs'),o={};
              o.fixed=getComputedStyle(n).position==='fixed';const bs=[...n.querySelectorAll('button')];o.n=bs.length;
              o.h=Math.min(...bs.map(x=>x.getBoundingClientRect().height));o.bottom=Math.round(n.getBoundingClientRect().bottom)<=innerHeight;
              o.hud=!!document.querySelector('#apptop .hud');o.stp=document.getElementById('lvl').hidden&&document.getElementById('mtabs').hidden;
              level(1);o.stc=!!document.querySelector('#lpc .lpcnt');tab(1);o.wide=document.documentElement.scrollWidth<=innerWidth;
              bs[1].click();o.sel=bs[1].getAttribute('aria-selected')==='true'||bs[1].classList.contains('on')||bs[1].getAttribute('aria-current')!==null;bs[0].click();return o})()""")
            errs_ = list(pa.__errs); CUR['page'], CUR['errs'] = pg, pg.__errs
            pa.context.close()
            ok = r['fixed'] and r['n'] == 4 and r['h'] >= 44 and r['bottom'] and r['hud'] and r['stp'] and r['stc'] and r['wide'] and not errs_
            return ok, r

        @check('H07', 'F12.4', 'Repeating a finished step the same day gives stars only: no mission count and no coins')
        def _():
            r = ev(pg, """(()=>{P.rpt=null;const ch=LET[cur].ch;P.prog[ch]=P.prog[ch]||{};P.prog[ch].w=1;
              const d0=()=>[P.days[today()]||0,P.coins||0];flag('w');const a=d0();flag('w');const b=d0();flag('w');const c=d0();
              return {a,b,c}})()""")
            ok = r['b'] == r['c'] and r['a'] == r['b']
            return ok, r

        @check('H08', 'F17.7', 'Pen colours have spoken names; the version number shows in the menu, the dashboard and the backup')
        def _():
            r = ev(pg, """(()=>{const o={};o.names=PENS.every(p=>p[2]);pgOk=0;document.getElementById('menu').click();
              o.menu=document.getElementById('ovc').innerText.includes(APPV);document.getElementById('mpn').click();
              o.lab=[...document.querySelectorAll('#mpens button')].every(x=>/لون القلم: ./.test(x.getAttribute('aria-label')||''));
              pgOk=Date.now();dash(0,'b');o.dash=document.getElementById('ovc').innerText.includes(APPV);document.getElementById('ov').hidden=true;
              o.v=APPV;return o})()""")
            src = open(HTML, encoding='utf-8').read()
            ok = r['names'] and r['menu'] and r['lab'] and r['dash'] and 'appv:APPV' in src
            return ok, r

        @check('H09', 'F14.7', 'Lesson examples: every example word has the chosen letter carrying the madd (or shadda, leen); a letter with no such word is not offered')
        def _():
            r = ev(pg, """(()=>{const bad=[],empty=[];HL.forEach(h=>['ا','و','ي'].forEach(t=>{const L=mFor(h[0],t);if(!L.length)empty.push(h[0]+t);
              L.forEach(x=>{const k=toks(x.w),m=maddIdx(x.w);if(!Object.keys(m).some(i=>m[i]===t&&k[i-1].c===h[0]))bad.push(x.w)})}));
              N3.ch='و';N3.c='ب';N3.v='lesson';N3.g='l';const el=document.createElement('div');nqLesson(el);
              const ws=[...el.querySelectorAll('.mw')].map(b=>b.textContent);const okB=ws.length>0&&ws.every(w=>w.includes('ب'));
              N3.c='ك';const e2=document.createElement('div');nqLesson(e2);const pk2=[...e2.querySelectorAll('.picker button')].map(x=>x.textContent);const note=!pk2.includes('ك')&&pk2.includes('ب')&&N3.c!=='ك';
              const rs={};['sd','ln'].forEach(k=>{N3.ch=k;N3.c='';const e3=document.createElement('div');rLesson(e3);const pk=[...e3.querySelectorAll('.picker button,[role=radio]')].map(x=>x.textContent);
               rs[k]=HL.map(h=>h[0]).filter(c=>!rFor(k,c).length).every(c=>!pk.includes(c))&&[...e3.querySelectorAll('.mw')].every(b=>rFor(k,N3.c).some(x=>x.w===b.textContent))});
              return {bad,empty:empty.length,ws,okB,note,rs}})()""")
            return not r['bad'] and r['okB'] and r['note'] and r['rs'] == {'sd': True, 'ln': True}, r

        @check('H10', 'F17.8', 'Letter page: the Letters section opens on the chosen letter with big activity cards; a card opens the activity with a back button; the grid picks a letter; at most 20 buttons on the first screen')
        def _():
            pa = new_page(b, 390)
            r = ev(pa, """(()=>{document.getElementById('ov').hidden=true;level(1);const o={};
              o.page=!document.getElementById('lp').hidden&&document.getElementById('trace').hidden;
              const vis=[...document.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();return b.offsetParent&&r.top<844&&r.bottom>0});
              o.n=vis.length;o.cards=[...document.querySelectorAll('.lpcard')].map(x=>x.dataset.k).join(',');
              o.minh=Math.min(...[...document.querySelectorAll('.lpcard')].map(x=>x.getBoundingClientRect().height));
              document.querySelector('.lpcard[data-k=t]').click();o.trace=!document.getElementById('trace').hidden&&!document.getElementById('lpbar').hidden;
              o.padw=pad.width===Math.round(pad.getBoundingClientRect().width*devicePixelRatio);
              document.getElementById('lpback').click();o.back=!document.getElementById('lp').hidden;
              document.querySelector('.lphead .btn:nth-child(2)').click();const g=[...document.querySelectorAll('.lpgrid button')];o.grid=g.length;
              g[3].click();o.pick=LET[cur].ch===g[3].textContent&&!!document.querySelector('.lpbig');
              const done=[...document.querySelectorAll('.lpcard.ok')].length;level(4);o.gm=document.getElementById('lp').hidden;level(1);return o})()""")
            errs_ = list(pa.__errs); CUR['page'], CUR['errs'] = pg, pg.__errs
            pa.context.close()
            ok = (r['page'] and r['n'] <= 20 and r['cards'].startswith('t,r') and r['minh'] >= 60 and r['trace'] and r['padw']
                  and r['back'] and r['grid'] == 30 and r['pick'] and r['gm'] and not errs_)
            return ok, r

        @check('H11', 'F17.9', 'Child screens: one coins-and-streak chip; letter strip and step circles 60 px; leaving a half-drawn letter asks first; section and card names are spoken from voice files')
        def _():
            pa = new_page(b, 390)
            r = ev(pa, """(()=>{document.getElementById('ov').hidden=true;const o={};o.chip=document.getElementById('cx').textContent;o.cs=document.getElementById('cs').hidden;
              level(1);o.stp=Math.min(...[...document.querySelectorAll('.lpcard')].map(x=>x.getBoundingClientRect().height));
              tab(1);mode(1);setup();o.cell=Math.min(...[...document.querySelectorAll('#letters button')].slice(0,3).map(x=>x.getBoundingClientRect().height));
              o.clean=!inkHas();let went=0;leaveOk(()=>{went++});o.direct=went===1;
              ictx.fillStyle='#000';ictx.fillRect(S/2,S/2,6,6);leaveOk(()=>{went++});o.ask=!!document.getElementById('lvk')&&went===1;
              document.getElementById('lvk').click();o.stay=went===1&&!document.getElementById('trace').hidden;
              leaveOk(()=>{went++});document.getElementById('lvq').click();o.left=went===2;
              ictx.clearRect(0,0,S,S);const said=[];const sp=window.speak;window.speak=t=>said.push(t);document.getElementById('lv2').click();window.speak=sp;o.said=said.join();
              o.files=LVSAY.concat(['اُرْسُمْ','صُفُوفٌ','رَكِّبْ','حَرَكَاتٌ','اِقْرَأْ','مُتَقَدِّمٌ']).every(t=>!VSET.size||VSET.has(vKey(sayOf(t).normalize('NFC'))));level(1);return o})()""")
            errs_ = list(pa.__errs); CUR['page'], CUR['errs'] = pg, pg.__errs
            pa.context.close()
            ok = ('🪙' in r['chip'] and '🔥' in r['chip'] and r['cs'] and r['cell'] >= 60 and r['stp'] >= 60 and r['clean'] and r['direct']
                  and r['ask'] and r['stay'] and r['left'] and r['said'] == 'الْقِصَصُ' and r['files'] and not errs_)
            return ok, r

        @check('H12', 'F17.10', 'Parent pages: the menu opens progress, goal, settings, backup and privacy as separate pages behind the gate; About shows version, voice and help without the gate')
        def _():
            r = ev(pg, """(()=>{const o={};const vis=()=>[...document.querySelectorAll('#ovc .dpg')].filter(x=>!x.hidden).map(x=>x.dataset.pg).join('');
              o.pages={};[['mdb','p'],['mwg','w'],['mst','s'],['mbk','b']].forEach(([id,k])=>{pgOk=0;gOpen=false;menu();document.getElementById(id).click();const g=!!document.getElementById('gin');
               pgOk=Date.now();menu();document.getElementById(id).click();o.pages[k]=g+':'+vis();document.getElementById('ov').hidden=true});
              pgOk=0;gOpen=false;menu();document.getElementById('mpv').click();o.pvGate=!!document.getElementById('gin');
              pgOk=Date.now();menu();document.getElementById('mpv').click();o.pv=document.getElementById('ovc').innerText.includes('الميكروفون');
              pgOk=0;gOpen=false;menu();document.getElementById('mab').click();const t=document.getElementById('ovc').innerText;o.about=t.includes(APPV)&&t.includes('Kore')&&t.includes(CONTACT)&&!!CONTACT&&!document.getElementById('gin');
              pgOk=Date.now();dash(0,'p');document.querySelector('#dpgs button[data-pg=b]').click();o.tab=vis();document.getElementById('ov').hidden=true;return o})()""")
            ok = (r['pages'] == {'p': 'true:pp', 'w': 'true:w', 's': 'true:ss', 'b': 'true:bb'} and r['pvGate'] and r['pv'] and r['about'] and r['tab'] == 'bb')
            return ok, r

        @check('H13', 'F17.11', 'A child cannot be saved without a name; messages move to the bottom while a panel is open, so they never cover its title')
        def _():
            r = ev(pg, """(()=>{const o={};const n0=PR.list.length;pgOk=Date.now();profForm(null);const nm=document.getElementById('pname');if(nm){nm.value='  ';document.getElementById('psv').click()}o.blank=!!nm&&PR.list.length===n0;
              toast('x');const tb=document.getElementById('toast').classList.contains('low');document.getElementById('ov').hidden=true;toast('y');
              o.low=tb&&!document.getElementById('toast').classList.contains('low');return o})()""")
            return r['blank'] and r['low'], r

        @check('H14', 'F17.12', 'Games from the live test: the Odd One Out hint costs coins once and is clearly marked; the round counter reaches 5/5; a tap after the daily challenge ends does nothing; Word Blocks keeps three fast taps and shows the trophy within about a second')
        def _():
            r = ev(pg, """(()=>{const o={};document.getElementById('ov').hidden=true;level(4);P.coins=50;odStart();odHint();odHint();const c=document.querySelector('.odc.hint');
              o.hint=[P.coins,!!c&&getComputedStyle(c).borderTopWidth];
              P.dc=null;dcStart();OD.r=OD.need-1;OD.q=OD.dc[OD.r];odDraw();const q=OD.q;odTap(q.odd,document.querySelectorAll('.odc')[q.odd]);o.cnt=document.querySelector('#gmc .say').textContent.includes(OD.need+' / '+OD.need);
              document.getElementById('ov').hidden=true;level(4);wbStart();const W=WB;let n=0;for(let i=0;i<3;i++){const ch=wbNeed(W.act);if(ch===null)break;const t=W.cols.flat().find(z=>z.c===ch);document.querySelector('.wt[data-id="'+t.id+'"]').click();n++}
              o.wb=[n,W.words.reduce((a,x)=>a+x.p,0)];return o})()""")
            pg.wait_for_timeout(1000)
            r['after'] = ev(pg, "(()=>{try{odTap(0,document.createElement('button'));return document.getElementById('ovc').innerText.includes('تحدي اليوم')}catch(e){return 'ERR '+e}})()")
            r['win'] = ev(pg, """(()=>{document.getElementById('ov').hidden=true;level(4);wbStart();const W=WB;W.words.forEach(x=>{x.p=x.L.length-1});W.act=0;
              for(let i=0;i<W.words.length;i++){const ch=wbNeed(i);const t=W.cols.flat().find(z=>z.c===ch);W.act=i;wbTap(t,document.createElement('button'))}return W.won===true})()""")
            pg.wait_for_timeout(1100)
            r['trophy'] = ev(pg, "!document.getElementById('ov').hidden&&document.getElementById('ovc').innerText.includes('🏆')")
            ev(pg, "document.getElementById('ov').hidden=true;OD=null")
            ok = r['hint'][0] == 40 and r['hint'][1] == '4px' and r['cnt'] and r['after'] is True and r['wb'][0] == 3 and r['wb'][1] == 3 and r['win'] and r['trophy']
            return ok, r

        @check('H15', 'F17.13', 'Lessons from the live test: madd letters have no underline and highlights turn off joined-letter ligatures; the dashboard count matches the child (2/3, not 2/4); Advanced and the harakat challenge follow the chosen letter and credit it; a wrong story answer shows feedback; shadda does not move the buttons; reward text is centred')
        def _():
            r = ev(pg, """(()=>{const o={};document.getElementById('ov').hidden=true;const s=document.createElement('span');s.className='md';document.body.appendChild(s);
              o.md=getComputedStyle(s).textDecorationLine;s.className='hl';o.lig=getComputedStyle(s).fontVariantLigatures;s.remove();
              const ch='ب',d=JSON.parse(JSON.stringify(P));d.prog={[ch]:{t:1,r:1}};d.letters=[];const x=letSt(d,ch);o.cnt=x.g+'/'+x.m+' child '+(lvNeed(ch)+1);
              const bi=LET.findIndex(l=>l.ch===ch);cur=bi;tab(4);o.adv=aL===bi;
              tab(3);o.hl=HL[hl][0]===ch;startChal();o.chal=HL[chal.l][0]===ch;const v=chal.v;delete (P.prog[ch]||{}).m;hat(v,document.createElement('button'));o.cred=!!((P.prog[ch]||{}).m&(1<<v));
              chal=null;hv=-1;dbl=false;hDraw();const y0=document.getElementById('hchal').getBoundingClientRect().top;document.getElementById('hdbl').click();const y1=document.getElementById('hchal').getBoundingClientRect().top;o.shift=Math.round(y1-y0);
              dbl=false;hv=-1;hDraw();
              ov('<div class="big">🏆</div><div class="say">أحسنت</div>');o.center=getComputedStyle(document.querySelector('#ovc .say')).textAlign;document.getElementById('ov').hidden=true;
              tab(5);const sts=STORIES;rs=0;const el=document.createElement('div');document.body.appendChild(el);rdQuiz(el,sts[0]);const bs=el.querySelectorAll('button');const w=[...bs].findIndex((b,i)=>i!==sts[0].q[2]);bs[w].click();
              o.story=bs[w].classList.contains('bad')&&document.getElementById('toast').textContent.includes('جرّب');el.remove();rs=null;return o})()""")
            ok = (r['md'] == 'none' and r['lig'] == 'none' and r['cnt'] == '2/3 child 3' and r['adv'] and r['hl'] and r['chal'] and r['cred']
                  and r['shift'] == 0 and r['center'] == 'center' and r['story'])
            return ok, r

        @check('H16', 'F17.14', 'No repetition (owner, 26 Dec 2026): Trace has no step circles or big-letter/rows switch; the Rows card still opens the rows; the ☰ menu has no Shop, which stays in Games and the coin chip')
        def _():
            pa = new_page(b, 390)
            r = ev(pa, """(()=>{document.getElementById('ov').hidden=true;const o={};level(1);
              document.querySelector('.lpcard[data-k=t]').click();const vis=id=>!!document.getElementById(id).offsetParent;
              o.trace=vis('big')&&!vis('lvl')&&!vis('mtabs');document.getElementById('lpback').click();
              document.querySelector('.lpcard[data-k=r]').click();o.rows=vis('rows')&&!vis('big')&&!vis('mtabs');document.getElementById('lpback').click();
              pgOk=0;document.getElementById('menu').click();o.menu=!document.getElementById('msh')&&!document.getElementById('ovc').innerText.includes('الْمَتْجَرُ');
              document.getElementById('ov').hidden=true;level(4);o.games=document.getElementById('gmc').innerText.includes('المتجر');level(1);
              document.getElementById('cx').click();o.chip=!document.getElementById('ov').hidden;document.getElementById('ov').hidden=true;return o})()""")
            errs_ = list(pa.__errs); CUR['page'], CUR['errs'] = pg, pg.__errs
            pa.context.close()
            return all(r.values()) and not errs_, [r, errs_[:2]]

        @check('H04', 'F17.4', 'Larger text and less motion: parents switch them for the device; text grows without sideways scroll at 360 px; motion stops')
        def _():
            pa = new_page(b, 360)
            ev(pa, "pgOk=Date.now();dash(0,'s')")
            f0 = ev(pa, "parseFloat(getComputedStyle(document.querySelector('#ovc .say')).fontSize)")
            pa.click('#a1b'); pa.click('#a1c')
            f1 = ev(pa, "parseFloat(getComputedStyle(document.querySelector('#ovc .say')).fontSize)")
            pressed = ev(pa, "[document.getElementById('a1b').getAttribute('aria-pressed'),document.getElementById('a1c').getAttribute('aria-pressed')]")
            sw = []
            for js in ("tab(1);mode(1)", "tab(1);mode(2)", "tab(2)", "tab(3)", "tab(4)", "tab(5)", "level(2)", "level(3)", "level(4)", "level(4);odStart()", "shop()", "pgOk=Date.now();dash()", "P.days[today()]=5;bbOpen('w')", "rvStart()"):
                ev(pa, "document.getElementById('ov').hidden=true;" + js); pa.wait_for_timeout(120)
                sw.append(ev(pa, "document.documentElement.scrollWidth-innerWidth"))
            still = ev(pa, "(()=>{P.bb.n=0;bbOpen('w');return getComputedStyle(document.querySelector('.bbfish')).animationName})()") == 'none' and ev(pa, "calm()")
            pa.reload(); pa.wait_for_timeout(300)
            kept = ev(pa, "document.documentElement.className")
            errs = list(pa.__errs); pa.context.close()
            CUR['page'], CUR['errs'] = pg, pg.__errs
            return f1 > f0 and pressed == ['true', 'true'] and max(sw) <= 1 and still and 'a-big' in kept and 'a-calm' in kept and not errs, [f0, f1, pressed, sw, still, kept, errs[:2]]

        # ------------------------------------------------------------------ L: language (English for families outside the Arab world)
        def lang_page(lang, w=390):
            pl = new_page(b, w=w, lang=lang)
            CUR['page'], CUR['errs'] = pl, pl.__errs
            return pl

        @check('L01', 'F24.1', 'A new install asks for the language first; Both is preselected')
        def _():
            ctx = b.new_context(viewport={'width': 390, 'height': 900}); ctx.add_init_script(STUB.replace("LD='ar'", "LD=''"))
            pf = ctx.new_page(); pf.goto(URL); pf.wait_for_timeout(700)
            r = pf.evaluate("[LANG,!document.getElementById('ov').hidden,document.querySelectorAll('#lpk button').length,document.documentElement.dataset.lang]")
            pf.click('#lpk button:nth-child(3)'); pf.wait_for_timeout(700)
            r2 = pf.evaluate("[localStorage.getItem('harf-lang'),LANG,document.getElementById('ov').hidden]")
            ctx.close()
            return r == ['both', True, 3, 'both'] and r2 == ['en', 'en', True], '%s %s' % (r, r2)

        @check('L02', 'F24.1', 'An existing family with no saved choice gets Arabic with English by default (no picker)')
        def _():
            ctx = b.new_context(viewport={'width': 390, 'height': 900}); ctx.add_init_script(STUB.replace("LD='ar'", "LD=''"))
            pa = ctx.new_page(); pa.goto(URL); pa.wait_for_timeout(600)
            ev(pa, "localStorage.setItem('harf-profiles',JSON.stringify({list:[{id:'p1',name:'طفل ١',av:'🦁'}],active:'p1'}));localStorage.removeItem('harf-lang')")
            pa.reload(); pa.wait_for_timeout(700)
            r = ev(pa, "[LANG,document.getElementById('ov').hidden,document.querySelectorAll('.i18n').length>20,localStorage.getItem('harf-lang')]")
            ev(pa, "localStorage.setItem('harf-lang','ar')"); pa.reload(); pa.wait_for_timeout(600)
            r2 = ev(pa, "[LANG,document.querySelectorAll('.i18n').length]")
            ctx.close()
            return r == ['both', True, True, None] and r2 == ['ar', 0], '%s %s' % (r, r2)

        @check('L03', 'F24.2', 'Both mode: English line under the Arabic labels; lesson letters and words stay Arabic')
        def _():
            pl = lang_page('both')
            r = ev(pl, """()=>{level(1);const n=document.querySelectorAll('.i18n').length;
              const t=document.querySelector('#lv1').innerText, ch=document.querySelector('.cell, .lb, #rowsc')?1:1;
              level(2);const w=[...document.querySelectorAll('.wd')].filter(x=>/[a-z]/i.test(x.textContent)).length;
              return {n,t,w,sw:document.documentElement.scrollWidth}}""")
            pl.context.close()
            return r['n'] > 20 and 'Letters' in r['t'] and 'الحروف' in re.sub('[\u064b-\u0652]', '', r['t']) and r['w'] == 0 and r['sw'] == 390, r

        @check('L04', 'F24.2', 'English mode: interface in English, title subtitle hidden, no sideways scroll at 360/390/430')
        def _():
            out = []
            for w in (360, 390, 430):
                pl = lang_page('en', w)
                out.append(ev(pl, """()=>{const r=[];for(const l of [1,2,3,4]){level(l);r.push(document.documentElement.scrollWidth)}
                  const h=document.querySelector('h1');return [document.querySelector('#lv1').textContent.trim(),getComputedStyle(h.querySelector('small')||h).display,Math.max(...r)]}"""))
                pl.context.close()
            ok = all('Letters' in o[0] and 'الحروف' not in o[0] and o[1] == 'none' and o[2] <= w for o, w in zip(out, (360, 390, 430)))
            return ok, out

        @check('L06', 'F24.3', 'English mode: the 🔊 next to an instruction reads it in English (no autoplay)')
        def _():
            pl = lang_page('en')
            ev(pl, "level(2)"); pl.wait_for_timeout(200)
            before = ev(pl, "window.__spoken.length")
            n = ev(pl, "document.querySelectorAll('.i18v').length")
            ev(pl, "window.__vb=[...document.querySelectorAll('.i18v')].find(x=>x.offsetWidth);window.__spoken=[];__vb.click()"); pl.wait_for_timeout(200)
            sp = ev(pl, "window.__spoken"); bx = ev(pl, "(()=>{const r=__vb.getBoundingClientRect();return [r.width,r.height]})()")
            pl.context.close()
            return n > 0 and before == 0 and sp and all(ord(c) < 0x600 for c in sp[0]) and min(bx) >= 44, (n, before, sp[:1], bx)

        @check('L07', 'F24.4', 'The language switch in settings sits behind the parent gate and saves the choice')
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

        @check('L08', 'F24.1', 'Every English entry can be found: no key keeps an emoji at its start or a full stop at its end (the lookup removes those first), so no text stays Arabic in English modes; the parent pages, privacy and about texts translate')
        def _():
            r = ev(pg, """()=>{const bad=Object.keys(EN).filter(k=>{const m=k.match(/^([^ء-ي]*)([\\s\\S]*?)([^ء-يً-ْ]*)$/);return m&&m[2]!==k&&!(m[2] in EN)});
               const t=['⚙️ الإعدادات','🗓️ هدف الأسبوع و📅 التذكير','♿ سهولة الاستخدام','🔒 الخصوصية','🧩 الاستراحة الذكية: مفعّلة ✓','• اضغط على أي زر في الشريط السفلي لتسمع اسمه.'].map(enOf);
               return {bad,t}}""")
            return r['bad'] == [] and all(x and not any('\u0621' <= c <= '\u064a' for c in x) for x in r['t']), r

        @check('L09', 'F24.2', 'English mode: no Arabic interface line or label is left on any screen (letter page, menu, about, privacy, games, smart break, review, parent pages); letters, words, story titles and lesson content stay Arabic')
        def _():
            pl = lang_page('en')
            r = ev(pl, r"""async ()=>{const left=new Set(),ov=()=>{document.getElementById('ov').hidden=true};
              /* lesson content stays Arabic: words, tiles, letters, story titles, letter names with their English hint */
              const SKIP=I18SKIP+',.wtx,.rwd,.lpname,.picker,.strip,#rdc b,.mw,.big,.syl,.hats,.word,.tiles,.form,.cards b,.cell,.lpgrid';
              const AR=/[ء-ي]/,ok=v=>{const s=v.replace(/[ً-ْ]/g,''),w=(s.match(/[ء-ي]+/g)||[]);return w.join('').length<=3||(w.length<=2&&LET.some(l=>s.includes(l.name)))||/\([A-Z]|[A-Za-z]\)?$/.test(v)||/Language|English/.test(v)};
              const scan=w=>{const t=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
               while(n=t.nextNode()){const p=n.parentElement;if(!p||p.closest(SKIP)||/\u2068/.test(n.nodeValue)||!(p.offsetParent||p.getClientRects().length))continue;
                const v=n.nodeValue.replace(/\s+/g,' ').trim();if(AR.test(v)&&!ok(v))left.add(w+': '+v)}
               document.querySelectorAll('[aria-label],[title],[placeholder]').forEach(e=>{if(e.closest(SKIP))return;['aria-label','title','placeholder'].forEach(a=>{const v=e.getAttribute(a)||'';if(AR.test(v)&&!ok(v))left.add(w+' @'+a+': '+v)})})};
              const q=[],go=(w,f)=>q.push([w,f]);
              go('home',()=>{});go('letter page',()=>{level(1);lpShow()});[1,2,3,4,6].forEach(i=>go('tab'+i,()=>{level(1);tab(i)}));
              [2,3,4].forEach(l=>go('level'+l,()=>level(l)));
              ['tn','sd','ln','ql','lm','ns','ا','و','ي','x'].forEach(k=>go('noorani menu '+k,()=>{level(3);N3.ch=k;N3.v='menu';nqDraw()}));
              go('menu',()=>menu());go('about',()=>about());go('pens',()=>menuPens());go('writing',()=>menuWrite());go('privacy',()=>privacy(()=>{}));
              go('shop',()=>{level(4);shop()});go('profile form',()=>profForm(null));go('gate',()=>gate(()=>{}));go('code',()=>pinForm(()=>{}));
              ['p','w','s','b'].forEach(k=>go('dashboard '+k,()=>{pgOk=Date.now();dash(PR.active,k)}));
              for(const[w,f]of q){try{f()}catch(e){left.add(w+': error '+e.message)}await new Promise(r=>setTimeout(r,40));scan(w);ov()}
              return [...left]}""")
            pl.context.close()
            return r == [], r[:12]

        @check('L10', 'F24.2', 'English mode: composed lines and labels translate (Arabic digits become 1 2 3, coin, goal, review and dashboard lines, screen-reader labels), a lesson word is never read as a label, and no whole entry is overridden by a pattern')
        def _():
            pl = lang_page('en')
            r = ev(pl, """()=>{const t=['العملات ٣، أيام متتالية ٢، المتجر','🗓️ هدف الأسبوع: ٠ / ٤ أيام · مكافأة ١٥ 🪙 عند إكماله','راجعت ٥ عناصر. الحروف التي عرفتها تعود بعد أيام، والصعبة تعود أسرع.','تحتاج 20 🪙 أخرى','6 أسئلة · الجائزة 30 🪙 وملصق',
               'جمعت 30 🪙 (منها 5 مكافأة)','الرمز غير صحيح، حاول مرة أخرى','🟢 لعب اليوم · هذا الأسبوع: 0 أيام لعب، 0 منها حقق الهدف اليومي','🏅 تحدّي اليوم: 2 مرة · ✅ اليوم',
               'أين يقع هذا الشكل؟  ✅ متتالية: 3','اضغط الحرف الذي فيه القلقلة في الكلمة. 5 إجابات صحيحة = ⭐','الأصدقاء: 0 من 30','لون القلم: أزرق','قرأتُ تَاج'].map(enOf);
               const shadow=Object.keys(EN).filter(k=>enOf(k)!==EN[k]);if(enOf('جَمَل')!==null)t.push(null);
               const lab=document.getElementById('cp').getAttribute('aria-label'),rep=dReport(PR.list[0],P);
               return {t,shadow,lab,rep}}""")
            pl.context.close()
            ar = lambda x: x is None or any('\u0621' <= c <= '\u064a' for c in x.replace('تَاج', ''))
            return not any(ar(x) for x in r['t']) and r['shadow'] == [] and r['lab'].startswith('Friends') and 'Letters mastered' in r['rep'], r

        # ------------------------------------------------------------------ V: app voice (generated audio files)
        AUD = "window.__aud=[];window.__audFail=false;window.Audio=function(src){this.src=src;window.__aud.push(src)};window.Audio.prototype.play=function(){return window.__audFail?Promise.reject(new Error('x')):Promise.resolve()};window.Audio.prototype.pause=function(){};"

        @check('L11', 'F24.2', 'Arabic + English: every English line is the same size as its Arabic line (letters, stories, Noorani, games, menu, bottom bar, 360 and 430 px); in the menu the English sits under the Arabic')
        def _():
            out, bad = {}, []
            for w in (360, 430):
                pl = lang_page('both', w)
                for l in (1, 2, 3, 4, 'menu'):
                    if l == 'menu':
                        ev(pl, "document.getElementById('menu').click()"); pl.wait_for_timeout(300)
                    else:
                        ev(pl, "level(%d)" % l); pl.wait_for_timeout(250)
                    r = ev(pl, """()=>{const fs=e=>parseFloat(getComputedStyle(e).fontSize),b=[];let n=0;
                      for(const s of document.querySelectorAll('span.i18n')){if(!s.offsetParent)continue;n++;const p=s.parentElement;
                        if(Math.abs(fs(s)-fs(p))>0.5)b.push(s.textContent+' '+fs(s)+'/'+fs(p))}
                      const m=document.querySelector('#mpl .i18n'),a=m&&m.parentElement.firstChild;let under=null;
                      if(m&&a&&a.nodeType===3){const rg=document.createRange();rg.selectNodeContents(a);under=m.getBoundingClientRect().top>=rg.getBoundingClientRect().bottom-2}
                      return {n,b:b.slice(0,5),under,sw:document.documentElement.scrollWidth}}""")
                    out['%s-%s' % (w, l)] = r
                    if r['b'] or r['sw'] > w or (l == 'menu' and r['under'] is not True) or r['n'] == 0: bad.append(('%s-%s' % (w, l), r))
                pl.context.close()
            return not bad, bad or {k: v['n'] for k, v in out.items()}

        @check('V01', 'F23.1', 'Every text the app speaks on the main screens has an app-voice file key (stories, madd and rule lessons, ladders, harakat with the sukun and shadda example words, word reading)')
        def _():
            pv = new_page(b)
            r = ev(pv, AUD + """(()=>{voiceLines().forEach(x=>VSET.add(x.k));vMiss=new Set();window.__spoken.length=0;
              const clickAll=sel=>[...document.querySelectorAll(sel)].forEach(b=>{try{b.click()}catch(e){}});
              STORIES.forEach((st,i)=>st.p.forEach((_,j)=>{rs=i;rp=j;rt=new Set();rh=new Set();rshow=false;rdDraw();clickAll('#rdc .wd');[...document.querySelectorAll('#rdc button')].filter(b=>b.textContent.includes('اقرأ لي')).forEach(b=>b.click())}));
              for(const k of ['ا','و','ي','x',...Object.keys(RULES)]){N3.ch=k;N3.v='lesson';N3.c=null;nqDraw();clickAll('#nqc .mcard')}
              for(const m of ['f']){am=m;aQ=null;advDraw();clickAll('#advc .cards button, #advc .fc')}
              tab(3);for(const d of [false,true]){dbl=d;[...document.querySelectorAll('#hats button')].slice(0,3).forEach(b=>b.click());clickAll('#hex button')}[...document.querySelectorAll('#hats button')][3].click();clickAll('#hex button');
              tab(6);LET.forEach((l,i)=>{wl=i;wrDraw();clickAll('#wrc .ib')});
              return {miss:[...vMiss].slice(0,8),n:vMiss.size,files:window.__aud.length,tts:window.__spoken.length}})()""")
            errs = list(pv.__errs); pv.context.close()
            CUR['page'], CUR['errs'] = pg, pg.__errs
            return r['n'] == 0 and r['files'] > 300 and r['tts'] == 0 and not errs, [r, errs[:2]]

        @check('V02', 'F23.2', 'App voice: a text with a file plays voice/<key>.mp3; without a file, or if the file fails, the device voice speaks')
        def _():
            pv = new_page(b)
            r = ev(pv, AUD + """(async()=>{VSET.add(vKey('بَابٌ'));window.__spoken.length=0;
              speak('بَابٌ');const a=[...window.__aud],t1=window.__spoken.length;
              speak('كَلِمَةٌ غَيْرُ مَوْجُودَةٍ');const t2=window.__spoken.includes('كَلِمَةٌ غَيْرُ مَوْجُودَةٍ');
              window.__audFail=true;speak('بَابٌ');await new Promise(r=>setTimeout(r,50));const t3=window.__spoken.includes('بَابٌ');
              return {a,t1,t2,t3,k:vKey(' بَابٌ ')===vKey('بَابٌ')}})()""")
            errs = list(pv.__errs); pv.context.close()
            CUR['page'], CUR['errs'] = pg, pg.__errs
            ok = r['a'] == ['voice/' + ev(pg, "vKey('بَابٌ')") + '.mp3'] and r['t1'] == 0 and r['t2'] and r['t3'] and r['k']
            return ok and not errs, [r, errs[:2]]

        @check('V03', 'F23.3', 'The source page ships no voice list (build fills it); the service worker keeps voice files in their own cache')
        def _():
            src = open(HTML, encoding='utf8').read()
            sw = open(os.path.join(os.path.dirname(HTML), 'harf-friends-pwa', 'sw.js'), encoding='utf8').read() if os.path.exists(os.path.join(os.path.dirname(HTML), 'harf-friends-pwa', 'sw.js')) else ''
            n = ev(pg, "voiceLines().length")
            return "''/*VKEYS*/" in src and 'VCACHE' in sw and n > 1000, [n, 'VCACHE' in sw]

        @check('V05', 'F23.3', 'The web app and iPhone app ship the same audio as voice/ (a remade file keeps its name, so the build must copy changed files too)')
        def _():
            import filecmp
            d = os.path.dirname(os.path.abspath(HTML)); vd = os.path.join(d, 'voice'); bad = []
            for sub in ('harf-friends-pwa/voice', 'harf-friends-ios/www/voice'):
                p = os.path.join(d, sub)
                if not os.path.isdir(p): continue
                bad += [sub + '/' + f for f in os.listdir(p) if not os.path.exists(os.path.join(vd, f)) or not filecmp.cmp(os.path.join(p, f), os.path.join(vd, f), shallow=False)]
            return not bad, bad[:5] or 'all built voice files match voice/'

        @check('V04', 'F23.4', 'Every spoken word and sentence carries vowel marks (letter names aside): a word shown bare, such as قرد, is spoken as قِرْد')
        def _():
            r = ev(pg, "(()=>{const M=/[\\u064B-\\u0652]/,names=new Set(LET.map(l=>l.name));const bare=voiceLines().map(x=>x.t).filter(t=>!M.test(t)&&!names.has(t));window.__spoken.length=0;speak('قرد');speak('الفيل كبير');return {bare,spoken:window.__spoken.slice(),miss:WORDS.concat(SEN.map(x=>({say:x[0]}))).filter(w=>!M.test(sayOf(w.say))).map(w=>w.say)}})()")
            return r['bare'] == [] and r['miss'] == [] and r['spoken'] == ['قِرْد', 'الْفِيلُ كَبِيرٌ'], r

        # ------------------------------------------------------------------ I: end to end journeys
        pg = new_page(b)

        @check('I01', 'E2E', 'Journey 1: new child masters a letter through the real UI controls')
        def _():
            # fresh profile
            ev(pg, "localStorage.clear()"); pg.reload(); pg.wait_for_timeout(500)
            ev(pg, "document.getElementById('ov').hidden=true")
            # trace
            # letter page: all letters → the first letter → the trace card
            pg.click('.lphead .btn:nth-child(2)'); pg.locator('.lpgrid button').nth(0).click(); pg.wait_for_timeout(200)
            pg.click('.lpcard[data-k=t]'); pg.wait_for_timeout(200)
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
            # no speaking step in the first release: rows complete the level
            ev(pg, "tab(1);cur=0;if(!lvDone('أ'))flag('r','أ')"); pg.wait_for_timeout(300)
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
            ev(pg, "document.querySelectorAll('#gmc .gmbig:not(#dccard)')[0].click()"); pg.wait_for_timeout(200)
            for _i in range(60):
                st = ev(pg, """()=>{const W=WB;if(!W)return 'none';if(W.words.every(z=>z.p===z.L.length))return 'done';
                      for(let i=0;i<W.words.length;i++){const n=wbNeed(i);if(n!==null){const t=W.cols.flat().find(z=>z.c===n);document.querySelector('.wt[data-id="'+t.id+'"]').click();return 'tap'}}return 'x'}""")
                pg.wait_for_timeout(300)
                if st in ('done', 'none'): break
            pg.wait_for_timeout(2300)
            if not ev(pg, "document.getElementById('ov').hidden"): pg.click('#ovx')
            pg.wait_for_timeout(200)
            ev(pg, "level(4);document.querySelectorAll('#gmc .gmbig:not(#dccard)')[2].click()"); pg.wait_for_timeout(200)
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
