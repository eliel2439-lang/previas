#!/usr/bin/env python3
"""design.py - NOTA DE DESIGN automática do site, no PC e no celular, página por página.
uso: python3 scripts/design.py SITE.html SAIDA_DIR [--so-pc] [--so-cel]

Abre cada página (rota #/...) com o movimento reduzido (tudo à vista), faz a página inteira e olha:
- blocos iguais seguidos: a mesma peça com o mesmo fundo, um atrás do outro (cara de página repetida)
- respiro fora do padrão: bloco com espaço em cima e embaixo muito menor ou muito maior que o resto do site
- buraco vazio: faixa da página sem nada (pixel por pixel) maior que boa parte da tela
- texto longo no celular: parágrafo à vista com mais de 90 palavras (aviso) ou mais de 140 (falha)
- foto repetida: a mesma foto duas vezes na mesma página
- página mais larga que a tela no celular (rolagem para o lado)
Nota: começa em 10, cada aviso tira 0,25 e cada falha tira 1,5 (no mínimo 0). Abaixo de 7 é PONTO ABERTO.
Sai em SAIDA_DIR/design.json e na última linha: NOTA DE DESIGN x/10 {json}."""
import json, os, sys, io, statistics, hashlib
from playwright.sync_api import sync_playwright
from PIL import Image

CHROME = os.environ.get('CHROME_PATH', '/usr/bin/google-chrome')
JS_INFO = r"""(cel) => {
  const pg = document.querySelector('section.pg:not([hidden])'); if (!pg) return null;
  const vis = el => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && !el.closest('details:not([open])') && !el.closest('[hidden]'); };
  const bgDe = el => { let e = el; while (e && e !== document.documentElement) { const c = getComputedStyle(e).backgroundColor; if (c && c !== 'rgba(0, 0, 0, 0)' && c !== 'transparent') return c; e = e.parentElement; } return getComputedStyle(document.body).backgroundColor; };
  const blocos = [...document.querySelectorAll('main#conteudo section.pg:not([hidden]) > section, main#conteudo section.pg:not([hidden]) > header, main#conteudo section.pg:not([hidden]) > div > section')]
    .filter(vis).map(s => { const cs = getComputedStyle(s); const cl = [...s.classList].filter(c => !/^(sec|sec-c|alt|bk|wrap|vis|on|in)$/.test(c));
      return { peca: (cl[0] || s.classList[0] || s.tagName.toLowerCase()) + (s.classList.contains('bk') && !cl.length ? '' : ''), cls: s.className, bg: bgDe(s),
        pad: parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom), h: s.getBoundingClientRect().height, capa: s.classList.contains('capa') || s.tagName === 'HEADER',
        tit: ((s.querySelector('h1,h2,h3') || {}).textContent || '').trim().slice(0, 60), card: !!s.parentElement.closest('.pf-painel') }; });
  const ps = [...pg.querySelectorAll('p, li')].filter(p => vis(p) && !p.querySelector('p')).map(p => ({ n: (p.innerText || '').trim().split(/\s+/).filter(Boolean).length, t: (p.innerText || '').trim().slice(0, 70) })).filter(x => x.n > 90);
  const fotos = []; pg.querySelectorAll('img').forEach(im => { const r = im.getBoundingClientRect(); if (!vis(im) || r.width < 120 || r.height < 90 || im.closest('.logo, .tp-logo, .rd-logo, header.tp, footer, .segue, [class^="mk-"], [class*=" mk-"]')) return; const u = im.currentSrc || im.src; if (u) fotos.push(u); });
  pg.querySelectorAll('*').forEach(el => { const b = getComputedStyle(el).backgroundImage; if (!b || b === 'none' || !/url\(/.test(b)) return; const r = el.getBoundingClientRect(); if (r.width < 160 || r.height < 120 || !vis(el)) return; const m = b.match(/url\("?([^")]+)"?\)/); if (m) fotos.push(m[1]); });
  return { blocos, ps, fotos, largo: document.documentElement.scrollWidth - innerWidth };
}"""

def buracos(png, vh):
    """maior faixa da página sem nada (linhas de cor única), em px de CSS"""
    im = Image.open(io.BytesIO(png)).convert('L'); W, H = im.size; esc = 4
    im = im.resize((max(1, W // esc), max(1, H // esc))); w, h = im.size; px = im.load()
    maior = (0, 0); atual = 0; ini = 0; cor = None
    for y in range(h):
        linha = [px[x, y] for x in range(0, w, 2)]
        vazio = max(linha) - min(linha) <= 10
        if vazio and cor is not None and abs(linha[0] - cor) > 5: atual = 0   # troca de fundo entre dois blocos quebra a faixa
        cor = linha[0]
        if vazio:
            if not atual: ini = y
            atual += 1
            if atual > maior[0]: maior = (atual, ini)
        else: atual = 0
    return maior[0] * esc, maior[1] * esc

def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    site, saida = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(saida, exist_ok=True)
    modos = [('PC', 1366, 768, False), ('celular', 390, 844, True)]
    if '--so-pc' in sys.argv: modos = modos[:1]
    if '--so-cel' in sys.argv: modos = modos[1:]
    itens = []   # (gravidade, onde, texto)
    def add(g, onde, t): itens.append({'g': g, 'onde': onde, 'o_que': t})
    pads = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-background-networking', '--disable-component-update', '--no-first-run', '--disable-sync'])
        for nome, W, H, cel in modos:
            ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1, reduced_motion='reduce', is_mobile=cel, has_touch=cel)
            ctx.route(lambda u: not (u.startswith('file:') or u.startswith('data:') or 'unsplash' in u or 'pexels' in u), lambda r: r.abort())
            pg = ctx.new_page(); pg.goto('file://' + site); pg.wait_for_timeout(600)
            pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager')")
            rotas = pg.evaluate("[...document.querySelectorAll('section.pg[data-rota]')].map(s => s.dataset.rota).filter(r => !/^(404|politica-de-privacidade|termos-de-uso)$/.test(r))")
            for r in rotas:
                onde = f'{nome} /{r}'
                pg.evaluate(f"location.hash = '#/{r}'"); pg.wait_for_timeout(350)
                pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); pg.wait_for_timeout(250); pg.evaluate("window.scrollTo(0, 0)")
                try: pg.wait_for_load_state('networkidle', timeout=2500)
                except Exception: pass
                inf = pg.evaluate(JS_INFO, cel)
                if not inf: add('falha', onde, 'página não abriu'); continue
                bl = [x for x in inf['blocos'] if not x['capa']]
                for a_, b_ in zip(bl, bl[1:]):
                    if a_['peca'] == b_['peca'] and a_['bg'] == b_['bg'] and a_['peca'] not in ('bk', 'sec-c'):
                        add('aviso', onde, f"dois blocos iguais seguidos ({a_['peca']}, mesmo fundo): \"{a_['tit']}\" e \"{b_['tit']}\"")
                if not cel: pads += [(x['pad'], onde, x['peca'], x['tit']) for x in bl if 'ch-' not in x['peca'] and 'rd' != x['peca'][:2] and not x['card']]   # bloco em cartão (formato painel) tem o respiro dentro do cartão
                vistas = {}
                for u in inf['fotos']:
                    if u.startswith('data:'): continue   # foto do próprio cliente (retrato, logo): com uma foto só, repetir é inevitável
                    k = hashlib.md5(u.encode()).hexdigest() if u.startswith('data:') else u.split('?')[0]
                    vistas[k] = vistas.get(k, 0) + 1
                rep = [n for n in vistas.values() if n > 1]
                for n in rep: add('falha' if n > 2 else 'aviso', onde, f'uma foto aparece {n} vezes na página ({len(rep)} fotos repetidas)')
                if cel:
                    for x in inf['ps']:
                        add('falha' if x['n'] > 140 else 'aviso', onde, f"texto longo no celular ({x['n']} palavras): \"{x['t']}…\"")
                    if inf['largo'] > 2: add('falha', onde, f"página {inf['largo']} px mais larga que a tela (rola para o lado)")
                try: pg.evaluate("() => Promise.race([Promise.all([...document.querySelectorAll('section.pg:not([hidden]) img')].map(i => i.decode().catch(() => 0))), new Promise(r => setTimeout(r, 4000))])")   # foto ainda não desenhada parece buraco
                except Exception: pass
                pg.evaluate("() => document.querySelectorAll('[data-presa]').forEach(s => { s.style.setProperty('height', 'auto', 'important'); s.style.setProperty('--q', '1') })")   # parte presa à rolagem: no print inteiro seriam telas vazias que quem navega nunca vê
                png = pg.screenshot(full_page=True, type='png')
                tam, y = buracos(png, H)
                lim_f, lim_a = (.72, .5) if not cel else (.65, .45)
                if tam > H * lim_a:
                    try:
                        from PIL import Image as _I; im_ = _I.open(io.BytesIO(png)); im_.crop((0, max(0, y - 80), im_.width, min(im_.height, y + tam + 80))).convert('RGB').save(f'{saida}/buraco-{nome}-{(r or "inicio").replace("/", "-")}.jpg', quality=70)
                    except Exception: pass
                if tam > H * lim_f: add('falha', onde, f'buraco vazio de {tam} px (a {y} px do topo)')
                elif tam > H * lim_a: add('aviso', onde, f'faixa vazia de {tam} px (a {y} px do topo)')
            ctx.close()
        b.close()
    if len(pads) > 4:
        md = statistics.median(x[0] for x in pads); vistos = set()
        for v, onde, peca, tit in pads:
            if (v < md * .4 or v > md * 2.4) and (peca, round(v)) not in vistos:
                vistos.add((peca, round(v))); add('aviso', onde, f"respiro fora do padrão no bloco {peca} \"{tit}\": {v:.0f} px (o normal do site é {md:.0f} px)")
    nota = max(0.0, 10 - .25 * sum(i['g'] == 'aviso' for i in itens) - 1.5 * sum(i['g'] == 'falha' for i in itens))
    res = {'nota': round(nota, 1), 'ok': nota >= 7, 'avisos': sum(i['g'] == 'aviso' for i in itens), 'falhas': sum(i['g'] == 'falha' for i in itens), 'itens': itens}
    json.dump(res, open(f'{saida}/design.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for i in itens: print(f"- {i['g'].upper()} {i['onde']}: {i['o_que']}")
    print(f"NOTA DE DESIGN {res['nota']}/10", json.dumps({k: res[k] for k in ('nota', 'ok', 'avisos', 'falhas')}))
    sys.exit(0 if res['ok'] else 1)

if __name__ == '__main__': main()
