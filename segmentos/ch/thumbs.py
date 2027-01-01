# thumbs.py saida.jpg id1 id2 ... — folha numerada de fotos do Unsplash (220x150)
import asyncio,sys
from playwright.async_api import async_playwright
async def m():
    ids=sys.argv[2:]; h='<body style="margin:0;background:#222;display:grid;grid-template-columns:repeat(8,220px);gap:4px;font:bold 15px sans-serif;color:#fff">'+''.join(f'<div style="position:relative;height:150px"><img src="https://images.unsplash.com/{i}?auto=format&fit=crop&w=440&h=300&q=60" style="width:220px;height:150px;object-fit:cover"><span style="position:absolute;left:3px;top:2px;background:#000c;padding:1px 5px">{k}</span></div>' for k,i in enumerate(ids))
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':8*224,'height':154*((len(ids)+7)//8)}); await pg.set_content(h); await pg.wait_for_load_state('networkidle'); await pg.wait_for_timeout(800); await pg.screenshot(path=sys.argv[1],type='jpeg',quality=78); await b.close()
asyncio.run(m())
