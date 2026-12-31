#!/usr/bin/env python3
"""gosto_dele.py - o que o Eliel disse de cada site fica gravado e vale para os próximos (29/dez/2026).

Antes, cada "ficou feio" virava uma regra escrita à mão no texto da skill. Agora fica num arquivo do kit (gostos/gostos.json, enviado ao
repositório para valer nas próximas conversas), ligado às peças, aos efeitos e às regulagens que aquele site tinha. A montagem lê os votos:
cada "feio" conta como 3 usos a mais daquela peça (ela quase some do sorteio), cada "gostei" como 2 a menos (volta mais vezes).
Três "feio" na mesma peça: é hora de pôr a peça em pecas/nunca.json.

uso:
  python3 gosto_dele.py anota <pasta do site> gostei|feio "<a frase dele>" [--parte capa,areas,etapas,prof,cham,topo,rodape,sit,onde,fx_cena,...]
      sem --parte, o voto vale para a capa (é do que ele mais fala); com "tudo", para todas as peças do site
  python3 gosto_dele.py lista
"""
import sys, os, json, subprocess, datetime
KIT = '/home/claude/kit'
def arq(): return os.path.join(KIT, 'gostos', 'gostos.json')
def carrega():
    try: return json.load(open(arq(), encoding='utf-8'))
    except Exception: return []
def pesos():
    P = {}
    for g in carrega():
        for peca in g.get('pecas', {}).values(): P[peca] = P.get(peca, 0) + (3 if g['voto'] == 'feio' else -2)
    return P
def anota(S, voto, frase, partes):
    E = json.load(open(os.path.join(S, 'escolhas.json'), encoding='utf-8'))
    ks = [k for k, v in E.items() if isinstance(v, str) and k not in ('cliente', 'par', 'cor', 'direcao')] if partes == ['tudo'] else partes
    G = carrega(); G.append({'data': datetime.date.today().isoformat(), 'cliente': E.get('cliente', ''), 'voto': voto, 'frase': frase, 'pecas': {k: E[k] for k in ks if E.get(k)}})
    os.makedirs(os.path.dirname(arq()), exist_ok=True); json.dump(G, open(arq(), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    try:
        subprocess.run(['git', '-C', KIT, 'add', 'gostos/gostos.json'], capture_output=True, timeout=60)
        subprocess.run(['git', '-C', KIT, 'commit', '-q', '-m', f'gosto do Eliel: {voto} ({E.get("cliente", "")})'], capture_output=True, timeout=60)
        r = subprocess.run(['git', '-C', KIT, 'push', '-q', 'origin', 'HEAD:kit'], capture_output=True, text=True, timeout=240); st = 'enviado' if r.returncode == 0 else 'gravado, não enviado'
    except Exception: st = 'gravado, não enviado'
    P = pesos(); tres = [p for p, n in P.items() if n >= 9]
    print(f'gosto gravado ({st}): {voto} em {G[-1]["pecas"]}' + (f' | 3 vezes "feio": pôr em pecas/nunca.json -> {tres}' if tres else ''))
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['lista']:
        for g in carrega(): print(g['data'], g['voto'], g['pecas'], '|', g['frase'])
        print('pesos:', pesos())
    elif a[:1] == ['anota'] and len(a) >= 4 and a[2] in ('gostei', 'feio'):
        anota(a[1], a[2], a[3], a[a.index('--parte') + 1].split(',') if '--parte' in a else ['capa'])
    else: print(__doc__)
