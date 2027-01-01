# -*- coding: utf-8 -*-
"""Revisão das fichas com o tempo: mostra o que venceu (ou vai vencer) agrupado por página oficial, para reler cada página uma vez só.
uso: python3 scripts/revisar.py                       -> lista por área e por fonte, e grava revisao-das-fichas.md
     python3 scripts/revisar.py --aviso 30            -> inclui o que vence nos próximos 30 dias
     python3 scripts/revisar.py --relido familia <trecho da url>   -> depois de reler a página e conferir cada fato dela, marca a data de hoje
Reler é trabalho de leitura (busca e leitura de página na fonte oficial). Fato que mudou: corrigir o texto, os números e o cuidado ANTES de marcar."""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
hoje = datetime.date.today()
if '--relido' in sys.argv:
    i = sys.argv.index('--relido'); area, trecho = sys.argv[i + 1], sys.argv[i + 2]; p = os.path.join(RAIZ, 'dados', 'fatos', area + '.json'); d = le(p); n = 0
    for x in d['fatos']:
        if trecho in x['fonte']: x['conferido'] = str(hoje); n += 1
    grava(p, d); print(f'{n} fatos de {area} marcados como relidos em {hoje}'); sys.exit(0)
aviso = int(sys.argv[sys.argv.index('--aviso') + 1]) if '--aviso' in sys.argv else 0
L = [f'# Revisão das fichas ({hoje})', '']; tot = 0
for area in areas():
    d, F = fatos(area); por = {}
    for x in d['fatos']:
        idade = (hoje - datetime.date.fromisoformat(x['conferido'])).days
        if idade > VALIDADE_DIAS - aviso: por.setdefault(x['fonte'], []).append((idade, x))
    usados = {}
    for a in mapa(area)['artigos']:
        for f_ in a['fatos']: usados.setdefault(f_, []).append(a['id'])
    L.append(f"## {area}: {sum(len(v) for v in por.values())} de {len(d['fatos'])} fatos para reler · {len(d.get('pendencias', []))} pendências abertas")
    for fonte, v in sorted(por.items(), key=lambda kv: -len(kv[1])):
        tot += len(v); L.append(f'- {fonte}  ({len(v)} fatos, o mais antigo lido há {max(i for i, _ in v)} dias)')
        for _, x in v: L.append(f"    - {x['lei']}: {x['t'][:110]}  [artigos: {', '.join(usados.get(x['id'], [])) or 'nenhum'}]")
    for pnd in d.get('pendencias', []): L.append(f"- PENDÊNCIA: {pnd['assunto']} ({pnd['porque'][:120]})")
    L.append('')
L.append(f'{tot} fatos para reler.' if tot else 'Nenhuma ficha vencida.')
open('revisao-das-fichas.md', 'w', encoding='utf-8').write('\n'.join(L)); print('\n'.join(L[-14:]))
