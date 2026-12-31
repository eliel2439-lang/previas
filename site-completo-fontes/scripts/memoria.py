#!/usr/bin/env python3
"""memoria.py - memória dos sites já entregues, guardada no repositório (kit), para valer entre conversas.

Para que serve: o sorteio de peças só enxergava os sites feitos na mesma conversa (registro/usos.json recomeça
a cada conversa). Aqui fica a combinação de cada site FECHADO (peças, efeitos, estilo, fontes e cores), e a
medida de quanto um site novo parece com cada um deles.

uso:
  python3 memoria.py lista                 -> os sites na memória
  python3 memoria.py mede <pasta do site>  -> quanto esse site parece com cada um da memória
  python3 memoria.py fecha <pasta do site> -> grava (ou atualiza) o site na memória e envia ao repositório
  python3 memoria.py tira "<nome>"         -> tira um cliente da memória (site refeito do zero, teste gravado por engano)
O telefone é guardado só como código (hash), como no registro das prévias.
"""
import sys, os, json, hashlib, subprocess, time, colorsys

KIT = '/home/claude/kit'
ARQ = os.environ.get('SITE_MEMORIA') or f'{KIT}/sites-feitos/sites.json'   # SITE_MEMORIA=arquivo: memória de teste, sem repositório
LIMITE = 0.40          # 29/dez/2026: era 0.55 e o Eliel achou os sites de teste parecidos (principalmente a parte de baixo). Acima disso o site novo é "parecido demais" com um já entregue: o sorteio troca peças até baixar
PESOS = {'capa': 3, 'direcao': 2, 'topo': 2, 'sit': 2, 'areas': 2, 'prof': 2, 'marca': 1.5, 'rodape': 2, 'etapas': 2, 'onde': 2, 'cham': 2, 'par': 1.5, 'cor': 2}   # 29/dez: a parte de baixo (onde atende, chamada, rodapé) passou a pesar como as outras
FORA = {'cliente', 'id', 'data', 'parecido', 'sit_max', 'fundo_hex', 'destaque_hex'}


def peso(k): return PESOS.get(k, .5 if k.startswith('fx_') else 1)


def chave(cli):
    """código do cliente: hash do WhatsApp (ou do nome, sem número)."""
    return hashlib.md5(str(cli.get('wa') or cli.get('nome') or '').encode()).hexdigest()[:12]


def cor(tema):
    """a cor do site em uma palavra: fundo + família do destaque (12 fatias do círculo de cores)."""
    try:
        h = tema.get('destaque_hex', '').lstrip('#'); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        hh, ss, vv = colorsys.rgb_to_hsv(r, g, b); fam = 'neutro' if ss < .15 else str(int(hh * 12) % 12)
    except Exception: fam = '?'
    return f"{tema.get('fundo', '?')}/{fam}"


def carrega(puxa=False):
    if os.environ.get('SITE_BATERIA'): return []          # a bateria de testes não lê nem grava a memória
    if puxa and not os.environ.get('SITE_MEMORIA') and os.path.isdir(f'{KIT}/.git'):
        try: subprocess.run(['git', '-C', KIT, 'pull', '--ff-only', '-q', 'origin', 'kit'], capture_output=True, timeout=60)
        except Exception: pass
    try: return json.load(open(ARQ, encoding='utf-8'))
    except Exception: return []


def parecido(a, b):
    """0 a 1: parte (pelo peso de cada lugar) em que os dois sites usam a mesma coisa. Só conta o que os dois têm."""
    ks = [k for k in a if k in b and k not in FORA and isinstance(a[k], str) and isinstance(b[k], str)]
    tot = sum(peso(k) for k in ks)
    return (sum(peso(k) for k in ks if a[k] == b[k]) / tot) if tot else 0.0


def mais_parecido(E, lista):
    """(quanto, nome, lugares iguais por ordem de peso) do site da lista mais parecido com E."""
    melhor = (0.0, '', [])
    for u in lista:
        p = parecido(E, u)
        if p > melhor[0]:
            ig = sorted([k for k in E if k in u and k not in FORA and E[k] == u[k]], key=lambda k: -peso(k))
            melhor = (p, u.get('cliente', '?'), ig)
    return melhor


def fecha(S, envia=True):
    """grava o site fechado da pasta S na memória (troca a linha antiga do mesmo cliente) e envia ao repositório."""
    if os.environ.get('SITE_BATERIA'): return 'bateria: não grava'
    try:
        E = json.load(open(f'{S}/escolhas.json', encoding='utf-8')); M = json.load(open(f'{S}/trabalho/modelo.json', encoding='utf-8'))
        T = json.load(open(f'{S}/trabalho/tema.json', encoding='utf-8'))
    except Exception as e: return f'não gravou: {e}'
    import re as _re
    _teste = bool(_re.fullmatch(r'\d{2}90000\d{4}', _re.sub(r'\D', '', str(M['cli'].get('wa') or M['cli'].get('tel') or ''))[-11:]))   # 31/dez: site de teste também grava o DESENHO (template, capa, ordem, cores, fontes, efeitos, fotos); texto e dado dele nunca entram no banco de textos
    E = {k: v for k, v in E.items() if k not in ('parecido', 'analise_fx')}
    if _teste: E['teste'] = True
    E.update(id=chave(M['cli']), cliente=M['cli']['nome'], data=time.strftime('%Y-%m-%d'), cor=cor(T), fundo_hex=T.get('fundo_hex', ''), destaque_hex=T.get('destaque_hex', ''))
    L = [u for u in carrega(puxa=True) if u.get('id') != E['id']] + [E]
    os.makedirs(os.path.dirname(ARQ), exist_ok=True); json.dump(L, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not envia or os.environ.get('SITE_MEMORIA'): return f'gravado ({len(L)} sites na memória)'
    try:
        subprocess.run(['git', '-C', KIT, 'add', 'sites-feitos'], capture_output=True, timeout=60)
        r = subprocess.run(['git', '-C', KIT, 'commit', '-m', f'memória dos sites: {E["cliente"]}'], capture_output=True, text=True, timeout=60)
        if 'nothing to commit' in (r.stdout + r.stderr): return f'já estava na memória ({len(L)} sites)'
        r = subprocess.run(['git', '-C', KIT, 'push', 'origin', 'HEAD:kit'], capture_output=True, text=True, timeout=120)
        return f'gravado e enviado ({len(L)} sites na memória)' if r.returncode == 0 else 'gravado aqui, mas NÃO enviou ao repositório: ' + (r.stderr or r.stdout)[-160:]
    except Exception as e: return f'gravado aqui, mas NÃO enviou ao repositório: {e}'


def tira(nome):
    L = carrega(puxa=True); L2 = [u for u in L if u.get('cliente', '').lower() != nome.lower()]
    if len(L2) == len(L): return 'não achei esse cliente na memória'
    json.dump(L2, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    subprocess.run(['git', '-C', KIT, 'add', 'sites-feitos'], capture_output=True); subprocess.run(['git', '-C', KIT, 'commit', '-m', f'memória dos sites: tira {nome}'], capture_output=True)
    r = subprocess.run(['git', '-C', KIT, 'push', 'origin', 'HEAD:kit'], capture_output=True, text=True)
    return 'tirado' + ('' if r.returncode == 0 else ' (não enviou ao repositório)')


if __name__ == '__main__' and sys.argv[1:2] != ['preenche']:
    a = sys.argv[1:]
    if a[:1] == ['lista']:
        for u in carrega(puxa=True): print(u.get('data'), '|', u.get('cliente'), '|', u.get('direcao'), u.get('capa'), u.get('topo'), u.get('rodape'), u.get('marca') or '-', '|', u.get('cor'), u.get('par'))
    elif a[:1] == ['mede'] and len(a) > 1:
        E = json.load(open(f'{a[1]}/escolhas.json', encoding='utf-8'))
        for u in sorted(carrega(puxa=True), key=lambda u: -parecido(E, u)): print(f'{parecido(E, u) * 100:3.0f}%  {u.get("cliente")}')
    elif a[:1] == ['fecha'] and len(a) > 1: print(fecha(a[1]))
    elif a[:1] == ['tira'] and len(a) > 1: print(tira(a[1]))
    else: print(__doc__)


def preenche(pasta):
    """31/dez/2026: a memória estava vazia e a medida de "parecido" não comparava com nada. Lê as prévias que já existem (uma pasta por cliente, com index.html)
    e grava o DESENHO de cada uma: capa, direção, peças, efeitos, cor do destaque e do fundo e fotos. Nenhum texto e nenhum dado do cliente além do nome da pasta."""
    import re as _re, hashlib
    L = carrega(puxa=True); ids = {u.get('id') for u in L}; n = 0
    for d in sorted(os.listdir(pasta)):
        f = os.path.join(pasta, d, 'index.html')
        if not os.path.isfile(f): continue
        h = open(f, encoding='utf-8', errors='ignore').read(); h = _re.sub(r'data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]+', 'data:', h); i = 'previa-' + hashlib.md5(d.encode()).hexdigest()[:10]
        if i in ids: continue
        body = (_re.search(r'<body[^>]*class="([^"]*)"', h) or [None, ''])[1]; U = dict(id=i, cliente=d, origem='previa', data='')
        m = _re.search(r'(?:^| )dir-([a-z]+)', body); U['direcao'] = m.group(1) if m else ''
        m = _re.search(r'(?:^| )tpl-([a-z]+)', body); U['template'] = m.group(1) if m else ''
        for fx in _re.findall(r'(?:^| )(fx-[a-z]+-[a-z0-9]+)', body): U['fx_' + fx.split('-')[1]] = fx
        m = _re.search(r'<section[^>]*class="capa ([^"]*)"', h); U['capa'] = next((c for c in (m.group(1).split() if m else []) if c.startswith('c-') or c.startswith('tq-')), '')
        for slot, rx in (('sit', r'sec (s-[a-z]+)'), ('areas', r'sec (a-[a-z]+)'), ('etapas', r'sec (e-[a-z]+)'), ('prof', r'(p-[a-z]+)(?: |")'), ('onde', r'(o-[a-z]+)(?: |")'), ('cham', r'class="(?:sec )?(ch-[a-z]+)'), ('topo', r'class="topo (t-[a-z]+)'), ('rodape', r'class="rodape (r-[a-z]+)')):
            m = _re.search(rx, h); U[slot] = m.group(1) if m else ''
        m = _re.search(r'--ac:\s*(#[0-9A-Fa-f]{3,8})', h); U['destaque_hex'] = m.group(1) if m else ''
        m = _re.search(r'--bg:\s*(#[0-9A-Fa-f]{3,8})', h); U['fundo_hex'] = m.group(1) if m else ''
        U['cor'] = (U['destaque_hex'] + '/' + U['fundo_hex']).lower()
        U['fotos'] = list(dict.fromkeys(_re.findall(r'images\.unsplash\.com/(photo-[A-Za-z0-9_-]+)', h)))[:40]
        # prévia antiga (outro formato de classes): o desenho é lido pelo que existe nela: ordem das partes, cores e fontes da raiz
        secs = [c.split()[0] for c in _re.findall(r'<section[^>]*class="([^"]+)"', h) if c.split()[0] != 'pg'][:10]; U['ordem_previa'] = secs
        if not U['capa'] and secs: U['capa'] = secs[0]
        raiz = (_re.search(r':root\s*\{([^}]*)\}', h) or [None, ''])[1]; hexes = list(dict.fromkeys(x.upper() for x in _re.findall(r'#[0-9A-Fa-f]{6}\b', raiz)))[:5]; U['cores'] = hexes
        if not U['destaque_hex'] and hexes:
            def sat(x): r, g, b = (int(x[k:k + 2], 16) / 255 for k in (1, 3, 5)); return colorsys.rgb_to_hsv(r, g, b)[1] * (.3 + colorsys.rgb_to_hsv(r, g, b)[2])
            U['destaque_hex'] = max(hexes, key=sat); U['fundo_hex'] = U['fundo_hex'] or hexes[0]; U['cor'] = (U['destaque_hex'] + '/' + U['fundo_hex']).lower()
        U['fontes'] = list(dict.fromkeys(x.strip(' \'"') for x in _re.findall(r"@font-face\s*\{[^}]*font-family:\s*([^;}]+)", h)))[:4]
        if not (U['capa'] or U['destaque_hex'] or U['fotos']): continue
        L.append(U); n += 1
    os.makedirs(os.path.dirname(ARQ), exist_ok=True); json.dump(L, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return n, len(L)


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'preenche':
    print('prévias lidas e gravadas na memória: %d (total na memória: %d)' % preenche(sys.argv[2]))
