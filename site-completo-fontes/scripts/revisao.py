#!/usr/bin/env python3
"""Revisão de texto obrigatória do site fechado: ortografia, concordância, crase, acentuação e palavra certa no lugar errado
("esta"/"está", "pais"/"país"), que o dicionário sozinho não pega.

Como funciona:
1. A segunda passada (fazer.py) deixa o texto inteiro do site, página por página, em <saida>/escrita/textos-do-site.txt
   e a lista do dicionário em <saida>/escrita/escrita.txt. Sem revisão, o resumo fica com PONTO ABERTO.
2. Eu leio o texto todo e gravo <saida>/textos/revisao.json:
     {"trocas": [["trecho errado", "trecho certo"], ...],      <- trecho com contexto (2+ palavras), igual ao do site
      "aceitar": ["palavra", ...]}                              <- palavra certa que o dicionário não conhece (nome, termo jurídico)
   Sem erro nenhum: {"trocas": [], "aceitar": [...]} - a revisão vale do mesmo jeito (fica registrado que foi lido).
3. python3 revisao.py aplicar <saida>
   aplica as trocas no site (index.html e site-no-ar), confere a escrita de novo, refaz os zips, atualiza o resumo
   e, se não sobrar ponto aberto, publica a prévia (quando a segunda passada foi com --previa). Leva menos de 1 minuto.
As trocas ficam gravadas: se o site for montado de novo, o fazer.py aplica de novo sozinho.
"""
import glob, hashlib, json, os, re, subprocess, sys, zipfile, html as H
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)


def le(S):
    try: return json.load(open(f'{S}/textos/revisao.json', encoding='utf-8'))
    except Exception: return None


def hash_texto(S):
    try: return hashlib.sha1(open(f'{S}/escrita/textos-do-site.txt', encoding='utf-8').read().encode()).hexdigest()[:16]
    except Exception: return ''


def _rx(trecho):
    """o trecho no texto: em qualquer forma (normal ou com &amp; / &quot;), sem pegar pedaço de outra palavra"""
    formas = {trecho, H.escape(trecho, quote=False), H.escape(trecho, quote=True)}
    alts = '|'.join(re.escape(f) for f in sorted(formas, key=len, reverse=True))
    return re.compile(r'(?<![\w-])(?:' + alts + r')(?![\w-])')


def aplica_trocas(t, trocas):
    """aplica as trocas no HTML (texto, atributos, dados estruturados e dados das páginas); devolve (html, [(trecho, vezes)])"""
    rel = []
    for par in trocas or []:
        if not (isinstance(par, (list, tuple)) and len(par) == 2): continue
        errado, certo = par[0], par[1]
        if not errado or errado == certo or len(errado) < 3: rel.append((errado, 0)); continue
        n = [0]
        def troca(m):
            n[0] += 1; v = m.group(0)
            return H.escape(certo, quote=('&quot;' in v)) if v != errado else certo
        # fora de base64 e de endereços: só texto
        partes = re.split(r'(data:[a-z/+-]+;base64,[A-Za-z0-9+/=]+|https?://[^\s"\'<>]+)', t)
        rx = _rx(errado)
        partes = [p if i % 2 else rx.sub(troca, p) for i, p in enumerate(partes)]
        t = ''.join(partes)
        # dentro de JSON com acento escapado (\u00e1)
        ej = json.dumps(errado)[1:-1]
        if ej != errado and ej in t: n[0] += t.count(ej); t = t.replace(ej, json.dumps(certo)[1:-1])
        rel.append((errado, n[0]))
    return t, rel


def estado(S, exige=True):
    """(ok, linha para o resumo)"""
    R = le(S)
    if R is None:
        return (not exige), (f'PENDENTE: ler {S}/escrita/textos-do-site.txt (o site inteiro) e {S}/escrita/escrita.txt (dicionário), gravar {S}/textos/revisao.json e rodar: python3 {AQUI}/revisao.py aplicar {S}')
    h = hash_texto(S)
    if R.get('lido') and R['lido'] == h:
        return True, f'OK: texto inteiro lido; {len(R.get("trocas") or [])} correções aplicadas; {len(R.get("aceitar") or [])} palavras certas aceitas'
    if not R.get('lido'):
        return (not exige), f'revisao.json gravado e ainda não aplicado: python3 {AQUI}/revisao.py aplicar {S}'
    return (not exige), f'o texto do site mudou depois da revisão: ler de novo {S}/escrita/textos-do-site.txt, ajustar revisao.json e aplicar'


def aplicar(S):
    R = le(S)
    if R is None: print(f'falta {S}/textos/revisao.json'); sys.exit(1)
    arqs = [f'{S}/index.html'] + sorted(glob.glob(f'{S}/site-no-ar/*.html'))
    tot = {}
    for f in arqs:
        if not os.path.exists(f): continue
        t = open(f, encoding='utf-8').read(); t2, rel = aplica_trocas(t, R.get('trocas'))
        for e, n in rel: tot[e] = tot.get(e, 0) + n
        if t2 != t: open(f, 'w', encoding='utf-8').write(t2)
    nao = [e for e, n in tot.items() if n == 0]
    print(f'trocas aplicadas: {sum(1 for n in tot.values() if n)} de {len(tot)}' + (f' | NÃO ACHADAS (conferir o trecho exato): {nao}' if nao else ''))
    # escrita de novo (com as palavras aceitas)
    py = [sys.executable, '-W', 'ignore']
    ac = ','.join(R.get('aceitar') or [])
    r = subprocess.run(py + [f'{RAIZ}/etapa1/scripts/escrita.py', f'{S}/index.html', '--saida', f'{S}/escrita'] + (['--aceitar', ac] if ac else []), capture_output=True, text=True, timeout=300)
    out = r.stdout + r.stderr
    graves = [l.strip() for l in out.splitlines() if re.search(r'palavra repetida|espaço antes|dois espaços|marca que sobrou|lorem|dado diferente|divergente|fora do dicionário|gramática', l, re.I) and not re.search(r'\b0\b', l[:40])]
    R['lido'] = hash_texto(S); json.dump(R, open(f'{S}/textos/revisao.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('escrita: ' + ('OK' if not graves else 'AINDA FALTA: ' + ' | '.join(graves[:8])))
    # conferência 9 e resumo
    try:
        conf = json.load(open(f'{S}/conferencia.json', encoding='utf-8')); its = conf if isinstance(conf, list) else conf.get('itens', [])
        for it in its:
            if it.get('n') == 9:
                it['estado'] = 'ok' if not graves else 'falha'
                it['detalhe'] = 'sem erro de escrita (dicionário, gramática e pontuação), texto inteiro revisado' if not graves else '; '.join(graves[:5])
        json.dump(conf, open(f'{S}/conferencia.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    except Exception: its = []
    ok_rev, linha = estado(S)
    est = {}
    try: est = json.load(open(f'{S}/trabalho/estado.json', encoding='utf-8'))
    except Exception: pass
    import diretor   # o site só fecha com a nota do diretor de arte (scripts/diretor.py)
    d_ok, d_l = (True, 'não se aplica') if os.environ.get('SITE_BATERIA') else diretor.ok(S)
    sem_ponto = bool(est.get('outros_ok')) and ok_rev and not graves and d_ok
    try:
        res = open(f'{S}/resumo.md', encoding='utf-8').read()
        res = re.sub(r'(- )(OK|FALHOU|NÃO CONFERIDO)( 9\. Escrita: )[^\n]*', lambda m: m.group(1) + ('OK' if not graves else 'FALHOU') + m.group(3) + (next((i['detalhe'] for i in its if i.get('n') == 9), '')), res)
        res = re.sub(r'## Revisão de texto: [^\n]*', '## Revisão de texto: ' + ('OK' if ok_rev else 'PENDENTE'), res)
        res = re.sub(r'## Diretor de arte[^\n]*\n- [^\n]*', lambda m: '## Diretor de arte: ' + ('OK' if d_ok else 'ABERTO') + '\n- ' + d_l, res)
        res = re.sub(r'(## Revisão de texto: [^\n]*\n)- [^\n]*', lambda m: m.group(1) + '- ' + linha, res)
        res = re.sub(r'(?m)^(SEM PONTO ABERTO|PONTO ABERTO: corrigir antes de entregar)$', 'SEM PONTO ABERTO' if sem_ponto else 'PONTO ABERTO: corrigir antes de entregar', res)
        if '## Revisão de texto' not in res: res = res.replace('## Conferências no site final', '## Revisão de texto: ' + ('OK' if ok_rev else 'PENDENTE') + '\n- ' + linha + '\n\n## Conferências no site final', 1)
        open(f'{S}/resumo.md', 'w', encoding='utf-8').write(res)
    except Exception as e: print('resumo:', e)
    if sem_ponto:   # site fechado: entra na memória dos sites (vale entre conversas)
        try:
            import memoria; print('Memória dos sites:', memoria.fecha(S))
        except Exception as e: print('memória:', e)
    # zips
    for z in glob.glob(f'{S}/Site - *.zip'):
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz: zz.write(f'{S}/index.html', 'index.html')
    for z in glob.glob(f'{S}/* - site no ar com SEO.zip'):
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz:
            for raiz, _, fs in os.walk(f'{S}/site-no-ar'):   # igual ao no_ar.py (inclusive .htaccess)
                for fn in fs: zz.write(os.path.join(raiz, fn), os.path.relpath(os.path.join(raiz, fn), f'{S}/site-no-ar'))
    print('zips refeitos')
    # prévia
    slug = est.get('previa')
    if slug and sem_ponto:
        REPO = '/home/claude/previas'
        if os.path.isdir(f'{REPO}/.git'):
            os.makedirs(f'{REPO}/{slug}', exist_ok=True)
            import shutil; shutil.copy(f'{S}/index.html', f'{REPO}/{slug}/index.html')
            subprocess.run(['git', '-C', REPO, 'add', slug], capture_output=True)
            c = subprocess.run(['git', '-C', REPO, 'commit', '-m', f'prévia revisada: {slug}'], capture_output=True, text=True)
            p = subprocess.run(['git', '-C', REPO, 'push', '-q'], capture_output=True, text=True, timeout=180)
            lin = 'prévia: ' + ('no ar (revisada)' if p.returncode == 0 else 'não publicou: ' + p.stderr[-200:]) + f' - https://eliel2439-lang.github.io/previas/{slug}/ (abrir no Chrome e conferir antes de mandar)'
            print(lin)
            try: open(f'{S}/resumo.md', 'a', encoding='utf-8').write('\n## Prévia\n- ' + lin + '\n')
            except Exception: pass
    print('Revisão: ' + linha)
    print('SEM PONTO ABERTO' if sem_ponto else 'PONTO ABERTO: corrigir antes de entregar (ver resumo.md)')


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'aplicar': aplicar(sys.argv[2].rstrip('/'))
    elif len(sys.argv) >= 3 and sys.argv[1] == 'estado': print(estado(sys.argv[2].rstrip('/')))
    else: print(__doc__)
