#!/usr/bin/env python3
"""prints.py <index.html> <pasta> [--rotas r1,r2] [--cel] [--movimento]
Tira prints do site para conferir de olho: a página inicial inteira cortada em telas e as rotas pedidas.
Sai <pasta>/folha-pc.jpg (ou folha-cel.jpg): uma folha com as telas lado a lado, pequena, para ver tudo de uma vez.
Sem --movimento, abre com movimento reduzido (tudo já aparece no lugar, que é o que interessa para ver layout)."""
import sys, os, argparse, threading, http.server, socketserver, functools, io
from PIL import Image
from playwright.sync_api import sync_playwright
a = argparse.ArgumentParser(); a.add_argument('site'); a.add_argument('pasta'); a.add_argument('--rotas', default=''); a.add_argument('--cel', action='store_true')
a.add_argument('--movimento', action='store_true'); a.add_argument('--larg', type=int, default=0); a.add_argument('--telas', type=int, default=14)
o = a.parse_args(); os.makedirs(o.pasta, exist_ok=True)
pasta = os.path.dirname(os.path.abspath(o.site)); arq = os.path.basename(o.site)
Hd = functools.partial(http.server.SimpleHTTPRequestHandler, directory=pasta); Hd.log_message = lambda *x: None
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Hd); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
W, Hh = (390, 844) if o.cel else (1440, 900)
if o.larg: W = o.larg
tiles = []; erros = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    cx = b.new_context(viewport={'width': W, 'height': Hh}, device_scale_factor=1, reduced_motion='no-preference' if o.movimento else 'reduce', is_mobile=o.cel, has_touch=o.cel)
    pg = cx.new_page(); pg.on('pageerror', lambda e: erros.append(str(e)))
    rotas = [''] + [r for r in o.rotas.split(',') if r]
    for r in rotas:
        pg.goto(f'http://127.0.0.1:{port}/{arq}#/{r}', wait_until='load'); pg.wait_for_timeout(1500)
        if r: pg.evaluate("r=>{location.hash='#/'+r}", r); pg.wait_for_timeout(900)
        alt = pg.evaluate('document.documentElement.scrollHeight'); ov = pg.evaluate('document.documentElement.scrollWidth-innerWidth')
        if ov > 1: erros.append(f'rolagem lateral de {ov}px em #/{r}')
        n = min(o.telas if not r else 6, -(-alt // Hh))
        for i in range(n):
            pg.evaluate(f'window.scrollTo(0,{i * Hh})'); pg.wait_for_timeout(450 if o.movimento else 250)
            im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); tiles.append((r or 'início', i, im))
    b.close()
esc = .34 if not o.cel else .5
tw, th = int(W * esc), int(Hh * esc); cols = 4 if not o.cel else 7
linhas = -(-len(tiles) // cols)
folha = Image.new('RGB', (cols * tw + (cols - 1) * 6, linhas * th + (linhas - 1) * 6), (60, 60, 60))
for k, (r, i, im) in enumerate(tiles):
    folha.paste(im.resize((tw, th)), ((k % cols) * (tw + 6), (k // cols) * (th + 6)))
nome = f'{o.pasta}/folha-{"cel" if o.cel else "pc"}.jpg'; folha.save(nome, quality=78)
print(nome, len(tiles), 'telas', '| erros:', erros or 'nenhum')
