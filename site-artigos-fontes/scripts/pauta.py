# -*- coding: utf-8 -*-
"""Monta a pauta dos artigos de um cliente: escolhe os artigos do mapa (os ligados aos serviços dele e os menos usados em outros sites),
dá a cada um um ângulo e um formato que nenhum outro site usou naquele artigo, e junta os fatos e os dados do cliente.
uso: python3 scripts/pauta.py entrada.json --saida S [--area familia] [--so id1,id2] [--quantos 12]"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
ap = argparse.ArgumentParser(); ap.add_argument('cliente'); ap.add_argument('--saida', required=True); ap.add_argument('--area'); ap.add_argument('--so'); ap.add_argument('--quantos', type=int)
a = ap.parse_args(); C = cliente(le(a.cliente)); R = regras(); cod = cod_cliente(C); N = a.quantos or R['artigos_por_site']
ars = [a.area] if a.area else [x for x in dict.fromkeys(area_do_cliente(n) for n in C['areas']) if x]
if not ars: raise SystemExit('Nenhuma área do cliente tem mapa de artigos ainda. Áreas com mapa: ' + ', '.join(areas()))
antiga = le(os.path.join(a.saida, 'pauta.json')) if os.path.exists(os.path.join(a.saida, 'pauta.json')) else None
fixo = {x['id']: x for x in antiga['artigos']} if antiga and antiga.get('cod') == cod else {}      # o mesmo cliente, de novo, mantém ângulo e formato
DUV = le(os.path.join(a.saida, 'duvidas-por-artigo.json')) if os.path.exists(os.path.join(a.saida, 'duvidas-por-artigo.json')) else {}
P, avisos = [], []; serv = chave(' '.join(map(str, (C.get('servicos') or []) + (C.get('areas') or []))) + ' ' + str(C.get('sobre') or ''))
for ar in ars:
    M = mapa(ar); D, F = fatos(ar); cand = []
    for art in M['artigos']:
        if a.so and art['id'] not in a.so.split(','): continue
        fs = [F[i] for i in art['fatos']]
        ruins = [x['id'] for x in fs if x.get('status') != 'ok']; velhos = [x['id'] for x in fs if vencida(x)]
        if ruins: avisos.append(f"{art['id']}: fato sem conferência ({', '.join(ruins)}): fora da pauta"); continue
        if velhos: avisos.append(f"{art['id']}: ficha lida há mais de {VALIDADE_DIAS} dias ({', '.join(velhos)}): reler na fonte, atualizar 'conferido' e rodar de novo"); continue
        bk = {k: v for k, v in banco(ar, art['id']).items() if k != cod}
        casa = any(c in serv for c in art.get('chaves', []))
        cand.append((0 if art['papel'] == 'principal' else 1, 0 if art['id'] in fixo else 1, -sum(x['vezes'] for x in DUV.get(art['id'], [])), 0 if casa else 1, len(bk), hashlib.sha1((cod + art['id']).encode()).hexdigest(), art, fs, bk))
    cand.sort(key=lambda x: x[:6]); grupos, esc = set(), []
    for c in cand:
        art = c[6]
        if len(esc) >= N // len(ars) and not a.so: break
        if art.get('grupo') in grupos: continue                       # dois artigos para a mesma busca no mesmo site: não (conteúdo em massa)
        if art.get('grupo'): grupos.add(art['grupo'])
        esc.append(c)
    ids = {c[6]['id'] for c in esc}
    for _, _, _, _, usos, _, art, fs, bk in esc:
        combos = [(i, f) for i in range(len(art['angulos'])) for f in R['formatos']]
        usados = {(v.get('ang'), v.get('fmt')) for v in bk.values()}
        livres = [c for c in combos if c not in usados]
        if art['id'] in fixo: ang, fmt = fixo[art['id']]['angulo_n'], fixo[art['id']]['formato']
        else:
            if not livres: avisos.append(f"{art['id']}: os {len(combos)} pares de ângulo e formato já foram usados em outros sites; criar ângulos novos no mapa"); livres = combos
            import duvidas as _dv; _td = set().union(*[_dv.termos(x['texto']) for x in DUV.get(art['id'], [])]) if DUV.get(art['id']) else set()
            menos = lambda c: (-len(_td & _dv.termos(art['angulos'][c[0]])), sum(v.get('ang') == c[0] for v in bk.values()) + sum(v.get('fmt') == c[1] for v in bk.values()), hashlib.sha1((cod + art['id'] + str(c)).encode()).hexdigest())
            ang, fmt = min(livres, key=menos)
        P.append(dict(area=ar, id=art['id'], papel=art['papel'], busca=art['busca'], titulo_base=art['titulo'], perguntas=art['perguntas'],
                      duvidas_reais=[x['texto'] for x in DUV.get(art['id'], [])[:5]], angulo_n=ang, angulo=art['angulos'][ang], formato=fmt, formato_como=R['formatos'][fmt], ja_feito_em=usos,
                      fatos=[dict(id=x['id'], fato=x['t'], lei=x['lei'], cuidado=x.get('obs') or '') for x in fs], liga=[l for l in art['liga'] if l in ids],
                      tamanho='2000 a 2800 palavras' if art['papel'] == 'principal' else '1200 a 1900 palavras', arquivo=f"artigos/{art['id']}.md"))
cli = {k: C.get(k) for k in ('nome', 'advogado', 'oab', 'cidade', 'uf', 'cidades_atendidas', 'areas', 'servicos', 'online', 'sobre', 'genero', 'pratica') if C.get(k)}
grava(os.path.join(a.saida, 'pauta.json'), dict(cliente=cli, cod=cod, teste=bool(re.search(r'9000000\d\d$', re.sub(r'\D', '', str(C.get('telefone', ''))))) and not os.environ.get('GRAVA_TESTE'), hoje=str(datetime.date.today()), artigos=P, avisos=avisos))
os.makedirs(os.path.join(a.saida, 'artigos'), exist_ok=True)
if not C.get('pratica'):
    open(os.path.join(a.saida, 'perguntas-para-o-advogado.md'), 'w', encoding='utf-8').write('# Perguntas para o advogado (opcional)\n\nAs respostas entram nos artigos como "Na prática do escritório", com as palavras dele. Sem resposta, os artigos saem sem essa parte: nada é inventado.\n\n' + '\n'.join(f"{i}. Sobre {x['busca']}: qual é a dúvida que mais chega ao escritório e o que o senhor costuma orientar primeiro?" for i, x in enumerate(P, 1)) + '\n\nGravar as respostas na entrada, em "pratica": {"id-do-artigo": "resposta"}.\n')
print(f"{len(P)} artigos na pauta ({', '.join(ars)}) em {a.saida}/pauta.json")
for x in P: print(f"  {x['id']:28} {x['formato']:13} {x['angulo']}" + (f"  [{len(x['duvidas_reais'])} dúvidas reais]" if x['duvidas_reais'] else ''))
[print('AVISO', x) for x in avisos]
