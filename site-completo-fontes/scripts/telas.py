#!/usr/bin/env python3
"""telas.py - PASSO DE TAMANHOS (o celular da antiga site-3-celular, agora em todos os tamanhos): mede, conserta sozinho e mede de novo.

Tamanhos: celular 360, 390 e 430; tablet em pé 768 e 820; tablet deitado 1024; notebook 1280x720 e 1366x768; computador 1440; tela grande 1920.
Todas as páginas no celular de 390 e no notebook de 1366; nos outros tamanhos, uma página de cada tipo (início, área, assunto, cidade,
artigo, escritório, contato).

O que mede (e o que faz sozinho):
- rolagem para o lado, ou página mais larga que a tela (o celular afasta o zoom e tudo fica miúdo) -> falha (aponta o que passa da tela)
- toque com menos de 40 px de altura ou 28 de largura (celular e tablet)          -> conserta: regra de 44 px para aquele elemento, só no celular/tablet
- letra com menos de 12 px em texto                    -> conserta: 12,5 px para aquele elemento naquele tamanho
- botão ou título cortado                              -> conserta: botão quebra a linha em vez de cortar
- título principal com palavra sozinha na última linha  -> conserta: título equilibrado
- título e contato fora da primeira tela               -> falha (o título acompanha a altura da tela no notebook baixo)
- foto antes do texto no celular (retrato, escritório)  -> falha (texto, título e botões vêm primeiro)
- quadro sozinho na última linha (3 + 1)               -> conserta: número de colunas que não deixa sobra
- menu sem os links à vista no computador, notebook e tablet deitado -> falha
- tamanho das páginas no celular: início até 9 telas, internas até 7 (aviso; acima de 11 e 9, falha)
O que conserta vai num <style id="ajustes-telas"> no próprio HTML, separado por tamanho (o computador só muda quando o erro é nele).
uso: python3 telas.py site.html [--saida pasta] [--sem-consertar]"""
import json, os, re, sys, time
from playwright.sync_api import sync_playwright
CHROME = '/usr/bin/google-chrome'
TAMS = [('celular pequeno', 360, 740, 'cel'), ('celular', 390, 844, 'cel'), ('celular grande', 430, 932, 'cel'),
        ('tablet em pé', 768, 1024, 'tab'), ('iPad em pé', 820, 1180, 'tab'), ('tablet deitado', 1024, 768, 'tab'),
        ('notebook pequeno', 1280, 720, 'pc'), ('notebook', 1366, 768, 'pc'), ('computador', 1440, 900, 'pc'), ('tela grande', 1920, 1080, 'pc')]
TODAS = {390, 1366}
MEDIA = {'cel': '(max-width:860px)', 'tab': '(min-width:861px) and (max-width:1100px)', 'pc': '(min-width:1101px)'}
def faixa(w): return 'cel' if w <= 860 else ('tab' if w <= 1100 else 'pc')

JS = r"""([tipo, VW]) => {
 const pg = document.querySelector('section.pg:not([hidden])') || document.body, W = innerWidth, H = innerHeight;
 const vis = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 1 && r.height > 1 && s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > .05; };
 const sel = el => { const cls = e => [...(e.classList || [])].filter(c => !/^(on|ativo|vis|atual|fx-|aberto|fn-fora|tx-corta|fq-corta|pf-corta)/.test(c)).slice(0, 2).map(c => '.' + CSS.escape(c)).join('');
   const sec = el.closest('section[class], header[class], footer[class], nav[class]'); const sc = sec && sec !== el ? (sec.tagName.toLowerCase() + '.' + CSS.escape([...sec.classList].filter(c => !/^(alt|sec|fx-|faixa|pg|vis|atual)/.test(c))[0] || sec.classList[0])) : '';
   let me = el.tagName.toLowerCase() + cls(el); if (!cls(el) && el.parentElement) me = el.parentElement.tagName.toLowerCase() + cls(el.parentElement) + '>' + me;
   return (sc && !(sec === el.parentElement && me.includes('>')) ? sc + ' ' : '') + me; };
 const out = {lateral: [], toque: [], letra: [], cortado: [], orfa: null, primeira: null, foto_antes: [], sozinho: [], menu: null, telas: Math.round(document.documentElement.scrollHeight / H * 10) / 10};
 if (W > VW + 1) out.lateral.push('a página ficou mais larga que a tela (' + W + ' px num aparelho de ' + VW + '): o celular afasta o zoom e tudo fica pequeno; mais largo: ' + [...pg.querySelectorAll('ul, ol, div')].filter(vis).filter(e => e.scrollWidth > VW && !e.closest('[data-car], .marq, .marq-box')).sort((a, b) => b.scrollWidth - a.scrollWidth).slice(0, 2).map(sel).join(', '));
 if (document.documentElement.scrollWidth > W + 1) {
   [...pg.querySelectorAll('*')].filter(vis).filter(e => e.getBoundingClientRect().right > W + 2 && !e.closest('[data-car], .marq, .marq-box, [aria-hidden=true]')).slice(0, 4).forEach(e => out.lateral.push(sel(e)));
   if (!out.lateral.length) out.lateral.push('(página)'); }
 if (tipo !== 'pc') [...document.querySelectorAll('a, button, summary, select, input:not([type=hidden])')].filter(vis)
   .filter(e => !e.closest('p, .texto, .fq-r, .car-pts, .rd-leg, [aria-hidden=true]') && !(e.closest('header.topo') && tipo === 'pc'))
   .filter(e => { const r = e.getBoundingClientRect(); return r.height < 40 || r.width < 28; }).forEach(e => out.toque.push([sel(e), Math.round(e.getBoundingClientRect().height), Math.round(e.getBoundingClientRect().width)]));
 [...pg.querySelectorAll('p, li, span, a, small, figcaption, label, dd, dt, td')].filter(vis).filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 20))
   .filter(e => parseFloat(getComputedStyle(e).fontSize) < 12 && getComputedStyle(e).textTransform !== 'uppercase').forEach(e => out.letra.push([sel(e), parseFloat(getComputedStyle(e).fontSize)]));
 out.cabe = {};
 [...pg.querySelectorAll('.bt, button, .chip, h1, h2, h3')].filter(vis).filter(e => e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflowX !== 'auto').forEach(e => { out.cortado.push(sel(e)); if (/^H[1-3]$/.test(e.tagName)) out.cabe[sel(e)] = [parseFloat(getComputedStyle(e).fontSize), e.clientWidth / e.scrollWidth]; });
 /* 31/dez: título com palavra mais larga que a coluna, mesmo quando a caixa não acusa (a palavra vaza por cima do vizinho ou é partida com hífen): mede palavra por palavra */
 [...pg.querySelectorAll('h1, h2')].filter(vis).forEach(e => { const bw = e.getBoundingClientRect(), cs = getComputedStyle(e); if (bw.width < 40 || out.cabe[sel(e)]) return; let pior = 1;
   const tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let nd; while (nd = tw.nextNode()) { const t = nd.nodeValue; let m; const rx = /\S+/g; while (m = rx.exec(t)) { const rg = document.createRange(); rg.setStart(nd, m.index); rg.setEnd(nd, m.index + m[0].length); const rs = [...rg.getClientRects()].filter(q => q.width > 1);
     if (!rs.length) continue; const tops = new Set(rs.map(q => Math.round(q.top / 6))); const larg = rs.reduce((a, q) => a + q.width, 0);
     if (tops.size > 1 || larg > bw.width + 2) pior = Math.min(pior, bw.width / (larg * 1.04)); } }
   if (pior < 1) { out.cortado.push(sel(e)); out.cabe[sel(e)] = [parseFloat(cs.fontSize), pior]; } });
 const h1 = pg.querySelector('h1');
 if (h1 && vis(h1)) {   // 01/jan/2027: as linhas são juntadas pelo MEIO de cada pedaço de texto. Antes era pelo topo, e o itálico (4 px mais alto) virava outra "linha": "Advogado / perto de Sabará" saía como palavra sozinha
   const fs = parseFloat(getComputedStyle(h1).fontSize) || 40; const rs = []; const tw1 = document.createTreeWalker(h1, NodeFilter.SHOW_TEXT); let n1;
   while (n1 = tw1.nextNode()) { if (!n1.nodeValue.trim()) continue; const rg = document.createRange(); rg.selectNodeContents(n1); [...rg.getClientRects()].forEach(r => { if (r.width > 1) rs.push([r.top + r.height / 2, r.width]); }); }
   rs.sort((a, b) => a[0] - b[0]); const ws = []; let c0 = null; rs.forEach(([c, w]) => { if (c0 === null || c - c0 > fs * .5) { ws.push(w); c0 = c; } else ws[ws.length - 1] += w; });
   if (ws.length > 1 && ws[ws.length - 1] < Math.max(...ws) * .38 && h1.innerText.trim().split(/\s+/).pop().length < 9) out.orfa = sel(h1);
   const hb = h1.getBoundingClientRect().bottom + scrollY; const ct = [...document.querySelectorAll('a[href*="wa.me"], a[href^="tel:"], .bt')].filter(vis).some(a => { const r = a.getBoundingClientRect(); return r.top + scrollY >= 0 && r.bottom + scrollY <= H + 2; });
   out.primeira = {h1: hb <= H + 2, contato: ct}; }
 if (tipo === 'cel') pg.querySelectorAll('section').forEach(s => { const f = s.querySelector('.pr-fig, .bk-quem-f, .cp-fig'), t = s.querySelector('h1, h2');
   if (f && t && vis(f) && vis(t) && f.getBoundingClientRect().top + 20 < t.getBoundingClientRect().top && f.getBoundingClientRect().height > H * .35) out.foto_antes.push(sel(f)); });
 if (tipo !== 'cel') pg.querySelectorAll('*').forEach(g => { if (getComputedStyle(g).display !== 'grid' || g.closest('[aria-hidden=true], .cp-vis')) return; const k = [...g.children].filter(vis); if (k.length < 3 || k.some(x => x.getBoundingClientRect().height < 120)) return;
   if (k.some(x => { const c = getComputedStyle(x); return /span|\d/.test(c.gridColumnEnd + c.gridRowEnd) && (c.gridColumnEnd + c.gridRowEnd) !== 'autoauto'; }) || /mosaico|am-grade/.test(g.className)) return;   // mosaico de propósito (quadro grande e pequenos)
   const top = x => Math.round(x.getBoundingClientRect().top / 8); const ys = [...new Set(k.map(top))]; if (ys.length < 2) return;
   const ult = k.filter(x => top(x) === ys[ys.length - 1]).length, prim = k.filter(x => top(x) === ys[0]).length;
   if (ult === 1 && prim >= 2 && k.length >= 3) out.sozinho.push([sel(g), k.length, prim, Math.round(g.getBoundingClientRect().width)]); });
 if (W >= 961) { const hd = document.querySelector('header.topo'); if (hd) { const ls = [...hd.querySelectorAll('nav a')].filter(vis).filter(a => a.getBoundingClientRect().top < 140);
   const sobra = hd.scrollWidth > hd.clientWidth + 2 || ls.some(a => a.getBoundingClientRect().right > W - 4);
   out.menu = {links: ls.length, sobra}; } }
 return out; }"""

def mede(site, paginas_alvo=None):
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-gpu'])
        for nome, w, h, tipo in TAMS:
            ctx = b.new_context(viewport={'width': w, 'height': h}, is_mobile=tipo != 'pc', has_touch=tipo != 'pc', reduced_motion='reduce', device_scale_factor=1)
            pg = ctx.new_page(); pg.goto('file://' + site, wait_until='load', timeout=90000)
            pg.add_style_tag(content='*{content-visibility:visible!important}*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;transition:none!important}[data-rev],[data-stg]>*,[data-rev] *{opacity:1!important;transform:none!important;clip-path:none!important;filter:none!important}')
            pg.wait_for_timeout(500)
            rotas = pg.evaluate("() => [...document.querySelectorAll('section.pg[data-rota]')].map(s => [s.dataset.rota, s.dataset.tipo || ''])")
            todas = [r for r, _ in rotas if r and not re.match(r'^(404|politica|termos)', r)]
            if w in TODAS: alvo = [''] + todas
            else:   # uma de cada tipo
                alvo = ['']; vistos = set()
                for r in todas:
                    k = ('assunto' if '/' in r else 'cidade' if r.startswith(('advogado-em-', 'advocacia-em-')) else 'artigo' if r.startswith(('conteudos/', 'artigos/', 'blog/')) else r if r in ('o-escritorio', 'contato') else 'area')
                    if k not in vistos: vistos.add(k); alvo.append(r)
            for r in alvo:
                pg.evaluate(f"location.hash = '#/{r}'"); pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(220)
                try: res.setdefault(r or 'inicio', {})[f'{nome} {w}'] = dict(pg.evaluate(JS, [tipo, w]), w=w, h=h, tipo=tipo)
                except Exception as e: res.setdefault(r or 'inicio', {})[f'{nome} {w}'] = {'erro': str(e)[:120], 'w': w, 'h': h, 'tipo': tipo}
            ctx.close()
        b.close()
    return res

def problemas(res):
    """lista (gravidade, página, tamanho, o que, dado para consertar)"""
    P = []
    for r, tams in res.items():
        for tn, d in tams.items():
            if 'erro' in d: P.append(('falha', r, tn, f'não abriu: {d["erro"]}', None)); continue
            w, tipo = d['w'], d['tipo']
            if d['lateral']: P.append(('falha', r, tn, 'rolagem para o lado: ' + ', '.join(d['lateral'][:3]), None))
            for s, hh, ww in d['toque'][:8]: P.append(('conserto', r, tn, f'toque pequeno ({hh}x{ww} px): {s}', ('toque', faixa(w), s, hh < 40, ww < 28)))
            for s, fs in d['letra'][:8]: P.append(('conserto', r, tn, f'letra de {fs:.1f} px: {s}', ('letra', faixa(w), s)))
            for s in d['cortado'][:6]: P.append(('conserto', r, tn, f'cortado: {s}', ('cortado', faixa(w), s, (d.get('cabe') or {}).get(s))))
            if d['orfa']: P.append(('conserto', r, tn, f'título com palavra sozinha: {d["orfa"]}', ('orfa', None, d['orfa'])))
            pr = d.get('primeira') or {}
            if pr and not pr.get('h1'): P.append(('falha', r, tn, 'título principal não cabe na primeira tela', None))
            if pr and not pr.get('contato'): P.append(('falha', r, tn, 'nenhum contato (WhatsApp, telefone ou botão) na primeira tela', None))
            for s in d['foto_antes']: P.append(('falha', r, tn, f'foto antes do texto no celular: {s}', None))
            for s, n, prim, gw in d['sozinho']: P.append(('conserto', r, tn, f'quadro sozinho na última linha ({n} quadros, {prim} na primeira): {s}', ('sozinho', faixa(w), s, n, prim, gw)))
            m = d.get('menu')
            if m and (m['links'] < 4 or m['sobra']): P.append(('falha', r, tn, f'menu do topo sem os links à vista ({m["links"]} links' + (', passando da tela' if m['sobra'] else '') + ')', None))
            if w == 390:
                lim = 9 if r == 'inicio' else 7
                folga = 3 if ('/' in r or re.match(r'^(direito|advocacia|advogad[oa])-(?!em-)', r)) else 2   # página de área e de assunto é a página do Google (documentos, prazo, perguntas): um pouco mais longa
                if d['telas'] > lim + folga: P.append(('falha', r, tn, f'{d["telas"]} telas no celular (limite {lim + folga}; ideal até {lim})', None))
                elif d['telas'] > lim: P.append(('aviso', r, tn, f'{d["telas"]} telas no celular (ideal até {lim})', None))
    return P

def regras(P):
    """regras de conserto, por tamanho; cada uma uma vez"""
    R = {}
    def add(fx, regra): R.setdefault(fx or 'todas', set()).add(regra)
    for g, r, tn, txt, dado in P:
        if not dado: continue
        k = dado[0]
        if k == 'toque':
            _, fx, s, alt, larg = dado
            add(fx, f'{s}{{' + ('min-height:44px!important;' if alt else '') + ('min-width:44px!important;' if larg else '') + 'display:inline-flex;align-items:center;justify-content:center}')
        elif k == 'letra': add(dado[1], f'{dado[2]}{{font-size:12.5px!important}}')
        elif k == 'cortado':
            if re.search(r'(^|[ >])h[1-3]', dado[2].split(' ')[-1]):
                # 31/dez: título NUNCA é consertado partindo a palavra ("Advo-cacia imobi-liária" saiu assim na bateria): a letra diminui até a palavra mais comprida caber na coluna
                cb = dado[3] if len(dado) > 3 else None
                if cb and cb[0] and 0 < cb[1] < 1: add(dado[1], f'{dado[2]}{{font-size:{max(22, int(cb[0] * cb[1] * .97))}px!important;hyphens:manual!important;overflow-wrap:normal!important;word-break:normal!important}}')
                else: add(dado[1], f'{dado[2]}{{hyphens:manual!important;overflow-wrap:normal!important}}')
            else: add(dado[1], f'{dado[2]}{{white-space:normal!important;height:auto!important;min-height:44px;text-align:center;overflow-wrap:anywhere;padding-block:.55em}}')
        elif k == 'orfa':
            add(None, f'{dado[2]}{{text-wrap:balance}}')
            if r != 'inicio' and tn.split()[0] in ('notebook', 'computador', 'tela', 'tablet'):   # o título já é equilibrado e a palavra continuava sozinha ("Advogado perto de / Sabará"): o destaque em itálico não quebra no meio, só nesta página e em tela larga
                add(None, f'@media(min-width:1000px){{section.pg[data-rota="{r}"] {dado[2]} em{{white-space:nowrap}}}}')
        elif k == 'sozinho':
            _, fx, s, n, prim, gw = dado
            cs = [c for c in (4, 3, 2) if c <= max(prim, 2) + 1 and n % c != 1 and gw / c >= 220]
            if cs:
                c = cs[0]; rem = n % c
                if rem == 0: add(fx, f'{s}:has(>:nth-child({n}):last-child){{grid-template-columns:repeat({c},minmax(0,1fr))!important}}')
                else:   # 01/jan/2027: 5 quadros em 3 colunas deixavam a última linha com 2 de 3 (a varredura reprova linha que não fecha). A grade ganha colunas finas e os quadros da última linha ficam mais largos, fechando a linha
                    add(fx, f'{s}:has(>:nth-child({n}):last-child){{grid-template-columns:repeat({c * rem},minmax(0,1fr))!important}}{s}:has(>:nth-child({n}):last-child)>*{{grid-column:span {rem}!important}}{s}:has(>:nth-child({n}):last-child)>:nth-last-child(-n+{rem}){{grid-column:span {c}!important}}')
    return R

def aplica(site, R):
    h = open(site, encoding='utf-8').read()
    antigo = re.search(r'<style id="ajustes-telas">(.*?)</style>', h, re.S)
    css = antigo.group(1) if antigo else ''
    for fx, rs in R.items():
        bloco = ''.join(sorted(rs))
        css += (f'@media {MEDIA[fx]}{{{bloco}}}' if fx in MEDIA else bloco)
    tag = f'<style id="ajustes-telas">{css}</style>'
    h = h.replace(antigo.group(0), tag) if antigo else h.replace('</head>', tag + '</head>', 1)
    open(site, 'w', encoding='utf-8').write(h)
    return sum(len(v) for v in R.values())

def main():
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    site = os.path.abspath(sys.argv[1]); S = sys.argv[sys.argv.index('--saida') + 1] if '--saida' in sys.argv else os.path.dirname(site)
    t0 = time.time(); rodadas = []; feitas = 0
    res = mede(site); P = problemas(res); rodadas.append(len(P))
    for volta in range(2):
        if '--sem-consertar' in sys.argv: break
        R = regras([x for x in P if x[0] == 'conserto'])
        if not R: break
        feitas += aplica(site, R); res = mede(site); P = problemas(res); rodadas.append(len(P))
    abertos = [x for x in P if x[0] in ('falha', 'conserto')]   # conserto que sobrou depois de 2 voltas vira falha
    avisos = [x for x in P if x[0] == 'aviso']
    resumo = {'tamanhos': [f'{n} {w}x{h}' for n, w, h, _ in TAMS], 'paginas': len(res), 'medicoes': sum(len(v) for v in res.values()),
              'problemas_por_volta': rodadas, 'regras_aplicadas': feitas, 'falhas': [list(x[:4]) for x in abertos], 'avisos': [list(x[:4]) for x in avisos],
              'telas_celular': {r: (v.get('celular 390') or {}).get('telas') for r, v in res.items()}, 'tempo_s': round(time.time() - t0)}
    json.dump({'resumo': resumo, 'medicao': res}, open(os.path.join(S, 'telas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"Tamanhos: {resumo['medicoes']} medições ({resumo['paginas']} páginas x {len(TAMS)} tamanhos), problemas por volta {rodadas}, {feitas} consertos aplicados, {round(time.time() - t0)} s")
    for x in abertos[:25]: print(f'FALHA  {x[1]} | {x[2]} | {x[3]}')
    for x in avisos[:10]: print(f'AVISO  {x[1]} | {x[2]} | {x[3]}')
    print(f'FALHAS: {len(abertos)}')

if __name__ == '__main__': main()
