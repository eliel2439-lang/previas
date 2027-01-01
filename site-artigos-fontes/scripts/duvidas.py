# -*- coding: utf-8 -*-
"""Liga as dúvidas reais do cliente (perfil Google, avaliações, Search Console, o que o advogado contou) aos artigos do mapa.
uso: python3 scripts/duvidas.py duvidas-reais.json --area familia --saida S
Entrada: [{"texto": "posso me divorciar no cartório tendo filho pequeno", "fonte": "perfil-google | avaliacao | search-console | advogado", "vezes": 3}]
Só o assunto da dúvida, em palavras minhas: nunca nome de pessoa, nunca o texto da avaliação copiado, nada disso vai para o kit."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
PARA = set('a o e de da do das dos em no na nos nas um uma para por com sem que se eu meu minha como quando qual quais posso pode tem ter ser é foi vai sobre mais ou ao à os as me já não sim quem onde quanto quero preciso fazer faz'.split())
def termos(t): return {(w[:-1] if w.endswith('s') and len(w) > 3 else w)[:6] for w in chave(t).split() if len(w) > 2 and w not in PARA}
def liga(duvidas, area):
    M = mapa(area); saida, soltas = {}, []
    for d in duvidas:
        td = termos(d['texto']); melhor, nota = None, 0
        for a in M['artigos']:
            if a['papel'] == 'principal': continue
            tb = termos(a['busca']); tp = termos(' '.join(a['perguntas']) + ' ' + a['titulo']); tc = {c for c in a.get('chaves', [])}
            n = 3 * len(td & tb) + len(td & tp) + 2 * len({c for c in tc if ' ' + c in ' ' + chave(d['texto'])})
            if n > nota: melhor, nota = a['id'], n
        if melhor and nota >= 4: saida.setdefault(melhor, []).append(dict(texto=d['texto'], fonte=d.get('fonte', ''), vezes=int(d.get('vezes') or 1), nota=nota))
        else: soltas.append(d)
    for k in saida: saida[k].sort(key=lambda x: (-x['vezes'], -x['nota']))
    return saida, soltas
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('arquivo'); ap.add_argument('--area', required=True); ap.add_argument('--saida', required=True); a = ap.parse_args()
    S, soltas = liga(le(a.arquivo), a.area); grava(os.path.join(a.saida, 'duvidas-por-artigo.json'), S)
    L = ['# Dúvidas reais sem artigo no mapa', '', 'Cada uma é candidata a artigo novo. Só vira artigo depois de ter ficha conferida na fonte oficial.', ''] + [f"- {d['texto']} ({d.get('fonte', '')}, {d.get('vezes', 1)}x)" for d in soltas]
    open(os.path.join(a.saida, 'duvidas-sem-artigo.md'), 'w', encoding='utf-8').write('\n'.join(L))
    for k, v in S.items(): print(f'{k:28} {len(v)} dúvidas: ' + ' | '.join(x['texto'][:50] for x in v[:3]))
    print(f'{len(soltas)} sem artigo no mapa (ver duvidas-sem-artigo.md)')
