#!/usr/bin/env python3
"""render.py <site do kit.html> <saida.html>: abre cada rota no navegador e guarda a página já montada (com o que o JS escreve)."""
import sys,os,re,json,threading,http.server,socketserver,functools
from playwright.sync_api import sync_playwright
src,dst=sys.argv[1],sys.argv[2]
pasta=os.path.dirname(os.path.abspath(src)); arq=os.path.basename(src)
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=pasta); H.log_message=lambda *x:None
srv=socketserver.ThreadingTCPServer(('127.0.0.1',0),H); port=srv.server_address[1]; threading.Thread(target=srv.serve_forever,daemon=True).start()
t=open(src,encoding='utf-8').read()
rotas=re.findall(r'<section[^>]*class="pg[^"]*"[^>]*data-rota="([^"]*)"',t)
PH=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'placeholder.webp'),'rb').read()
out={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':1366,'height':900},reduced_motion='reduce')
    cx.route('**/*',lambda r: r.fulfill(body=PH,content_type='image/webp') if 'unsplash.com' in r.request.url else (r.continue_() if '127.0.0.1' in r.request.url else r.abort()))
    pg=cx.new_page(); pg.goto(f'http://127.0.0.1:{port}/{arq}',wait_until='load'); pg.wait_for_timeout(1500)
    for r in rotas:
        pg.evaluate("r=>{location.hash='#/'+r}",r); pg.wait_for_timeout(700)
        pg.evaluate("()=>window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(250)
        out[r]=pg.evaluate("r=>{const s=[...document.querySelectorAll('section.pg')].find(x=>x.dataset.rota===r);return s?s.outerHTML:''}",r)
    topo=pg.evaluate("()=>{const q=s=>{const e=document.querySelector(s);return e?e.outerHTML:''};return {header:q('header.topo')||q('body>header'),footer:q('footer'),nav:q('nav')}}")
    b.close()
dados=re.search(r'<script[^>]*id="dados"[^>]*>.*?</script>',t,re.S).group(0)
lds=''.join(re.findall(r'<script type="application/ld\+json"[^>]*>.*?</script>',t,re.S))
head=re.search(r'<head>.*?</head>',re.sub(r'<style.*?</style>','',t,flags=re.S),re.S).group(0)
head=re.sub(r'<script(?![^>]*ld\+json)[^>]*>.*?</script>','',head,flags=re.S)
html='<!doctype html><html lang="pt-BR">'+head+'<body>'+topo['header']+'<main>'+''.join(out.values())+'</main>'+topo['footer']+dados+'</body></html>'
html=re.sub(r'data:image/[a-z+]+;base64,[A-Za-z0-9+/=]{400,}','DATAIMG',html)
open(dst,'w',encoding='utf-8').write(html)
print('rotas',len(out),'tamanho %.0f KB'%(len(html)/1e3), {k:len(v) for k,v in list(out.items())[:4]})
