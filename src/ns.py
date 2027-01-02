import asyncio,glob,sys
from playwright.async_api import async_playwright
from PIL import Image
import io
F=sys.argv[1];NN=int(sys.argv[2]);U=f'file:///home/claude/admin-law-notes/{F}.html'
async def br(p):
    try: return await p.chromium.launch()
    except Exception: return await p.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob('/usr/bin/chromium*')+glob.glob('/usr/bin/google-chrome*'))[0])
async def main():
    async with async_playwright() as p:
        b=await br(p); er=[]
        for nm,mode,w,h in (('a','mob',390,844),('s','mob',360,640)):
            c=await b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce'); await c.add_init_script(f"localStorage.setItem('adm_mode','{mode}')")
            pg=await c.new_page(); pg.on('pageerror',lambda e:er.append(str(e))); await pg.goto(U); await pg.wait_for_timeout(400)
            ims=[];ov=[]
            for i in range(NN):
                ims.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB'))
                o=await pg.evaluate("i=>{const c=document.querySelectorAll('.c')[i],t=c.querySelector('.t,.end');return [t.scrollHeight-t.clientHeight,document.getElementById('no').textContent,document.getElementById('now').textContent]}",i)
                if o[0]>0 or not o[1].startswith(str(i+1)+' '): ov.append((i+1,o))
                if i<NN-1: await pg.click('#nx'); await pg.wait_for_timeout(90)
            print(nm,'overflow/위치',ov,'끝 버튼',await pg.is_disabled('#nx'))
            for k in range(0,NN,7):
                S=Image.new('RGB',(7*(w+10),h),'#555')
                for j,im in enumerate(ims[k:k+7]): S.paste(im,(j*(w+10),0))
                S.resize((S.width*2//3,S.height*2//3)).save(f'/tmp/{F}_{nm}{k//7}.png')
            await c.close()
        for nm,w,h in (('t1',1180,820),('t2',820,1180)):
            c=await b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce'); await c.add_init_script("localStorage.setItem('adm_mode','tab')")
            pg=await c.new_page(); pg.on('pageerror',lambda e:er.append(str(e))); await pg.goto(U); await pg.wait_for_timeout(400); await pg.screenshot(path=f'/tmp/{F}_{nm}.png')
            seq=[]
            for _ in range(NN):
                seq.append(await pg.inner_text('#no'))
                if await pg.is_disabled('#nx'): break
                await pg.click('#nx'); await pg.wait_for_timeout(90)
            print(nm,seq); await pg.screenshot(path=f'/tmp/{F}_{nm}e.png'); await c.close()
        print('errors',er); await b.close()
asyncio.run(main())
