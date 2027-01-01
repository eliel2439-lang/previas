# folha.py saida.jpg arquivo[:rota@y,...]...  — celular 360x649; cada arquivo uma linha
import asyncio,sys
from playwright.async_api import async_playwright
from PIL import Image
PAD=[('',0),('',660),('',1500),('',2500),('',3500),('',4700),('',5900),('',7100)]
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); fs=sys.argv[2:]; linhas=[]
        for f in fs:
            arq,_,spec=f.partition('::'); R=[(x.split('@')[0],int(x.split('@')[1]) if '@' in x else 0) for x in spec.split(',')] if spec else PAD
            cx=await b.new_context(viewport={'width':360,'height':649},is_mobile=True,has_touch=True,device_scale_factor=1.5); pg=await cx.new_page(); last=None; ims=[]; er=[]
            pg.on('pageerror',lambda e:er.append(str(e)[:150]))
            for r,y in R:
                if r!=last: await pg.goto('file://'+arq+'#/'+r); await pg.wait_for_timeout(3000); last=r
                await pg.evaluate(f"scrollTo({{top:{y},behavior:'instant'}})"); await pg.wait_for_timeout(1300)
                await pg.screenshot(path='/tmp/x.png'); ims.append(Image.open('/tmp/x.png').convert('RGB').resize((300,541)))
            if er: print('ERRO JS',arq,er[:3])
            linhas.append(ims); await cx.close()
        W=max(len(l) for l in linhas); S=Image.new('RGB',(305*W,545*len(linhas)),(30,30,30))
        for j,l in enumerate(linhas):
            for i,im in enumerate(l): S.paste(im,(i*305,j*545))
        S.save(sys.argv[1],quality=82); await b.close()
asyncio.run(m())
