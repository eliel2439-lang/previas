# larg.py arquivo... — todas as rotas em 360 e 1366: página mais larga que a tela, foto que não carregou (só as da própria página), erro de script
import asyncio,sys
from playwright.async_api import async_playwright
async def um(b,f):
    out=[]
    for w,h in ((360,700),(1366,768)):
        cx=await b.new_context(viewport={'width':w,'height':h},is_mobile=w<800,has_touch=w<800); pg=await cx.new_page(); er=[]
        pg.on('pageerror',lambda e:er.append(str(e)[:120]))
        await pg.goto('file://'+f); await pg.wait_for_timeout(2500)
        rs=await pg.evaluate("[...document.querySelectorAll('section.pg')].map(e=>e.dataset.rota)")
        for r in rs:
            await pg.evaluate("r=>{location.hash='#/'+r}",r); await pg.wait_for_timeout(450)
            x=await pg.evaluate("()=>{const d=document.documentElement,p=document.querySelector('.pg.atual');let o=[];if(d.scrollWidth>innerWidth+1)o.push('LARGA '+d.scrollWidth);if(!p)o.push('SEM PAGINA');else{const t=p.innerText.trim().length;if(t<200)o.push('VAZIA '+t)}return o}")
            if x: out.append(f'{w} /{r}: {x}')
        if er: out.append(f'{w} ERRO JS {er[:3]}')
        await cx.close()
    print(f.split('/')[-2],'rotas',len(rs),'achados',len(out)); [print('   ',o) for o in out[:12]]
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); await asyncio.gather(*[um(b,f) for f in sys.argv[1:]]); await b.close()
asyncio.run(m())
