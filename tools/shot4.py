import asyncio, sys, subprocess, time
from playwright.async_api import async_playwright
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBJ = sys.argv[1] if len(sys.argv) > 1 else 'calculus1'
async def main():
    srv = subprocess.Popen([sys.executable,'-m','http.server','8765','-d',ROOT+'/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            pg = await b.new_page(viewport={'width':390,'height':844})
            await pg.add_init_script("localStorage.setItem('balmunUi:prefs', JSON.stringify({tourDone:true}));localStorage.setItem('balmun-subj','%s')" % SUBJ)
            errs=[]
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: errs.append(m.text) if m.type=='error' and 'favicon' not in m.text and '404' not in m.text else None)
            await pg.goto('http://localhost:8765/index.html', wait_until='networkidle')
            await pg.wait_for_timeout(500)
            n = await pg.evaluate("document.querySelectorAll('.fit').length")
            probs=[]
            for i in range(n):
                await pg.evaluate(f"document.querySelectorAll('.fit')[{i}].click()")
                await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
                await pg.evaluate("document.querySelectorAll('.reveal').forEach(b=>b.click())")
                for _ in range(4): await pg.evaluate("document.querySelector('#next').click()")
                await pg.evaluate("document.querySelectorAll('input[type=range]').forEach(r=>{r.value=r.max;r.dispatchEvent(new Event('input'))})")
                k = await pg.evaluate("document.querySelectorAll('.katex-error').length")
                sw = await pg.evaluate("document.documentElement.scrollWidth")
                figs = await pg.evaluate("document.querySelectorAll('figure.fig').length")
                emptyrd = await pg.evaluate("[...document.querySelectorAll('.slide .rd')].filter(r=>!r.textContent.trim()).length")
                if k or sw>390 or emptyrd: probs.append((i,k,sw,emptyrd))
                print(i, 'figs', figs, end='; ')
                if i==0: print('subject', await pg.evaluate("document.querySelector('#subjTag').textContent"), end='; ')
            print('\nproblems', probs, 'errors', errs[:5])
            for name,h,w in ([] if SUBJ!='calculus1' else [('0103','#s0103',390),('0201','#s0201',390),('0304','#s0304',1280),('0210','#s0210',390)]):
                pg2 = await b.new_page(viewport={'width':w,'height':900})
                await pg2.goto('http://localhost:8765/index.html'+h, wait_until='networkidle')
                await pg2.wait_for_timeout(400)
                await pg2.screenshot(path=f'{ROOT}/s_{name}.png')
                await pg2.close()
            await b.close()
    finally:
        srv.terminate()
asyncio.run(main())
