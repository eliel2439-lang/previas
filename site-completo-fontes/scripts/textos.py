#!/usr/bin/env python3
"""Reescrita dos textos por cliente (para clientes da mesma área não terem o mesmo texto no Google).
  python3 scripts/textos.py extrair MODELO.json SAIDA.json
      -> lista dos textos mais vistos (lead e pontos das páginas, títulos e primeiro parágrafo dos blocos, perguntas e respostas,
         títulos das situações), cada um com id, texto, tipo e o que não pode mudar.
  python3 scripts/textos.py aplicar MODELO.json REESCRITO.json MODELO-NOVO.json
      -> REESCRITO.json = {"id": "texto novo", ...}. Cada texto passa por: mesmos números, leis e nomes próprios do original;
         tamanho parecido; escrito de outro jeito de verdade (no máximo metade dos trechos de 3 palavras iguais); nada proibido
         pela OAB; sem aspas nem marcação. O que não passa fica com o texto do modelo e sai no relatório.
Sai com código 1 se menos de 85% dos textos forem aplicados."""
import sys, json, re, copy, os
# 28/dez/2026 (estudo da Taste Skill, copy-tells): palavra ou frase de enchimento que denuncia texto de IA não entra na reescrita
CHAVAO = re.compile(r'(?<![\wÀ-ÿ])(compromisso com (a |o )?(excel[êe]ncia|resultado|qualidade|[ée]tica)|atua[çc][ãa]o pautada|pautad[oa]s? (na|pela|em) [ée]tica|[ée]tica e transpar[êe]ncia|transpar[êe]ncia e [ée]tica|solu[çc][õo]es jur[íi]dicas|atendimento (personalizado|diferenciado|de qualidade)|equipe (altamente )?qualificada|profissionais (altamente )?(qualificados|capacitados)|ampla experi[êe]ncia|vasta experi[êe]ncia|seus direitos garantidos|defesa dos seus (direitos e )?interesses|inovador\w*|revolucion\w+|de ponta|de excel[êe]ncia|refer[êe]ncia no mercado|solu[çc][õo]es? (sob medida|personalizadas?|completas?|inteligentes?)|sob medida|muito mais (que|do que)|n[ãa]o [ée] apenas|'
                    r'no mundo de hoje|nos dias de hoje|na palma da m[ãa]o|em poucos cliques|descomplic\w+|sem complica[çc][ãa]o|potencializ\w+|alavanc\w+|impec[áa]ve(l|is)|incompar[áa]ve(l|is)|(sua|nessa|nesta|essa) jornada|ecossistema|'
                    r'atendimento humanizado|de forma humanizada|seja qual for|conte conosco|diferenciad[oa]s?|alto padr[ãa]o)(?![\wÀ-ÿ])', re.I)
PROIB = re.compile(r'garant\w* (de |o )?(resultado|êxito|sucesso|vitória)|causas? ganhas?|100 ?%|sucesso garantido|melhor(es)? advogad|o mais (experiente|competente)|'
                   r'honorários? (a partir|de r\$)|r\$ ?\d|consulta grátis|gratuit|imperdível|promoção|resolvemos (tudo|seu problema)|ganhe (sua|a) causa|líder', re.I)
COMUNS = set('A O As Os E É De Da Do Das Dos Em No Na Nos Nas Para Por Com Sem Se Seu Sua Quando Como Onde Que Quem Antes Depois Cada Nesta Neste Esta Este Isso Essa Esse Também Mas Ou Um Uma Sim Não Já Até Ao Aos Pela Pelo Entre Sobre Todo Toda'.split())
def plano(t): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t or '')).strip()
def itens(M):
    out = []
    def ad(i, t, tipo):
        t = plano(t); n = len(t.split())
        if not t or n < {'ponto': 6, 'titulo': 3, 'situacao': 3}.get(tipo, 2): return
        if re.search(r'\bCEP\b|\bR\.\s|\bRua\b|\bAv\.|Olá!|^Agora:|Copiar$|\d{1,2}h às \d{1,2}h', t): return   # endereço, horário e mensagem pronta não mudam
        par = next((x for x in out if x['texto'] == t and ':'.join(x['id'].split(':')[:4]) == ':'.join(i.split(':')[:4])), None)
        if par: par.setdefault('junto', []).append(i); return     # mesmo texto no mesmo bloco (parágrafo e html): reescreve uma vez
        out.append({'id': i, 'tipo': tipo, 'texto': t})
    for pi, p in enumerate(M['paginas']):
        if p.get('tipo') in ('legal', '404') or p.get('gerada'): continue   # página gerada com os dados do cliente (cidades em volta): não vem do modelo
        ad(f'p:{pi}:h1', p.get('h1'), 'titulo'); ad(f'p:{pi}:title', p.get('title'), 'seo'); ad(f'p:{pi}:desc', p.get('desc'), 'descricao')
        ad(f'p:{pi}:lead', p.get('lead'), 'lead')
        for k, x in enumerate(p.get('pontos') or []): ad(f'p:{pi}:pontos:{k}', x, 'ponto')
        for bi, b in enumerate(p['blocos']):
            if b.get('cliente'): continue   # texto escrito pelo próprio cliente: fica como ele escreveu
            if b.get('h2'): ad(f'p:{pi}:b:{bi}:h2', b['h2'], 'titulo')
            if b.get('ps'): ad(f'p:{pi}:b:{bi}:ps:0', b['ps'][0], 'paragrafo')
            m = re.search(r'<p>([^<]{60,})</p>', b.get('html') or '')
            if m and b.get('k') in ('texto', 'fim'): ad(f'p:{pi}:b:{bi}:htmlp', m.group(1), 'paragrafo')
            if b.get('k') == 'cartoes':   # cartões do que a área atende (vêm do modelo da área)
                for ci, it in enumerate(b.get('itens') or []):
                    if isinstance(it, dict) and it.get('d') and not any(it['d'] == (a.get('lead') or '') for a in M.get('areas') or []): ad(f'p:{pi}:b:{bi}:it:{ci}', it['d'], 'paragrafo')
    h = M.get('home') or {}
    ad('home:h1', h.get('h1'), 'titulo'); ad('home:title', h.get('title'), 'seo'); ad('home:desc', h.get('desc'), 'descricao')
    ad('home:lead', h.get('lead'), 'lead')
    if M.get('assuntos_h2'): ad('assuntos_h2', M['assuntos_h2'], 'titulo')
    X = M.get('estrutura') or {}
    faq_aparece = (not X.get('home') or 'faq' in X['home']) or any(b.get('k') == 'faq' for p in M['paginas'] if p.get('tipo') != 'legal' and not p.get('gerada') for b in p['blocos'])
    for k, q in enumerate(M.get('faq') or [] if faq_aparece else []):   # perguntas que não aparecem no site não precisam de reescrita
        ad(f'faq:{k}:q', q.get('q'), 'pergunta'); ad(f'faq:{k}:a', q.get('a'), 'resposta')
    for k, x in enumerate(M.get('situacoes') or []): ad(f'sit:{k}:titulo', x.get('titulo'), 'situacao')
    global NOMES, FORA; NOMES = nomes(M); FORA = fora(M)
    for it in out: it['manter'] = sorted(fixos(it['texto']))
    return out
NOMES = set(); FORA = None
def fora(M):
    """áreas do modelo que o cliente não atende (estrutura.py): não ficam no 'manter' e não podem aparecer no texto novo"""
    X = M.get('estrutura') or {}; rem = X.get('removidas') or []; ter = X.get('removidas_termos') or []
    import unicodedata
    def n(t): return unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    _PF = {'trabalhista': 'trabalhist|justica do trabalho|rescis|horas? extras?', 'tributario': '(?<!at)tribut', 'consumidor': 'consumid'}   # igual ao estrutura.py: 'trabalh' acusava "incapaz para o trabalho"
    pd = [_PF.get(n(x), re.escape(n(x)[:7])) for x in rem] + [r'\b' + re.escape(x.lower()) + r'\b' for x in ter]
    return re.compile('|'.join(pd), re.I) if pd else None
def sem_acento(t):
    import unicodedata; return unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
def nomes(M):
    """nomes próprios do cliente: escritório, pessoa, cidades, bairro, áreas e siglas"""
    c = M.get('cli') or {}; v = [c.get(k) or '' for k in ('nome', 'pessoa', 'curta', 'cidade', 'bairro', 'uf')] + list(c.get('cidades') or [])
    v += [a.get('nome') or a.get('titulo') or '' for a in (M.get('areas') or []) if isinstance(a, dict)] + [x.get('nome', '') for x in (M.get('cidades') or []) if isinstance(x, dict)]
    out = set()
    for x in v:
        for w in re.findall(r'[A-ZÀ-Ú][\wÀ-ÿ]+', x):
            if w not in COMUNS and len(w) > 1: out.add(w)
    return out
def fixos(t):
    """o que tem que continuar igual: números, leis e siglas, e os nomes próprios do cliente (escritório, pessoa, cidades, áreas)"""
    f = set(re.findall(r'\d[\d.,/º°ª-]*\d|\d', t))
    f |= set(m.group(0) for m in re.finditer(r'\b(?:Lei|Código|CPC|CLT|STJ|STF|INSS|OAB|CDC|IPTU|Constituição|[A-Z]{2,6})\b', t))
    f |= {w for w in re.findall(r'[A-ZÀ-Ú][\wÀ-ÿ]+', t) if w in NOMES}
    if FORA: f = {x for x in f if not FORA.search(sem_acento(x))}
    return f
MUDA = False   # cliente pediu pouco texto: pode encurtar à vontade
def tri(t): w = re.findall(r'\w+', t.lower()); return {tuple(w[i:i + 3]) for i in range(len(w) - 2)}
def valida(orig, novo, tipo):
    if not isinstance(novo, str) or not novo.strip(): return 'vazio'
    n = novo.strip()
    if re.search(r'[<>*_#`]|^["“”\']|["“”\']$', n): return 'marcação ou aspas'
    falta = [x for x in fixos(orig) if x not in n and not (x in NOMES and x.lower() in n.lower())]   # nome do cliente pode virar minúscula (Advogado → advogado)
    if falta: return 'perdeu ' + ', '.join(falta[:4])
    lo, ln = len(orig), len(n)
    if FORA and FORA.search(sem_acento(n)): return 'fala de área que o cliente não atende'
    if tipo == 'seo' and ln > 62: return f'título do Google longo ({ln}, máximo 60)'
    if re.search(r'(?:^|\s)(a|o|as|os|de|do|da|dos|das|e|em|no|na|nos|nas|para|por|com|que|onde|ao|à|ou)\.\s*$', n, re.I) and tipo != 'pergunta': return 'frase cortada: termina em palavra solta'
    if tipo == 'descricao' and not (110 <= ln <= 165): return f'descrição do Google com {ln} letras (entre 120 e 160)'
    if tipo in ('titulo', 'situacao', 'pergunta') and ln > max(80, lo * 1.35): return 'título longo demais'
    if tipo in ('seo', 'descricao'): pass
    elif not (lo * .55 <= ln <= lo * 1.5 + 12) and not (MUDA and ln < lo): return f'tamanho {ln} (original {lo})'
    if PROIB.search(n) and not PROIB.search(orig): return 'expressão proibida pela OAB'
    m_ = CHAVAO.search(n)
    if m_ and not CHAVAO.search(orig): return f'chavão com cara de IA: "{m_.group(0)}" (diga o fato no lugar do adjetivo)'
    try:   # frase de texto pronto (cara de IA) e erro de gramática que não depende de contexto: as mesmas regras da conferência de escrita
        import importlib.util as _iu
        if not hasattr(valida, '_esc'):
            _sp = _iu.spec_from_file_location('escrita', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'etapa1', 'scripts', 'escrita.py'))
            valida._esc = _iu.module_from_spec(_sp); _sp.loader.exec_module(valida._esc)
        for _rx in valida._esc.CLICHES:
            m = re.search(_rx, n, re.I)
            if m and not re.search(_rx, orig, re.I): return f'frase de texto pronto: "{m.group(0)}"'
        for _rx, _msg in valida._esc.GRAMATICA:
            m = re.search(_rx, n)
            if m: return f'erro de gramática ({_msg}): "{m.group(0)}"'
    except Exception: pass
    a, b = tri(orig), tri(n)
    if tipo not in ('titulo', 'situacao', 'pergunta', 'seo', 'descricao') and len(orig.split()) >= 10 and len(a & b) / max(1, len(a)) > .5: return 'quase igual ao modelo'
    if tipo in ('pergunta',) and not n.endswith('?'): return 'pergunta sem ponto de interrogação'
    return ''
def aplica(M, i, novo):
    pr = i.split(':')
    if pr[0] == 'home': M['home'][pr[1]] = novo; return
    if pr[0] == 'assuntos_h2': M['assuntos_h2'] = novo; return
    if pr[0] == 'faq': M['faq'][int(pr[1])][pr[2]] = novo; return
    if pr[0] == 'sit': M['situacoes'][int(pr[1])]['titulo'] = novo; return
    p = M['paginas'][int(pr[1])]
    if pr[2] in ('h1', 'title', 'desc'): p[pr[2]] = novo
    if pr[2] == 'lead':
        for a in M.get('areas') or []:   # o resumo da área (quadros da página inicial) acompanha o da página dela
            if a.get('rota') == p['rota']: a['lead'] = novo
        for a in M.get('assuntos') or []:
            if a.get('rota') == p['rota']: a['lead'] = novo; a['d'] = novo
    if pr[2] == 'lead': p['lead'] = novo
    elif pr[2] == 'pontos': p['pontos'][int(pr[3])] = novo
    elif pr[2] == 'b':
        b = p['blocos'][int(pr[3])]
        if pr[4] == 'h2':
            if b.get('html'): b['html'] = b['html'].replace(b['h2'].strip(), novo, 1)
            b['h2'] = novo
        elif pr[4] == 'ps': b['ps'][0] = novo
        elif pr[4] == 'it': b['itens'][int(pr[5])]['d'] = novo
        elif pr[4] == 'htmlp':
            m = re.search(r'<p>([^<]{60,})</p>', b['html']); b['html'] = b['html'][:m.start(1)] + novo + b['html'][m.end(1):]
if __name__ == '__main__':
    if len(sys.argv) < 4 or sys.argv[1] not in ('extrair', 'aplicar'): print(__doc__); sys.exit(2)
    M = json.load(open(sys.argv[2], encoding='utf-8'))
    if sys.argv[1] == 'extrair':
        its = itens(M)
        try:   # versões já aprovadas para outros clientes (banco de textos no kit): ponto de partida, nunca cópia
            sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import banco_textos as BT
            BB = BT.carrega(); nb = 0
            for x in its:
                v = BT.versoes(x, M.get('cli') or {}, BB)
                if v: x['banco'] = v; nb += 1
            if nb: print(f'banco de textos: {nb} textos já têm versões aprovadas de outros clientes (campo "banco"): ajustar, sem copiar')
        except Exception as e: print('banco de textos:', e)
        json.dump(its, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'{len(its)} textos ({sum(len(x["texto"].split()) for x in its)} palavras) em {sys.argv[3]}'); sys.exit(0)
    R = json.load(open(sys.argv[3], encoding='utf-8')); its = {x['id']: x for x in itens(M)}; mantidos = 0
    try:
        sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import banco_textos as BT; _BB = BT.carrega()
        BANCO_V = lambda x: BT.versoes(x, M.get('cli') or {}, _BB, n=12)
    except Exception: BANCO_V = lambda x: []
    MUDA = (M.get('estrutura') or {}).get('texto') == 'pouco'
    N = copy.deepcopy(M); ok, ruins = 0, []
    for i, x in its.items():
        if i not in R: ruins.append((i, 'não reescrito')); continue
        if R[i].strip() == x['texto'] and x['tipo'] in ('titulo', 'situacao', 'pergunta', 'seo') and not (FORA and FORA.search(sem_acento(x['texto']))): ok += 1; mantidos += 1; continue   # título curto mantido de propósito
        motivo = valida(x['texto'], R[i], x['tipo'])
        if not motivo and x['tipo'] not in ('titulo', 'situacao', 'pergunta', 'seo') and len(x['texto'].split()) >= 10:
            for v in BANCO_V(x):   # igual a texto aprovado para outro cliente: o Google veria texto repetido
                if len(tri(v) & tri(R[i])) / max(1, len(tri(v))) > .5: motivo = 'quase igual a texto de outro cliente (banco de textos)'; break
        if motivo: ruins.append((i, motivo + ' | ' + x['texto'][:60])); continue
        for j in [i] + x.get('junto', []): aplica(N, j, R[i].strip())
        ok += 1
    # dados estruturados acompanham o título e a descrição novos de cada página
    trocas = [(its[i]['texto'], R[i].strip()) for i in its if its[i]['tipo'] in ('seo', 'descricao', 'titulo') and i in R and len(its[i]['texto']) > 25 and not any(i == r[0] for r in ruins)]
    def sinc(o):
        if isinstance(o, dict): return {k: sinc(v) for k, v in o.items()}
        if isinstance(o, list): return [sinc(v) for v in o]
        if isinstance(o, str):
            for a, b in trocas:
                if o.strip().rstrip('.') == a.strip().rstrip('.'): return b
        return o
    N['ld'] = sinc(N.get('ld') or {}); N['ld_site'] = sinc(N.get('ld_site') or [])
    json.dump(N, open(sys.argv[4], 'w', encoding='utf-8'), ensure_ascii=False)
    tx = ok / max(1, len(its)); print(f'reescrita: {ok} de {len(its)} textos aplicados ({tx:.0%}; {mantidos} títulos curtos mantidos de propósito)')
    for i, m in ruins[:40]: print(' -', i, m)
    sys.exit(0 if tx >= .85 else 1)
