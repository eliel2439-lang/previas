#!/usr/bin/env python3
"""extras.py - o que o kit não troca sozinho: e-mail, redes, horário, áreas nos dados estruturados e acertos de texto.
Uso: python3 extras.py entrada.json cliente.json site.html   (grava no próprio site.html e imprime o que fez)
Regras do Eliel: e-mail não informado SAI do site; nada inventado; texto de lei não se mexe."""
import re, sys, json, html, urllib.parse

def aplica(s, E, C):
    feito = []
    q = lambda x: urllib.parse.quote(x, safe='')
    # ---------- e-mail ----------
    mail = (E.get('email') or '').strip()
    if mail:
        n = s.count('[e-mail]'); s = s.replace('[e-mail]', mail)
        feito.append('e-mail colocado em %d lugares' % n)
    elif '[e-mail]' in s:
        # itens de lista inteiros (contato e rodapé); o botão do montador fica escondido (o código da página usa ele)
        s, a = re.subn(r'<li>(?:(?!</li>).)*?mailto:\[e-mail\](?:(?!</li>).)*?</li>', '', s, flags=re.S)
        s, b = re.subn(r'<a class="([^"]*\bmt-mail\b[^"]*)" href="mailto:\[e-mail\]"', r'<a hidden="" class="\1" href="mailto:"', s)
        s = s.replace(' ou no seu e-mail', '').replace(' ou por e-mail', '')
        s = re.sub(r',?\s*"email":\s*"\[e-mail\]"', '', s)
        s = re.sub(r'(>[^<]*)\[e-mail\]', lambda m: m.group(1) + 'o WhatsApp do escritório', s)
        feito.append('e-mail não informado: saiu do site (%d itens, %d botão)' % (a, b))
    # ---------- redes sociais ----------
    redes = []
    for nome, chave, base in [('Instagram', 'instagram', 'https://www.instagram.com/'), ('Facebook', 'facebook', 'https://www.facebook.com/'), ('LinkedIn', 'linkedin', 'https://www.linkedin.com/in/')]:
        v = (E.get(chave) or '').strip().lstrip('@')
        if not v: continue
        url = v if v.startswith('http') else ('https://' + v if '.' in v.split('/')[0] else base + v.strip('/') + '/')
        redes.append((nome, url))
    if redes:
        lis = ''.join('<li><a href="%s" rel="noopener" target="_blank">%s</a></li>' % (html.escape(u), n) for n, u in redes)
        m = re.search(r'(<div class="rd-gr rd-ct"><h4>Contato</h4><ul>.*?)(</ul>)', s, flags=re.S)
        if m and redes[0][1] not in s:
            s = s[:m.end(1)] + lis + s[m.end(1):]
        def same(m):
            try: d = json.loads(m.group(2))
            except Exception: return m.group(0)
            if d.get('@type') != 'LegalService': return m.group(0)
            d['sameAs'] = [u for _, u in redes]
            return m.group(1) + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + m.group(3)
        s = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', same, s, count=1, flags=re.S)
        feito.append('redes no rodapé e nos dados estruturados: ' + ', '.join(n for n, _ in redes))
    # ---------- horário ----------
    hor = (E.get('horario') or '').strip()
    if hor:
        n = s.count('Atendimento mediante contato prévio'); s = s.replace('Atendimento mediante contato prévio', hor)
        n += s.count('[confirmar com o escritório]'); s = s.replace('[confirmar com o escritório]', hor)
        feito.append('horário colocado em %d lugares' % n)
    # ---------- áreas nos dados estruturados: só o que este site tem ----------
    areas = []
    for m in re.finditer(r'<section class="pg"[^>]*>', s):
        tag = m.group(0); r = (re.search(r'data-rota="([^"]*)"', tag) or [0, ''])[1]
        if not (r.startswith('direito-') or r.startswith('advocacia-') and '/' in r) or '-em-' in r.split('/')[0]: continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s[m.end():m.end() + 60000], flags=re.S)
        if h1:
            t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h1.group(1)))).strip()
            t = re.sub(r'\s+(?:em|no|na)\s+%s.*$' % re.escape(C.get('cidade', '§')), '', t).strip(' :,.')
            if t and t not in areas and len(t) < 70: areas.append(t)
    if areas:
        def ka(m):
            try: d = json.loads(m.group(2))
            except Exception: return m.group(0)
            if d.get('@type') != 'LegalService' or 'knowsAbout' not in d: return m.group(0)
            d['knowsAbout'] = areas
            d['description'] = re.sub(r'Direito Direito', 'Direito', d.get('description', ''))
            return m.group(1) + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + m.group(3)
        s2 = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ka, s, count=1, flags=re.S)
        if s2 != s: s = s2; feito.append('áreas dos dados estruturados: %d, só as deste site' % len(areas))
    # ---------- acertos de texto já vistos ----------
    b = C.get('bairro') or ''
    if b and '%20' in q(b):
        n = len(re.findall(r'>[^<]*' + re.escape(q(b)), s))
        s = re.sub(r'(>[^<]*)' + re.escape(q(b)), lambda m: m.group(1) + b, s)
        if n: feito.append('bairro com %%20 no texto: %d corrigidos' % n)
    if C.get('genero') == 'f' and not C.get('escritorio'):
        for a, bb in [('Contato: advogado ', 'Contato: advogada '), ('análise do advogado', 'análise da advogada'), ('com o advogado', 'com a advogada')]:
            if a in s: s = s.replace(a, bb); feito.append('feminino: "%s"' % bb.strip())
    s, nf, tf = fotos(s)
    if nf or tf: feito.append('fotos do modelo reprovadas e trocadas: %d usos; fotos de ferramenta que o site não tem: %d tiradas' % (nf, tf))
    s, nt, nd = seo(s, C)
    if nt or nd: feito.append('SEO: %d títulos e %d descrições postos no tamanho' % (nt, nd))
    if C.get('foto'): s = rosto(s)
    return s, feito

ROSTO_CSS = """
/* skill 1 · nada em cima do rosto e rosto inteiro na moldura */
@media (min-width:981px){.ct-comp{--rh:clamp(400px,31vw,460px);padding-top:calc(var(--rh)*.86)}.ct-ret{top:0;right:3%;width:60%;height:var(--rh)}
.ct-ret img{-webkit-mask:linear-gradient(180deg,#000 70%,transparent 96%);mask:linear-gradient(180deg,#000 70%,transparent 96%)}}
@media (min-width:761px) and (max-width:980px){.ct-ret{height:400px;margin:0 auto -30px}.ct-comp .ct-cartao-w{margin-top:-40px}}
.fq2-ret.fq2-foto{height:auto;aspect-ratio:560/703;width:100%;max-width:330px;margin-inline:auto}.fq2-ret.fq2-foto img{object-position:center top}
@media (max-width:900px){.es-ret.es-foto{aspect-ratio:760/1079;max-width:420px;margin-inline:auto}.es-ret.es-foto img{object-position:center top}}
@media (max-width:760px){.qm-foto{aspect-ratio:4/5}.qm-foto img{object-position:center top}}
/* celular: nome e OAB embaixo do retrato da capa, nunca em cima do peito ou do queixo */
@media (max-width:760px){.cr-capa .cc-ret,.cr-capa.chegou .cc-ret{margin-bottom:52px!important}.cr-capa .cc-leg{bottom:auto;top:calc(100% - 10px)}}
.cr-autor .af-av.af-foto{aspect-ratio:560/703!important}.cr-autor .af-av.af-foto img{object-position:center top!important}
@media (max-width:760px){.af-autor.cr-autor.com-foto{grid-template-columns:118px minmax(0,1fr)!important;gap:16px!important}.cr-autor .af-av.af-foto{width:118px!important}.cr-autor .af-cargo{letter-spacing:.06em}}
"""
def rosto(s):
    """regras que evitam cartão, placa ou moldura em cima do rosto (as mesmas que zeraram a GDP)"""
    if 'skill 1 · nada em cima do rosto' in s: return s
    k = s.rfind('</style>', 0, s.find('</head>'))
    return s[:k] + ROSTO_CSS + s[k:]

def atras_de_texto(s):
    """índices dos espaços de foto que ficam ATRÁS de texto (cartões): ali não entra o retrato do cliente, entram as iniciais"""
    idx = []
    for i, m in enumerate(re.finditer(r'data:image/(?:webp|jpeg|png);base64,[A-Za-z0-9+/=]+', s)):
        pre = re.sub(r'base64,[A-Za-z0-9+/=]+', '', s[max(0, m.start() - 900):m.start()])
        pre = pre[:pre.rfind('<img')] if '<img' in pre else pre
        if re.search(r'class="et-foto">\s*$', pre) or re.search(r'<a class="cn"[^>]*>\s*$', pre): idx.append(i)
    return idx

def seo(s, C):
    """título de 30 a 60 e descrição de 120 a 160 em toda página, sem inventar: corta o excesso do título e completa a descrição
    com o que é fato (onde atende, nome do escritório, WhatsApp)."""
    marca = C['marca']; cid = None if C.get('sem_endereco') else C.get('cidade')
    frases = (['Atendimento presencial em %s e on-line.' % cid] if cid else ['Atendimento on-line.']) + ['Fale com o escritório pelo WhatsApp.', 'Conversa reservada, com horário marcado.', 'Orientação em linguagem simples.', marca + '.']
    vistos_t, vistos_d, cont = set(), set(), [0, 0]
    H1 = {}
    for m in re.finditer(r'<section class="pg"[^>]*data-rota="([^"]*)"[^>]*>', s):
        h = re.search(r'<h1[^>]*>(.*?)</h1>', s[m.end():m.end() + 80000], flags=re.S)
        if h: H1[m.group(1)] = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h.group(1)))).strip()
    def um(m):
        tag = m.group(0)
        mt = re.search(r'data-title="([^"]*)"', tag); md = re.search(r'data-desc="([^"]*)"', tag); rota = re.search(r'data-rota="([^"]*)"', tag).group(1)
        if mt:
            ti = html.unescape(mt.group(1)); t0 = ti
            while len(ti) > 60:
                if ' | ' in ti:
                    cab, rab = ti.rsplit(' | ', 1)
                    ped = re.split(r',\s+|\s+e\s+', rab)
                    ti = (cab + ' | ' + ', '.join(ped[:-1])) if len(ped) > 1 else cab
                elif ': ' in ti: ti = ti.split(': ', 1)[0]
                else: ti = ti[:60].rsplit(' ', 1)[0]
            for extra in ([cid] if cid else []) + [marca]:
                if len(ti) < 30 and extra not in ti and len(ti) + len(extra) + 3 <= 60: ti = '%s | %s' % (ti, extra)
            for extra in ('Advogado', 'Advocacia', 'Atendimento on-line'):   # 31/dez: nome do escritório comprido não cabia e o título ficava com menos de 30 letras
                if len(ti) < 30 and extra.lower() not in ti.lower() and len(ti) + len(extra) + 3 <= 60: ti = '%s | %s' % (ti, extra)
            if ti in vistos_t:                                   # título repetido: usa o H1 da própria página
                h = H1.get(rota, '')
                h = h if len(h) <= 60 else h[:60].rsplit(' ', 1)[0]
                ti = ('%s | %s' % (h, marca)) if h and len(h) + len(marca) + 3 <= 60 else (h or ti)
                if ti in vistos_t: ti = ('%s | %s' % (ti, marca))[:60]
            vistos_t.add(ti)
            if ti != t0: tag = tag.replace(mt.group(0), 'data-title="%s"' % html.escape(ti)); cont[0] += 1
        if md:
            de = html.unescape(md.group(1)); d0 = de
            for f in frases:
                if len(de) >= 120: break
                if f not in de and not (f.startswith('Atendimento') and re.search(r'(?i)presencial|on-line', de)) and len(de) + 1 + len(f) <= 160: de = de.rstrip() + ('' if de.rstrip().endswith(('.', '!', '?')) else '.') + ' ' + f
            if len(de) > 160:
                de = de[:159].rsplit(' ', 1)[0].rstrip(',;: ')
                # não termina em palavra solta ("Presencial e.", "em São Paulo ou."): tira as palavras de ligação do fim (auditoria da versão no ar, 29/dez)
                while re.search(r'\s(a|o|as|os|de|do|da|dos|das|e|em|no|na|nos|nas|para|por|com|que|onde|ao|à|às|aos|ou|um|uma|pelo|pela|pelos|pelas|sem|sobre|se|como|mas|nem|seu|sua|seus|suas|quando|até|entre)$', de, re.I): de = de.rsplit(' ', 1)[0].rstrip(',;: ')
                de += '.'
            vistos_d.add(de)
            if de != d0: tag = tag.replace(md.group(0), 'data-desc="%s"' % html.escape(de)); cont[1] += 1
        return tag
    s = re.sub(r'<section class="pg"[^>]*data-rota="[^"]*"[^>]*>', um, s)
    ini = re.search(r'<section class="pg"[^>]*data-rota=""[^>]*>', s)   # cabeçalho igual ao da página inicial
    if ini:
        mt = re.search(r'data-title="([^"]*)"', ini.group(0)); md = re.search(r'data-desc="([^"]*)"', ini.group(0))
        if mt: s = re.sub(r'<title>[^<]*</title>', lambda m: '<title>%s</title>' % mt.group(1), s, count=1)
        if md: s = re.sub(r'(<meta content=")[^"]*(" name="description")', lambda m: m.group(1) + md.group(1) + m.group(2), s, count=1)
    return s, cont[0], cont[1]

def fotos(s):
    """troca as fotos dos modelos já reprovadas na folha do Chrome (dados/trocas-de-fotos.json) e tira do código
    as fotos de ferramentas que este site não tem"""
    import os
    arq = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dados', 'trocas-de-fotos.json')
    T = {k: v for k, v in json.load(open(arq, encoding='utf8')).items() if not k.startswith('_')}
    n = 0
    for velho, v in T.items():
        if 'photo-' + velho not in s: continue
        c = s.count('photo-' + velho); n += c
        # a foto reprovada sai sempre, mesmo se a nova já aparece no site (a foto repetida na mesma página é trocada depois, no compor)
        s = s.replace('photo-' + velho, 'photo-' + v['por'])
        s = re.sub(r'<img\b[^>]*photo-%s[^>]*>' % re.escape(v['por']), lambda m: re.sub(r'alt="[^"]+"', 'alt="%s"' % v['alt'], m.group(0), count=1), s)
    m = re.search(r'const FOTO_F = \{(.*?)\};', s, flags=re.S); tirou = 0
    md = re.search(r'<script id="dados" type="application/json">(.*?)</script>', s, flags=re.S)
    if m and md:
        try:
            tem = set(x.get('s') for x in json.loads(md.group(1)).get('ferr', []))
            pares = re.findall(r"'([^']+)'\s*:\s*'([^']+)'", m.group(1))
            fica = [(k, v) for k, v in pares if k in tem]
            if pares and len(fica) < len(pares) and (tem or not fica):
                tirou = len(pares) - len(fica)
                s = s[:m.start()] + 'const FOTO_F = { ' + ', '.join("'%s': '%s'" % kv for kv in fica) + ' };' + s[m.end():]
        except Exception: pass
    return s, n, tirou

if __name__ == '__main__':
    E = json.load(open(sys.argv[1], encoding='utf8')); C = json.load(open(sys.argv[2], encoding='utf8'))
    s = open(sys.argv[3], encoding='utf8').read()
    s, feito = aplica(s, E, C)
    open(sys.argv[3], 'w', encoding='utf8').write(s)
    for f in feito: print('EXTRA', f)
