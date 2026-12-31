# monta.py — monta o site de um cliente a partir da base (modelo padrao, M ou F) com um comando so
# uso: python3 monta.py cliente.json saida.html
import re, json, sys, csv, unicodedata, urllib.parse, math, os
KIT = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]
sys.path.insert(0, KIT); from base import carrega
B, ARQ, MODELO = carrega(C)
s = open(ARQ, encoding='utf-8').read()
q = lambda x: urllib.parse.quote(x, safe='')
norm = lambda x: unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode().lower()
slug = lambda x: re.sub(r'[^a-z0-9]+', '-', norm(x)).strip('-')

# ---------- cidades vizinhas automaticas (tabela IBGE) ----------
UFC = {r['uf']: (r['codigo_uf'], r['nome']) for r in csv.DictReader(open(f'{KIT}/dados/estados.csv', encoding='utf-8-sig'))}
MUN = [r for r in csv.DictReader(open(f'{KIT}/dados/municipios.csv', encoding='utf-8'))]
cod = UFC[C['uf']][0]
mun = [m for m in MUN if m['codigo_uf'] == cod]
me = next((m for m in mun if norm(m['nome']) == norm(C['cidade'])), None)
lat0, lon0 = C.get('lat') or float(me['latitude']), C.get('lon') or float(me['longitude'])
dist = lambda m: math.hypot((float(m['latitude']) - lat0) * 111, (float(m['longitude']) - lon0) * 111 * math.cos(math.radians(lat0)))
cand = sorted([m for m in mun if norm(m['nome']) != norm(C['cidade'])], key=dist)
mesmo_ddd = [m for m in cand if not me or m['ddd'] == me['ddd']]  # filtra erro de coordenada da tabela
viz = (mesmo_ddd if len(mesmo_ddd) >= 7 else cand)[:7]
VIZ = C.get('vizinhas') or [m['nome'] for m in viz[:4]]
EXTRA = C.get('extras') or [m['nome'] for m in viz if m['nome'] not in VIZ][:3]
coord = {m['nome']: (float(m['latitude']), float(m['longitude'])) for m in viz}
coord.update({k: tuple(v) for k, v in (C.get('coords') or {}).items()})  # vizinhas manuais (ex.: DF, que so tem 1 municipio)
estado = UFC[C['uf']][1]

# ---------- pares de troca ----------
P = []
def par(a, b, *, todas=True):
    P.append((a, b))
    if todas:
        P.append((q(a), q(b)))
        P.append((a.upper(), b.upper()))
        if norm(a) != a: P.append((norm(a), norm(b)))
pessoa, pessoa_b = C['pessoa'], B['pessoa']
par(B['marca'], C['marca']); par(pessoa_b, pessoa)
par(f"{B['titulo']} {pessoa_b}", f"{C['titulo']} {pessoa}".strip())
if not C.get('titulo'): par(f"{B['titulo']} {B['pessoa_curta']}", C['pessoa_curta'])
par(B['pessoa_curta'], C['pessoa_curta'])
P.append((B['vcard_nome'], C['vcard_nome']))
P.append((B['vcf'], '-'.join(re.sub(r'[^A-Za-z0-9 ]', '', unicodedata.normalize('NFKD', C['marca']).encode('ascii', 'ignore').decode()).split()) + '.vcf'))
for a, b in B.get('arquivos', {}).items(): P.append((a, b.replace('{slug}', slug(C['marca'])).replace('{pessoa}', slug(pessoa))))
P.append((B['dominio'], C['dominio']))
P.append((f">{B['iniciais']}</text>", f">{C['iniciais']}</text>"))
P.append((B['alt_marca'], B['alt_foto']) if C.get('foto') else (B['alt_marca'], B['alt_marca']))
# endereco (rua + numero juntos, porque [número] tambem aparece na OAB)
for ra, rb in [(B['rua_longa'], C['rua_longa']), (B['rua_curta'], C['rua_curta'])]:
    a, b = f"{ra}, {B['numero']}", f"{rb}, {C['numero']}"
    P += [(a, b), (q(a), q(b)), (q(a).replace('%2C', '%5C%2C'), q(b).replace('%2C', '%5C%2C')), (norm(a), norm(b))]
    P.append((ra, rb))
P += [(B['cep'], C['cep']), (B['cep'].replace('-', ''), C['cep'].replace('-', ''))]
# telefone
tb, tc = B['tel'], C['tel']  # so digitos com DDD: 53999723029
fm = lambda t: [('55' + t, '+55 %s %s-%s' % (t[:2], t[2:7], t[7:])), ('(%s) %s-%s' % (t[:2], t[2:7], t[7:]),), (t,), ('%s-%s' % (t[2:7], t[7:]),), (t[2:],)]
for a, b in zip(fm(tb), fm(tc)):
    for x, y in zip(a, b): P.append((x, y))
P.append((q('+55 %s %s-%s' % (tb[:2], tb[2:7], tb[7:])), q('+55 %s %s-%s' % (tc[:2], tc[2:7], tc[7:]))))
# cidades
par(B['cidade'], C['cidade']); P.append((slug(B['cidade']), slug(C['cidade'])))
for a, b in zip(B['vizinhas'] + B['extras'], VIZ + EXTRA):
    par(a, b); P.append((slug(a), slug(b)))
if B.get('regiao'): par(B['regiao'], C.get('regiao') or estado)
par(B['estado'], estado)
D = {}
for a, b in P:
    if a and a != b and a not in D: D[a] = b
keys = sorted(D, key=len, reverse=True)
L = r'A-Za-zÀ-ÿ'
rx = re.compile('|'.join(f'(?:(?<=%[0-9A-Fa-f]{{2}})|(?<![{L}])){re.escape(k)}(?![{L.lower()}])' if k[:1].isalpha() else re.escape(k) for k in keys))
s, n = rx.subn(lambda m: D[m.group(0)], s)
print('trocas', n)
# rotas com cidade de duas palavras: "advocacia-em-santa maria" -> "advocacia-em-santa-maria"
# (a cidade de uma palavra da base tem a mesma forma em rota e em texto sem acento; a troca do texto entra nas rotas com espaco)
for x in [C['cidade']] + VIZ + EXTRA:
    if ' ' in norm(x): s = s.replace('-' + norm(x), '-' + slug(x))
# idem nos nomes de classe do CSS e do JavaScript (ex.: class 'maua-h' -> 'santa maria-h'): no codigo vale a forma com hifen
def _cod(t):
    for x in [C['cidade']] + VIZ + EXTRA:
        if ' ' in norm(x): t = t.replace(norm(x), slug(x))
    return t
_p = re.split(r'(<style[^>]*>.*?</style>|<script(?![^>]*(?:id="dados"|application/ld\+json|id="cr-geo"))[^>]*>.*?</script>)', s, flags=re.S)
s = ''.join(_cod(p) if i % 2 else p for i, p in enumerate(_p))
# texto de busca das perguntas (data-x, minusculo e sem acento): o modelo traz a rua escrita de outro jeito ("rua clarisse ... bedesch, 207, sala 01")
nuc = norm(B['rua_longa']).split(' ', 1)[1][:-2]
s = re.sub(r'(?:rua|avenida|av\.?)\s+%s[a-z]*(,\s*%s)?' % (re.escape(nuc), re.escape(norm(B['numero']))),
           lambda m: norm(C['rua_longa']) + (', ' + norm(C['numero']) if m.group(1) else ''), s)
# bairro: o marcador [bairro] troca em todo lugar; bairro real da base so quando vem colado na cidade
if B['bairro'] == '[bairro]' and C.get('bairro') and C['bairro'] != '[bairro]':
    s = s.replace('[bairro]', C['bairro']).replace('%5Bbairro%5D', q(C['bairro']))
cid_rx = '|'.join(re.escape(x) for x in [C['cidade'], q(C['cidade']), norm(C['cidade'])])
s, nb = re.subn(r'(?<![%s])(%s)(?=(?:, | · | - |%%2C%%20|%%20-%%20|%%3B)(?:%s))' % (L, '|'.join(re.escape(x) for x in [B['bairro'], q(B['bairro']), norm(B['bairro'])]), cid_rx),
                # 29/dez/2026: bairro da base sem acento nem espaço ("Centro") é igual à forma de link dele; o bairro do cliente com acento saía como Cambu%C3%AD no texto visível.
                # A forma de link só vale quando o que vem depois é pedaço de link (%2C, %20, %3B).
                lambda m: (q(C['bairro']) if s[m.end():m.end() + 1] == '%' else (norm(C['bairro']) if m.group(1) == norm(B['bairro']) and m.group(1) != B['bairro'] else C['bairro'])), s)
s = s.replace(f'"[bairro], {C["cidade"]}"', f'"{C["bairro"]}, {C["cidade"]}"')
print('bairro', nb)
# estado (UF)
uo, un = B['uf'], C['uf']
for pat, rep in [(f'BR-{uo}', f'BR-{un}'), (f'OAB/{uo}', f'OAB/{un}'), (f"e.uf === '{uo}'", f"e.uf === '{un}'"), (f'%3B{uo}%3B', f'%3B{un}%3B')]:
    s = s.replace(pat, rep)
s = re.sub(r'"addressRegion":(\s*)"%s"' % uo, r'"addressRegion":\1"%s"' % un, s)
cids = '|'.join(re.escape(x) for x in [C['cidade'], q(C['cidade'])] + VIZ + [q(v) for v in VIZ])
s = re.sub(r'(%s)(\s*[-,/·]\s*|%%20-%%20|%%2C%%20|%%2F)%s\b' % (cids, uo), lambda m: m.group(1) + m.group(2) + un, s)
s = re.sub(r'(%s)(\s*[-,/]\s*)%s\b' % ('|'.join(re.escape(norm(x)) for x in [C['cidade']] + VIZ), uo.lower()), lambda m: m.group(1) + m.group(2) + un.lower(), s)
if C['genero'] == 'f': s = s.replace('TITLE%3AAdvogado%0D', 'TITLE%3AAdvogada%0D')
if C['genero'] == 'f' and MODELO != 'geral':
    from femin import feminino; s = feminino(s)
if C.get('escritorio'):
    from escritorio import escritorio; s = escritorio(s, C['marca'], 'Advogada' if C['genero'] == 'f' else 'Advogado')
# numero da OAB, quando o cliente tem (senao fica [número])
if C.get('oab'):
    s = re.sub(r'(OAB/%s[^<\[\]"]{0,6})\[número\]' % C['uf'], lambda m: m.group(1) + C['oab'], s)
    s = re.sub(r'(OAB%%2F%s(?:%%20|\+)(?:n%%C2%%BA%%20)?)%%5Bn%%C3%%BAmero%%5D' % C['uf'], lambda m: m.group(1) + q(C['oab']), s)
# logo (duas letras) e foto do escritorio
s = re.sub(r'(<text class="lg-letra"[^>]*x="50"[^>]*>)[^<]*(</text>)', r'\g<1>%s\2' % C['letras'][0], s)
s = re.sub(r'(<text class="lg-letra"[^>]*x="150"[^>]*>)[^<]*(</text>)', r'\g<1>%s\2' % C['letras'][1], s)
s = re.sub(r'\.es-ret\.es-foto img\{object-position:center \d+%\}', '.es-ret.es-foto img{object-position:center %d%%}' % C.get('foto_escritorio', 16), s)
# olho da capa
s = re.sub(r'(<p class="cc-olho"><i aria-hidden="true"></i>)[^<]*(</p>)', r'\g<1>%s\2' % C['olho'], s)
# mapa
def xy(la, lo): return round(96.573 * lo + 5214.912, 2), round(-100 * la - 1500, 2)
m = re.search(r'(<script[^>]*id="cr-geo"[^>]*>)(.*?)(</script>)', s, re.S)
G = json.loads(m.group(2))
pts = [(C['cidade'], lat0, lon0)] + [(nme, *coord[nme]) for nme in VIZ + EXTRA]
G['cid'] = [{'n': nme, 'x': xy(a, b)[0], 'y': xy(a, b)[1]} for nme, a, b in pts]
s = s[:m.start(2)] + json.dumps(G, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + s[m.end(2):]
mx, my = xy(lat0, lon0); lado = {}
for nme, a, b in pts[1:]:
    x, y = xy(a, b); dx, dy = x - mx, y - my
    lado[nme] = [-1 if dx < -1 else (1 if dx > 1 else 0), 0 if abs(dx) > 1 else (-1 if dy < 0 else 1)]
s = re.sub(r'const LADO = \{[^}]*\};', 'const LADO = { ' + ', '.join(f"'{k}': {v}" for k, v in lado.items()) + ' };', s)
curto = {n_: (n_ if len(n_) <= 16 else ' '.join(w if i == 0 or len(w) <= 3 else w[0] + '.' for i, w in enumerate(n_.split()))) for n_, *_ in pts[1:] if len(n_) > 16}
s = re.sub(r'const CURTO = \{[^}]*\};', 'const CURTO = { ' + ', '.join(f"'{k}': '{v}'" for k, v in curto.items()) + ' };', s)
# areas do cliente (opcional): titulo, descricao, H1 e subtitulo da capa
A = C.get('areas')
if A:
    t0 = re.search(r'<title>([^<]*)</title>', s).group(1)
    d0 = re.search(r'<meta content="([^"]*)" name="description"', s).group(1)
    s = s.replace(t0, A['titulo']).replace(d0, A['descricao'])
    s = re.sub(r'<h1 class="cc-h1">.*?</h1>', '<h1 class="cc-h1">' + ''.join(f'<span class="ln" style="--k:{i}"><span>{l}</span></span>' for i, l in enumerate(A['h1'])) + '</h1>', s, count=1, flags=re.S)
    s = re.sub(r'(<p class="cc-sub">)[^<]*(</p>)', r'\g<1>%s\2' % A['sub'], s, count=1)
    s = re.sub(r'("@type": "LegalService", "name": "[^"]*", "description": ")[^"]*(")', r'\g<1>%s\2' % A['schema'], s, count=1)
from perfil import perfil; s = perfil(s, C)  # pagina do advogado, so com formacao enviada pelo cliente
open(OUT, 'w', encoding='utf-8').write(s)
json.dump({'vizinhas': VIZ, 'extras': EXTRA}, open(OUT + '.cidades.json', 'w'), ensure_ascii=False)
print('vizinhas', VIZ, 'extras', EXTRA)
