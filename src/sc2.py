import asyncio,glob
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        try: b=await p.chromium.launch()
        except Exception: b=await p.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob('/usr/bin/chromium*')+glob.glob('/usr/bin/google-chrome*'))[0])
        for mode,w,h in (('mob',390,844),('tab',1180,820)):
          for rd in '1','4','5':
            out={}
            for f in sorted(glob.glob('/home/claude/admin-law-notes/adv-*.html')):
                c=await b.new_context(viewport={'width':w,'height':h}); await c.add_init_script(f"localStorage.setItem('adm_mode','{mode}');localStorage.setItem('adm_round','{rd}')")
                pg=await c.new_page(); await pg.goto('file://'+f); await pg.wait_for_timeout(700)
                y=await pg.evaluate("scrollY"); 
                if y: out[f.split('/')[-1]]=y
                await c.close()
            print(mode,rd,out)
        await b.close()
asyncio.run(main())
