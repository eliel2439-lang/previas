# -*- coding: utf-8 -*-
"""Monta a pauta dos artigos de um cliente: para cada artigo do mapa da área, o que escrever, com quais fatos e com quais dados do cliente.
uso: python3 scripts/pauta.py cliente.json --saida S [--area familia] [--so id1,id2]"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
ap = argparse.ArgumentParser(); ap.add_argument('cliente'); ap.add_argument('--saida', required=True); ap.add_argument('--area'); ap.add_argument('--so')
a = ap.parse_args(); C = le(a.cliente)
ars = [a.area] if a.area else [x for x in dict.fromkeys(area_do_cliente(n) for n in (C.get('areas') or [C.get('area', '')])) if x]
if not ars: raise SystemExit('Nenhuma área do cliente tem mapa de artigos ainda. Áreas com mapa: ' + ', '.join(areas()))
P, avisos = [], []
for ar in ars:
    M = mapa(ar); D, F = fatos(ar)
    for art in M['artigos']:
        if a.so and art['id'] not in a.so.split(','): continue
        fs = [F[i] for i in art['fatos']]
        ruins = [x['id'] for x in fs if x.get('status') != 'ok']; velhos = [x['id'] for x in fs if vencida(x)]
        if ruins: avisos.append(f"{art['id']}: fato sem conferência ({', '.join(ruins)}): artigo fora da pauta"); continue
        if velhos: avisos.append(f"{art['id']}: ficha conferida há mais de {VALIDADE_DIAS} dias ({', '.join(velhos)}): reler na fonte, atualizar 'conferido' e rodar de novo"); continue
        P.append(dict(area=ar, id=art['id'], papel=art['papel'], busca=art['busca'], titulo_base=art['titulo'], perguntas=art['perguntas'],
                      fatos=[dict(id=x['id'], fato=x['t'], lei=x['lei'], cuidado=x.get('obs') or '') for x in fs], liga=art['liga'],
                      tamanho='1500 a 2400 palavras' if art['papel'] == 'principal' else '900 a 1500 palavras', arquivo=f"artigos/{art['id']}.md"))
cli = {k: C.get(k) for k in ('nome', 'advogado', 'oab', 'cidade', 'uf', 'cidades_atendidas', 'areas', 'servicos', 'online', 'sobre', 'genero') if C.get(k)}
grava(os.path.join(a.saida, 'pauta.json'), dict(cliente=cli, cod=cod_cliente(C), teste=re.sub(r'\D', '', str(C.get('telefone', ''))).endswith('900000000'), hoje=str(datetime.date.today()), artigos=P, avisos=avisos))
os.makedirs(os.path.join(a.saida, 'artigos'), exist_ok=True)
print(f"{len(P)} artigos na pauta ({', '.join(ars)}) em {a.saida}/pauta.json"); [print('AVISO', x) for x in avisos]
