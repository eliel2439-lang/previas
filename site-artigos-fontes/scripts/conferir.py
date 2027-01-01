# -*- coding: utf-8 -*-
"""Confere os artigos escritos contra a pauta e as fichas. Nota de 0 a 100 por artigo; fecha com 85 ou mais e nenhuma trava.
uso: python3 scripts/conferir.py S [--fechar]     (--fechar grava no kit a impressão digital dos artigos aprovados)"""
import sys, os, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
S = sys.argv[1]; FECHAR = '--fechar' in sys.argv; PT = le(os.path.join(S, 'pauta.json')); C = PT['cliente']
R = le(os.path.join(RAIZ, 'dados', 'regras.json'))
BANCO = os.path.join(KIT, 'artigos-feitos')
def banco(area, aid):
    p = os.path.join(BANCO, area, aid + '.json'); return le(p) if os.path.exists(p) else {}
def leis_do_texto(t):
    arts = set(re.findall(r'art(?:igo|s)?\.?\s*(\d[\d.]*(?:-[A-Z])?)', t, re.I))
    for m in re.finditer(r'arts\.\s*([\d., e-]+)', t): arts |= set(re.findall(r'\d[\d.]*\d', m.group(1)))
    leis = set(re.findall(r'Lei\s+(?:n[ºo.]*\s*)?(\d[\d.]*/\d{4})', t)) | set(re.findall(r'Resolu[çc][ãa]o\s+(?:CNJ\s+)?(?:n[ºo.]*\s*)?(\d+/\d{4})', t)) | set('Tema ' + x for x in re.findall(r'Tema\s+([\d.]+)', t))
    return {x.rstrip('.') for x in arts}, leis
def numeros(t): return {chave(f'{n} {u}') for n, u in re.findall(r'\b(\d+(?:\s*a\s*\d+)?)\s*(dias?|meses|m[êe]s|anos?|presta[çc][õo]es|horas?|%)', t)} | {chave(x + ' %') for x in re.findall(r'(\d+)%', t)}
rel, soma = [], 0
for A in PT['artigos']:
    p = os.path.join(S, A['arquivo']); item = dict(id=A['id'], travas=[], falhas=[], nota=0)
    if not os.path.exists(p): item['travas'].append('artigo não escrito'); rel.append(item); continue
    cab, B, corpo = le_artigo(p); D, F = fatos(A['area']); fs = [F[x['id']] for x in A['fatos']]
    txt = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', corpo); n = len(palavras(txt)); pts = dict(lei=30, seo=25, cliente=15, escrita=15, tamanho=15)
    def falha(g, v, m): pts[g] = max(0, pts[g] - v); item['falhas'].append(m)
    # 1. fatos e lei (trava)
    perm_t = ' '.join(x['lei'] + ' ' + x['t'] + ' ' + ' '.join(x['arts']) for x in fs); pa, pl = leis_do_texto(perm_t); pa |= {a for x in fs for a in x['arts']}
    ta, tl = leis_do_texto(txt)
    for x in sorted(ta - pa): item['travas'].append(f'cita o art. {x}, que não está nas fichas deste artigo')
    for x in sorted(tl - pl): item['travas'].append(f'cita {x}, que não está nas fichas deste artigo')
    pn = numeros(perm_t) | {chave(x) for f_ in fs for x in f_.get('nums', [])}
    for x in sorted(numeros(txt) - pn): item['travas'].append(f'número com unidade fora das fichas: {x}')
    usados = [x for x in fs if any(a in ta for a in x['arts'])]
    if len(usados) < max(3, len(fs) // 2): falha('lei', 10, f'usa {len(usados)} de {len(fs)} fatos da ficha (cada afirmação de lei precisa citar o artigo)')
    if re.search(r'R\$\s*\d', txt): item['travas'].append('valor em reais no texto (honorário, custo ou cálculo não entra)')
    # 2. estrutura para o Google
    t, d = cab.get('titulo', ''), cab.get('descricao', '')
    kb = [w for w in chave(A['busca']).split() if len(w) > 3]
    if not (30 <= len(t) <= 65): falha('seo', 4, f'título com {len(t)} letras (de 30 a 65)')
    if sum(w in chave(t) for w in kb) < max(1, len(kb) - 1): falha('seo', 5, f'título sem as palavras da busca "{A["busca"]}"')
    if not (110 <= len(d) <= 160): falha('seo', 3, f'descrição com {len(d)} letras (de 110 a 160)')
    hs = [b for b in B if b['h2']]; perg = [b for b in hs if b['h2'].endswith('?')]
    if len(hs) < 5: falha('seo', 5, f'{len(hs)} subtítulos (mínimo 5)')
    if hs and len(perg) / len(hs) < .6: falha('seo', 3, f'{len(perg)} de {len(hs)} subtítulos são perguntas (mínimo 60%)')
    longos = [b['h2'] for b in hs if b['ps'] and len(palavras(b['ps'][0])) > 65]
    if longos: falha('seo', 4, 'a resposta não vem primeiro (1º parágrafo com mais de 65 palavras) em: ' + '; '.join(longos[:3]))
    intro = ' '.join(B[0]['ps']) if not B[0]['h2'] else ''
    if not intro or sum(w in chave(intro) for w in kb) < max(1, len(kb) - 1): falha('seo', 3, 'a abertura não responde à busca (falta o assunto nas primeiras linhas)')
    links = set(re.findall(r'\]\(#/([a-z0-9-]+)\)', corpo))
    if len(links & set(A['liga'])) < min(2, len(A['liga'])): falha('seo', 4, f'liga para {len(links & set(A["liga"]))} dos artigos vizinhos ({", ".join(A["liga"])}): mínimo 2')
    for l in sorted(links - {x['id'] for x in PT['artigos']} - {'contato'}): item['travas'].append(f'link para página que não existe na pauta: {l}')
    # 3. cliente
    if C.get('cidade') and chave(txt).count(chave(C['cidade'])) < 2: falha('cliente', 6, f'a cidade {C["cidade"]} aparece menos de 2 vezes')
    aut = cab.get('autor', '')
    if C.get('advogado') and chave(C['advogado']) not in chave(aut): falha('cliente', 4, 'falta quem escreve (autor) no cabeçalho')
    if C.get('oab') and re.sub(r'\D', '', C['oab']) not in re.sub(r'\D', '', aut): falha('cliente', 3, 'falta a OAB de quem escreve')
    if cab.get('revisado', '') != PT['hoje'][:7] and not re.match(r'\d{4}-\d{2}', cab.get('revisado', '')): falha('cliente', 2, 'falta a data de revisão (revisado: AAAA-MM)')
    if '#/contato' not in corpo: falha('cliente', 2, 'falta o caminho para o contato no fim')
    for k in ('nome', 'advogado'):
        v = C.get(k)
    # 4. escrita, OAB e cara de IA
    kt = ' ' + chave(txt + ' ' + t + ' ' + d) + ' '
    for w in R['oab']:
        if ' ' + chave(w) + ' ' in kt: item['travas'].append(f'OAB: "{w}"')
    ia = [w for w in R['cara_de_ia'] if ' ' + chave(w) + ' ' in kt]
    if ia: falha('escrita', min(9, 3 * len(ia)), 'frase de texto pronto: ' + ', '.join(ia))
    if '—' in corpo or ' – ' in corpo: falha('escrita', 3, 'travessão no texto')
    fr = [f_ for f_ in re.split(r'(?<=[.!?])\s+', re.sub(r'\n+', ' ', txt)) if len(palavras(f_)) > 38]
    if len(fr) > 2: falha('escrita', 3, f'{len(fr)} frases com mais de 38 palavras')
    pg = [x for b in B for x in b['ps'] if not x.startswith('- ') and len(palavras(x)) > 95]
    if pg: falha('escrita', 3, f'{len(pg)} parágrafos com mais de 95 palavras (no celular vira parede)')
    copia = [x['id'] for x in fs if len(trigramas(x['t'])) > 6 and len(trigramas(x['t']) & trigramas(txt)) / len(trigramas(x['t'])) > .7]
    if copia: falha('escrita', 4, 'copia a frase da ficha em vez de explicar: ' + ', '.join(copia))
    # 5. tamanho
    mn, mx = (1500, 2400) if A['papel'] == 'principal' else (900, 1500)
    if n < mn: falha('tamanho', 15 if n < mn * .8 else 8, f'{n} palavras (mínimo {mn})')
    if n > mx * 1.15: falha('tamanho', 5, f'{n} palavras (máximo {mx})')
    # 6. parecido com o mesmo artigo de outros clientes (trava)
    meu = set(codigos(txt)); bk = banco(A['area'], A['id']); pior = 0
    for cod, cs in bk.items():
        if cod != PT['cod'] and meu: pior = max(pior, len(meu & set(cs)) / len(meu))
    item['parecido'] = round(pior * 100)
    if pior > R['parecido_max']: item['travas'].append(f'{item["parecido"]}% igual ao mesmo artigo de outro cliente (máximo {int(R["parecido_max"]*100)}%): reescrever com outra ordem, outros exemplos e os dados deste cliente')
    item.update(nota=sum(pts.values()), palavras=n, pontos=pts, ok=not item['travas'] and sum(pts.values()) >= 85)
    if item['ok'] and FECHAR and not PT.get('teste'):
        bk[PT['cod']] = sorted(meu); grava(os.path.join(BANCO, A['area'], A['id'] + '.json'), bk)
    if item['ok']:
        def par(x):
            x = html.escape(x, quote=False); x = re.sub(r'\[([^\]]+)\]\((#/[a-z0-9-]+)\)', r'<a href="\2">\1</a>', x); x = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', x)
            if x.startswith('- '): return '<ul>' + ''.join(f'<li>{l[2:]}</li>' for l in x.split('\n')) + '</ul>'
            return f'<p>{x}</p>'
        corpo_h = ''.join((f'<h2>{html.escape(b["h2"])}</h2>' if b['h2'] else '') + ''.join(par(x) for x in b['ps']) for b in B)
        item['site'] = dict(rota=A['id'], t=t, descricao=d, resumo=cab.get('resumo', d), area=mapa(A['area'])['nome'], autor=aut, revisado=cab.get('revisado'), html=corpo_h,
                            faq=[dict(q=b['h2'], a=re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', b['ps'][0])) for b in perg if b['ps']][:6],
                            fontes=[dict(lei=x['lei'], url=x['fonte']) for x in usados])
    rel.append(item)
ok = [x for x in rel if x.get('ok')]
grava(os.path.join(S, 'conferencia.json'), rel); grava(os.path.join(S, 'artigos-para-o-site.json'), [x['site'] for x in ok])
L = [f'# Conferência dos artigos ({len(ok)} de {len(rel)} aprovados)', '']
for x in rel:
    L.append(f"## {x['id']}: {'APROVADO' if x.get('ok') else 'ABERTO'} · nota {x['nota']} · {x.get('palavras', 0)} palavras · {x.get('parecido', 0)}% parecido")
    L += [f'- TRAVA: {t}' for t in x['travas']] + [f'- {t}' for t in x['falhas']] + ['']
L.append('SEM PONTO ABERTO' if len(ok) == len(rel) and rel else 'COM PONTO ABERTO')
open(os.path.join(S, 'conferencia.md'), 'w', encoding='utf-8').write('\n'.join(L)); print('\n'.join(L))
