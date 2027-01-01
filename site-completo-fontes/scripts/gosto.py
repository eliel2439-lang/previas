#!/usr/bin/env python3
"""gosto.py - CONFERÊNCIA DE GOSTO: o site está no padrão dos sites do Eliel?
uso: python3 scripts/gosto.py SITE.html SAIDA_DIR [--escolhas escolhas.json] [--ref nome,nome] [--so-medir]

As 11 conferências e a nota de design acham ERRO. Esta acha o que o Eliel reprova por GOSTO (site do Élvio, dez/2026:
"tudo branco", "menu escondido", "áreas numa lista", "quem somos nada a ver", "rodapé horrível"). Mede na página inicial,
no computador (1440 de largura), pelo print e pela página aberta:
- branco: quanto da página é fundo quase branco (falha acima de 55%, aviso acima de 45%)
- trecho claro seguido: o maior pedaço claro sem faixa de cor no meio (falha acima de 2 telas; a CH, clara, dá 1,9)
- faixas de cor: faixas escuras ou de foto entre a capa e o rodapé (fundo claro: no mínimo 2)
- vazio: faixa da página sem nada, do mesmo fundo (falha acima de 300 px, aviso acima de 240)
- menu: links à vista no topo do computador (no mínimo 4) - menu só com o botão "Menu" é falha
- áreas: cada área em quadro com foto (o quadro que leva à página da área tem foto)
- foto de quem atende: com retrato do cliente, uma foto dele com pelo menos 380 px de largura fora da capa
- rodapé: logo, pelo menos 3 colunas com links e nenhum telefone, e-mail ou nome gigante (texto acima de 44 px; frase de chamada em título pode)
- topo das páginas internas: toda página (menos privacidade, termos e 404) começa com foto
- peças fora do padrão: nenhuma das peças tiradas do sorteio (lista PECAS_FORA)
No CELULAR (390 de largura), a página inicial de novo: branco (falha acima de 60%) e vazio (falha acima de 300 px).
Nas PÁGINAS INTERNAS (uma de cada tipo: área, assunto, cidade, escritório, contato), no computador: branco (aviso acima de 60%,
falha acima de 72%), vazio (falha acima de 360 px: entre duas seções do mesmo fundo o respiro normal chega a 300) e quadro sem foto (quadro que leva a outra página sem foto é falha:
regra do Eliel, texto por cima da foto em todos os quadrinhos).
Faz também o GABARITO: o print da página inicial ao lado dos sites de referência (referencias/gabarito/), para eu olhar
lado a lado antes de entregar. Sai em SAIDA_DIR/gosto.json, SAIDA_DIR/prints/gabarito.jpg e na última linha:
GOSTO ok|PONTO ABERTO {json}."""
import json, os, sys, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(AQUI)
CHROME = os.environ.get('CHROME_PATH', '/usr/bin/google-chrome')
GAB = f'{SK}/referencias/gabarito'
PECAS_FORA = {'e-cartoes', 't-barra', 't-capsula', 'r-nome', 'r-contato', 'a-indice', 'e-linha', 'p-carta', 's-lista', 'h-tipo', 'r-gigante', 'c-nome', 'ch-iris', 'ar-lista', 'mk-manchas', 'mk-revela', 'mk-liquida', 'mk-particulas', 'mk-letreiro', 'fx-fd-pontos', 'fx-fd-grade', 'fx-fd-luz', 'fx-q-luz', 'fx-q-incl', 'fx-q-borda', 'fx-bt-luz', 'fx-bt-feixe'}
W, VH = 1440, 900

JS_ROLAR = """async () => { const h = () => document.documentElement.scrollHeight;
  for (let y = 0; y < h(); y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
  window.scrollTo(0, 0); document.querySelectorAll('img').forEach(i => { i.loading = 'eager'; });
  await Promise.all([...document.images].map(i => i.decode ? i.decode().catch(() => 0) : 0)); }"""
# parte presa à rolagem (data-presa): no print da página inteira ela ocuparia várias telas vazias, porque o conteúdo fica preso numa só.
# Para medir, a seção fica com a altura do conteúdo e no estado final (texto à mostra). Quem navega nunca vê esse vazio.
PRESA = "() => document.querySelectorAll('[data-presa]').forEach(s => { s.style.setProperty('height', 'auto', 'important'); s.style.setProperty('--q', '1') })"

JS_SIMPLES = r"""() => {
  // 28/dez/2026: mede "simples". Fundo igual em seções vizinhas, blocos seguidos no mesmo formato, destaques da página e profundidade da capa.
  const pgs = document.querySelector('section.pg:not([hidden])') || document.querySelector('section.pg[data-rota=""]') || document.body;
  const vis = el => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const secs = [...pgs.querySelectorAll('section, header.pcab')].filter(s => s !== pgs && !(s.parentElement.closest('section') !== pgs && s.parentElement.closest('section')) && vis(s) && s.getBoundingClientRect().height > 220);
  const info = secs.map(s => { const cs = getComputedStyle(s); const r = s.getBoundingClientRect();
    const fotoFundo = /url\(/.test(cs.backgroundImage) || !!s.querySelector(':scope > .cp-fundo img, :scope > [class*="fundo"] img, :scope > .cf-f img, :scope > .pcab-f img, :scope > figure img, .chc-foto img, .chf-fundo img');
    const cards = [...s.querySelectorAll('.cartao, .aru, .bk-as, .bk-cart, .fn-op, [class*="-it"], .ac-it, .lei-it')].filter(c => { if (!vis(c)) return false; const b = c.getBoundingClientRect(); return b.width > 150 && b.height > 110 && !c.parentElement.closest('.cartao, .aru, .bk-as, .bk-cart'); });
    const topo = cards.length ? Math.min(...cards.map(c => c.getBoundingClientRect().top)) : 0;
    const cols = new Set(cards.filter(c => Math.abs(c.getBoundingClientRect().top - topo) < 40).map(c => Math.round(c.getBoundingClientRect().left / 40))).size;
    const fotoG = [...s.querySelectorAll('img')].some(im => { const b = im.getBoundingClientRect(); return vis(im) && b.width > 360 && b.height > 240 && !im.closest('.cartao, .aru, .bk-as, .bk-cart, [class*="-it"]'); });
    const presa = !!s.querySelector('[data-hs]') || [...s.querySelectorAll('*')].slice(0, 400).some(e => getComputedStyle(e).position === 'sticky');
    const q = x => [...s.querySelectorAll(x)].filter(vis).length;
    const fmt = s.matches('header, .capa') ? 'CAPA' : presa ? 'PRESA' : q('textarea, select, input:not([type=hidden]), [data-funil] .fn-op, .fn-op') >= 1 || s.matches('[data-funil]') ? 'FERRAMENTA'
              : q('.om-mapa, .or-radar, iframe') ? 'MAPA' : q('[data-conta], .lei-n') >= 2 ? 'NUMEROS' : cards.length >= 3 ? 'G' + cols : q('details') >= 3 ? 'PERGUNTAS' : fotoG ? 'FOTO'
              : q('ol > li') >= 3 ? 'ETAPAS' : cards.length ? 'C' + cards.length : 'TEXTO';
    return { c: s.className.split(' ').slice(0, 4).join(' '), bg: cs.backgroundColor, fotoFundo, fmt, h: Math.round(r.height), sep: !!(s.previousElementSibling && s.previousElementSibling.matches('figure.pf-faixa') && vis(s.previousElementSibling) && s.previousElementSibling.getBoundingClientRect().height > 120), dq: s.hasAttribute('data-dq') || !!s.querySelector('[data-dq]') }; });
  const capa = pgs.querySelector('.capa'); let prof = null;
  if (capa) { const els = [...capa.querySelectorAll('*')];
    prof = { tresD: els.some(e => { const c = getComputedStyle(e); return c.perspective !== 'none' || /matrix3d/.test(c.transform) || c.transformStyle === 'preserve-3d'; }) || !!capa.querySelector('[data-tilt]'),
             camadas: [...capa.querySelectorAll('img')].filter(vis).length, rolagem: capa.hasAttribute('data-prog') || !!capa.querySelector('[data-px],[data-prog]') }; }
  /* destaque = o que foge de texto e cartão: bloco marcado (data-dq), ferramenta, mapa, números ou parte presa à rolagem; cada seção conta uma vez */
  return { secs: info, capa: prof, destaques: info.filter(x => x.fmt !== 'CAPA' && (x.dq || ['FERRAMENTA', 'MAPA', 'NUMEROS', 'PRESA'].includes(x.fmt))).length };
}"""
def simples(d, onde, add, interna=False):
    """o que o Eliel chama de simples: fundo igual em seções vizinhas, três blocos seguidos no mesmo formato, capa chapada, página interna com menos de dois destaques"""
    S = d.get('secs') or []
    for a, b in zip(S, S[1:]):
        if b.get('sep'): continue   # entre as duas há uma faixa de foto de largura inteira: não são vizinhas de fundo igual
        if a['bg'] == b['bg'] and not a['fotoFundo'] and not b['fotoFundo'] and 'capa' not in a['c'] and 'pcab' not in a['c'] and 'CAPA' not in (a['fmt'], b['fmt']):
            add('falha', f'{onde}: duas seções seguidas com o mesmo fundo ({a["c"].split(" ")[1] if " " in a["c"] else a["c"]} e {b["c"].split(" ")[1] if " " in b["c"] else b["c"]}): faltou alternar as faixas')
            break
    F = [x['fmt'] for x in S if x['fmt'] != 'CAPA']
    for i in range(len(F) - 2):
        if F[i] == F[i + 1] == F[i + 2] and F[i] not in ('PRESA',):
            add('falha', f'{onde}: três blocos seguidos no mesmo formato ({F[i]}): a página fica com cara de lista'); break
    if len(F) >= 5:
        from collections import Counter
        k, n = Counter(F).most_common(1)[0]
        if n / len(F) > .6: add('aviso', f'{onde}: {n} de {len(F)} blocos no mesmo formato ({k})')
    c = d.get('capa')
    _tpl = any('c-tpl' in (x.get('c') or '') for x in (d.get('secs') or [])[:1])   # 31/dez: capa de template (cinema é foto em tela cheia por pedido do Eliel) tem movimento próprio conferido pela conferência do pedido
    if c and not interna and not _tpl and not (c['tresD'] or c['camadas'] >= 2 or c['rolagem']):
        add('falha', f'{onde}: capa chapada (uma foto só, sem camadas, sem 3D e sem nada preso à rolagem)')
    if interna and d.get('destaques', 0) < 2 and len(F) >= 4:
        add('falha', f'{onde}: só {d.get("destaques", 0)} destaque(s) na página (mínimo 2 em página com 4 blocos ou mais)')

JS_DOM = r"""() => {
  const vis = el => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && cs.display !== 'none' && cs.opacity !== '0'; };
  const topo = document.querySelector('header.topo, header');
  const links = topo ? [...topo.querySelectorAll('nav a, a')].filter(a => vis(a) && a.getBoundingClientRect().top < 120 && (a.innerText || '').trim().length > 2) : [];
  const home = document.querySelector('section.pg[data-rota=""]') || document.body;
  const capa = home.querySelector('.capa'); const capaH = capa ? capa.getBoundingClientRect().bottom + scrollY : 0;
  // áreas: quadro (link) para a página de cada área, com foto dentro
  const D = JSON.parse((document.getElementById('dados') || {}).textContent || '{}');
  const rotasArea = [...new Set([...document.querySelectorAll('section.pg[data-rota]')].map(s => s.dataset.rota).filter(r => r && !r.includes('/')))];
  const areasCom = [], areasSem = [];
  const secAreas = [...home.querySelectorAll(':scope > section')].find(s => /\b(a-[\w-]+)\b/.test(s.className));
  if (secAreas) secAreas.querySelectorAll('a[href^="#/"]').forEach(a => { if (!vis(a) || a.closest('.sobre-foto') && !a.matches('.cartao, [class*="-it"]')) return;
      const r = a.getAttribute('href').slice(2); if (!r || a.matches('.bt, .bt-l, .chip, .ac-ver')) return;
      (a.querySelector('img') || a.closest('[class*="-it"], .cartao')?.querySelector('img') ? areasCom : areasSem).push(r); });
  // foto de quem atende fora da capa
  let maiorRet = 0; home.querySelectorAll('img[src^="data:image"]').forEach(im => { if (capa && capa.contains(im)) return; if (im.closest('header.topo, .tp-logo, .mono, .sc-cab, .pc-mini')) return;
      if (im.classList.contains('mono')) return; const r = im.getBoundingClientRect(); if (vis(im)) maiorRet = Math.max(maiorRet, r.width); });
  const temRet = !!(capa && capa.querySelector('img.cp-ret, figure img[src^="data:image/webp"]:not(.mono)'));   // o símbolo da logo também é WebP: só conta o retrato
  // rodapé
  const rod = document.querySelector('footer'); let rodInfo = null;
  if (rod) { const cols = [...rod.querySelectorAll('ul')].filter(u => u.querySelectorAll('a').length >= 2).length;
    let maxF = 0; rod.querySelectorAll('a, p, span, li').forEach(e => { if (!vis(e) || !(e.innerText || '').trim() || e.closest('[aria-hidden="true"], h1, h2, h3')) return; maxF = Math.max(maxF, parseFloat(getComputedStyle(e).fontSize)); });
    rodInfo = { cols, logo: !!rod.querySelector('img.mono, .mono-t, img'), maxF }; }
  // topo das páginas internas com foto
  const semFoto = [...document.querySelectorAll('section.pg[data-rota]')].filter(s => s.dataset.rota && !/^(404|politica|termos)/.test(s.dataset.rota))
     .filter(s => { const cab = s.querySelector(':scope > header'); return cab && !cab.querySelector('img'); }).map(s => s.dataset.rota);
  // seções da página inicial: fundo e altura (para saber onde estão as faixas)
  const secs = [...home.querySelectorAll(':scope > section, :scope > div.marq-box')].filter(vis).map(s => { const r = s.getBoundingClientRect();
      return { c: s.className.split(' ').slice(0, 3).join(' '), y: Math.round(r.top + scrollY), h: Math.round(r.height), bg: getComputedStyle(s).backgroundColor }; });
  return { links: links.map(a => a.innerText.trim()).slice(0, 12), capaH, areasCom: [...new Set(areasCom)], areasSem: [...new Set(areasSem)], rotasArea,
           maiorRet, temRet, rod: rodInfo, semFoto, secs, alturaPg: document.documentElement.scrollHeight };
}"""

def medir_print(png, ini=0, fim=None, largura=None):
    """pelo print: % de fundo quase branco, maior trecho claro seguido, faixas escuras/foto, maior vazio do mesmo fundo"""
    im = Image.open(io.BytesIO(png)).convert('RGB'); Wp, Hp = im.size; esc = Wp / (largura or W)
    pq = im.resize((240 if not largura else 120, int(Hp / esc / 4)))   # uma linha = 4 px de CSS
    g = pq.convert('L'); w, h = g.size; px = g.load(); cp = pq.load()
    fim = fim or h * 4
    branco = claro_seq = maior_claro = 0; faixas = []; esc_run = 0; vazio_max = 0; vazio = 0; cor_ant = None; linhas = 0; vazio_y = 0
    for y in range(h):
        yy = y * 4
        if yy < ini or yy > fim: continue
        linhas += 1
        lin = [px[x, y] for x in range(0, w, 2)]; srt = sorted(lin); med = srt[len(srt) // 2]
        # fundo da linha = cor que mais aparece (moda grosseira)
        moda = max(set(v // 6 for v in lin), key=lambda v: sum(1 for z in lin if z // 6 == v)) * 6 + 3
        r, gg, b = cp[3, y]; quase_branco = min(r, gg, b) >= 232 and moda >= 228
        if quase_branco: branco += 1
        claro = moda >= 200
        if claro: claro_seq += 4; maior_claro = max(maior_claro, claro_seq); esc_run = 0
        else:
            claro_seq = 0; esc_run += 4
            if esc_run == 160: faixas.append(yy - 156)
        uniforme = max(lin) - min(lin) <= 10
        if uniforme and cor_ant is not None and abs(lin[0] - cor_ant) <= 5: vazio += 4
        elif uniforme: vazio = 4
        else: vazio = 0
        cor_ant = lin[0] if uniforme else None
        if vazio > vazio_max: vazio_max = vazio; vazio_y = yy - vazio + 4
    return {'branco_pct': round(100 * branco / max(1, linhas)), 'maior_claro_px': maior_claro, 'faixas_escuras': faixas, 'maior_vazio_px': vazio_max, 'vazio_y': vazio_y}

def colunas(im, alt, larg=480, maxw=2600):
    im = im.resize((larg, int(im.height * larg / im.width)))
    cols = [im.crop((0, y, larg, min(y + alt, im.height))) for y in range(0, im.height, alt)][:5]
    f = Image.new('RGB', (len(cols) * (larg + 8) - 8, alt), (236, 236, 236))
    for i, c in enumerate(cols): f.paste(c, (i * (larg + 8), 0))
    return f

def gabarito(png, refs, saida):
    """folha: o site novo em cima, as referências embaixo, todos em colunas da mesma altura"""
    alt = 1100
    linhas = [('ESTE SITE', colunas(Image.open(io.BytesIO(png)).convert('RGB'), alt))]
    for r in refs:
        f = f'{GAB}/{r}-pc.jpg'
        if os.path.exists(f): linhas.append((f'REFERÊNCIA: {r}', colunas(Image.open(f).convert('RGB'), alt)))
    Wf = max(l.width for _, l in linhas); Hf = sum(l.height + 46 for _, l in linhas)
    F = Image.new('RGB', (Wf, Hf), (250, 250, 250)); d = ImageDraw.Draw(F); y = 0
    try: fonte = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    except Exception: fonte = None
    for t, l in linhas:
        d.text((10, y + 8), t, fill=(200, 0, 90), font=fonte); F.paste(l, (0, y + 46)); y += l.height + 46
    if F.width > 2600: F = F.resize((2600, int(F.height * 2600 / F.width)))
    F.save(saida, quality=80)

def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    site, S = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(f'{S}/prints', exist_ok=True)
    arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    esc_f = arg('--escolhas', f'{S}/escolhas.json'); E = json.load(open(esc_f)) if os.path.exists(esc_f) else {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        ctx = b.new_context(viewport={'width': W, 'height': VH}, device_scale_factor=1, reduced_motion='reduce')
        pg = ctx.new_page(); pg.goto('file://' + site, wait_until='load', timeout=90000); pg.wait_for_timeout(900)
        pg.add_style_tag(content='*,*::before,*::after{animation-duration:0s!important;transition:none!important} .zap{display:none!important}')
        try: pg.evaluate(JS_ROLAR)
        except Exception: pass
        pg.wait_for_timeout(1200)
        dom = pg.evaluate(JS_DOM) if '--so-medir' not in sys.argv else {}
        simp_home = pg.evaluate(JS_SIMPLES) if '--so-medir' not in sys.argv else None; simp_int = []
        pg.evaluate(PRESA); png = pg.screenshot(full_page=True)
        if '--recorte' in sys.argv: open(f'{S}/prints/gosto-pagina.png', 'wb').write(png)
        internas = []
        if '--so-medir' not in sys.argv:   # páginas internas: uma de cada tipo
            rotas = pg.evaluate("""() => [...document.querySelectorAll('section.pg[data-rota]')].map(s => [s.dataset.rota, (s.querySelector(':scope > header') || {}).className || '']).filter(x => x[0] && !/^(404|politica|termos)/.test(x[0]))""")
            escolha = []
            def pega(f):
                r = next((r for r, _ in rotas if f(r) and r not in escolha), None)
                if r: escolha.append(r)
            pega(lambda r: '/' not in r and not r.startswith(('advoga', 'contato', 'o-escritorio', 'conteudos', 'perguntas')) and '-em-' not in r)
            pega(lambda r: '/' in r); pega(lambda r: r.startswith('advogado-em-')); pega(lambda r: r.startswith('advocacia-em-')); pega(lambda r: r == 'o-escritorio'); pega(lambda r: r == 'contato')
            for r in escolha:
                try:
                    pg.evaluate(f"location.hash = '#/{r}'"); pg.wait_for_timeout(700)
                    try: pg.evaluate(JS_ROLAR)
                    except Exception: pass
                    pg.wait_for_timeout(500)
                    sem = pg.evaluate("""() => { const s = document.querySelector('section.pg:not([hidden])'); if (!s) return [[], []];
                        const v = el => { const r = el.getBoundingClientRect(); return r.width > 2 && r.height > 2 && getComputedStyle(el).display !== 'none'; };
                        const q = [...s.querySelectorAll('.bk-as, .bk-cart, .cartao')].filter(v).filter(c => !c.querySelector('img') && !c.matches('.fn-op, .ec-it, .chip'));
                        return [q.filter(c => c.matches('a, [href]')).map(c => (c.innerText || '').trim().split('\\n')[0].slice(0, 40)), q.filter(c => !c.matches('a, [href]')).map(c => (c.innerText || '').trim().split('\\n')[0].slice(0, 40))]; }""")
                    simp_int.append((r, pg.evaluate(JS_SIMPLES)))
                    pg.evaluate(PRESA); internas.append((r, medir_print(pg.screenshot(full_page=True)), sem))
                except Exception as e: internas.append((r, None, [[], [f'não abriu: {e}']]))
        b.close()
        # celular: a página inicial em 390 de largura
        cel = None
        if '--so-medir' not in sys.argv:
            b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
            ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1, reduced_motion='reduce', is_mobile=True, has_touch=True)
            pg = ctx.new_page(); pg.goto('file://' + site, wait_until='load', timeout=90000); pg.wait_for_timeout(900)
            pg.add_style_tag(content='*,*::before,*::after{animation-duration:0s!important;transition:none!important} .zap{display:none!important}')
            try: pg.evaluate(JS_ROLAR)
            except Exception: pass
            pg.wait_for_timeout(900)
            pg.evaluate(PRESA); cel = medir_print(pg.screenshot(full_page=True), largura=390)
            b.close()
    capaH = (dom or {}).get('capaH') or 0
    rod_y = None
    m = medir_print(png, ini=int(capaH))
    m_todo = medir_print(png)
    claro = (E.get('fundo') == 'claro') or m_todo['branco_pct'] > 20
    itens = []
    def add(g, t): itens.append({'g': g, 'o_que': t})
    if m_todo['branco_pct'] > 55: add('falha', f'página inicial {m_todo["branco_pct"]}% branca (máximo 45%): faltam faixas na cor da logo ou com foto')
    elif m_todo['branco_pct'] > 45: add('aviso', f'página inicial {m_todo["branco_pct"]}% branca (ideal até 45%)')
    if m['maior_claro_px'] > 2.0 * VH: add('falha', f'trecho claro seguido de {m["maior_claro_px"]} px ({m["maior_claro_px"] / VH:.1f} telas) sem faixa de cor no meio (máximo 2 telas)')
    if claro and len(m['faixas_escuras']) < 3: add('falha', f'só {max(0, len(m["faixas_escuras"]) - 1)} faixa(s) de cor entre a capa e o rodapé (mínimo 2)')
    if m['maior_vazio_px'] > 300: add('falha', f'faixa vazia de {m["maior_vazio_px"]} px do mesmo fundo (máximo 300), a {m["vazio_y"]} px do alto da página')
    elif m['maior_vazio_px'] > 240: add('aviso', f'faixa vazia de {m["maior_vazio_px"]} px do mesmo fundo (ideal até 240), a {m["vazio_y"]} px do alto da página')
    if dom:
        if len(dom['links']) < 4: add('falha', f'menu escondido no computador: só {len(dom["links"])} link(s) à vista no topo ({", ".join(dom["links"])})')
        if dom['areasSem']: add('falha', f'área sem foto no quadro da página inicial: {", ".join(dom["areasSem"])}')
        if not dom['areasCom'] and not dom['areasSem']: add('aviso', 'não achei os quadros de área na página inicial')
        if dom['temRet'] and dom['maiorRet'] < 380: add('falha', f'foto de quem atende pequena fora da capa ({int(dom["maiorRet"])} px; mínimo 380)')
        r = dom.get('rod')
        if not r: add('falha', 'sem rodapé')
        else:
            if r['cols'] < 1: add('falha', f'rodapé com {r["cols"]} coluna(s) de links (mínimo 2; o rodapé enxuto foi pedido em 28/dez/2026)')
            if not r['logo']: add('falha', 'rodapé sem a logo')
            if r['maxF'] > 44: add('falha', f'letra gigante no rodapé ({int(r["maxF"])} px)')
        if dom['semFoto']: add('falha', f'topo sem foto em {len(dom["semFoto"])} página(s): {", ".join(dom["semFoto"][:6])}')
    if cel:
        if cel['branco_pct'] > 60: add('falha', f'celular: página inicial {cel["branco_pct"]}% branca (máximo 60%)')
        if cel['maior_vazio_px'] > 300: add('falha', f'celular: faixa vazia de {cel["maior_vazio_px"]} px (máximo 300), a {cel["vazio_y"]} px do alto da página')
    for r, mm, (sem_link, sem_txt) in internas:
        if mm:
            if mm['branco_pct'] > 72: add('falha', f'página {r}: {mm["branco_pct"]}% branca (máximo 72%)')
            elif mm['branco_pct'] > 60: add('aviso', f'página {r}: {mm["branco_pct"]}% branca (ideal até 60%)')
            if mm['maior_vazio_px'] > 360: add('falha', f'página {r}: faixa vazia de {mm["maior_vazio_px"]} px (máximo 360), a {mm["vazio_y"]} px do alto')
            elif mm['maior_vazio_px'] > 300: add('aviso', f'página {r}: faixa vazia de {mm["maior_vazio_px"]} px (ideal até 300; duas seções do mesmo fundo seguidas), a {mm["vazio_y"]} px do alto')
        if sem_link: add('falha', f'página {r}: {len(sem_link)} quadro(s) que levam a outra página sem foto ({", ".join(sem_link[:3])})')
        if sem_txt: add('aviso', f'página {r}: {len(sem_txt)} quadro(s) de texto sem foto ({", ".join(sem_txt[:3])})')
    if simp_home:
        simples(simp_home, 'página inicial', add)
        for r, d in simp_int: simples(d, f'página {r}', add, interna=True)
    fora = sorted({v for v in E.values() if isinstance(v, str)} & PECAS_FORA)
    if fora: add('falha', f'peça fora do padrão: {", ".join(fora)}')
    refs = (arg('--ref') or ('elvio-no-ar,ch' if claro else 'padrao,cba')).split(',')
    try: gabarito(png, refs, f'{S}/prints/gabarito.jpg')
    except Exception as e: add('aviso', f'gabarito não saiu: {e}')
    ok = not any(i['g'] == 'falha' for i in itens)
    out = {'ok': ok, 'medidas': {**m_todo, 'maior_claro_px': m['maior_claro_px'], 'faixas_escuras': len(m['faixas_escuras']), 'maior_vazio_px': m['maior_vazio_px']},
           'menu': (dom or {}).get('links'), 'areas_com_foto': (dom or {}).get('areasCom'), 'foto_quem_atende_px': int((dom or {}).get('maiorRet') or 0),
           'rodape': (dom or {}).get('rod'), 'celular': cel, 'internas': {r: (mm or {}).get('branco_pct') for r, mm, _ in internas}, 'formatos': {'inicio': [x['fmt'] for x in (simp_home or {}).get('secs', [])], **{r: [x['fmt'] for x in d.get('secs', [])] for r, d in (simp_int if simp_home else [])}}, 'itens': itens, 'referencias': refs}
    json.dump(out, open(f'{S}/gosto.json', 'w'), ensure_ascii=False, indent=1)
    print(('GOSTO ok ' if ok else 'GOSTO PONTO ABERTO ') + json.dumps(out, ensure_ascii=False))

if __name__ == '__main__': main()
