#!/usr/bin/env python3
"""conferir.py - as 11 conferências da skill 1 (MONTAR). Só entrega com tudo zerado.
Uso: python3 conferir.py site.html --cliente cliente.json [--entrada entrada.json] [--kit /home/claude/kit] [--zip arquivo.zip]
                         [--saida pasta] [--sem-navegador] [--fotos-vistas]
Sai: pasta/conferencia.json e a lista na tela. Código de saída = quantos itens reprovaram.
Cada item diz o que MEDIU. O que não deu para medir aqui sai como "não conferido", nunca como aprovado."""
import argparse, hashlib, html, json, os, re, subprocess, sys, unicodedata, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__))
a = argparse.ArgumentParser(); a.add_argument('site'); a.add_argument('--cliente', required=True); a.add_argument('--entrada')
a.add_argument('--kit', default='/home/claude/kit'); a.add_argument('--zip'); a.add_argument('--saida', default='.')
a.add_argument('--sem-navegador', action='store_true'); a.add_argument('--fotos-vistas', action='store_true')
a.add_argument('--banco', default='')
o = a.parse_args()
os.makedirs(o.saida, exist_ok=True)
C = json.load(open(o.cliente, encoding='utf8')); E = json.load(open(o.entrada, encoding='utf8')) if o.entrada else {}
t = open(o.site, encoding='utf8').read()
u = re.sub(r'data:[a-z/+;=\-0-9]+base64,[A-Za-z0-9+/=]+', 'DATA', t)
norm = lambda x: unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode().lower()
R = []   # (numero, nome, estado, detalhe)   estado: ok | falha | nao-conferido
def item(n, nome, ok, det, nc=False): R.append({'n': n, 'nome': nome, 'estado': 'nao-conferido' if nc else ('ok' if ok else 'falha'), 'detalhe': det})
def roda(cmd, timeout=560):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout); return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired: return 99, 'TEMPO ESGOTADO'

secs = [(m.start(), re.search(r'data-rota="([^"]*)"', m.group(0)).group(1), m.group(0)) for m in re.finditer(r'<section class="pg"[^>]*data-rota="[^"]*"[^>]*>', u)]
def corpo(i): return u[secs[i][0]:(secs[i + 1][0] if i + 1 < len(secs) else len(u))]
rotas = [r for _, r, _ in secs]
visivel = re.sub(r'<(script|style)\b.*?</\1>', ' ', u[u.find('<body'):], flags=re.S)
texto = html.unescape(re.sub(r'<[^>]+>', ' ', visivel))

# 1. sobras do modelo ------------------------------------------------------------
rc, out = roda(['python3', os.path.join(o.kit, 'confere.py'), o.cliente, o.site])
sob = [l for l in out.splitlines() if l.startswith('SOBRA')]
lei = [l for l in sob if re.match(r'SOBRA (S[aã]o Paulo|sao paulo)\b', l)]      # texto de lei do modelo (SP): só avisa
reais = [l for l in sob if l not in lei and not l.startswith('SOBRAS ')]
_na = lambda t: unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower().strip()
_viz = {_na(x) for x in os.environ.get('SOBRAS_CIDADES_OK', '').split('|') if x.strip()}   # 31/dez: cidade vizinha do cliente que por acaso é a cidade do modelo não é sobra (a lista vem da montagem)
if _viz: reais = [l for l in reais if _na(re.sub(r'^SOBRA\s+', '', l).split('|')[0]) not in _viz]
n = re.search(r'SOBRAS (\d+)', out)
item(1, 'Sobras do modelo', bool(n) and not reais, ('0 sobras' if not reais else '%d sobras: %s' % (len(reais), ' | '.join(x[:90] for x in reais[:4]))) + (' (+%d menções a São Paulo em texto de lei: só aviso)' % len(lei) if lei else '') if n else 'confere.py não rodou: ' + out[-200:], nc=not n)

# 2. dados do cliente iguais em todo lugar ------------------------------------------
tel = C['tel']; prob = []
for x in set(re.findall(r'wa\.me/(\d+)', u)):
    if x != '55' + tel: prob.append('WhatsApp %s' % x)
for x in set(re.findall(r'href="tel:\+?(\d+)"', u)):
    if x[-len(tel):] != tel: prob.append('telefone %s' % x)
for x in set(re.findall(r'\(\d{2}\)\s?9?\d{4}-\d{4}', texto)):
    if re.sub(r'\D', '', x) != tel: prob.append('telefone no texto %s' % x)
for x in set(re.findall(r'\b\d{5}-\d{3}\b', texto)):
    if C.get('cep') and C['cep'] != '[CEP]' and x != C['cep']: prob.append('CEP %s' % x)
ms = set(m.lower() for m in re.findall(r'mailto:([^"?]+)', u) if m)
if E.get('email'):
    if ms - {E['email'].lower()}: prob.append('e-mail %s' % ', '.join(ms - {E['email'].lower()}))
elif ms: prob.append('e-mail que o cliente não informou: %s' % ', '.join(ms))
oabs = set(re.findall(r'OAB/([A-Z]{2})\s*(?:n[ºo]\s*)?([\d.]+|\[número\])', texto))
_eq = {re.sub(r'\D', '', x) for x in os.environ.get('DADOS_OAB_EQUIPE', '').split('|') if re.sub(r'\D', '', x)}   # 31/dez: OAB dos sócios e da equipe (formulário online) aparece no site e é dado do cliente
oabs = {x for x in oabs if re.sub(r'\D', '', x[1]) not in _eq}
if len(set(x[0] for x in oabs)) > 1 or (C.get('oab') and any(x[1] != C['oab'] for x in oabs)): prob.append('OAB diferente: %s' % sorted(oabs))
item(2, 'Dados do cliente iguais em todo lugar', not prob, 'telefone, WhatsApp, CEP, e-mail e OAB batem' if not prob else '; '.join(prob[:6]))

# 3. rotas abrem no PC e no celular ---------------------------------------------------
if o.sem_navegador: item(3, 'Páginas abrem (PC e celular)', False, 'navegador desligado nesta rodada', nc=True)
else:
    rc, out = roda(['node', os.path.join(o.kit, 'teste.js'), os.path.abspath(o.site)])
    m = re.search(r'rotas (\d+) ERROS (\d+)', out)
    item(3, 'Páginas abrem (PC e celular)', bool(m) and m.group(2) == '0', ('%s páginas, %s erros' % m.groups() + ('' if m.group(2) == '0' else ': ' + out.strip()[:300])) if m else 'teste não rodou: ' + out[-200:], nc=not m)

# 4. links internos e WhatsApp --------------------------------------------------------
redir = set()
md = re.search(r'<script id="dados" type="application/json">(.*?)</script>', t, flags=re.S)
D = json.loads(md.group(1)) if md else {}
redir = set(D.get('redir', {}))
ruins = sorted(set(h for h in re.findall(r'href="#/([^"#?]*)"', visivel) if h.rstrip('/') not in rotas and h not in redir))
semtxt = len(re.findall(r'href="https://wa\.me/\d+"', u))
item(4, 'Links internos e botões do WhatsApp', not ruins, '%d links internos certos, todos os WhatsApp no número do cliente' % len(re.findall(r'href="#/', u)) if not ruins else 'link para página que não existe: ' + ', '.join(ruins[:6]))

# 5. títulos, descrições e H1 ---------------------------------------------------------
tit, des, pr = {}, {}, []
for i, (_, r, tag) in enumerate(secs):
    ti = html.unescape((re.search(r'data-title="([^"]*)"', tag) or [0, ''])[1]); de = html.unescape((re.search(r'data-desc="([^"]*)"', tag) or [0, ''])[1])
    if r in ('404',): continue
    if ti:
        if not 30 <= len(ti) <= 60: pr.append('título com %d letras em /%s' % (len(ti), r))
        tit.setdefault(ti, []).append(r)
    if de:
        if not 120 <= len(de) <= 160: pr.append('descrição com %d letras em /%s' % (len(de), r))
        des.setdefault(de, []).append(r)
    h = len(re.findall(r'<h1\b', corpo(i)))
    if h != 1: pr.append('%d H1 em /%s' % (h, r))
pr += ['título repetido: /' + ', /'.join(v) for v in tit.values() if len(v) > 1] + ['descrição repetida: /' + ', /'.join(v) for v in des.values() if len(v) > 1]
item(5, 'Títulos, descrições e H1', not pr, '%d páginas no tamanho, sem repetição, um H1 em cada' % len(secs) if not pr else '; '.join(pr[:6]) + (' ... (+%d)' % (len(pr) - 6) if len(pr) > 6 else ''))

# 6. dados estruturados ----------------------------------------------------------------
pr = []; ls = None
for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, flags=re.S):
    try:
        d = json.loads(blob)
        if d.get('@type') == 'LegalService' or d.get('@type') == 'AccountingService': ls = d
    except Exception as e: pr.append('JSON quebrado no cabeçalho')
if not ls: pr.append('sem LegalService no cabeçalho')
else:
    if re.sub(r'\D', '', ls.get('telephone', ''))[-len(tel):] != tel: pr.append('telefone do escritório: %s' % ls.get('telephone'))
    if not C.get('sem_endereco') and (ls.get('address') or {}).get('addressLocality') != C.get('cidade'): pr.append('cidade: %s' % (ls.get('address') or {}).get('addressLocality'))
    if C.get('sem_endereco') and ls.get('address'): pr.append('endereço nos dados de um cliente sem endereço')
    if ls.get('name') != C['marca']: pr.append('nome: %s' % ls.get('name'))
for r in rotas:
    if r not in D.get('ld', {}) and r not in ('404',) and D.get('ld'): pr.append('página /%s sem dados estruturados' % r)
item(6, 'Dados estruturados', not pr, 'escritório com nome, telefone e endereço do cliente; %d páginas com dados próprios' % len(D.get('ld', {})) if not pr else '; '.join(pr[:6]))

# 7. fotos de banco --------------------------------------------------------------------
pr = []; ids = set()
for i, (_, r, _) in enumerate(secs):
    c = corpo(i); vistos = {}
    for m in re.finditer(r'<img\b[^>]*photo-([0-9]{10,}-[0-9a-f]{6,})[^>]*>', c):
        ids.add(m.group(1))
        if 'pm-foto' in m.group(0) or 'data-ft' in m.group(0): continue
        vistos[m.group(1)] = vistos.get(m.group(1), 0) + 1
banco = o.banco or next((p for p in [os.path.join(os.path.dirname(AQUI), 'registro', 'banco-de-fotos.json')] if os.path.exists(p)), '')
outros = []
if banco:
    try:
        B = json.load(open(banco, encoding='utf8')); fotos = B.get('fotos', B)
        for pid in ids:
            v = fotos.get('photo-' + pid) or fotos.get(pid)
            if isinstance(v, dict):
                cl = [c for c in (v.get('clientes') or v.get('sites') or []) if norm(str(c)) not in (norm(C['marca']), norm(C.get('slug', '')), 'modelo')]
                if cl: outros.append('%s (%s)' % (pid[:13], cl[0]))
    except Exception: pass
if outros: pr.append('%d fotos já usadas em site de outro cliente: %s' % (len(outros), ', '.join(outros[:4])))
det = '%d fotos de banco diferentes' % len(ids)
if pr: item(7, 'Fotos de banco', False, det + '; ' + '; '.join(pr))
elif not o.fotos_vistas: item(7, 'Fotos de banco', False, det + '; falta VER a folha no Chrome (fotos_folha.py): se abrem e se combinam com o texto', nc=True)
else: item(7, 'Fotos de banco', True, det + ', vistas na folha do Chrome, nenhuma de outro cliente')

# 8. rosto coberto ou cortado -----------------------------------------------------------
if not C.get('foto'): item(8, 'Rosto livre em todas as páginas', True, 'cliente sem foto: o site usa as iniciais, não há rosto para cobrir')
elif o.sem_navegador: item(8, 'Rosto livre em todas as páginas', False, 'navegador desligado nesta rodada', nc=True)
else:
    rc, out = roda(['python3', os.path.join(AQUI, 'caca.py'), o.site, '--todas', '--so-rosto', '--saida', os.path.join(o.saida, 'rosto')])
    m = re.search(r'CAÇA de .+?: (\d+) ponto\(s\) em (\d+) página', out)
    item(8, 'Rosto livre em todas as páginas', bool(m) and m.group(1) == '0', ('%s pontos em %s páginas (PC, tela baixa e celular)' % m.groups()) if m else 'a caça não rodou até o fim: ' + out[-200:], nc=not m)

# 9. escrita ------------------------------------------------------------------------------
rc, out = roda(['python3', os.path.join(AQUI, 'escrita.py'), o.site, '--saida', os.path.join(o.saida, 'escrita')])
graves = [l.strip() for l in out.splitlines() if re.search(r'palavra repetida|espaço antes|dois espaços|marca que sobrou|lorem|dado diferente|divergente|fora do dicionário|gramática', l, re.I) and not re.search(r'\b0\b', l[:40])]   # palavra fora do dicionário só passa corrigida ou aceita na revisão
marc = sorted(set(re.findall(r'\[(?:número|bairro|CEP|endereço|completar|e-mail|confirmar[^\]]*)\]', texto)))
item(9, 'Escrita', not graves and rc != 99, ('sem erro de escrita (dicionário, gramática e pontuação)' if not graves else '; '.join(graves[:5])) + ('; marcas para o cliente completar: ' + ', '.join(marc) if marc else ''), nc=(rc == 99))

# 10. OAB --------------------------------------------------------------------------------
PROIB = r'\b(especialistas?|o melhor(?! (?:momento|caminho|benefício|regra|cálculo|data|prazo|jeito))|a melhor(?! (?:data|forma|opção|regra|momento|alternativa|estratégia|saída|maneira|época|hora|idade|aposentadoria|renda|regra de transição))|os melhores|garantimos|garantia de (?:resultado|êxito|sucesso)|causas? ganhas?|\d+\s?% de (?:sucesso|êxito)|consulta gr[aá]tis|consulta gratuita|honor[aá]rios a partir|sem custo|100% de)\b'
ach = []
for m in re.finditer(PROIB, texto, flags=re.I):
    ctx = texto[max(0, m.start() - 60):m.end() + 40]
    if re.search(r'\b(?:não|nem|sem|nenhum[a]?)\b[^.]{0,60}$', texto[max(0, m.start() - 70):m.start()], flags=re.I): continue
    ach.append(re.sub(r'\s+', ' ', ctx).strip())
if 'advog' not in norm(C.get('marca', '') + texto[:3000]) and C.get('segmento', 'advocacia') != 'advocacia': item(10, 'Regras da OAB', True, 'não é site de advocacia')
else: item(10, 'Regras da OAB', not ach, 'nenhuma expressão proibida no texto' if not ach else '%d para conferir: %s' % (len(ach), ' | '.join(ach[:3])))

# 11. arquivo do zip igual ao de trabalho --------------------------------------------------
if not o.zip: item(11, 'Arquivo do zip igual ao de trabalho', False, 'zip ainda não gerado', nc=True)
else:
    try:
        z = zipfile.ZipFile(o.zip); nomes = z.namelist()
        igual = nomes == ['index.html'] and hashlib.md5(z.read('index.html')).hexdigest() == hashlib.md5(open(o.site, 'rb').read()).hexdigest()
        item(11, 'Arquivo do zip igual ao de trabalho', igual, 'index.html na raiz, idêntico ao arquivo conferido' if igual else 'zip com %s ou conteúdo diferente' % nomes)
    except Exception as e: item(11, 'Arquivo do zip igual ao de trabalho', False, str(e)[:120])

json.dump(R, open(os.path.join(o.saida, 'conferencia.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
ok = sum(1 for r in R if r['estado'] == 'ok'); nc = sum(1 for r in R if r['estado'] == 'nao-conferido')
for r in R: print('%-14s %2d. %s: %s' % ({'ok': 'OK', 'falha': 'FALHOU', 'nao-conferido': 'NÃO CONFERIDO'}[r['estado']], r['n'], r['nome'], r['detalhe']))
print('CONFERÊNCIA %d de 11 aprovados, %d reprovados, %d não conferidos' % (ok, 11 - ok - nc, nc))
sys.exit(11 - ok - nc)
