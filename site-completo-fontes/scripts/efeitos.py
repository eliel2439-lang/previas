#!/usr/bin/env python3
"""Confere o efeito marcante e a base de movimento de um site com movimento LIGADO.
Uso: python3 scripts/efeitos.py site.html pasta [--cel] [--medir]
- tira 3 prints da capa com o mouse em lugares diferentes (efeito.jpg), mais a troca de página (cortina) e um título entrando;
- --medir: rola a página inteira e mede os quadros (fps médio e quadros lentos), com o processador 4x mais lento no celular;
- lista erros do console. Sai com código 1 se houver erro de script ou rolagem travada (fps < 40 no PC / < 30 no celular)."""
import sys, os, json, argparse, http.server, threading, functools
from playwright.sync_api import sync_playwright
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('site'); ap.add_argument('pasta'); ap.add_argument('--cel', action='store_true'); ap.add_argument('--medir', action='store_true')
o = ap.parse_args(); os.makedirs(o.pasta, exist_ok=True)
raiz, nome = os.path.split(os.path.abspath(o.site))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=raiz))
threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_port}/{nome}'
tag = 'cel' if o.cel else 'pc'; erros = []; res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844} if o.cel else {'width': 1440, 'height': 900}, device_scale_factor=2 if o.cel else 1,
                        is_mobile=o.cel, has_touch=o.cel, reduced_motion='no-preference')
    ctx.route(lambda u: not (u.startswith('http://127.0.0.1') or 'images.unsplash.com' in u), lambda r: r.abort())   # nada de sair do site (WhatsApp, mapas)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: erros.append(str(e)[:200]))
    def cons(m):
        if m.type != 'error': return
        u = (m.location or {}).get('url', '')
        if 'favicon' in u or 'Failed to load resource' in m.text and not u.startswith('http://127.0.0.1'): return   # ícone da aba e links de fora bloqueados no teste
        if 'favicon' in m.text: return
        erros.append(m.text[:200] + (' ' + u if u else ''))
    pg.on('console', cons)
    pg.on('response', lambda r: r.status >= 400 and 'favicon' not in r.url and erros.append(f'{r.status} {r.url[:120]}'))
    pg.goto(url); pg.wait_for_timeout(2200)
    res['webgl'] = pg.evaluate("()=>!!document.createElement('canvas').getContext('webgl')")
    res['marca'] = pg.evaluate("()=>{const s=document.querySelector('section.capa');return s?[...s.classList].find(c=>c.startsWith('com-'))||'':''}")
    res['canvas_ok'] = pg.evaluate("()=>[...document.querySelectorAll('.mk-manchas,.mk-liq')].map(c=>c.classList.contains('ok'))")
    fotos = []
    W, H = (390, 844) if o.cel else (1440, 900)
    pts = [(.72, .42), (.55, .62), (.86, .3)] if not o.cel else [(.6, .35), (.4, .5), (.7, .25)]
    for i, (fx, fy) in enumerate(pts):
        if o.cel: pass   # no celular o efeito anda sozinho; tocar poderia abrir um link
        else:
            for k in range(12): pg.mouse.move(W * (fx - .08 + k * .0067), H * (fy - .05 + k * .004))
        pg.wait_for_timeout(900); f = f'{o.pasta}/_e{i}.jpg'; pg.screenshot(path=f, type='jpeg', quality=78); fotos.append(f)
    # título entrando linha por linha
    pg.evaluate("()=>{const h=[...document.querySelectorAll('section.pg.atual h2[data-split=linha]')][1];if(h)h.scrollIntoView({block:'center'})}"); pg.wait_for_timeout(350)
    f = f'{o.pasta}/_e3.jpg'; pg.screenshot(path=f, type='jpeg', quality=78); fotos.append(f)
    # troca de página: cortina no meio
    rota = pg.evaluate("()=>{const a=[...document.querySelectorAll('section.pg')].map(s=>s.dataset.rota).filter(r=>r&&r!=='404');return a[0]}")
    pg.evaluate("r=>location.hash='#/'+r", rota); pg.wait_for_timeout(260); f = f'{o.pasta}/_e4.jpg'; pg.screenshot(path=f, type='jpeg', quality=78); fotos.append(f)
    pg.wait_for_timeout(1200); f = f'{o.pasta}/_e5.jpg'; pg.screenshot(path=f, type='jpeg', quality=78); fotos.append(f)
    if o.medir:
        pg.evaluate("location.hash='#/'"); pg.wait_for_timeout(900)
        if o.cel:
            cdp = ctx.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        m = pg.evaluate("""async()=>{const ts=[];let on=true;const f=t=>{ts.push(t);if(on)requestAnimationFrame(f)};requestAnimationFrame(f);
            const H=document.documentElement.scrollHeight-innerHeight;const passos=90;for(let i=0;i<=passos;i++){scrollTo(0,H*i/passos);await new Promise(r=>requestAnimationFrame(()=>r()))}
            await new Promise(r=>setTimeout(r,300));on=false;const d=ts.slice(1).map((t,i)=>t-ts[i]);d.sort((a,b)=>a-b);
            const med=d.reduce((a,b)=>a+b,0)/d.length;return{fps:+(1000/med).toFixed(1),p95:+d[Math.floor(d.length*.95)].toFixed(1),lentos:d.filter(x=>x>50).length,quadros:d.length}}""")
        res['rolagem'] = m
        # CALIBRE (29/dez/2026): a máquina de teste é compartilhada e a MESMA página mede 46 num dia e 37 no outro. Na mesma sessão, logo depois,
        # mede-se uma página fixa (pecas/calibre.html), do mesmo jeito. A razão site/calibre não depende do dia: é ela que decide quando a medida crua reprova.
        try:
            import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pecas', 'calibre.html'), os.path.join(raiz, '_calibre.html'))
            pg.goto(url.rsplit('/', 1)[0] + '/_calibre.html'); pg.wait_for_timeout(500)
            c = pg.evaluate("""async()=>{const ts=[];let on=true;const f=t=>{ts.push(t);if(on)requestAnimationFrame(f)};requestAnimationFrame(f);
                const H=document.documentElement.scrollHeight-innerHeight;const passos=90;for(let i=0;i<=passos;i++){scrollTo(0,H*i/passos);await new Promise(r=>requestAnimationFrame(()=>r()))}
                await new Promise(r=>setTimeout(r,200));on=false;const d=ts.slice(1).map((t,i)=>t-ts[i]);return +(1000/(d.reduce((a,b)=>a+b,0)/d.length)).toFixed(1)}""")
            res['rolagem']['calibre'] = c; res['rolagem']['razao'] = round(m['fps'] / c, 3) if c else None
            os.remove(os.path.join(raiz, '_calibre.html'))
        except Exception as e: res['rolagem']['calibre_erro'] = str(e)[:120]
    b.close()
srv.shutdown()
# folha
ims = [Image.open(f) for f in fotos]; w = 560 if not o.cel else 260; ims = [i.resize((w, int(i.height * w / i.width))) for i in ims]
col = 3; lin = (len(ims) + col - 1) // col; hh = max(i.height for i in ims)
folha = Image.new('RGB', (col * w + (col - 1) * 8, lin * hh + (lin - 1) * 8), (40, 40, 40))
for k, i in enumerate(ims): folha.paste(i, ((k % col) * (w + 8), (k // col) * (hh + 8)))
folha.save(f'{o.pasta}/efeito-{tag}.jpg', quality=80)
for f in fotos: os.remove(f)
res['erros'] = erros
# reprova quando a medida crua fica abaixo do mínimo (40 no PC, 30 no celular) E a razão site/calibre também fica abaixo do piso.
# O piso veio de uma montagem que passava com folga num dia normal (46,6 e 52,3) medida junto com o calibre num dia lento: PC 1,56 x 40/46,6 = 1,34; celular 0,57 x 30/52,3 = 0,33.
# É uma calibragem de um dia só: se aparecer site claramente travado passando, subir o piso aqui.
_r = res.get('rolagem') or {}; _piso = .33 if o.cel else 1.34
_lento = bool(_r) and _r['fps'] < (30 if o.cel else 40) and (_r.get('razao') is None or _r['razao'] < _piso)
if _r: _r['piso'] = _piso; _r['veredito'] = 'lento' if _lento else ('ok pela medida' if _r['fps'] >= (30 if o.cel else 40) else 'ok pelo calibre (máquina lenta hoje)')
ruim = bool(erros) or _lento
print(f'{o.pasta}/efeito-{tag}.jpg', json.dumps(res, ensure_ascii=False)); sys.exit(1 if ruim else 0)
