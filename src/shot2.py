import sys,asyncio
from playwright.async_api import async_playwright
O='file:///home/claude/admin-law-notes/'
async def main():
    async with async_playwright() as p:
        try: b=await p.chromium.launch()
        except Exception as e:
            import glob; b=await p.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob('/usr/bin/chromium*')+glob.glob('/usr/bin/google-chrome*'))[0])
        errs=[]
        for name,w,h,url,mode,rd,sec in [('m_index',390,844,'index.html','mob',1,0),('m_basic9',390,844,'basic-9.html','mob',1,4),('m_adv1',390,844,'adv-1.html','mob',1,0),('m_adv4',390,844,'adv-4.html','mob',1,0),('t_index',1180,820,'index.html','tab',1,0),('t_adv4',1180,820,'adv-4.html','tab',5,1),('t_basic7',1180,820,'basic-7.html','tab',5,1),('p_adv3',390,844,'adv-3.html','mob',1,1)]:
            c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=1)
            pg=await c.new_page(); pg.on('pageerror',lambda e:errs.append(name+': '+str(e)))
            await pg.add_init_script(f"localStorage.setItem('adm_mode','{mode}');localStorage.setItem('adm_round','{rd}')")
            await pg.goto(O+url+(f'#s{sec+1}' if 'index' not in url else ''))
            await pg.wait_for_timeout(350)
            if False: await pg.click('#cnx'); await pg.click('section.cur .ox .opt:nth-child(1)'); await pg.wait_for_timeout(250)
            ov=await pg.evaluate("document.documentElement.scrollWidth-innerWidth")
            print(name,'overflow',ov); await pg.screenshot(path=f'/tmp/{name}.png')
            await c.close()
        print('errors',errs); await b.close()
asyncio.run(main())
