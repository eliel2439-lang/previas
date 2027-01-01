# junta.py — une 2 a 4 modelos de area num site so (cliente que atende varios segmentos).
# O primeiro segmento e o principal (layout, mapa, prazos); dos outros entram: paginas, menu, casos da capa, areas, artigos,
# perguntas, documentos, busca e funis. Roda ANTES do monta.py, com os dados de exemplo ainda no lugar.
# uso: python3 junta.py criminal+familia-e-sucessoes saida.html      (ou: from junta import junta)
import re, json, os, sys
KIT = os.path.dirname(os.path.abspath(__file__))
# adjetivo do titulo ("Advogado ... em Cidade"), nome da area e nome curto
NOMES = {'criminal': ('criminal', 'Direito Criminal', 'Criminal'), 'familia-e-sucessoes': ('de família', 'Direito de Família e Sucessões', 'Família'),
         'trabalhista': ('trabalhista', 'Direito Trabalhista', 'Trabalhista'), 'tributario': ('tributário', 'Direito Tributário', 'Tributário'),
         'consumidor': ('do consumidor', 'Direito do Consumidor', 'Consumidor'), 'previdenciario': ('previdenciário', 'Direito Previdenciário', 'Previdenciário'),
         'bancario': ('bancário', 'Direito Bancário', 'Bancário'), 'imobiliario': ('imobiliário', 'Direito Imobiliário', 'Imobiliário'),
         'transito': ('de trânsito', 'Direito de Trânsito', 'Trânsito'), 'empresarial': ('empresarial', 'Direito Empresarial', 'Empresarial'),
         'saude': ('da saúde', 'Direito da Saúde', 'Saúde')}
# "Advocacia ..." na capa: no feminino
FEM = {'tributário': 'tributária', 'previdenciário': 'previdenciária', 'bancário': 'bancária', 'imobiliário': 'imobiliária'}
def lista(x): return x[0] if len(x) == 1 else ', '.join(x[:-1]) + ' e ' + x[-1]
def um(pat, s, rot, fl=re.S):
    m = re.search(pat, s, fl)
    assert m, 'junta: não achei ' + rot
    return m
def bloco(s, ini, tag):            # do ini (posicao de <tag ...>) ate o </tag> que fecha
    n = 0
    for m in re.finditer(r'<(/?)%s\b[^>]*>' % tag, s[ini:]):
        n += -1 if m.group(1) else 1
        if n == 0: return ini, ini + m.end()
    raise AssertionError('junta: bloco sem fim ' + tag)
def filhos(s, tag):                # pedacos <tag>...</tag> de primeiro nivel
    out, p = [], 0
    while True:
        m = re.search(r'<%s\b' % tag, s[p:])
        if not m: return out
        a, b = bloco(s, p + m.start(), tag); out.append(s[a:b]); p = b
def paginas(s):
    i, j = s.find('<main'), s.find('</main>')
    ps = [m.start() for m in re.finditer(r'<section class="pg"', s[:j]) if m.start() > i]
    return [(re.search(r'data-rota="([^"]*)"', s[a:a + 6000]).group(1), a, b) for a, b in zip(ps, ps[1:] + [j])]
def pag(s, r): return next((a, b) for x, a, b in paginas(s) if x == r)
def troca(s, a, b, novo): return s[:a] + novo + s[b:]
def conteudo(s, pat, tag, rot):    # dentro do elemento <tag ...> que casa com pat: (inicio, fim) do miolo
    m = um(pat, s, rot); a, b = bloco(s, m.start(), tag)
    return s.find('>', a) + 1, b - len('</%s>' % tag)
def dados(s):
    m = um(r'(<script[^>]*id="dados"[^>]*>)(.*?)(</script>)', s, 'dados'); return json.loads(m.group(2)), m.start(2), m.end(2)
def renum(xs, var): return [re.sub(r'(style="[^"]*--%s:)\d+' % var, r'\g<1>%d' % i, x, count=1) for i, x in enumerate(xs)]
def junta(mods):
    mods = list(dict.fromkeys(mods))[:4]; n = len(mods)
    L = [open(f'{KIT}/modelos/modelo-{m}.html', encoding='utf-8').read() for m in mods]
    s = L[0]; base_rotas = {r for r, *_ in paginas(s)}
    t0 = um(r'<title>([^<]*)</title>', s, 'title').group(1); d0 = um(r'<meta content="([^"]*)" name="description"', s, 'descrição').group(1)
    DM, *_ = dados(s); D1 = [dados(x)[0] for x in L[1:]]
    roots = []                     # rota da pagina da area e o nome que o modelo usa no rodape
    for x in L:
        m = um(r'<h4>Áreas</h4><ul><li><a href="#/([^"]+)">([^<]*)</a>', x, 'rodapé'); roots.append((m.group(1), m.group(2)))
    usados = set(re.findall(r'\bid="([^"]+)"', s)); novas, Lx = [], [s]
    for k, x in enumerate(L[1:], 2):
        # codigos dos casos/documentos iguais entre modelos (ex.: "inss-negou"): ganham prefixo no segmento que entra
        ids = {t['id'] for t in D1[k - 2]['triagem'] if t['id'] != 'nao-sei'} | set(D1[k - 2]['funis']) | {d['id'] for d in D1[k - 2]['docs']}
        x = re.sub(r'(data-(?:funil|triagem|funil-solo|g|docs|ferr|ft-g|outra)=")([^"]+)(")', lambda m: m.group(1) + (f's{k}-' + m.group(2) if m.group(2) in ids else m.group(2)) + m.group(3), x)
        x = re.sub(r'(documentos-que-voce-precisa:)([^"&]+)', lambda m: m.group(1) + (f's{k}-' + m.group(2) if m.group(2) in ids else m.group(2)), x)
        x = re.sub(r'((?:data-h|data-n2|data-a|data-f|aria-controls|id)=")((?:pm-n2-)?u)(\d)(")', lambda m: f'{m.group(1)}{m.group(2)}{k}{m.group(3)}{m.group(4)}', x)
        Lx.append(x)
        for r, a, b in paginas(x):
            if r in base_rotas: continue
            p = x[a:b]; assert not re.search(r'data:image/(?:webp|jpeg|png);base64', p), 'junta: foto embutida em ' + r
            rep = {i for i in re.findall(r'\bid="([^"]+)"', p) if i in usados}
            if rep:
                fx = lambda m: m.group(1) + ' '.join(f's{k}-{w}' if w in rep else w for w in m.group(2).split(' ')) + m.group(3)
                p = re.sub(r'(\b(?:id|for|aria-controls|aria-labelledby|aria-describedby|data-ir|data-ancora)=")([^"]*)(")', fx, p)
                p = re.sub(r'(href="#)([^"/]+)(")', fx, p)
            usados |= set(re.findall(r'\bid="([^"]+)"', p)); base_rotas.add(r); novas.append(p)
    # ---- textos que dizem a area ----
    adj = [NOMES[m][0] for m in mods]; areas = [NOMES[m][1] for m in mods]; curtos = [NOMES[m][2] for m in mods]
    cid = 'Congonhinhas'
    t1 = f'Advogado {lista(adj)} em {cid}'
    d1 = f'Advogado em {cid}/PR com atuação em {lista(areas)}. Atendimento presencial em {cid} e on-line.'
    frentes = []                   # portas da capa de cada segmento
    for x in Lx:
        a, b = conteudo(x, r'<div class="lx-portas"', 'div', 'portas'); frentes.append(filhos(x[a:b], 'article'))
    # ---- capa: casos ----
    casos = []
    for x in Lx:
        a, b = conteudo(x, r'<ol class="hc-lista">', 'ol', 'casos'); casos.append(filhos(x[a:b], 'li'))
    ult = [c for c in casos[0] if 'data-funil="nao-sei"' in c]; casos = [[c for c in cs if 'data-funil="nao-sei"' not in c] for cs in casos]
    cota = {2: [4, 3], 3: [3, 2, 2], 4: [2, 2, 2, 1]}[n]
    ncasos = renum([c for cs, q in zip(casos, cota) for c in cs[:q]] + ult, 'i')
    a, b = conteudo(s, r'<ol class="hc-lista">', 'ol', 'casos'); s = troca(s, a, b, ''.join(ncasos))
    # ---- capa: portas das areas ----
    cota = {2: [2, 2], 3: [2, 1, 1], 4: [1, 1, 1, 1]}[n]; ps = []
    for fs, q, root, nome in zip(frentes, cota, roots, areas):
        for f in fs[:q]:
            if q == 1:             # uma porta so: leva o nome da area e abre a pagina dela
                f = re.sub(r'(<button[^>]*class="lx-abre"[^>]*><span>)[^<]*', r'\g<1>' + nome, f); f = re.sub(r'(<h3>)[^<]*', r'\g<1>' + nome, f)
                temas = [(re.search(r'<h3>([^<]*)', y).group(1), re.search(r'<a class="btn btn-ouro" href="([^"]*)"', y).group(1)) for y in fs]
                f = re.sub(r'(</h3><p>).*?(</p>)', lambda m: m.group(1) + 'Os assuntos desta área que o escritório atende. Toque em um deles para ver como funciona.' + m.group(2), f, count=1, flags=re.S)
                f = re.sub(r'(<div class="chips">).*?(</div>)', lambda m: m.group(1) + ''.join(f'<a href="{h}">{t}</a>' for t, h in temas) + m.group(2), f, count=1, flags=re.S)
                f = re.sub(r'(<a class="btn btn-ouro" href="#/)[^"]*(">.*?</svg>)[^<]*', lambda m: m.group(1) + root[0] + m.group(2) + 'Ver a área', f, flags=re.S)
            vistos = set()             # etiqueta repetida na mesma porta
            f = re.sub(r'(<div class="chips">)(.*?)(</div>)', lambda m: m.group(1) + ''.join(c for c in re.findall(r'<a\b.*?</a>', m.group(2), re.S) if (t := re.sub(r'<[^>]+>', '', c).strip()) not in vistos and not vistos.add(t)) + m.group(3), f, flags=re.S)
            i = len(ps); f = re.sub(r'lx-d\d+', f'lx-d{i}', f); f = re.sub(r'<article class="lx-p(?: on)?"', '<article class="lx-p%s"' % (' on' if i == 0 else ''), f)
            ps.append(re.sub(r'(class="lx-abre"[^>]*aria-expanded=|aria-expanded=)"(?:true|false)"', r'\g<1>"%s"' % ('true' if i == 0 else 'false'), f))
    a, b = conteudo(s, r'<div class="lx-portas"', 'div', 'portas'); s = troca(s, a, b, ''.join(renum(ps, 'k')))
    s = re.sub(r'(<div class="lx-portas" style="--n:)\d+', r'\g<1>%d' % len(ps), s)
    s = re.sub(r'(<h2 id="lx-ah">)[^<]*(</h2>)', r'\g<1>Áreas de atuação: %s\2' % lista(curtos), s)
    # ---- menu do computador: uma coluna por area ----
    cols = []
    for x, (root, _), nome in zip(Lx, roots, areas):
        a, b = conteudo(x, r'<div class="drop mg">', 'div', 'menu'); cs = filhos(x[a:b], 'div'); mg = [c for c in cs if c.startswith('<div class="mg-c"')]
        img = um(r'<img[^>]*>', mg[0], 'foto do menu').group(0); ls = []
        for c in mg:
            h, t = um(r'<a class="mg-f" href="([^"]*)".*?<b>([^<]*)</b>', c, 'coluna').groups()
            ls.append(f'<li><a href="{h}">{t}</a></li>')
        cols.append(f'<div class="mg-c"><a class="mg-f" href="#/{root}">{img}<b>{nome}</b></a><ul>{"".join(ls)}</ul></div>')
    a, b = conteudo(s, r'<div class="drop mg">', 'div', 'menu'); pe = [c for c in filhos(s[a:b], 'div') if c.startswith('<div class="mg-p"')]
    s = troca(s, a, b, ''.join(cols + pe)); s = s.replace('<div class="drop mg">', f'<div class="drop mg" style="grid-template-columns:repeat({n},minmax(0,1fr))">', 1)
    s = re.sub(r'(data-drop="" data-grupo=")([^"]*)(" data-rota="areas-de-atuacao")', lambda m: m.group(1) + ' '.join(f'{r} {r}-em-congonhinhas' for r, _ in roots) + m.group(3), s, count=1)
    # ---- menu do celular ----
    bts, pns = [], []
    for k, (x, (root, _), nome) in enumerate(zip(Lx, roots, areas)):
        a, b = conteudo(x, r'<div class="pm-areas">', 'div', 'menu do celular'); im = um(r'<img[^>]*>', x[a:b], 'foto').group(0)
        a, b = conteudo(x, r'<section class="cx-ar">', 'section', 'áreas'); arts = filhos(x[a:b], 'article'); ls = []
        for f in arts:
            h, t = um(r'<h2><a href="([^"]*)">([^<]*)</a>', f, 'área').groups(); ls.append((h, t))
        for h, t in re.findall(r'<li><a href="([^"]*)">([^<]*)</a></li>', ''.join(arts)):   # paginas por problema
            if h not in [q[0] for q in ls]: ls.append((h, t))
        bts.append(f'<button aria-controls="pm-n2-u{k}" aria-expanded="false" class="pm-a" data-n2="u{k}" type="button">\n{im}<span aria-hidden="true" class="pm-veu"></span><span>{nome}<small>{len(ls)} assuntos</small></span></button>')
        pns.append((k, root, nome, ls))
    mold = um(r'<div class="pm-n2" data-h="u0".*?<button class="pm-volta".*?</button>', s, 'painel do menu').group(0)
    seta = (re.search(r'<svg.*?</svg>', um(r'<ul class="pm-n2-l">.*?</li>', s, 'lista do menu').group(0), re.S) or [''])[0]
    tset = (re.search(r'</span>(.*?)</a>', um(r'<a class="pm-n2-t".*?</a>', s, 'título do menu').group(0), re.S) or ['', ''])[1]
    a, b = conteudo(s, r'<div class="pm-areas">', 'div', 'menu do celular'); s = troca(s, a, b, ''.join(bts))
    i0 = s.find('<div class="pm-n2" data-h="u'); i = i0
    while s.startswith('<div class="pm-n2" data-h="u', i):
        _, i = bloco(s, i, 'div')
        while s[i:i + 1] in ' \n': i += 1
    hp = ''.join(mold.replace('data-h="u0"', f'data-h="u{k}"').replace('pm-n2-u0', f'pm-n2-u{k}') + f'\n<a class="pm-n2-t" href="#/{root}"><svg aria-hidden="true"><use href="#i-balanca"></use></svg><span><b>{nome}</b><small>Ver a página da área</small></span>{tset}</a>\n<ul class="pm-n2-l">'
                 + ''.join(f'<li><a href="{h}"><span>{t}</span>{seta}</a></li>' for h, t in ls) + '</ul></div>' for k, root, nome, ls in pns)
    s = troca(s, i0, i, hp)
    # ---- pagina Areas de atuacao, O escritorio, Contato, rodape, atalhos de cidade ----
    def soma(s, pat, tag, filho, rot, var=None, alterna=False, q=None):
        fs = []
        for x in Lx:
            a, b = conteudo(x, pat, tag, rot); f = filhos(x[a:b], filho); fs += f[:q] if q else f
        if alterna: fs = [re.sub(r'^<article class="[^"]*"', '<article class="%s"' % ('tom-azul' if i % 2 == 0 else ''), f) for i, f in enumerate(fs)]
        if var: fs = renum(fs, var)
        a, b = conteudo(s, pat, tag, rot); return troca(s, a, b, ''.join(fs))
    s = soma(s, r'<section class="cx-ar">', 'section', 'article', 'áreas', alterna=True)
    s = soma(s, r'<div class="cr-tiles">(?=<a class="tl" href="#/direito-[a-z-]+-em-congonhinhas")', 'div', 'a', 'áreas no contato', 'k')
    # O escritorio: lista sanfonada + fita de fotos (mesma ordem)
    ls, fx = [], []
    for x, nome in zip(Lx, areas):
        e0, e1 = pag(x, 'o-escritorio'); e = x[e0:e1]
        a, b = conteudo(e, r'<div class="nv-la">', 'div', 'escritório'); z = e[a:b]
        a, b = conteudo(z, r'<ol>', 'ol', 'escritório'); ls += filhos(z[a:b], 'li')[:{2: 3, 3: 2, 4: 1}[n]]
        a, b = conteudo(z, r'<div aria-hidden="true" class="nv-fita">', 'div', 'fita'); fx += re.findall(r'<img[^>]*>', z[a:b])[:{2: 3, 3: 2, 4: 1}[n]]
    ls = [re.sub(r'<li(?: class="on")?>', '<li class="on">' if i == 0 else '<li>', re.sub(r'aria-expanded="\w+"', 'aria-expanded="%s"' % ('true' if i == 0 else 'false'), l), count=1) for i, l in enumerate(ls)]
    e0, e1 = pag(s, 'o-escritorio'); e = s[e0:e1]; a0, b0 = conteudo(e, r'<div class="nv-la">', 'div', 'escritório'); z = e[a0:b0]
    a, b = conteudo(z, r'<ol>', 'ol', 'escritório'); z = troca(z, a, b, ''.join(ls))
    a, b = conteudo(z, r'<div aria-hidden="true" class="nv-fita">', 'div', 'fita'); z = troca(z, a, b, '<div>' + ''.join(fx) + '</div>')
    s = troca(s, e0, e1, troca(e, a0, b0, z))
    a, b = conteudo(s, r'<ul>(?=<li><a href="#/%s">)' % roots[0][0], 'ul', 'rodapé')
    i = s.find('<h4>Áreas</h4><ul>') + len('<h4>Áreas</h4>'); a, b = bloco(s, i, 'ul')
    s = troca(s, a, b, '<ul>' + ''.join(f'<li><a href="#/{r}">{nm}</a></li>' for (r, _), nm in zip(roots, areas)) + '</ul>')
    lk = f'<li><a href="#/{roots[0][0]}-em-congonhinhas">'; i = s.find(lk); assert i > 0; f = s.find('</li>', i) + 5
    s = troca(s, f, f, ''.join(f'<li><a href="#/{r}-em-congonhinhas">{nm} em {cid}</a></li>' for (r, _), nm in list(zip(roots, areas))[1:]))
    m = um(r'(<nav[^>]*class="mp-locais">.*?)(</nav>)', s, 'mapa')
    s = troca(s, m.end(1), m.end(1), ''.join(f'<a href="#/{r}-em-congonhinhas">{nm} em {cid}</a>' for (r, _), nm in list(zip(roots, areas))[1:]))
    # ---- artigos: capa e pagina Conteudos ----
    s = soma(s, r'<div class="ar-grade">', 'div', 'a', 'artigos da capa', q={2: 2, 3: 1, 4: 1}[n])
    def cat(k): return 'imoveis' if k == 1 else f's{k}'
    cds, fil = [], []
    for k, (x, c) in enumerate(zip(Lx, curtos), 1):
        p0, p1 = pag(x, 'conteudos'); p = x[p0:p1]; a, b = conteudo(p, r'<div class="bb-grade">', 'div', 'artigos')
        g = [re.sub(r'(class="art-c2" data-ass=")[^"]*', r'\g<1>' + cat(k), f) for f in filhos(p[a:b], 'a')]
        cds += g; fil.append(f'<button aria-pressed="false" class="bb-p" data-f="{cat(k)}" type="button">{c} <span>{len(g)}</span></button>')
    p0, p1 = pag(s, 'conteudos'); p = s[p0:p1]
    a, b = conteudo(p, r'<div class="bb-grade">', 'div', 'artigos'); p = troca(p, a, b, ''.join(cds))
    a, b = conteudo(p, r'<div[^>]*class="bb-filtro"', 'div', 'filtro'); p = troca(p, a, b, ''.join(fil)); s = troca(s, p0, p1, p)
    # ---- perguntas frequentes: os grupos da area de cada segmento ----
    gr, fb = [], []
    for k, (x, c) in enumerate(zip(Lx[1:], curtos[1:]), 2):
        p0, p1 = pag(x, 'perguntas-frequentes'); p = x[p0:p1]
        q = [f for f in re.findall(r'<section class="fq2-g" data-cat="[^"]*">', p)]; tot = 0
        for h in q:
            if 'data-cat="atendimento"' in h: continue
            a, b = bloco(p, p.find(h), 'section'); g = p[a:b]; rep = {i for i in re.findall(r'\bid="([^"]+)"', g) if i in usados}
            g = re.sub(r'(\bid=")([^"]+)(")', lambda m: m.group(1) + (f's{k}-' if m.group(2) in rep else '') + m.group(2) + m.group(3), g)
            usados |= set(re.findall(r'\bid="([^"]+)"', g)); tot += g.count('<details'); gr.append(re.sub(r'data-cat="[^"]*"', f'data-cat="{cat(k)}"', g, count=1))
        fb.append(f'<button aria-pressed="false" class="bb-p" data-f="{cat(k)}" type="button">{c} <span>{tot}</span></button>')
    p0, p1 = pag(s, 'perguntas-frequentes'); p = s[p0:p1]; us = [m.start() for m in re.finditer(r'<section class="fq2-g"', p)][-1]; _, f = bloco(p, us, 'section')
    p = troca(p, f, f, ''.join(gr)); a, b = conteudo(p, r'<div[^>]*class="bb-filtro"', 'div', 'filtro das perguntas'); s = troca(s, p0, p1, troca(p, b, b, ''.join(fb)))
    # ---- documentos por situacao ----
    gs, fl = [], []
    for k, x in enumerate(Lx[1:], 2):
        p0, p1 = pag(x, 'documentos'); p = x[p0:p1]
        a, b = conteudo(p, r'<div class="cx-df"', 'div', 'filtro dos documentos'); fl += [f for f in filhos(p[a:b], 'button') if 'data-f=""' not in f]
        for m in re.finditer(r'<div class="cx-dgr"', p):
            a, b = bloco(p, m.start(), 'div'); g = p[a:b]; rep = {i for i in re.findall(r'\bid="([^"]+)"', g) if i in usados}
            gs.append(re.sub(r'(\bid=")([^"]+)(")', lambda q: q.group(1) + (f's{k}-' if q.group(2) in rep else '') + q.group(2) + q.group(3), g)); usados |= set(re.findall(r'\bid="([^"]+)"', g))
    p0, p1 = pag(s, 'documentos'); p = s[p0:p1]; us = [m.start() for m in re.finditer(r'<div class="cx-dgr"', p)][-1]; _, f = bloco(p, us, 'div')
    p = troca(p, f, f, ''.join(gs)); a, b = conteudo(p, r'<div class="cx-df"', 'div', 'filtro dos documentos'); s = troca(s, p0, p1, troca(p, b, b, ''.join(fl)))
    # ---- paginas novas ----
    i = s.find('</main>'); i404 = next((a for r, a, _ in paginas(s) if r == '404'), i); s = troca(s, i404, i404, ''.join(novas))
    # ---- dados (busca, casos, documentos, enderecos antigos) ----
    for k, d in enumerate(D1, 2):
        ids = {t['id'] for t in d['triagem'] if t['id'] != 'nao-sei'} | set(d['funis']) | {x['id'] for x in d['docs']}; P = lambda i: f's{k}-{i}' if i in ids else i
        d = json.loads(re.sub(r'(documentos-que-voce-precisa:)([^"&]+)', lambda m: m.group(1) + P(m.group(2)), json.dumps(d, ensure_ascii=False)))
        ns = DM['triagem'].pop() if DM['triagem'][-1]['id'] == 'nao-sei' else None
        DM['triagem'] += [{**t, 'id': P(t['id'])} for t in d['triagem'] if t['id'] != 'nao-sei'] + ([ns] if ns else [])
        DM['docs'] += [{**x, 'id': P(x['id'])} for x in d['docs']]
        DM['funis'].update({P(i): {**f, 'id': P(f.get('id', i))} for i, f in d['funis'].items()}); DM['fotoCaso'].update({P(i): v for i, v in d['fotoCaso'].items() if i != 'nao-sei'})
        ja = {(b_['u'], b_['t']) for b_ in DM['busca']}; DM['busca'] += [b_ for b_ in d['busca'] if (b_['u'], b_['t']) not in ja]
        for r, v in d['ld'].items(): DM['ld'].setdefault(r, v)
        for r, v in d['redir'].items():
            if r not in DM['redir'] and r not in base_rotas: DM['redir'][r] = v
    DM['redir'] = {r: v for r, v in DM['redir'].items() if r not in base_rotas}
    _, a, b = dados(s); s = troca(s, a, b, json.dumps(DM, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    # ---- titulo, descricao, capa e "quem atende" ----
    s = s.replace(t0, t1).replace(d0, d1)
    g = [FEM.get(x, x) for x in adj]
    linhas = ['Advocacia'] if n == 2 else [f'Advocacia <em>{g[0]},</em>']
    resto = g if n == 2 else g[1:]
    linhas += [f'<em>{x}{" e" if i == len(resto) - 2 else ("," if i < len(resto) - 2 else "")}</em>' for i, x in enumerate(resto)] + [f'em {cid}']
    s = re.sub(r'<h1 class="cc-h1">.*?</h1>', lambda m: '<h1 class="cc-h1">' + ''.join(f'<span class="ln" style="--k:{i}"><span>{l}</span></span>' for i, l in enumerate(linhas)) + '</h1>', s, count=1, flags=re.S)
    s = re.sub(r'(<p class="cc-sub">)[^<]*(</p>)', lambda m: f'{m.group(1)}Atuação em {lista(areas)}. Presencial em {cid} e on-line.{m.group(2)}', s, count=1)
    s = re.sub(r'(é o advogado titular do escritório, com atuação em )[^<]*?\.(?=</p>)', lambda m: m.group(1) + lista(areas) + '.', s)
    s = re.sub(r'(<dt>Áreas</dt><dd>)[^<]*', lambda m: m.group(1) + lista(areas), s)
    s = re.sub(r'(<h2 id="ea-h">Áreas de atuação: <em>)[^<]*', lambda m: m.group(1) + lista(curtos), s)
    s = re.sub(r'(<h2 id="ar-h">Artigos sobre <em>)[^<]*', lambda m: m.group(1) + 'os assuntos do escritório', s)
    def titulo(s, rota, h1, lead=None, tit=None, desc=None, h2=None):
        a, b = pag(s, rota); p = s[a:b]
        sp = lambda w: ''.join(f'<span class="pw"><span class="pi" style="--i:{i}">{x} </span></span> ' for i, x in enumerate(w.split()))
        p = re.sub(r'(<h1 class="split[^"]*">).*?(</h1>)', lambda m: m.group(1) + sp(h1) + m.group(2), p, count=1, flags=re.S)
        if h2: p = re.sub(r'(<h2 class="split[^"]*">).*?(</h2>)', lambda m: m.group(1) + sp(h2) + m.group(2), p, count=1, flags=re.S)
        if lead: p = re.sub(r'(<p class="lead"[^>]*>)[^<]*', lambda m: m.group(1) + lead, p, count=1)
        if tit: p = re.sub(r'(data-title=")[^"]*', lambda m: m.group(1) + tit, p, count=1)
        if desc: p = re.sub(r'(data-desc=")[^"]*', lambda m: m.group(1) + desc, p, count=1)
        return troca(s, a, b, p)
    s = titulo(s, 'areas-de-atuacao', 'Áreas de atuação do escritório', f'{lista(areas)}, com os assuntos de cada área. Se o nome da lei não diz nada para você, comece pela sua situação.', desc=f'Áreas de atuação do escritório em {cid}: {lista(areas)}. Atendimento presencial e on-line.')
    s = titulo(s, 'conteudos', 'Artigos do escritório', tit=f'Artigos do escritório | {cid}', desc=f'Artigos sobre {lista(areas)}, do escritório Gustavo Molonha, em {cid}.', h2='Artigos por assunto')
    s = titulo(s, 'perguntas-frequentes', 'Perguntas frequentes', tit=f'Perguntas frequentes | Advogado em {cid}', desc=f'Dúvidas sobre atendimento, documentos, {lista(areas)}. Escritório em {cid}.')
    a, b = pag(s, ''); p = s[a:b]; p = re.sub(r'(data-wa=")[^"]*', lambda m: m.group(1) + 'Olá! Vim pelo site da Advocacia Gustavo Molonha e quero falar sobre o meu caso.', p, count=1); s = troca(s, a, b, p)
    # ---- conferencia ----
    rot = [r for r, *_ in paginas(s)]; assert len(rot) == len(set(rot)), 'junta: página repetida'
    lks = {u.split('?')[0] for u in re.findall(r'href="#/([^"$]*)"', s)}; ruins = sorted(u for u in lks if u and u not in rot and u not in DM['redir'] and not u.startswith(('ferramentas/', 'perguntas-frequentes/')))
    assert not ruins, 'junta: link sem página ' + str(ruins[:5])
    d = [i for i in set(re.findall(r'\bid="([^"]+)"', s)) if len(re.findall(r'\sid="%s"' % re.escape(i), s)) > 1 and i not in re.findall(r'\sid="([^"]+)"', L[0])]
    assert not d, 'junta: id repetido ' + str(d[:5])
    f = re.findall(r'data-funil="([^"]+)"', s); tem = {t['id'] for t in DM['triagem']} | set(DM['funis']); assert not [x for x in f if x not in tem], 'junta: caso sem funil'
    return s
if __name__ == '__main__':
    h = junta(sys.argv[1].split('+')); open(sys.argv[2], 'w', encoding='utf-8').write(h); print('OK', len(h), 'páginas', len(paginas(h)))
