# -*- coding: utf-8 -*-
"""Diagnóstico de escrita com cara de IA, em duas passadas: esta aponta (categoria + frase); a reescrita é minha, só do que foi apontado.
uso direto: python3 scripts/escrita_ia.py artigo.md"""
import sys, os, re, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
def frases_de(t): return [f.strip() for f in re.split(r'(?<=[.!?])\s+', re.sub(r'\n+', ' ', t)) if palavras(f)]
def diagnostico(corpo, B):
    E = le(os.path.join(RAIZ, 'dados', 'escrita-ia.json')); L = E['limites']; txt = limpo(corpo); fr = frases_de(txt); n = max(1, len(palavras(txt))); A = []
    def acha(cat, grave, trecho, como): A.append(dict(cat=cat, grave=grave, trecho=trecho[:170], como=como))
    kf = [(f, ' ' + chave(f) + ' ') for f in fr]
    for cat, lista in E['frases'].items():
        for w in lista:
            k = ' ' + chave(w) + ' '
            for f, c in kf:
                if k in c: acha(cat, cat in ('importância vaga', 'abertura de aquecimento', 'fecho genérico', 'certeza sem base'), f, f'tirar "{w}" e dizer o fato direto')
    # contraste decorativo
    for f in fr:
        if re.search(r'\bn[ãa]o (?:é|s[ãa]o|se trata)(?: apenas| s[óo]| somente| de)?\b[^.;:]{3,60}?[,;:]\s*(?:é|s[ãa]o|mas|e sim)\b', f, re.I) or re.search(r'\b(?:mais|muito mais) (?:do )?que\b[^,]{3,40},\s*(?:é|trata-se)', f, re.I):
            acha('contraste decorativo', True, f, 'afirmar a ideia sem negar antes ("não é X, é Y")')
    # frases picadas em sequência
    for i in range(len(fr) - 2):
        if all(len(palavras(x)) <= 3 for x in fr[i:i + 3]): acha('frases picadas', True, ' '.join(fr[i:i + 3]), 'juntar numa frase que explique')
    # pergunta retórica no meio do parágrafo
    ret = [f for b in B for x in b['ps'] if not x.startswith('**') for f in frases_de(limpo(x)) if f.endswith('?') and len(palavras(f)) <= 7]
    if len(ret) > L['perguntas_retoricas']: acha('pergunta e resposta', False, ' / '.join(ret[:4]), f'{len(ret)} perguntas curtas respondidas em seguida no corpo: deixar no máximo {L["perguntas_retoricas"]}')
    # conectivos
    kt = ' ' + chave(txt) + ' '; cont = {c: kt.count(' ' + chave(c) + ' ') for c in E['conectivos']}; tot = sum(cont.values())
    if tot * 1000 / n > L['conectivos_por_mil']: acha('conectivos demais', False, ', '.join(f'{c} ({v})' for c, v in sorted(cont.items(), key=lambda x: -x[1]) if v)[:160], f'{tot} conectivos em {n} palavras: ligar as ideias pelo conteúdo')
    ini = {}
    for b in B:
        for x in b['ps']:
            k = chave(limpo(x))
            for c in E['conectivos']:
                if k.startswith(chave(c) + ' '): ini[c] = ini.get(c, 0) + 1
    for c, v in ini.items():
        if v >= L['mesmo_conectivo_abrindo_paragrafo']: acha('conectivos demais', False, c, f'"{c}" abre {v} parágrafos')
    # advérbios em -mente e tríades
    adv = re.findall(r'\b\w{4,}mente\b', txt.lower())
    if len(adv) * 1000 / n > L['adverbios_mente_por_mil']: acha('advérbios demais', False, ', '.join(sorted(set(adv))[:10]), f'{len(adv)} advérbios em -mente: cortar os que não mudam o sentido')
    tri = re.findall(r'\b[\wÀ-ÿ]+, [\wÀ-ÿ]+ e [\wÀ-ÿ]+\b', txt)
    if len(tri) * 1000 / n > L['triades_por_mil']: acha('listas de três', False, ' / '.join(tri[:5]), f'{len(tri)} listas de três itens: variar (dois, quatro, ou um só bem explicado)')
    # ritmo
    tam = [len(palavras(f)) for f in fr]
    if len(tam) > 12 and statistics.pstdev(tam) < L['desvio_minimo_frase']: acha('ritmo igual', False, f'frases quase do mesmo tamanho (desvio {statistics.pstdev(tam):.1f})', 'alternar frase curta e frase mais longa')
    vistos, unicos = set(), []
    for a in A:
        k = (a['cat'], a['trecho'])
        if k not in vistos: vistos.add(k); unicos.append(a)
    return unicos
if __name__ == '__main__':
    cab, B, corpo = le_artigo(sys.argv[1]); D = diagnostico(corpo, B)
    for a in D: print(('GRAVE ' if a['grave'] else 'aviso ') + a['cat'] + ': ' + a['trecho'] + '\n      -> ' + a['como'])
    print(f'{len(D)} apontamentos ({sum(a["grave"] for a in D)} graves)')
