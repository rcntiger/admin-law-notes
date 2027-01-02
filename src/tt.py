import asyncio,glob
from playwright.async_api import async_playwright
from PIL import Image
O='file:///home/claude/admin-law-notes/'
async def main():
    async with async_playwright() as p:
        try: b=await p.chromium.launch()
        except Exception: b=await p.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob('/usr/bin/chromium*')+glob.glob('/usr/bin/google-chrome*'))[0])
        er=[]
        async def ctx(m,w,h,rd='4'):
            c=await b.new_context(viewport={'width':w,'height':h}); await c.add_init_script(f"localStorage.setItem('adm_mode','{m}');localStorage.setItem('adm_round','{rd}')"); pg=await c.new_page(); pg.on('pageerror',lambda e:er.append(str(e))); return pg
        pg=await ctx('mob',390,844); await pg.goto(O+'terms.html'); await pg.wait_for_timeout(200); await pg.screenshot(path='/tmp/u1.png')
        for k in ('부작위','ㅂㅈㅇ','ㄱㅎ','하지 않는','돈','羈束','없는말'):
            await pg.fill('#q',k); print(k,await pg.inner_text('#C'),await pg.evaluate("[...document.querySelectorAll('dt')].slice(0,5).map(x=>x.firstChild.textContent||x.textContent)"))
        await pg.fill('#q','부작위'); await pg.screenshot(path='/tmp/u2.png')
        await pg.goto(O+'terms.html#'+'%EA%B0%81%ED%95%98'); await pg.wait_for_timeout(300); print('해시',await pg.evaluate("[document.querySelector('.hit').id,document.querySelector('.hit').getBoundingClientRect().top]"))
        pg=await ctx('mob',390,844); await pg.goto(O+'intro-3.html#s3'); await pg.wait_for_timeout(250); n=await pg.locator('section.cur .gt').count(); await pg.locator('section.cur .gt').first.click(); await pg.wait_for_timeout(150); await pg.screenshot(path='/tmp/u3.png'); print('용어수',n,await pg.inner_text('.gs')); await pg.click('.gs button'); print('닫힘',await pg.locator('.gs').count()==0)
        pg=await ctx('mob',390,844,'6'); await pg.goto(O+'basic-3.html#s3'); await pg.wait_for_timeout(200); await pg.locator('section.cur .gt').first.click(); print('6회독 팝업',await pg.locator('.gs').count())
        pg=await ctx('tab',1180,820); await pg.goto(O+'terms.html'); await pg.wait_for_timeout(200); await pg.screenshot(path='/tmp/u4.png')
        pg=await ctx('mob',390,844,'1'); await pg.goto(O+'adv-5.html#s3'); await pg.wait_for_timeout(300)
        r=await pg.evaluate("""()=>{let c=0;for(const k in S){S[k].forEach((q,i)=>{document.querySelector(`.quiz[data-set="${k}"]`).querySelectorAll(':scope>.q')[i].querySelectorAll('.opt')[q[2]].click();c++})}return [c,document.getElementById('tot').textContent,document.querySelectorAll('.opt.wrong').length,Object.values(S).flat().map(q=>q[2]+1).join('')]}"""); print('모의2',r)
        await pg.evaluate("document.querySelectorAll('#s3 .q')[2].scrollIntoView();scrollBy(0,-130)"); await pg.wait_for_timeout(150); await pg.screenshot(path='/tmp/u5.png')
        print('오류',er); await b.close()
    im=[Image.open(f'/tmp/{x}.png').convert('RGB') for x in('u1','u2','u3','u5')]; o=Image.new('RGB',(sum(i.width for i in im)+36,844),'#555'); x=0
    for i in im: o.paste(i,(x,0)); x+=i.width+12
    o.save('/tmp/U.png')
asyncio.run(main())
