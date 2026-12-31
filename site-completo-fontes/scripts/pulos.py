#!/usr/bin/env python3
"""pulos.py - COISAS QUE PULAM (29/dez/2026, do fix-layout-shift do Emil Kowalski).

Quem monta o site nunca vê o pulo: a máquina tem tudo em memória e internet rápida. Quem abre no ônibus vê a página se montar aos trancos
e toca no botão errado. Aqui o site abre como essa pessoa: internet lenta (1,6 Mbps, 150 ms), sem nada guardado, no celular (390) e no
computador (1440), na página inicial e em uma página de cada tipo. Mede o quanto as coisas saem do lugar sozinhas (a mesma medida do
Google, CLS), ao carregar e depois, rolando a página até o fim, e diz QUAL elemento pulou.

  python3 scripts/pulos.py <index.html> [--json saida.json]

Não conta: camada de enfeite, vazia e que não recebe toque (brilho e malha de fundo), quando só ela muda de tamanho. Num arquivo único grande a capa
cresce enquanto o resto do arquivo chega e essas camadas acompanham; o texto e os botões não saem do lugar, e é o texto e o botão que a pessoa
perde quando a página pula. Se junto com o enfeite mexer qualquer coisa com conteúdo, conta tudo.

Falha (ponto aberto): pulo ao carregar acima de 0,10 ou rolando acima de 0,25. Aviso: rolando acima de 0,10.
Conserto é sempre na causa (foto sem largura e altura reservadas, fonte que troca, bloco que aparece empurrando), nunca esconder a página
até carregar nem pôr fade por cima: fade em coisa que pula é só um pulo mais lento.
"""
import sys, os, json, re, http.server, threading, functools
from playwright.sync_api import sync_playwright

OBS = """window.__pl=[];try{new PerformanceObserver(l=>{for(const e of l.getEntries()){if(e.hadRecentInput)continue;
const s=(e.sources||[]).map(x=>{const n=x.node;if(!n||!n.tagName)return '';const c=(n.className&&n.className.baseVal!==undefined?n.className.baseVal:n.className)||'';
return n.tagName.toLowerCase()+(c?'.'+String(c).trim().split(/\\s+/).slice(0,2).join('.'):'')}).filter(Boolean).slice(0,3);
const en=(e.sources||[]).length>0&&(e.sources||[]).every(x=>{const n=x.node;try{return n&&n.nodeType===1&&getComputedStyle(n).pointerEvents==='none'&&!n.textContent.trim()&&!n.querySelector('img,svg,video,canvas')}catch(_){return false}});
if(en){window.__ple=(window.__ple||0)+e.value;continue}
window.__pl.push({v:e.value,t:Math.round(e.startTime),s:s})}}).observe({type:'layout-shift',buffered:true})}catch(e){}
try{sessionStorage.setItem('ab','1');localStorage.setItem('ck','1')}catch(e){}"""


def rotas_por_tipo(html):
    """a página inicial e a primeira página de cada tipo (pelo desenho da rota: área, assunto, cidade, artigo, escritório, contato)"""
    R = re.findall(r'<section class="pg" data-rota="([^"]*)"', html); out = ['']; vistos = set()
    def tipo(r):
        if r in ('contato', 'o-escritorio', 'artigos', 'perguntas'): return r
        if r.startswith('artigos/'): return 'artigo'
        if r.startswith('advogado-em-') or '/advogado-em-' in r: return 'cidade'
        if r.startswith('direito-') or r.startswith('area'): return 'assunto' if '/' in r else 'area'
        return 'outra'
    for r in R:
        if not r or r in ('404',): continue
        k = tipo(r)
        if k not in vistos and k != 'outra': vistos.add(k); out.append(r)
    return out[:7]


def mede(arq):
    raiz, nome = os.path.split(os.path.abspath(arq)); html = open(arq, encoding='utf-8').read()
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=raiz))
    threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_port}/{nome}'
    rotas = rotas_por_tipo(html); L = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for tela, vw, vh, cel in (('celular', 390, 844, True), ('PC', 1440, 900, False)):
            for rota in (rotas[:5] if cel else rotas[:2]):
                ctx = b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=2 if cel else 1, is_mobile=cel, has_touch=cel, reduced_motion='no-preference')
                ctx.route(lambda u: not (u.startswith('http://127.0.0.1') or 'images.unsplash.com' in u), lambda r: r.abort())
                pg = ctx.new_page(); pg.add_init_script(OBS)
                try:
                    cdp = ctx.new_cdp_session(pg); cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
                    cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 1.6 * 1024 * 1024 / 8, 'uploadThroughput': 750 * 1024 / 8})
                except Exception: pass
                try:
                    pg.goto(url + ('#/' + rota if rota else ''), wait_until='domcontentloaded', timeout=45000)
                    try: pg.wait_for_load_state('load', timeout=25000)
                    except Exception: pass
                    pg.wait_for_timeout(2500)
                    carga = pg.evaluate('window.__pl.slice()')
                    alt = pg.evaluate('document.documentElement.scrollHeight'); y = 0; passo = int(vh * .8)
                    while y < min(alt, vh * 14):
                        y += passo; pg.mouse.wheel(0, passo) if not cel else pg.evaluate(f'window.scrollTo(0,{y})'); pg.wait_for_timeout(260)
                    pg.wait_for_timeout(900)
                    tudo = pg.evaluate('window.__pl.slice()')
                except Exception as e:
                    L.append(dict(tela=tela, rota=rota, erro=str(e)[:160])); ctx.close(); continue
                ctx.close()
                rol = tudo[len(carga):]
                def soma(X): return round(sum(x['v'] for x in X), 3)
                def quem(X):
                    C = {}
                    for x in X:
                        for s in x['s'] or ['?']: C[s] = C.get(s, 0) + x['v']
                    return [f'{k} ({v:.3f})' for k, v in sorted(C.items(), key=lambda z: -z[1])[:3]]
                L.append(dict(tela=tela, rota=rota or 'início', carga=soma(carga), rolando=soma(rol), quem_carga=quem(carga), quem_rolando=quem(rol)))
        b.close()
    srv.shutdown()
    F = []; A = []
    for x in L:
        if x.get('erro'): A.append(f"{x['tela']} /{x['rota']}: não mediu ({x['erro']})"); continue
        if x['carga'] > .10: F.append(f"{x['tela']} /{x['rota']}: pula ao carregar {x['carga']} (máximo 0,10): " + ', '.join(x['quem_carga']))
        if x['rolando'] > .25: F.append(f"{x['tela']} /{x['rota']}: pula ao rolar {x['rolando']} (máximo 0,25): " + ', '.join(x['quem_rolando']))
        elif x['rolando'] > .10: A.append(f"{x['tela']} /{x['rota']}: mexe ao rolar {x['rolando']}: " + ', '.join(x['quem_rolando']))
    return dict(paginas=L, falhas=F, avisos=A, pior_carga=max([x.get('carga', 0) for x in L] or [0]), pior_rolando=max([x.get('rolando', 0) for x in L] or [0]))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    R = mede(a[0])
    if '--json' in a: json.dump(R, open(a[a.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for x in R['paginas']: print(f"{x['tela']:8} /{x['rota']:40} carga {x.get('carga', '-')}  rolando {x.get('rolando', '-')}  {', '.join(x.get('quem_carga') or [])}")
    for f in R['falhas']: print('FALHA', f)
    for f in R['avisos']: print('aviso', f)
    print('PULOS', 'OK' if not R['falhas'] else f"FALHOU ({len(R['falhas'])})", f"pior ao carregar {R['pior_carga']}, pior rolando {R['pior_rolando']}")
    sys.exit(1 if R['falhas'] else 0)
