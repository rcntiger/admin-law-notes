import asyncio,glob
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        try: b=await p.chromium.launch()
        except Exception: b=await p.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob('/usr/bin/chromium*')+glob.glob('/usr/bin/google-chrome*'))[0])
        for mode,w,h in (('mob',390,844),('tab',1180,820)):
            c=await b.new_context(viewport={'width':w,'height':h}); await c.add_init_script(f"localStorage.setItem('adm_mode','{mode}')")
            pg=await c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
            await pg.goto('file:///home/claude/admin-law-notes/adv-4.html'); await pg.wait_for_timeout(300)
            if mode=='mob': await pg.click('#cnx')if not await pg.is_visible('section.cur .opt') else None
            print('y',await pg.evaluate('scrollY'));await pg.wait_for_timeout(200);print('y',await pg.evaluate('scrollY')); await pg.screenshot(path=f'/tmp/mock_{mode}.png')
            # 정답을 모두 눌러 채점 확인
            n=await pg.evaluate("""()=>{let c=0;for(const k in S){S[k].forEach((q,i)=>{document.querySelector(`.quiz[data-set="${k}"]`).querySelectorAll(':scope>.q')[i].querySelectorAll('.opt')[q[2]].click();c++})}return [c,document.getElementById('tot').textContent,document.querySelectorAll('.opt.wrong').length]}""")
            print(mode,n,er,await pg.evaluate("document.documentElement.scrollWidth-innerWidth")); await c.close()
        await b.close()
asyncio.run(main())
