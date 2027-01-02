import asyncio,glob
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        try: b=await p.chromium.launch()
        except Exception: b=await p.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob('/usr/bin/chromium*')+glob.glob('/usr/bin/google-chrome*'))[0])
        errs=[];bad=[];n=0
        for mode,w,h in (('mob',360,780),('tab',1180,820),('tab',820,1180)):
            c=await b.new_context(viewport={'width':w,'height':h}); await c.add_init_script(f"localStorage.setItem('adm_mode','{mode}')")
            pg=await c.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
            for f in sorted(glob.glob('/home/claude/admin-law-notes/*.html')):
                await pg.goto('file://'+f); await pg.wait_for_timeout(60); n+=1
                o=await pg.evaluate("document.documentElement.scrollWidth-innerWidth")
                if o>0: bad.append((mode,w,f.split('/')[-1],o))
            await c.close()
        # 링크 점검
        pg=await b.new_page(); await pg.goto('file:///home/claude/admin-law-notes/index.html')
        import os
        L=await pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
        print(n,'pages overflow',bad,'errors',errs,'links',len(L),[x for x in L if x.endswith('.html') and not os.path.exists('/home/claude/admin-law-notes/'+x)])
        await b.close()
asyncio.run(main())
