#!/usr/bin/env python3
"""ver.py <pasta|arquivo.html> --rotas "" r1 r2 [--pre '?p='] [--cel] [--saida pasta] [--inteira] [--rolar y]
Abre o site num servidor local, tira print de cada rota e lista erros de console e rolagem lateral."""
import sys,os,argparse,threading,http.server,socketserver,functools,json,time
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser(); ap.add_argument('alvo'); ap.add_argument('--rotas',nargs='*',default=['']); ap.add_argument('--pre',default='?p=')
ap.add_argument('--cel',action='store_true'); ap.add_argument('--saida',default='/tmp/ver'); ap.add_argument('--inteira',action='store_true'); ap.add_argument('--rolar',type=int,nargs='*',default=[])
ap.add_argument('--espera',type=int,default=1800); ap.add_argument('--js',default=''); ap.add_argument('--larg',type=int,default=0)
a=ap.parse_args()
pasta=a.alvo if os.path.isdir(a.alvo) else os.path.dirname(os.path.abspath(a.alvo)); arq='' if os.path.isdir(a.alvo) else os.path.basename(a.alvo)
os.makedirs(a.saida,exist_ok=True)
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=pasta); H.log_message=lambda *x:None
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',0),H); port=srv.server_address[1]; threading.Thread(target=srv.serve_forever,daemon=True).start()
PH=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'placeholder.webp'),'rb').read()
res=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    vp={'width':a.larg or 390,'height':800} if a.cel else {'width':a.larg or 1366,'height':800}
    cx=b.new_context(viewport=vp,device_scale_factor=1,is_mobile=a.cel,has_touch=a.cel)
    cx.route('**/*',lambda r: r.fulfill(body=PH,content_type='image/webp') if 'unsplash.com' in r.request.url else (r.continue_() if '127.0.0.1' in r.request.url else r.abort()))
    for i,rota in enumerate(a.rotas):
        pg=cx.new_page(); erros=[]
        pg.on('console',lambda m: erros.append(m.text[:200]) if m.type=='error' else None); pg.on('pageerror',lambda e: erros.append('PAGEERROR '+str(e)[:300]))
        url=f'http://127.0.0.1:{port}/{arq}'+((a.pre+rota) if rota else '')
        try: pg.goto(url,wait_until='load',timeout=60000)
        except Exception as e: erros.append('GOTO '+str(e)[:100])
        pg.wait_for_timeout(a.espera)
        if a.js:
            try: pg.evaluate(a.js)
            except Exception as e: erros.append('JS '+str(e)[:200])
            pg.wait_for_timeout(600)
        info=pg.evaluate("""()=>{const d=document.documentElement;const pg=document.querySelector('main .pg.atual, section.pg.atual, .pg.atual')||document.body;
          return {titulo:document.title,h1:(document.querySelector('.pg.atual h1, main h1')||{}).innerText||null,alt:d.scrollHeight,lat:d.scrollWidth-d.clientWidth,rota:pg.dataset?pg.dataset.rota:null}}""")
        nome=(rota or 'inicio').replace('/','_')+('-cel' if a.cel else '-pc')
        if a.inteira:
            H=pg.evaluate('document.documentElement.scrollHeight'); y=0
            while y<H: pg.evaluate(f'window.scrollTo(0,{y})'); pg.wait_for_timeout(140); y+=500
            pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(500)
        pg.screenshot(path=f'{a.saida}/{nome}.png',full_page=a.inteira)
        for y in a.rolar:
            pg.evaluate(f'window.scrollTo(0,{y})'); pg.wait_for_timeout(700); pg.screenshot(path=f'{a.saida}/{nome}-y{y}.png')
        res.append({'rota':rota,**info,'erros':erros[:6]}); pg.close()
    b.close()
for r in res: print(json.dumps(r,ensure_ascii=False)[:420])
