#!/usr/bin/env python3
"""bloqueios.py - "o que o cliente NÃO quer no site" vira bloqueio no site inteiro: palavras no texto e fotos pelo tema (31/dez/2026).

le(texto_do_cliente) -> {'palavras': [...], 'temas': [...], 'sem_rosto': bool, 'pecas': [...]}
troca_fotos(html, bloqueio) -> (html, trocas, sem_tema)   troca no site pronto a foto de banco de tema bloqueado por outra já vista, de tema neutro
"""
import re, json, os, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__)); BANCO = os.path.join(AQUI, '..', 'etapa1', 'dados', 'banco-fotos.json')
def norm(t): return unicodedata.normalize('NFKD', str(t or '')).encode('ascii', 'ignore').decode().lower()
TEMAS = [(r'martel|malhete|balanc|estatua|themis|deusa|tribunal|toga|justica', ['justica']), (r'algema|pris|cadeia|grade|cela|pres[oa]\b|crime', ['prisao', 'criminal']),
         (r'dinheiro|nota[s]? de|cedula|moeda|cifr', ['dinheiro', 'calculo']), (r'hospital|sangue|cirurg|maca', ['hospital', 'cirurgia']), (r'remedio|medicament|comprimido', ['remedio']),
         (r'acidente|batida|colis', ['acidente', 'acidente-trabalho']), (r'idos[oa]|velh', ['idoso']), (r'crianc|bebe|famil', ['familia', 'guarda']), (r'carro|transit|estrada', ['carro', 'transito', 'velocidade']),
         (r'obra|capacete|fabrica|industria', ['trabalho-obra', 'trabalho-industria']), (r'aperto de mao|maos dadas', ['acordo'])]
PECAS = [(r'mapa', ['onde']), (r'pergunta|faq', ['faq']), (r'blog|artigo', ['art']), (r'numero', ['numeros']), (r'avaliac|depoiment', ['aval']), (r'efeito|animac|3d|moviment', ['efeitos-fortes'])]
VAZIAS = {'nao', 'quero', 'queria', 'gostaria', 'foto', 'fotos', 'imagem', 'imagens', 'de', 'do', 'da', 'dos', 'das', 'nem', 'e', 'ou', 'com', 'no', 'na', 'site', 'meu', 'minha', 'que', 'tenha', 'ter', 'nada', 'nenhum', 'nenhuma', 'coisa', 'coisas', 'tipo', 'uso', 'usar', 'colocar', 'por', 'favor', 'muito', 'muita', 'o', 'a', 'os', 'as', 'um', 'uma', 'sem', 'para', 'pra', 'aquela', 'aquelas', 'aquele', 'esse', 'essa', 'cor', 'cores'}

def le(txt):
    n = norm(txt); B = {'palavras': [], 'temas': [], 'sem_rosto': False, 'pecas': [], 'cores': [], 'livres': []}
    if not n.strip(): return B
    for rx, ts in TEMAS:
        if re.search(rx, n): B['temas'] += [t for t in ts if t not in B['temas']]
    for rx, ps in PECAS:
        if re.search(rx, n): B['pecas'] += ps
    if re.search(r'pessoa|rosto|gente|modelo[s]? |banco de imagen', n): B['sem_rosto'] = True
    B['cores'] = [c for c in ('vermelho', 'rosa', 'roxo', 'verde', 'amarelo', 'laranja', 'preto', 'azul', 'dourado', 'marrom') if re.search(r'\b' + c, n)]
    ws = [w for w in re.findall(r'[a-z]{4,}', n) if w not in VAZIAS and w not in B['cores'] and w not in ('pessoa', 'pessoas', 'rosto', 'rostos', 'gente', 'banco', 'modelo', 'modelos')]
    B['palavras'] = [w for w in ws if any(re.search(rx, w) for rx, _ in TEMAS)][:12]      # palavra que vira bloqueio no texto e na foto
    B['livres'] = [w for w in ws if w not in B['palavras']][:12]                              # o resto do pedido: eu cumpro à mão e digo no resumo
    return B

def troca_fotos(html, B, banco=None):
    """foto de banco com tema bloqueado sai do site pronto; entra outra já vista, de tema neutro, que ainda não está na página. Devolve também as fotos sem tema conhecido (essas só olhando)."""
    banco = banco or json.load(open(BANCO, encoding='utf-8'))
    ids = list(dict.fromkeys(re.findall(r'images\.unsplash\.com/(photo-[A-Za-z0-9_-]+)', html)))
    ruins = [i for i in ids if i in banco and (set(banco[i].get('temas') or []) & set(B['temas']) or (B['sem_rosto'] and banco[i].get('rosto')))]
    neutras = [k for k, v in banco.items() if v.get('status') == 'ok' and not v.get('rosto') and (v.get('temas') or [''])[0] in ('documentos', 'trabalho-escritorio', 'assinatura', 'agenda', 'celular', 'atendimento', 'reuniao', 'prazo')
               and not (set(v.get('temas') or []) & set(B['temas'])) and k not in ids]
    trocas = []
    for i, r in enumerate(ruins):
        if not neutras: break
        n = neutras.pop(0); html = html.replace(r, n); trocas.append((r, n, ', '.join(banco[r].get('temas') or [])))
    sem_tema = [i for i in ids if i not in banco]
    return html, trocas, sem_tema, [r for r in ruins if r not in [t[0] for t in trocas]]

if __name__ == '__main__':
    import sys; print(le(' '.join(sys.argv[1:])))
