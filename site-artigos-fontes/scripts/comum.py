# -*- coding: utf-8 -*-
"""Partes comuns da skill site-artigos."""
import json, re, os, hashlib, unicodedata, datetime
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.environ.get('KIT', '/home/claude/kit')
VALIDADE_DIAS = 180          # ficha conferida há mais tempo do que isso tem que ser relida na fonte
def le(p): return json.load(open(p, encoding='utf-8'))
def grava(p, d):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True); json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def sem_acento(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
def chave(s): return re.sub(r'[^a-z0-9]+', ' ', sem_acento(s.lower())).strip()
def areas(): return sorted(f[:-5] for f in os.listdir(os.path.join(RAIZ, 'dados', 'mapa')) if f.endswith('.json'))
def mapa(area): return le(os.path.join(RAIZ, 'dados', 'mapa', area + '.json'))
def fatos(area):
    d = le(os.path.join(RAIZ, 'dados', 'fatos', area + '.json')); return d, {x['id']: x for x in d['fatos']}
def vencida(f, hoje=None):
    hoje = hoje or datetime.date.today(); return (hoje - datetime.date.fromisoformat(f['conferido'])).days > VALIDADE_DIAS
def area_do_cliente(nome):
    """a área cujo mapa mais combina com o nome que o cliente deu (soma do tamanho dos termos achados); empate: ordem alfabética"""
    k = chave(nome); melhor = (0, None)
    for a in areas():
        p = sum(len(c) for c in mapa(a).get('casa', []) if c in k)
        if p > melhor[0]: melhor = (p, a)
    return melhor[1]
def palavras(t): return re.findall(r"[A-Za-zÀ-ÿ0-9]+", t)
def trigramas(t):
    w = chave(t).split(); return {' '.join(w[i:i + 3]) for i in range(len(w) - 2)}
def codigos(t): return sorted({hashlib.sha1(x.encode()).hexdigest()[:10] for x in trigramas(t)})
def cod_cliente(c): return hashlib.sha1(re.sub(r'\D', '', str(c.get('telefone') or c.get('nome') or '')).encode() or b'x').hexdigest()[:12]
def cliente(E):
    """lê a entrada.json da site-completo (ou uma ficha simples) e devolve os dados que os artigos usam"""
    C = dict(E); ars = E.get('areas') or ([E['area']] if E.get('area') else [])
    C['areas'] = [a['nome'] if isinstance(a, dict) else str(a) for a in ars]
    C['servicos'] = [x if isinstance(x, str) else str(x.get('nome') or '') for x in (E.get('servicos') or [])] + [i for a in ars if isinstance(a, dict) for i in (a.get('inclui') or [])]
    C['advogado'] = E.get('advogado') or E.get('pessoa') or ''
    oab = str(E.get('oab') or '')
    C['oab'] = oab if 'OAB' in oab.upper() else (f"OAB/{E.get('oab_uf')} {oab}" if oab and E.get('oab_uf') else oab)
    if not E.get('cidade') and E.get('endereco'):
        m = re.search(r'-\s*([^-,]+?)\s*-\s*([A-Z]{2})\b', str(E['endereco']))
        if m: C['cidade'], C['uf'] = m.group(1).strip(), m.group(2)
    return C
def regras(): return le(os.path.join(RAIZ, 'dados', 'regras.json'))
def banco(area, aid):
    p = os.path.join(KIT, 'artigos-feitos', area, aid + '.json'); return le(p) if os.path.exists(p) else {}
def limpo(corpo): return re.sub(r'\*\*', '', re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', corpo))
def cod_palavras(t): return sorted({hashlib.sha1(w.encode()).hexdigest()[:10] for w in chave(t).split() if len(w) > 3})
def le_artigo(p):
    """Artigo em texto simples: cabeçalho entre --- e corpo com ## títulos, parágrafos e listas com '- '."""
    t = open(p, encoding='utf-8').read(); m = re.match(r'---\n(.*?)\n---\n(.*)', t, re.S)
    if not m: raise SystemExit(f'{p}: falta o cabeçalho entre ---')
    cab = dict((k.strip(), v.strip()) for k, v in (l.split(':', 1) for l in m.group(1).splitlines() if ':' in l))
    blocos, atual = [], {'h2': None, 'ps': []}
    for par in re.split(r'\n\s*\n', m.group(2).strip()):
        par = par.strip()
        if par.startswith('## '):                                   # o texto pode vir colado no subtítulo, sem linha em branco
            cab_, _, resto = par.partition('\n')
            blocos.append(atual); atual = {'h2': cab_[3:].strip(), 'ps': []}
            if resto.strip(): atual['ps'].append(resto.strip())
        elif par: atual['ps'].append(par)
    blocos.append(atual)
    return cab, [b for b in blocos if b['h2'] or b['ps']], m.group(2)
