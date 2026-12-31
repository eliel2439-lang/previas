#!/usr/bin/env python3
"""diretor.py - DIRETOR DE ARTE: o site só fecha depois de ser olhado ao lado dos sites que o Eliel gosta, com nota por parte.

Nasceu em 29/dez/2026. As conferências acham erro (texto cortado, espaço vazio), mas um site passava em tudo e o Eliel achava feio.
Beleza não se mede com régua: quem dá a nota sou eu, olhando. Este script só garante que eu olhe o que importa, do jeito certo, e
não deixa o site fechar sem isso.

  python3 diretor.py folhas <pasta do site>
      tira os prints das 5 partes e monta, para cada uma, uma folha com o site novo em cima e as referências dele embaixo:
      prints/diretor-capa.jpg, diretor-meio.jpg (áreas, situações, quem atende), diretor-interna.jpg, diretor-celular.jpg, diretor-conjunto.jpg

  eu abro as 5 folhas e gravo <pasta>/diretor.json:
      {"capa": {"nota": 8, "porque": "o que está no nível das referências e o que não está"}, "meio": {...}, "interna": {...}, "celular": {...}, "conjunto": {...}}
      Nota de 0 a 10 contra as referências, não contra a régua. Menos de 7 em qualquer parte: refazer aquela parte
      (--forcar outra peça, outra regulagem, ou a peça exclusiva) e montar de novo. O "porque" tem que dizer o que eu vi, com pelo menos 40 letras.

  python3 diretor.py fecha <pasta do site>
      confere o diretor.json (5 partes, notas, porquês, e se é destas peças: site montado com outras peças pede olhar de novo) e atualiza o resumo.

Perguntas que eu respondo em cada folha (as mesmas que o Eliel faz):
  capa      dá vontade de continuar? tem foto ou objeto com presença, título grande, algo se mexendo? ou é texto sobre fundo escuro?
  meio      os quadros têm foto, tamanho e respiro? alguma parte parece "quadradinho"? as faixas de cor alternam?
  interna   a página tem destaque (número, foto grande, funil) ou é informação empilhada?
  celular   a primeira tela tem o título, o botão e algo vivo? os carrosséis mostram que continuam?
  conjunto  olhando de longe, parece um site da ES (menu à vista, faixas, fotos nos quadros) e NÃO parece o site anterior?
"""
import html as html_
import sys, os, json, hashlib, io, re
PARTES = ['capa', 'meio', 'interna', 'celular', 'conjunto']
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GAB = f'{SK}/referencias/gabarito'


def marca(S):
    # a marca é das ESCOLHAS (peças, efeitos, regulagens), não do arquivo: corrigir uma palavra na revisão de texto não pede olhar de novo; trocar peça pede
    try:
        E = json.load(open(os.path.join(S, 'escolhas.json'), encoding='utf-8'))
        return hashlib.md5(json.dumps({k: v for k, v in sorted(E.items()) if isinstance(v, str)}, ensure_ascii=False).encode()).hexdigest()[:12]
    except Exception: return ''


REGUA = {'foco': 'cada tela tem uma coisa principal e o resto não disputa com ela',
         'grupos': 'no máximo 4 itens por grupo e 6 quadros à vista por bloco',
         'hierarquia': 'bate o olho e sabe o que é mais importante (um elemento principal, dois ou três de apoio)',
         'escolhas': 'em cada ponto de decisão há no máximo 4 opções e um botão principal',
         'primeira_tela_celular': 'no celular, sem rolar: a promessa, uma prova real (OAB, cidade, horário) e o botão de contato',
         'consistencia': 'coisas iguais têm a mesma cara em todas as páginas',
         'linguagem': 'fala como o cliente fala, sem juridiquês sem explicação e sem frase que qualquer escritório assinaria',
         'respiro': 'grupos juntos, blocos separados, mais espaço acima do título que abaixo'}
SOLTAS = {'e', 'e também', 'também', 'além disso', 'ainda', 'e ainda', 'e mais'}


def titulos_home(S):
    """os títulos da página inicial, na ordem em que aparecem (para o teste da ligação)"""
    try: t = open(os.path.join(S, 'index.html'), encoding='utf-8').read()
    except Exception: return []
    m = re.search(r'<section class="pg" data-rota=""', t)
    if not m: return []
    f = t.find('<section class="pg" data-rota="', m.end()); h = t[m.start():f if f > 0 else len(t)]
    L = [re.sub(r'\s+', ' ', html_.unescape(re.sub(r'<[^>]+>', ' ', x))).strip() for x in re.findall(r'<h[12][^>]*>(.*?)</h[12]>', h, flags=re.S)]
    return [x for x in L if x]


def ok(S):
    """(fechou?, linha para o resumo)"""
    try: D = json.load(open(os.path.join(S, 'diretor.json'), encoding='utf-8'))
    except Exception: return False, f'PENDENTE: rodar "python3 scripts/diretor.py folhas {S}", olhar as 5 folhas em prints/diretor-*.jpg ao lado das referências e gravar {S}/diretor.json'
    if D.get('_site') != marca(S): return False, 'PENDENTE: o site foi montado de novo depois da última nota; olhar as folhas de novo (python3 scripts/diretor.py folhas)'
    falta = [p for p in PARTES if not isinstance(D.get(p), dict) or not isinstance(D[p].get('nota'), (int, float)) or len(str(D[p].get('porque') or '')) < 40]
    if falta: return False, 'PENDENTE: falta nota ou porquê (40 letras ou mais) em: ' + ', '.join(falta)
    fracas = [f'{p} {D[p]["nota"]}' for p in PARTES if D[p]['nota'] < 7]
    notas = ' · '.join(f'{p} {D[p]["nota"]}' for p in PARTES)
    R = D.get('regua') or {}
    fr = [k for k in REGUA if not isinstance(R.get(k), int) or not 0 <= R[k] <= 4]
    if fr: return False, 'PENDENTE: falta a régua (0 a 4) em: ' + ', '.join(fr) + '. Critérios em diretor.py (REGUA)'
    baixos = [f'{k} {R[k]}' for k in REGUA if R[k] < 3]
    if baixos: return False, 'REFAZER pela régua (abaixo de 3): ' + ', '.join(baixos)
    T = titulos_home(S); Lg = D.get('ligacao') or []
    if len(T) > 1 and len(Lg) != len(T) - 1: return False, f'PENDENTE: teste da ligação. A página inicial tem {len(T)} títulos; gravar "ligacao" com {len(T) - 1} palavras (então, mas, por isso, depois, para isso...), uma entre cada par de títulos seguidos. Títulos em escrita/titulos-da-home.txt'
    solt = [f'{i + 1}→{i + 2}' for i, w in enumerate(Lg) if str(w).strip().lower() in SOLTAS or not str(w).strip()]
    if solt: return False, 'REFAZER a ordem ou o título (só cabe "e também" entre os títulos ' + ', '.join(solt) + '): trocar a ordem com --forcar rg_ordem=... ou reescrever o título para ele seguir do anterior'
    if fracas: return False, f'REFAZER ({", ".join(fracas)}): nota abaixo de 7 contra as referências. Notas: {notas}'
    return True, 'OK: ' + notas


def folhas(S):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    arq = os.path.abspath(os.path.join(S, 'index.html')); P = os.path.join(S, 'prints'); os.makedirs(P, exist_ok=True)
    claro = bool(re.search(r'<(html|body)[^>]*class="[^"]*tema-claro', open(arq, encoding='utf-8').read()))
    refs_pc = [f for f in (['elvio-no-ar-pc.jpg', 'ch-pc.jpg', 'carolina-pc.jpg'] if claro else ['padrao-pc.jpg', 'cba-pc.jpg', 'joel-pc.jpg', 'cyrillo-pc.jpg', 'anieli-pc.jpg']) if os.path.exists(f'{GAB}/{f}')]
    refs_cel = [f for f in ['elvio-no-ar-cel.jpg', 'ch-cel.jpg'] if os.path.exists(f'{GAB}/{f}')]
    PRESA = "()=>document.querySelectorAll('[data-presa]').forEach(s=>{s.style.setProperty('height','auto','important');s.style.setProperty('--q','1')})"
    tiras = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        def abre(vw, vh, cel=False):
            ctx = b.new_context(viewport={'width': vw, 'height': vh}, is_mobile=cel, has_touch=cel, device_scale_factor=1)
            pg = ctx.new_page(); pg.add_init_script("try{sessionStorage.setItem('ab','1');localStorage.setItem('ck','0')}catch(e){}")
            pg.goto('file://' + arq); pg.wait_for_timeout(2200); return ctx, pg
        def inteira(pg):
            # print de página inteira do navegador engana: as fotos só carregam perto da tela e os efeitos presos à rolagem ficam no meio do caminho
            # (a folha mostrava quadro escuro que no site tem foto). Aqui a página é rolada tela por tela, como quem navega, e os prints são colados.
            pg.evaluate(PRESA); vw, vh = pg.viewport_size['width'], pg.viewport_size['height']
            H = pg.evaluate("document.documentElement.scrollHeight"); n = min(14, (H + vh - 1) // vh); F = Image.new('RGB', (vw, n * vh), (0, 0, 0))
            for k in range(n):
                y = min(k * vh, max(0, H - vh)); pg.evaluate(f"scrollTo(0,{y})"); pg.wait_for_timeout(1600 if k else 300)
                if k == 1: pg.add_style_tag(content='header.topo,.wa-f,.wa-flut,[class*="zap-f"],.ck{visibility:hidden!important}')
                F.paste(Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=84))), (0, k * vh if k * vh <= H - vh else n * vh - vh))
            pg.evaluate("scrollTo(0,0)"); return F
        ctx, pg = abre(1440, 810)
        tiras['capa'] = Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=85)))
        full = inteira(pg); tiras['conjunto'] = full
        tiras['meio'] = full.crop((0, 810, 1440, min(full.height, 810 + 3300)))
        rota = pg.evaluate("()=>{const a=document.querySelector('header a[href^=\"#/direito\"], header a[href^=\"#/\"]:not([href=\"#/\"])');return a?a.getAttribute('href').slice(2):''}")
        if rota:
            pg.evaluate("r=>{location.hash='#/'+r}", rota); pg.wait_for_timeout(1500); fi = inteira(pg); tiras['interna'] = fi.crop((0, 0, 1440, min(fi.height, 3600)))
        ctx.close()
        ctx, pg = abre(390, 780, True)
        c1 = Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=85))); fc = inteira(pg)
        cel = Image.new('RGB', (390 * 4 + 30, 780 * 2), (16, 16, 16)); cel.paste(c1, (0, 0))
        for i in range(3): cel.paste(fc.crop((0, 780 * (1 + 2 * i), 390, min(fc.height, 780 * (3 + 2 * i)))), ((390 + 10) * (i + 1), 0))
        tiras['celular'] = cel; ctx.close(); b.close()
    def folha(nome, site, refs, larg=1500, corte=None):
        ims = [site] + [Image.open(f'{GAB}/{r}') for r in refs]
        if corte: ims = [ims[0]] + [im.crop((0, 0, im.width, min(im.height, int(im.width * corte)))) for im in ims[1:]]
        w_ref = (larg - 10 * (len(refs) - 1)) // max(1, len(refs)); topo = site.resize((larg, int(site.height * larg / site.width)))
        baixo = [im.resize((w_ref, int(im.height * w_ref / im.width))) for im in ims[1:]]; hb = max([x.height for x in baixo] or [0])
        F = Image.new('RGB', (larg, topo.height + 14 + hb), (255, 0, 255)); F.paste(topo, (0, 0))
        for i, x in enumerate(baixo): F.paste(x, (i * (w_ref + 10), topo.height + 14))
        if F.height > 7600: F = F.resize((int(F.width * 7600 / F.height), 7600))
        F.save(f'{P}/diretor-{nome}.jpg', quality=80); print(f'{P}/diretor-{nome}.jpg  (em cima: o site novo; embaixo: {", ".join(refs)})')
    folha('capa', tiras['capa'], refs_pc[:3], corte=.6)
    folha('meio', tiras['meio'], refs_pc[:3], larg=1300, corte=2.4)
    if 'interna' in tiras: folha('interna', tiras['interna'], refs_pc[:2], larg=1200, corte=2.2)
    folha('celular', tiras['celular'], refs_cel, larg=1300, corte=4.2)
    cj = tiras['conjunto']; cj = cj.resize((520, int(cj.height * 520 / cj.width)))
    rs = [Image.open(f'{GAB}/{r}') for r in refs_pc[:3]]; rs = [r.resize((300, int(r.height * 300 / r.width))) for r in rs]
    F = Image.new('RGB', (520 + 10 + sum(r.width + 10 for r in rs), max([cj.height] + [r.height for r in rs])), (255, 0, 255)); F.paste(cj, (0, 0)); x = 530
    for r in rs: F.paste(r, (x, 0)); x += r.width + 10
    if F.height > 7600: F = F.crop((0, 0, F.width, 7600))
    F.save(f'{P}/diretor-conjunto.jpg', quality=78); print(f'{P}/diretor-conjunto.jpg  (à esquerda: o site novo inteiro; à direita: as referências)')
    T = titulos_home(S); os.makedirs(f'{S}/escrita', exist_ok=True)
    open(f'{S}/escrita/titulos-da-home.txt', 'w', encoding='utf-8').write('\n'.join(f'{i + 1}. {x}' for i, x in enumerate(T)) + '\n')
    print(f'\nTÍTULOS DA PÁGINA INICIAL, NA ORDEM (teste da ligação: entre cada par cabe "então", "mas", "por isso", "depois"? Se só cabe "e também", é lista solta):')
    for i, x in enumerate(T): print(f'  {i + 1}. {x}')
    print('\nRÉGUA (0 a 4 em cada; abaixo de 3 refaz):')
    for k, v in REGUA.items(): print(f'  {k}: {v}')
    print('  gravar no diretor.json: "regua": {' + ', '.join(f'"{k}": n' for k in REGUA) + '}, "ligacao": ["então", "mas", ...]')
    print(f'\nolhar as 5 folhas e gravar {S}/diretor.json com "_site": "{marca(S)}" e nota + porquê em: {", ".join(PARTES)}')


def fecha(S):
    fechou, linha = ok(S)
    try:
        res = open(f'{S}/resumo.md', encoding='utf-8').read()
        if '## Diretor de arte' in res: res = re.sub(r'## Diretor de arte[^\n]*\n- [^\n]*', '## Diretor de arte: ' + ('OK' if fechou else 'ABERTO') + '\n- ' + linha, res)
        est = json.load(open(f'{S}/trabalho/estado.json', encoding='utf-8')); rev_ok = '## Revisão de texto: OK' in res
        sem = bool(est.get('outros_ok')) and rev_ok and fechou
        res = re.sub(r'(?m)^(SEM PONTO ABERTO|PONTO ABERTO: corrigir antes de entregar)$', 'SEM PONTO ABERTO' if sem else 'PONTO ABERTO: corrigir antes de entregar', res)
        open(f'{S}/resumo.md', 'w', encoding='utf-8').write(res)
        print('Diretor de arte:', linha); print('SEM PONTO ABERTO' if sem else 'PONTO ABERTO: corrigir antes de entregar (ver resumo.md)')
    except Exception as e: print('Diretor de arte:', linha, '| resumo não atualizado:', e)
    return fechou


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'folhas': folhas(a[1])
    elif len(a) == 2 and a[0] == 'fecha': sys.exit(0 if fecha(a[1]) else 1)
    else: print(__doc__)
