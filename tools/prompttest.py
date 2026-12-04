import asyncio, sys, subprocess, time, json
from playwright.async_api import async_playwright
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U='http://localhost:8765/index.html'
async def main():
    srv = subprocess.Popen([sys.executable,'-m','http.server','8765','-d',ROOT+'/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    time.sleep(1); R=[]
    def ok(n,c,x=''): R.append(('OK ' if c else 'BAD')+' '+n+(' '+str(x) if x else ''))
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            ctx = await b.new_context(viewport={'width':390,'height':844})
            await ctx.grant_permissions(['clipboard-read','clipboard-write'])
            await ctx.add_init_script("localStorage.setItem('balmunUi:prefs', JSON.stringify({tourDone:true}))")
            pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(U+'#s0207', wait_until='networkidle'); await pg.wait_for_timeout(500)
            ok('two prompt buttons', await pg.evaluate("document.querySelectorAll('[data-prompt]').length")==2)
            await pg.evaluate("document.querySelector('#sec-side [data-prompt]').click()"); await pg.wait_for_timeout(200)
            ok('dialog open', await pg.evaluate("document.querySelector('#dlg').open"))
            t = await pg.evaluate("document.querySelector('#pText').value")
            d = json.load(open(ROOT+'/site/data/calculus1.json'))
            st=[s for s in d['sets'] if s['code'].endswith('02-07')][0]
            dom=[x for x in d['curriculum']['domains'] if any(s['code']==st['code'] for s in x['standards'])][0]
            std=[s for s in dom['standards'] if s['code']==st['code']][0]
            ok('has standard', f"[{std['code']}] {std['text']}" in t)
            ok('has idea', dom['idea'] in t)
            ok('has all explanations', all(e['text'] in t for e in dom['explanations'] if st['code'] in e['codes']))
            ok('has guard considerations', all(c['text'] in t for c in dom['considerations'] if c['id'] in st['guard']))
            ok('has terms', ', '.join(dom['terms']) in t)
            ok('has source', d['curriculum']['source'] in t)
            ok('5 parts', all(h in t for h in ['## 역할','## 맥락','## 요청','## 제약','## 예시']))
            n0=len(t)
            await pg.check('#pQs'); t2=await pg.evaluate("document.querySelector('#pText').value")
            ok('include questions', len(t2)>n0 and st['questions'][0]['text'] in t2)
            await pg.select_option('#pPurpose','f'); t3=await pg.evaluate("document.querySelector('#pText').value")
            ok('purpose switch', '형성평가 문항 3개' in t3)
            await pg.fill('#pClass','2학년, 그래프 해석을 어려워함'); await pg.dispatch_event('#pClass','change')
            t4=await pg.evaluate("document.querySelector('#pText').value")
            ok('class context', '우리 반 상황: 2학년, 그래프 해석을 어려워함' in t4)
            ok('dialog fits mobile', await pg.evaluate("document.documentElement.scrollWidth")<=390 and await pg.evaluate("document.querySelector('#dlg').getBoundingClientRect().width")<=390)
            await pg.screenshot(path=ROOT+'/p_dialog.png')
            await pg.click('#pCopy'); await pg.wait_for_timeout(150)
            clip = await pg.evaluate("navigator.clipboard.readText()")
            ok('copied', clip==t4)
            await pg.click('#dlgClose')
            # 다시 열면 선택 기억
            await pg.evaluate("document.querySelector('#sec-design [data-prompt]').click()"); await pg.wait_for_timeout(150)
            ok('remembers choices', await pg.evaluate("document.querySelector('#pPurpose').value")=='f' and await pg.evaluate("document.querySelector('#pQs').checked"))
            await pg.click('#dlgClose')
            # 모든 과목·모든 성취기준에서 프롬프트가 만들어지는지
            bad=[]
            for k in ['common1','common2','algebra','calculus1','calculus2','probstat','econmath','aimath','practstat','mathculture']:
                r = await pg.evaluate("""async k=>{const j=await (await fetch('data/'+k+'.json')).json();return j.sets.map(s=>s.code)}""", k)
                await pg.evaluate("k=>{const e=document.querySelector('#fSubj');e.value=k;e.dispatchEvent(new Event('change'))}",k); await pg.wait_for_timeout(500)
                for code in r:
                    res = await pg.evaluate("c=>{BALMUN.go(c);const t=BALMUN.buildPrompt(BALMUN.data().sets.find(s=>s.code===c),{req:'x',cls:'',qs:true});return [t.includes('['+c+']'),t.includes('undefined'),t.length]}", code)
                    if not res[0] or res[1]: bad.append((k,code,res))
            ok('all sets build', not bad, bad[:3])
            ok('no page errors', not errs, errs[:3])
            await b.close()
    finally:
        srv.terminate()
    print('\n'.join(R))
asyncio.run(main())
