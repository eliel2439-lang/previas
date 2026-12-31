# confere.py — procura qualquer sobra da base no site montado. uso: python3 confere.py cliente.json site.html  (tem que dar SOBRAS 0)
import re, json, sys, unicodedata, os
KIT = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(sys.argv[1], encoding='utf-8'))
sys.path.insert(0, KIT); from base import carrega
B, _, MODELO = carrega(C)
s = open(sys.argv[2], encoding='utf-8').read()
t = re.sub(r'data:[a-z/+;]+base64,[A-Za-z0-9+/=]+', 'DATA', s)
t = re.sub(r'<script[^>]*id="cr-geo"[^>]*>.*?</script>', '', t, flags=re.S)  # contorno dos estados (tem "uf":"XX")
norm = lambda x: unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode().lower()
tn = norm(t)
tb = B['tel']
toks = [B['marca'], B['pessoa'], B['pessoa_curta'], B['cidade'], B['rua_longa'], B['rua_curta'], B['cep'], B['dominio'], B['estado'],
        tb[2:7] + '-' + tb[7:], tb, B['vcard_nome'].split('%3B')[0]] + B['vizinhas'] + B['extras'] + ([B['regiao']] if B.get('regiao') else [])
toks += [w for w in B['pessoa'].split() if len(w) > 3]
# rua e numero do modelo escritos de outro jeito (ex.: "rua clarisse de jesus ..." no texto de busca) e numero do endereco
_rua = ' '.join(norm(B['rua_longa']).split()[1:4])  # rua com nome de estado ("Avenida São Paulo") não vale sozinha: o estado aparece em texto de lei
import csv as _c0
toks += ([] if _rua in {norm(r['nome']) for r in _c0.DictReader(open(f'{KIT}/dados/estados.csv', encoding='utf-8-sig'))} else [_rua]) + ([B['numero']] if '[' not in B['numero'] and len(B['numero']) > 4 else [])
# o que tambem e dado do proprio cliente (mesmo estado, cidade vizinha em comum...) nao conta como sobra
import os as _os
_cj = sys.argv[2] + '.cidades.json'
_cid = json.load(open(_cj)) if _os.path.exists(_cj) else {}
import csv as _csv
_est = {r['uf']: r['nome'] for r in _csv.DictReader(open(f'{KIT}/dados/estados.csv', encoding='utf-8-sig'))}.get(C['uf'], '')
meus = ' | '.join(norm(x) for x in [_est, C.get('marca', ''), C.get('pessoa', ''), C.get('cidade', ''), C.get('rua_longa', ''), C.get('bairro', '')] + _cid.get('vizinhas', []) + _cid.get('extras', []))
toks = [k for k in toks if not re.search(r'(?<![a-z])' + re.escape(norm(k)) + r'(?![a-z])', meus)]
achou = 0
# palavras soltas do nome (ex.: Ramos) so contam fora do codigo JavaScript e CSS
tc = re.sub(r'<style[^>]*>.*?</style>', '', t, flags=re.S)
tc = re.sub(r'<script(?![^>]*(?:id="dados"|application/ld\+json))[^>]*>.*?</script>', '', tc, flags=re.S)
tc = re.sub(r'"[A-Za-z_]+"\s*:', '', tc)  # chaves do JSON (ex.: "ramos")
tcn = norm(tc)
soltas = set(norm(w) for w in B['pessoa'].split() if len(w) > 3) | {norm(B['vcard_nome'].split('%3B')[0])}
for k in toks:
    kn = norm(k)
    for m in re.finditer(r'(?<![a-z-])' + re.escape(kn) + r'(?![a-z])', tcn if kn in soltas else tn):
        achou += 1
        if achou <= 25: print('SOBRA', k, '|', t[max(0, m.start() - 70):m.end() + 50].replace('\n', ' '))
# estado tem que bater em tudo
u = C['uf']
for rot, pat in [('vCard', r'%3B([A-Z]{2})%3B\d{5}'), ('geo.region', r'content="BR-([A-Z]{2})"'), ('e.uf', r"e\.uf === '([A-Z]{2})'"), ('OAB', r'OAB/([A-Z]{2})'), ('addressRegion', r'"addressRegion":\s*"([A-Z]{2})"'), ('cidade-UF', r'(?:%s)(?: - |, |/)([A-Z]{2})\b' % re.escape(C['cidade']))]:
    for x in set(re.findall(pat, t)):
        if x != u: achou += 1; print('SOBRA ESTADO', rot, x)
if re.search(r'\b%s\b' % B['uf'], re.sub(r'"uf":"[A-Z]{2}"', '', t)) and B['uf'] != u:
    for m in list(re.finditer(r'\b%s\b' % B['uf'], t))[:5]: print('UF?', t[max(0, m.start() - 50):m.end() + 30].replace('\n', ' '))
print('SOBRAS', achou)
