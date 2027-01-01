# -*- coding: utf-8 -*-
"""Confere os artigos escritos contra a pauta, as fichas e os artigos de outros sites. Nota de 0 a 100; fecha com a nota mínima e nenhuma trava.
uso: python3 scripts/conferir.py S [--fechar]     (--fechar grava no kit a impressão digital dos aprovados: é o que impede repetir em outro site)"""
import sys, os, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import escrita_ia
S = sys.argv[1]; FECHAR = '--fechar' in sys.argv; PT = le(os.path.join(S, 'pauta.json')); C = PT['cliente']; R = regras()
ESPECIAIS = ('em poucas palavras', 'perguntas rapidas', 'na pratica do escritorio')
def leis_do_texto(t):
    arts = set(re.findall(r'art(?:igo|s)?\.?\s*(\d[\d.]*(?:-[A-Z])?)', t, re.I))
    for m in re.finditer(r'arts\.\s*([\d., e-]+)', t): arts |= set(re.findall(r'\d[\d.]*\d', m.group(1)))
    leis = set(re.findall(r'Lei\s+(?:n[ºo.]*\s*)?(\d[\d.]*/\d{4})', t)) | set(re.findall(r'Resolu[çc][ãa]o\s+(?:CNJ\s+)?(?:n[ºo.]*\s*)?(\d+/\d{4})', t)) | set('Tema ' + x for x in re.findall(r'Tema\s+([\d.]+)', t))
    return {x.rstrip('.') for x in arts}, leis
def numeros(t): return {chave(f'{n} {u}') for n, u in re.findall(r'\b(\d+(?:\s*a\s*\d+)?)\s*(dias?|meses|m[êe]s|anos?|presta[çc][õo]es|horas?|%)', t)} | {chave(x + ' %') for x in re.findall(r'(\d+)%', t)}
def igual(a, b): return len(set(a) & set(b)) / len(set(a)) if a else 0
rel, feitos = [], {}
for A in PT['artigos']:
    p = os.path.join(S, A['arquivo']); item = dict(id=A['id'], travas=[], falhas=[], nota=0)
    if not os.path.exists(p): item['travas'].append('artigo não escrito'); rel.append(item); continue
    cab, B, corpo = le_artigo(p); D, F = fatos(A['area']); fs = [F[x['id']] for x in A['fatos']]
    txt = limpo(corpo); n = len(palavras(txt)); pts = dict(lei=25, google=20, unico=20, cliente=10, escrita=15, tamanho=10)
    def falha(g, v, m): pts[g] = max(0, pts[g] - v); item['falhas'].append(m)
    esp = lambda b: b['h2'] and chave(b['h2']) in ESPECIAIS
    hs = [b for b in B if b['h2'] and not esp(b)]; perg = [b for b in hs if b['h2'].endswith('?')]
    bloco = lambda nome: next((b for b in B if b['h2'] and chave(b['h2']) == nome), None)
    # 1. lei e fatos
    perm_t = ' '.join(x['lei'] + ' ' + x['t'] + ' ' + ' '.join(x['arts']) for x in fs); pa, pl = leis_do_texto(perm_t); pa |= {a for x in fs for a in x['arts']}
    ta, tl = leis_do_texto(txt)
    for x in sorted(ta - pa): item['travas'].append(f'cita o art. {x}, que não está nas fichas deste artigo')
    for x in sorted(tl - pl): item['travas'].append(f'cita {x}, que não está nas fichas deste artigo')
    pn = numeros(perm_t) | {chave(x) for f_ in fs for x in f_.get('nums', [])}
    for x in sorted(numeros(txt) - pn): item['travas'].append(f'número com unidade fora das fichas: {x}')
    usados = [x for x in fs if any(a in ta for a in x['arts'])]
    if len(usados) < max(3, len(fs) // 2): falha('lei', 10, f'usa {len(usados)} de {len(fs)} fatos da ficha (cada afirmação de lei cita o artigo)')
    if re.search(r'R\$\s*\d', txt): item['travas'].append('valor em reais no texto')
    # 2. estrutura para o Google e para as respostas com IA (resposta primeiro, texto fácil de entender)
    t, d = cab.get('titulo', ''), cab.get('descricao', ''); kb = [w for w in chave(A['busca']).split() if len(w) > 3]
    if not (30 <= len(t) <= 60): falha('google', 3, f'título com {len(t)} letras (de 30 a 60: acima disso a site-completo reprova o título da página)')
    if sum(w in chave(t) for w in kb) < max(1, len(kb) - 1): falha('google', 4, f'título sem as palavras da busca "{A["busca"]}"')
    if not (110 <= len(d) <= 160): falha('google', 2, f'descrição com {len(d)} letras (de 110 a 160)')
    if len(hs) < 6: falha('google', 4, f'{len(hs)} subtítulos (mínimo 6)')
    if hs and len(perg) / len(hs) < .6: falha('google', 2, f'{len(perg)} de {len(hs)} subtítulos são perguntas (mínimo 60%)')
    longos = [b['h2'] for b in hs if b['ps'] and len(palavras(b['ps'][0])) > 65]
    if longos: falha('google', 3, 'a resposta não vem primeiro (1º parágrafo com mais de 65 palavras) em: ' + '; '.join(longos[:3]))
    intro = ' '.join(B[0]['ps']) if not B[0]['h2'] else ''
    if not intro or sum(w in chave(intro) for w in kb) < max(1, len(kb) - 1): falha('google', 3, 'a abertura não responde à busca')
    links = set(re.findall(r'\]\(#/([a-z0-9-]+)\)', corpo)); quer = min(3, len(A['liga']))
    if len(links & set(A['liga'])) < quer: falha('google', 3, f'liga para {len(links & set(A["liga"]))} dos artigos vizinhos ({", ".join(A["liga"])}): mínimo {quer}')
    for l in sorted(links - {x['id'] for x in PT['artigos']} - {'contato'}): item['travas'].append(f'link para página que não existe neste site: {l}')
    # 3. o que torna o artigo único e útil (conteúdo que não é genérico)
    pp = bloco('em poucas palavras'); itens = [l for x in (pp['ps'] if pp else []) for l in x.split('\n') if l.startswith('- ')]
    if not (3 <= len(itens) <= 5): falha('unico', 5, 'falta o quadro "Em poucas palavras" com 3 a 5 pontos logo depois da abertura')
    exs = [x for b in B for x in b['ps'] if x.startswith('Exemplo:')]
    if len(exs) < 2: falha('unico', 5, f'{len(exs)} exemplo do dia a dia (mínimo 2 parágrafos começando com "Exemplo:", sempre situação hipotética)')
    pr = bloco('perguntas rapidas'); qs = re.findall(r'\*\*([^*]+\?)\*\*\s*(.+)', '\n'.join(pr['ps'])) if pr else []
    if not (3 <= len(qs) <= 5): falha('unico', 4, 'falta o bloco final "Perguntas rápidas" com 3 a 5 perguntas em negrito e resposta curta')
    if any(len(palavras(r_)) > 60 for _, r_ in qs): falha('unico', 2, 'resposta com mais de 60 palavras nas perguntas rápidas')
    if cab.get('angulo') != str(A['angulo_n']) or cab.get('formato') != A['formato']: falha('unico', 4, f'cabeçalho sem o ângulo e o formato da pauta (angulo: {A["angulo_n"]} · formato: {A["formato"]})')
    dr = A.get('duvidas_reais') or []
    if dr:
        import duvidas as _dv
        alvo = chave(' '.join(b['h2'] for b in hs) + ' ' + ' '.join(q for q, _ in qs))
        resp = [d for d in dr if len({w for w in _dv.termos(d) if w in alvo}) >= max(2, len(_dv.termos(d)) // 2)]
        if len(resp) < min(2, len(dr)): falha('unico', 4, f'responde {len(resp)} das {len(dr)} dúvidas reais do cliente em subtítulo ou pergunta rápida (mínimo {min(2, len(dr))}): ' + ' | '.join(d for d in dr if d not in resp)[:200])
    pra = (C.get('pratica') or {}).get(A['id'])
    if pra and not bloco('na pratica do escritorio'): falha('unico', 5, 'o advogado respondeu sobre este assunto e falta o bloco "Na prática do escritório"')
    if not pra and bloco('na pratica do escritorio'): item['travas'].append('"Na prática do escritório" sem resposta do advogado: experiência inventada')
    # 4. cliente
    if C.get('cidade') and chave(txt).count(chave(C['cidade'])) < 2: falha('cliente', 4, f'a cidade {C["cidade"]} aparece menos de 2 vezes')
    aut = cab.get('autor', '')
    if C.get('advogado') and chave(C['advogado']) not in chave(aut): falha('cliente', 3, 'falta quem escreve (autor)')
    if C.get('oab') and re.sub(r'\D', '', C['oab']) not in re.sub(r'\D', '', aut): falha('cliente', 2, 'falta a OAB de quem escreve')
    if not re.match(r'\d{4}-\d{2}', cab.get('revisado', '')): falha('cliente', 1, 'falta a data de revisão')
    if '#/contato' not in corpo: falha('cliente', 2, 'falta o caminho para o contato no fim')
    # 5. escrita, OAB e cara de IA
    kt = ' ' + chave(txt + ' ' + t + ' ' + d) + ' '
    for w in R['oab']:
        if ' ' + chave(w) + ' ' in kt: item['travas'].append(f'OAB: "{w}"')
    diag = escrita_ia.diagnostico(corpo, B); item['escrita_ia'] = diag
    gr = [a for a in diag if a['grave']]; av = [a for a in diag if not a['grave']]
    if gr: falha('escrita', min(12, 3 * len(gr)), f'cara de IA, {len(gr)} trechos para reescrever: ' + ' | '.join(f"[{a['cat']}] {a['trecho'][:90]}" for a in gr[:6]))
    if av: falha('escrita', min(4, len(av)), 'cara de IA, avisos: ' + ' | '.join(f"[{a['cat']}] {a['como']}" for a in av[:4]))
    if '—' in corpo or ' – ' in corpo: falha('escrita', 3, 'travessão no texto')
    frases = [f_ for f_ in re.split(r'(?<=[.!?])\s+', re.sub(r'\n+', ' ', txt)) if palavras(f_)]
    media = sum(len(palavras(f_)) for f_ in frases) / max(1, len(frases)); item['media_frase'] = round(media, 1)
    if media > 20: falha('escrita', 3, f'frases com {media:.0f} palavras em média (até 20: texto fácil de entender é o que mais ajuda a ser citado)')
    if sum(len(palavras(f_)) > 38 for f_ in frases) > 2: falha('escrita', 2, 'mais de 2 frases com mais de 38 palavras')
    pg = [x for b in B for x in b['ps'] if not x.startswith('- ') and len(palavras(x)) > 90]
    if pg: falha('escrita', 3, f'{len(pg)} parágrafos com mais de 90 palavras (no celular vira parede)')
    copia = [x['id'] for x in fs if len(trigramas(x['t'])) > 6 and igual(trigramas(x['t']), trigramas(txt)) > .7]
    if copia: falha('escrita', 4, 'copia a frase da ficha em vez de explicar: ' + ', '.join(copia))
    # 6. tamanho
    mn, mx = (2000, 2800) if A['papel'] == 'principal' else (1200, 1900)
    if n < mn: falha('tamanho', 10 if n < mn * .85 else 5, f'{n} palavras (mínimo {mn})')
    if n > mx * 1.15: falha('tamanho', 4, f'{n} palavras (máximo {mx})')
    # 7. REGRA FIXA: nada repete em outro site (nem neste)
    eu = dict(txt=codigos(txt), ab=codigos(' '.join(palavras(txt)[:90])), h2=sorted(hashlib.sha1(chave(b['h2']).encode()).hexdigest()[:10] for b in hs), tit=cod_palavras(t), ang=A['angulo_n'], fmt=A['formato'])
    pior = dict(txt=0, ab=0, h2=0, tit=0)
    for cod, v in banco(A['area'], A['id']).items():
        if cod == PT['cod']: continue
        for k in pior: pior[k] = max(pior[k], igual(eu[k], v.get(k, [])))
        if (v.get('ang'), v.get('fmt')) == (eu['ang'], eu['fmt']): item['travas'].append('outro site já tem este artigo com o mesmo ângulo e o mesmo formato: rodar a pauta de novo')
    item['parecido'] = {k: round(v * 100) for k, v in pior.items()}
    for k, lim, nome in (('txt', R['parecido_max'], 'o texto'), ('ab', R['abertura_max'], 'a abertura'), ('h2', R['subtitulos_max'], 'os subtítulos'), ('tit', R['titulo_max'], 'o título')):
        if pior[k] > lim: item['travas'].append(f'REPETIDO: {nome} está {round(pior[k]*100)}% igual ao de outro site (máximo {int(lim*100)}%)')
    for oid, o in feitos.items():
        if igual(eu['txt'], o) > R['mesmo_site_max']: item['travas'].append(f'REPETIDO: {round(igual(eu["txt"], o)*100)}% igual ao artigo {oid} deste mesmo site')
    feitos[A['id']] = eu['txt']
    item.update(nota=sum(pts.values()), palavras=n, pontos=pts, ok=not item['travas'] and sum(pts.values()) >= R['nota_minima'])
    if item['ok'] and FECHAR and not PT.get('teste'):
        bk = banco(A['area'], A['id']); bk[PT['cod']] = eu; grava(os.path.join(KIT, 'artigos-feitos', A['area'], A['id'] + '.json'), bk)
    if item['ok']:
        def par(x):
            x = html.escape(x, quote=False); x = re.sub(r'\[([^\]]+)\]\((#/[a-z0-9-]+)\)', r'<a href="\2">\1</a>', x); x = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', x)
            if x.startswith('- '): return '<ul>' + ''.join(f'<li>{l[2:]}</li>' for l in x.split('\n')) + '</ul>'
            if x.startswith('Exemplo:'): return f'<p class="art-ex">{x}</p>'
            return f'<p>{x}</p>'
        cls = {'em poucas palavras': ' class="art-resumo"', 'perguntas rapidas': ' class="art-faq"', 'na pratica do escritorio': ' class="art-pratica"'}
        corpo_h = ''.join(f'<section{cls.get(chave(b["h2"] or ""), "")}>' + (f'<h2>{html.escape(b["h2"])}</h2>' if b['h2'] else '') + ''.join(par(x) for x in b['ps']) + '</section>' for b in B)
        _gr = {}
        for x in usados: _gr.setdefault(x['fonte'], []).append(x['lei'])
        def _rot(ls):   # vários artigos da mesma lei viram uma linha só, com todos ("CDC: arts. 6º, VIII; 18, § 1º; 26"); antes ficava só o último e parecia que o texto inteiro vinha de um artigo
            ls = list(dict.fromkeys(ls))
            if len(ls) == 1: return ls[0]
            pr = [re.split(r',?\s*arts?\.\s*', l, 1) for l in ls]
            if all(len(p) == 2 and p[0] == pr[0][0] for p in pr): return pr[0][0] + ': arts. ' + '; '.join(p[1] for p in pr)
            return '; '.join(ls)
        fontes = [dict(lei=_rot(ls), url=u) for u, ls in _gr.items()]
        corpo_h += '<section class="art-fontes"><h2>Fontes oficiais</h2><ul>' + ''.join(f'<li><a href="{html.escape(x["url"])}" rel="noopener">{html.escape(x["lei"])}</a></li>' for x in fontes) + f'</ul><p>Texto revisado em {html.escape(cab.get("revisado", ""))}. Traz a regra geral da lei e não substitui a análise do caso.</p></section>'
        meio = ''.join((f'<h2>{html.escape(b["h2"])}</h2>' if b['h2'] else '') + ''.join(par(x) for x in b['ps']) for b in B if not (b['h2'] and chave(b['h2']) in ('em poucas palavras', 'perguntas rapidas')))
        item['site'] = dict(rota=A['id'], t=t, descricao=d, resumo=cab.get('resumo', d), area=mapa(A['area'])['nome'], busca=A['busca'], autor=aut, revisado=cab.get('revisado'), html=corpo_h,
                            pontos=[l[2:] for l in itens], corpo_html=meio, rapidas=[dict(q=q, a=limpo(r_)) for q, r_ in qs], palavras=n,
                            faq=[dict(q=q, a=limpo(r_)) for q, r_ in qs] + [dict(q=b['h2'], a=limpo(b['ps'][0])) for b in perg if b['ps']][:4], fontes=fontes)
    rel.append(item)
ok = [x for x in rel if x.get('ok')]
grava(os.path.join(S, 'conferencia.json'), rel); grava(os.path.join(S, 'artigos-para-o-site.json'), [x['site'] for x in ok])
L = [f'# Conferência dos artigos ({len(ok)} de {len(rel)} aprovados)', '']
for x in rel:
    pz = x.get('parecido', {})
    L.append(f"## {x['id']}: {'APROVADO' if x.get('ok') else 'ABERTO'} · nota {x['nota']} · {x.get('palavras', 0)} palavras · igual a outro site: texto {pz.get('txt', 0)}%, abertura {pz.get('ab', 0)}%, subtítulos {pz.get('h2', 0)}%, título {pz.get('tit', 0)}%")
    L += [f'- TRAVA: {t}' for t in x['travas']] + [f'- {t}' for t in x['falhas']] + ['']
L.append('SEM PONTO ABERTO' if len(ok) == len(rel) and rel else 'COM PONTO ABERTO')
open(os.path.join(S, 'conferencia.md'), 'w', encoding='utf-8').write('\n'.join(L)); print('\n'.join(L))
