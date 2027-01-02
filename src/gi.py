import asyncio,glob,re,collections
from playwright.async_api import async_playwright
from PIL import Image
from pathlib import Path
key={}
for f in glob.glob('exam/*.txt'):
    k=Path(f).stem; r=[]
    if k=='adv-5': continue
    for l in Path(f).read_text().split('\n'):
        if l.startswith('* '): r.append(l[2:].split('||')[0].strip())
    key[k]=r
async def main():
    async with async_playwright() as p:
        try: b=await p.chromium.launch()
        except Exception: b=await p.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob('/usr/bin/chromium*')+glob.glob('/usr/bin/google-chrome*'))[0])
        er=[]; pos=collections.Counter(); bad=[]; hid=[]
        for k,ans in sorted(key.items()):
            for rd in '1','2','4','6','7':
                c=await b.new_context(viewport={'width':390,'height':844}); await c.add_init_script(f"localStorage.setItem('adm_mode','mob');localStorage.setItem('adm_round','{rd}')")
                pg=await c.new_page(); pg.on('pageerror',lambda e:er.append(str(e)))
                await pg.goto(f'file:///home/claude/admin-law-notes/{k}.html'); await pg.wait_for_timeout(120)
                await pg.click('#nav a:last-child'); await pg.wait_for_timeout(80)
                if not await pg.evaluate("(()=>{const q=document.querySelector('section.gi .quiz');return q&&q.offsetHeight>200&&getComputedStyle(document.querySelector('section.gi .opt')).color})()"): hid.append((k,rd))
                if rd=='1':
                    got=await pg.evaluate("()=>{const id=document.querySelector('section.gi').id;return S[id].map(q=>[q[1][q[2]],q[2]])}")
                    for (g,i),a in zip(got,ans):
                        pos[i+1]+=1
                        if g!=a: bad.append((k,g,a))
                    assert len(got)==len(ans)
                await c.close()
        print('오류',er,'숨김',hid,'정답불일치',bad,'위치',pos)
        for nm,m,w,h,pgname,rd in (('g1','mob',390,844,'basic-3','1'),('g2','mob',390,844,'basic-5','4'),('g3','tab',1180,820,'basic-9','4')):
            c=await b.new_context(viewport={'width':w,'height':h}); await c.add_init_script(f"localStorage.setItem('adm_mode','{m}');localStorage.setItem('adm_round','{rd}')")
            pg=await c.new_page(); await pg.goto(f'file:///home/claude/admin-law-notes/{pgname}.html'); await pg.wait_for_timeout(200); await pg.click('#nav a:last-child'); await pg.wait_for_timeout(150)
            if nm=='g1': await pg.evaluate("(()=>{const q=document.querySelectorAll('section.gi .q')[5];q.querySelectorAll('.opt')[0].click();q.scrollIntoView();scrollBy(0,-150)})()")
            else: await pg.click('section.gi .q .opt >> nth=1')
            await pg.wait_for_timeout(150); await pg.screenshot(path=f'/tmp/{nm}.png'); await c.close()
        await b.close()
    im=[Image.open(f'/tmp/{x}.png').convert('RGB') for x in('g1','g2','g3')]; o=Image.new('RGB',(sum(i.width for i in im)+24,844),'#555'); x=0
    for i in im: o.paste(i,(x,0)); x+=i.width+12
    o.save('/tmp/G.png')
asyncio.run(main())
