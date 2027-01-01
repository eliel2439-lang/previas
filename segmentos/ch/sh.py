# sh.py saida.jpg arquivo "larg,alt,rota,y[,js]" ... — uma folha com as telas pedidas (altura 520 cada)
import asyncio,sys
from playwright.async_api import async_playwright
from PIL import Image
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ims=[]
        for sp in sys.argv[3:]:
            q=sp.split(',',4); w,h,r,y=int(q[0]),int(q[1]),q[2],int(q[3]); js=q[4] if len(q)>4 else ''
            cx=await b.new_context(viewport={'width':w,'height':h},is_mobile=w<800,has_touch=w<800,device_scale_factor=1); pg=await cx.new_page(); er=[]
            pg.on('pageerror',lambda e:er.append(str(e)[:150]))
            await pg.goto('file://'+sys.argv[2]+'#/'+r); await pg.wait_for_timeout(2800)
            if y: await pg.evaluate(f"scrollTo({{top:{y},behavior:'instant'}})"); await pg.wait_for_timeout(1200)
            if js: await pg.evaluate(js); await pg.wait_for_timeout(1300)
            await pg.screenshot(path='/tmp/x.png'); im=Image.open('/tmp/x.png').convert('RGB'); ims.append(im.resize((int(im.width*520/im.height),520)))
            if er: print('ERRO JS',sp,er[:2])
            await cx.close()
        S=Image.new('RGB',(sum(i.width+5 for i in ims),520),(30,30,30)); x=0
        for i in ims: S.paste(i,(x,0)); x+=i.width+5
        S.save(sys.argv[1],quality=82); await b.close()
asyncio.run(m())
