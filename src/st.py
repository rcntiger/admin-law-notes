import asyncio,glob,json
from playwright.async_api import async_playwright
from PIL import Image
O='file:///home/claude/admin-law-notes/'
async def main():
    async with async_playwright() as p:
        try: b=await p.chromium.launch()
        except Exception: b=await p.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob('/usr/bin/chromium*')+glob.glob('/usr/bin/google-chrome*'))[0])
        er=[]
        async def ctx(m,w,h,ls={}):
            c=await b.new_context(viewport={'width':w,'height':h}); pg=await c.new_page(); pg.on('pageerror',lambda e:er.append(str(e)))
            await pg.goto(O+'terms.html'); await pg.evaluate("o=>{for(const k in o)localStorage.setItem(k,o[k])}",{'adm_mode':m,**ls}); return pg
        g=lambda pg:pg.evaluate("()=>({r:document.body.dataset.r,on:document.querySelector('.rd .on').textContent,prog:document.getElementById('prog').textContent,h:document.querySelector('.rd .h').textContent})")
        # 처음 여는 사람
        pg=await ctx('mob',390,844); await pg.goto(O+'intro-1.html'); await pg.wait_for_timeout(300); print('처음',await g(pg)); await pg.screenshot(path='/tmp/s1.png')
        vis=lambda q:pg.evaluate("q=>[...document.querySelectorAll('section.cur '+q)].filter(e=>e.offsetParent).length",q)
        for i in (1,2,3,4):
            await pg.click(f'.rd button[data-r="{i}"]'); await pg.wait_for_timeout(120)
            print(i,await g(pg),'본문문단',await vis('p'),'문제',await vis('.q'),'함정',await vis('.trap'),'빈칸',await pg.evaluate("getComputedStyle(document.querySelector('section.cur .bl')||document.body).color"))
            await pg.screenshot(path=f'/tmp/s{i+1}.png')
        # 체크 → 안내 말
        await pg.click('.rd button[data-r="1"]')
        n=await pg.evaluate("()=>{document.querySelectorAll('.chk7 button[data-n=\"1\"]').forEach(b=>b.click());return document.querySelector('.toast')?.innerText}"); print('읽기 완료 안내:',n); await pg.screenshot(path='/tmp/s6.png')
        await pg.click('.toast button'); print('다음 단계',await g(pg)); await pg.goto(O+'index.html'); await pg.wait_for_timeout(150); print('목차',await pg.evaluate("[document.querySelector('.card .pg').textContent,document.getElementById('go').textContent]"))
        # 틀린 문제 → 목차 표시, 복습 단계
        await pg.goto(O+'intro-1.html#s1'); await pg.evaluate("()=>{const q=S.s1[0];document.querySelectorAll('.quiz[data-set=s1]>.q')[0].querySelectorAll('.opt')[(q[2]+1)%q[1].length].click()}"); await pg.goto(O+'index.html'); print('틀린 표시',await pg.evaluate("[...document.querySelectorAll('.wr')].map(x=>x.textContent)"))
        await pg.evaluate("document.getElementById('how').open=true"); await pg.wait_for_timeout(100); await pg.screenshot(path='/tmp/s7.png')
        # 예전 7회독 기록 이어받기
        old=json.dumps({'_r':{'s1':'1111100','s2':'1110000'},'_n':2}); pg=await ctx('mob',390,844,{'adm_intro2':old,'adm_intro2_round':'5','adm_round':'5','adm_basic1_round':'3'})
        await pg.goto(O+'index.html'); print('예전기록 목차',await pg.evaluate("[...document.querySelectorAll('.card .pg')].slice(0,3).map(x=>x.textContent)"))
        await pg.goto(O+'intro-2.html'); await pg.wait_for_timeout(200); print('예전기록',await g(pg),await pg.evaluate("JSON.stringify([JSON.parse(localStorage.adm_intro2)._s,JSON.parse(localStorage.adm_intro2)._r])"))
        await pg.click('.rd button[data-r="3"]'); await pg.goto(O+'basic-2.html'); await pg.wait_for_timeout(200); print('기본은 그대로',await pg.evaluate("[document.body.dataset.r,document.querySelectorAll('.rd button').length,document.querySelector('.rd .h').textContent]")); await pg.goto(O+'intro-3.html'); print('입문끼리 이어짐',await g(pg))
        # 태블릿
        pg=await ctx('tab',1180,820); await pg.goto(O+'intro-3.html'); await pg.wait_for_timeout(300); await pg.screenshot(path='/tmp/s8.png'); await pg.goto(O+'index.html'); await pg.evaluate("document.getElementById('how').open=true"); await pg.wait_for_timeout(100); await pg.screenshot(path='/tmp/s9.png')
        # 좁은 화면 넘침
        pg=await ctx('mob',320,640); await pg.goto(O+'intro-6.html'); await pg.wait_for_timeout(200); print('320 넘침',await pg.evaluate("[document.documentElement.scrollWidth-innerWidth,document.querySelector('.rd').scrollWidth-document.querySelector('.rd').clientWidth,document.querySelector('header').offsetHeight]"))
        print('오류',er); await b.close()
    for nm,L in (('S1',(1,3,4,5)),('S2',(6,7)),('S3',(8,9))):
        im=[Image.open(f'/tmp/s{x}.png').convert('RGB') for x in L]; o=Image.new('RGB',(sum(i.width for i in im)+12*len(im),max(i.height for i in im)),'#555'); x=0
        for i in im: o.paste(i,(x,0)); x+=i.width+12
        o.save(f'/tmp/{nm}.png')
asyncio.run(main())
