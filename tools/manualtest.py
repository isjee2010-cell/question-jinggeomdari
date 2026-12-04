"""사용 설명서(manual.html) 검사: 그림 로딩, 목차 연결, 화면 폭, 다크 모드, 앱↔설명서 이동"""
import asyncio, subprocess, sys, time
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
SITE=sys.argv[1] if len(sys.argv)>1 else ROOT+'/site'
async def main():
    srv=subprocess.Popen([sys.executable,'-m','http.server','8796','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    R=[]
    def ok(n,c,x=''): R.append(('OK ' if c else 'BAD')+' '+n+(' '+str(x) if x else ''))
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
            for name,vw,cs in [('desk',1280,'light'),('mob',390,'light'),('dark',1280,'dark')]:
                ctx=await b.new_context(viewport={'width':vw,'height':900},color_scheme=cs,is_mobile=(vw<500),has_touch=(vw<500))
                await ctx.add_init_script("localStorage.setItem('balmunUi:prefs',JSON.stringify({tourDone:true}))")
                pg=await ctx.new_page(); errs=[]; bad404=[]
                pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
                pg.on('response',lambda r: bad404.append(r.url) if r.status>=400 else None)
                await pg.goto('http://localhost:8796/manual.html',wait_until='networkidle')
                await pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); await pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); await pg.wait_for_timeout(800)
                imgs=await pg.evaluate("[...document.images].map(i=>[i.getAttribute('src'),i.complete&&i.naturalWidth>0])")
                ok(f'{name} images', all(x[1] for x in imgs), [x for x in imgs if not x[1]])
                ok(f'{name} width', await pg.evaluate("document.documentElement.scrollWidth")<=vw, await pg.evaluate("document.documentElement.scrollWidth"))
                links=await pg.evaluate("[...document.querySelectorAll('a[href^=\"#\"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!document.querySelector(h))")
                ok(f'{name} anchors', not links, links)
                ok(f'{name} no errors/404', not errs and not bad404, (errs+bad404)[:3])
                await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(200)
                await pg.screenshot(path=f'/tmp/m_{name}.png')
                if name=='desk':
                    await pg.goto('http://localhost:8796/manual.html#basket'); await pg.wait_for_timeout(500)
                    await pg.screenshot(path='/tmp/m_desk2.png')
                await ctx.close()
            # 앱에서 설명서로 갔다가 돌아오기
            ctx=await b.new_context(viewport={'width':1280,'height':900}); await ctx.add_init_script("localStorage.setItem('balmunUi:prefs',JSON.stringify({tourDone:true}))")
            pg=await ctx.new_page(); await pg.goto('http://localhost:8796/index.html#al0301',wait_until='networkidle'); await pg.wait_for_timeout(400)
            await pg.click('#setBtn'); await pg.click('#manualBtn'); await pg.wait_for_load_state('networkidle')
            ok('settings → manual', pg.url.endswith('manual.html'), pg.url)
            await pg.click('#back'); await pg.wait_for_load_state('networkidle'); await pg.wait_for_timeout(500)
            cur=await pg.evaluate("BALMUN.cur()"); ok('back keeps set', pg.url.endswith('#al0301') and cur.endswith('03-01'), (pg.url,cur))
            ok('footer link', await pg.evaluate("!!document.querySelector('#foot a[href=\"manual.html\"]')"))
            # 직접 설명서로 들어온 경우 돌아가기 = index.html
            pg2=await ctx.new_page(); await pg2.goto('http://localhost:8796/manual.html',wait_until='networkidle'); await pg2.click('#back'); await pg2.wait_for_load_state('networkidle')
            ok('direct back → app', pg2.url.endswith('index.html'), pg2.url)
            await b.close()
    finally: srv.terminate()
    print('\n'.join(R))
asyncio.run(main())
