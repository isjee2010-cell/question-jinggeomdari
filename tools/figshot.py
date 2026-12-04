import asyncio, sys, subprocess, time
from playwright.async_api import async_playwright
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
async def main(hashes):
    srv = subprocess.Popen([sys.executable,'-m','http.server','8774','-d',ROOT+'/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    time.sleep(1)
    out=[]
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            ctx = await b.new_context(viewport={'width':1100,'height':900})
            await ctx.add_init_script("localStorage.setItem('balmunUi:prefs',JSON.stringify({tourDone:true}))")
            pg = await ctx.new_page()
            for h in hashes:
                await pg.goto('http://localhost:8774/index.html#'+h, wait_until='networkidle'); await pg.wait_for_timeout(700)
                await pg.evaluate("document.querySelector('#expandAll')&&document.querySelector('#expandAll').click()")
                await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
                await pg.wait_for_timeout(400)
                figs = await pg.query_selector_all('#main figure.fig')
                seen=set()
                for i,f in enumerate(figs):
                    cap = await f.evaluate("e=>e.innerText.slice(0,40)")
                    if cap in seen: continue
                    seen.add(cap)
                    path=f'/tmp/fig_{h}_{i}.png'
                    await f.scroll_into_view_if_needed()
                    await f.screenshot(path=path); out.append(path)
            await b.close()
    finally:
        srv.terminate()
    print('\n'.join(out))
asyncio.run(main(sys.argv[1:]))
