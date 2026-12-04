"""사용 설명서 그림 다시 찍기: /tmp/manualshots/*.png 로 찍은 뒤 1200px 이하 WebP로 바꿔 site/manual/ 에 넣는다"""
import asyncio, subprocess, sys, time
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
OUT='/tmp/manualshots'
os.makedirs(OUT,exist_ok=True)
U='http://localhost:8795/index.html'
async def main():
    srv=subprocess.Popen([sys.executable,'-m','http.server','8795','-d',ROOT+'/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
            async def newpage(w=1280,h=820,mobile=False,tour=True):
                ctx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=1.5,color_scheme='light',is_mobile=mobile,has_touch=mobile)
                await ctx.grant_permissions(['clipboard-read','clipboard-write'])
                if tour: await ctx.add_init_script("localStorage.setItem('balmunUi:prefs',JSON.stringify({tourDone:true}))")
                pg=await ctx.new_page(); return pg
            pg=await newpage()
            await pg.goto(U+'#s0207',wait_until='networkidle'); await pg.wait_for_timeout(700)
            await pg.screenshot(path=f'{OUT}/01-overview.png')
            # 단원 찾기
            await pg.click('#fOpen'); await pg.fill('#fq','접선'); await pg.wait_for_timeout(300)
            await pg.locator('#finder').screenshot(path=f'{OUT}/02-finder.png')
            await pg.click('#fClose'); await pg.wait_for_timeout(200)
            await pg.add_style_tag(content='nav.crumb,#jump{position:static!important}')
            # 칠판 + 비계 2단
            await pg.click('#next'); await pg.click('#next'); await pg.wait_for_timeout(300)
            await pg.locator('.board').screenshot(path=f'{OUT}/03-board.png')
            await pg.click('#reset')
            # 핵심 탐구 카드(오개념·되묻기·잇기)
            card=pg.locator('article.card.q[data-qid="B1"]')
            await card.scroll_into_view_if_needed(); await pg.wait_for_timeout(200)
            await card.screenshot(path=f'{OUT}/04-card.png')
            # 점검 문항 정답 보기
            h=pg.locator('article.card.q[data-qid="B3"]')
            await h.locator('.reveal').click(); await pg.wait_for_timeout(200)
            await h.screenshot(path=f'{OUT}/05-hinge.png')
            # 기다림 타이머
            await pg.locator('article.card.q[data-qid="A2"] button.wait').click(); await pg.wait_for_timeout(1600)
            await pg.locator('.tdock').screenshot(path=f'{OUT}/06-timer.png')
            await pg.evaluate("document.querySelector('.tdock .tclose').click()")
            # 기초 질문 + 힌트 1개
            await pg.locator('#hintBtn').scroll_into_view_if_needed(); await pg.click('#hintBtn'); await pg.wait_for_timeout(200)
            await pg.locator('#sec-basic').screenshot(path=f'{OUT}/07-basic.png')
            # 근거 탭
            sp=await newpage(820,1000)
            await sp.goto(U+'#s0207',wait_until='networkidle'); await sp.wait_for_timeout(600)
            await sp.add_style_tag(content='nav.crumb,#jump{position:static!important}')
            await sp.click('[data-view="side"]'); await sp.wait_for_timeout(300)
            await sp.locator('#sec-side').screenshot(path=f'{OUT}/08-side.png')
            await pg.click('[data-view="side"]'); await pg.wait_for_timeout(300)
            # AI 프롬프트
            await pg.locator('#sec-side [data-prompt]').click(); await pg.wait_for_timeout(300)
            await pg.locator('#dlg').screenshot(path=f'{OUT}/09-prompt.png')
            await pg.click('#dlgClose')
            await pg.click('[data-view="all"]'); await pg.wait_for_timeout(200)
            # 담기 → 오늘 쓸 질문
            for q in ['A2','B1','B3','C1']:
                await pg.locator(f'.pick[data-q="{q}"]').first.click(); await pg.wait_for_timeout(80)
            await pg.click('#basketBtn'); await pg.wait_for_timeout(300)
            await pg.locator('dialog.basket').screenshot(path=f'{OUT}/10-basket.png')
            # 발표 모드 (두 번째 질문=핵심 탐구, 비계 1단)
            await pg.click('#bPres'); await pg.wait_for_timeout(500)
            await pg.click('#pNext'); await pg.wait_for_timeout(200); await pg.click('#pStep'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{OUT}/11-present.png')
            await pg.click('#pClose'); await pg.wait_for_timeout(200)
            # 인쇄용 발문 계획
            await pg.click('#basketBtn'); await pg.wait_for_timeout(200); await pg.click('#bPrint'); await pg.wait_for_timeout(500)
            await pg.evaluate("window.scrollTo(0,0)")
            r=await pg.evaluate("(()=>{const a=document.querySelector('#printView .pvbar').getBoundingClientRect(),b=document.querySelector('#printView .sheet').getBoundingClientRect();return [Math.min(a.left,b.left)-16,Math.max(a.right,b.right)+16]})()")
            await pg.screenshot(path=f'{OUT}/12-print.png',clip={'x':r[0],'y':0,'width':r[1]-r[0],'height':700})
            await pg.click('#pvClose')
            # 설정
            await pg.evaluate("window.scrollTo(0,0)"); await pg.click('#setBtn'); await pg.wait_for_timeout(200)
            r=await pg.evaluate("(()=>{const a=document.querySelector('#setBtn').getBoundingClientRect(),b=document.querySelector('#setPop').getBoundingClientRect();return [b.left-6,a.top-8,Math.max(a.right,b.right)+6,b.bottom+8]})()")
            await pg.screenshot(path=f'{OUT}/13-settings.png',clip={'x':r[0],'y':r[1],'width':r[2]-r[0],'height':r[3]-r[1]})
            # 정리: 담은 것 비우기
            await pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('balmun-pick')).forEach(k=>localStorage.removeItem(k))")
            # 모바일
            m=await newpage(390,844,True)
            await m.goto(U+'#s0207',wait_until='networkidle'); await m.wait_for_timeout(700)
            await m.screenshot(path=f'{OUT}/14-mobile.png')
            await b.close()
    finally: srv.terminate()
asyncio.run(main())

from PIL import Image
import glob
for f in sorted(glob.glob(OUT+'/[0-9]*.png')):
    im=Image.open(f).convert('RGB')
    if im.width>1200: im=im.resize((1200,round(im.height*1200/im.width)),Image.LANCZOS)
    im.save(ROOT+'/site/manual/'+os.path.basename(f).replace('.png','.webp'),'WEBP',quality=80,method=6)
print('manual 그림을 다시 만들었습니다')
