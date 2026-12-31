# semendereco.py — cliente sem endereco: tira do site montado toda cidade, endereco, mapa e paginas de cidade.
# O monta.py precisa de uma cidade para rodar (qualquer uma, so interna); este script apaga tudo dela.
# uso: python3 semendereco.py cliente.json site.html   (roda depois do monta.py e antes do confere.py)
import re, json, sys, csv, os, unicodedata, urllib.parse
KIT = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(sys.argv[1], encoding='utf-8')); ARQ = sys.argv[2]
s = open(ARQ, encoding='utf-8').read()
q = lambda x: urllib.parse.quote(x, safe='')
norm = lambda x: unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode().lower()
slug = lambda x: re.sub(r'[^a-z0-9]+', '-', norm(x)).strip('-')
cj = json.load(open(ARQ + '.cidades.json', encoding='utf-8'))
CID, UF = C['cidade'], C['uf']
EST = {r['uf']: r['nome'] for r in csv.DictReader(open(f'{KIT}/dados/estados.csv', encoding='utf-8-sig'))}[UF]
VIZ = cj['vizinhas'] + cj['extras']
TODAS = [CID] + VIZ
E = re.escape

def fim_el(s, i):
    """fim do elemento que abre em s[i] (conta aninhamento da mesma tag)"""
    tag = re.match(r'<([a-zA-Z0-9]+)', s[i:]).group(1)
    if s[i:s.find('>', i) + 1].endswith('/>') or tag in ('img', 'br', 'input', 'meta', 'link'): return s.find('>', i) + 1
    d = 0
    for m in re.finditer(r'<(/?)%s\b[^>]*>' % tag, s[i:]):
        d += -1 if m.group(1) else 1
        if d == 0: return i + m.end()
    raise ValueError('sem fim: ' + s[i:i + 80])

def tira(s, pat, flags=0):
    """apaga o elemento inteiro de cada abertura que casa com pat (pat casa na tag de abertura)"""
    n = 0
    while True:
        m = re.search(pat, s, flags)
        if not m: return s, n
        st = s.rfind('<', 0, m.start() + 1) if s[m.start()] != '<' else m.start()
        s = s[:st] + s[fim_el(s, st):]; n += 1

def tira_dentro(s, tag, pat):
    """apaga o menor elemento <tag> cujo conteudo casa com pat (pula o que nao esta dentro de um <tag>)"""
    n, pos = 0, 0
    while True:
        m = re.compile(pat).search(s, pos)
        if not m: return s, n
        st, ok = m.start(), False
        while True:
            st = s.rfind('<' + tag, 0, st)
            if st < 0: break
            if re.match(r'<%s\b' % tag, s[st:]) and fim_el(s, st) >= m.end(): ok = True; break
        if not ok: pos = m.end(); continue
        s = s[:st] + s[fim_el(s, st):]; n += 1; pos = st

log = {}
# ---------- 1. paginas de cidade ----------
rotas = re.findall(r'data-rota="([^"]*)"', s)
cid_slugs = [slug(x) for x in TODAS]
ROTAS_CID = sorted({r for r in rotas if any(re.search(r'(?:^|-)%s$' % E(c), r) for c in cid_slugs)})
for r in ROTAS_CID:
    s, n = tira(s, r'<section\b[^>]*data-rota="%s"' % E(r)); log['pag ' + r] = n
    s, n = tira(s, r'<a\b[^>]*href="#/%s"' % E(r)); log['link ' + r] = n
    s = re.sub(r'\sdata-grupo="%s"' % E(r), '', s)
# data-grupo com varias rotas (menu do modelo geral): tira da lista so as rotas de cidade
def _grupo(m):
    fica = [x for x in m.group(1).split() if x not in ROTAS_CID]
    return (' data-grupo="%s"' % ' '.join(fica)) if fica else ''
s = re.sub(r'\sdata-grupo="([^"]*)"', _grupo, s)
# ---------- 2. blocos de endereco, mapa e como chegar ----------
for nome, pat in [('mapa', r'<section\b[^>]*class="cr-mapa"'), ('como chegar', r'<section\b[^>]*id="como-chegar"'),
                  ('onde fica', r'<div\b[^>]*class="od-c\b'), ('cartao endereco', r'<div\b[^>]*class="cr-end"'),
                  ('copiar', r'<button\b[^>]*class="copiar"[^>]*data-copiar="[^"]*\[endere'), ('maps', r'<a\b[^>]*href="https://(?:www\.google\.com/maps|maps\.google|waze\.com)[^"]*"'),
                  ('iframe', r'<iframe\b[^>]*(?:google\.com/maps|maps)'), ('locais', r'<nav\b[^>]*class="mp-locais"'),
                  ('geo meta', r'<meta\b[^>]*name="(?:geo\.[a-z]+|ICBM)"')]:
    s, log[nome] = tira(s, pat)
# links internos para o "como chegar" e a sugestao "Onde fica" da busca das perguntas
s, log['link chegar'] = tira(s, r'<a\b[^>]*(?:href="#/[^"]*#como-chegar"|data-ancora="como-chegar")')
s, log['sugestao onde fica'] = tira(s, r'<button\b[^>]*data-q="endereco"')
# perguntas e itens cujo texto traz o endereco
s, log['pergunta endereco'] = tira_dentro(s, 'details', r'\[endereço\]')
s, log['pergunta onde fica'] = tira(s, r'<details\b[^>]*data-x="onde fica o escritorio')
# etiquetas com o pino e a cidade
s, log['etiqueta cidade'] = tira(s, r'<span><svg[^>]*><use href="#i-pin"></use></svg>%s</span>' % E(CID))
for tg in ('li', 'p', 'small', 'span', 'b', 'dd'):
    s, k = tira_dentro(s, tg, r'>[^<]*\[endereço\][^<]*<'); log['el ' + tg] = k
# ---------- 3. dados estruturados ----------
def limpa_ld(t):
    t = re.sub(r',\s*"address":\s*\{[^{}]*\}', '', t)
    t = re.sub(r',\s*"geo":\s*\{[^{}]*\}', '', t)
    t = re.sub(r',\s*"hasMap":\s*"[^"]*"', '', t)
    t = re.sub(r'"areaServed":\s*(?:\[[^\]]*\]|\{[^{}]*\}|"[^"]*")', '"areaServed": {"@type": "Country", "name": "Brasil"}', t)
    return t
s = re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', lambda m: m.group(1) + limpa_ld(m.group(2)) + m.group(3), s, flags=re.S)
m = re.search(r'(<script id="dados" type="application/json">)(.*?)(</script>)', s, re.S)
D = json.loads(m.group(2).replace('<\\/', '</'))
for r in ROTAS_CID: D.get('ld', {}).pop(r, None)
if isinstance(D.get('redir'), dict):
    for k, v in list(D['redir'].items()):
        alvo = v[0] if isinstance(v, list) else v
        if alvo in ROTAS_CID: D['redir'][k] = ['contato'] + (v[1:] if isinstance(v, list) else [])
if isinstance(D.get('busca'), list):
    D['busca'] = [b for b in D['busca'] if not any(r in json.dumps(b, ensure_ascii=False) for r in ROTAS_CID)]
dj = limpa_ld(json.dumps(D, ensure_ascii=False, separators=(',', ':')))
s = s[:m.start(2)] + dj.replace('</', '<\\/') + s[m.end(2):]
# vCard: sem ADR
s = re.sub(r'ADR%3B[^%]*(?:%(?!0D%0A)[0-9A-Fa-f]{2}[^%]*)*%0D%0A', '', s)
# ---------- 4. frases ----------
C_ = E(CID)
L = r'A-Za-zÀ-ÿ'
FR = [
    # bairro (sem endereco, nao tem bairro)
    (r'\s*e o escritório no \[bairro\]', ''), (r'O escritório fica no \[bairro\]\.\s*', ''),
    (r'Escritório no \[bairro\], com atendimento', 'Atendimento'),
    (r'<small>\s*·?\s*\[bairro\]\s*</small>', ''),
    (r',\s*no escritório (?:do|da|no|na|em) \[bairro\](?:,\s*em %s)?,?' % C_, ''),   # "presencial, no escritório do [bairro], em Cidade, ou on-line"
    (r'\s*·\s*%%5Bbairro%%5D,?\s*(?:em\s+)?%s' % C_, ''),            # cargo "Advogado titular · OAB [número] · %%5Bbairro%%5D, Cidade"
    (r'<em>\s*(?:\[bairro\]|%5Bbairro%5D)\s*</em>', ''),              # cartão de contato: linha só com o bairro
    (r'\s+em <small>%s</small>' % C_, ''),                          # selo "Atendimento presencial em <small>Cidade</small>"
    (r'%%20(?:em|de|no|na)%%20(?:%s|%s)' % (C_, E(q(CID))), ''),      # mensagem pronta do WhatsApp com a cidade no meio do texto codificado
    # endereco por extenso que sobrou em texto
    (r'[^<>".]*\[endereço\][^<>"]*?(?:\[CEP\]|%s\s*-\s*%s)\.?' % (C_, UF), ''),
    (r'\s*·\s*\[bairro\],?\s*(?:em\s+)?%s(?:\s*-\s*%s)?' % (C_, UF), ''),
    (r'\[bairro\]\s*·\s*%s' % C_, ''),
    # cidade com UF
    (r',?\s*(?:em|de|no|na)?\s*%s\s*(?:-|/|,|·)\s*(?:%s|%s)\b' % (C_, UF, E(EST)), ''),
    # frases de mensagem
    (r'Moro fora de %s e quero' % C_, 'Quero'), (r'Moro em %s e quero' % C_, 'Quero'),
    (r'vir até %s' % C_, 'vir até o escritório'),
    (r'(Advogad[oa][^<>"|.]{0,40}?) em %s ou on-line' % C_, r'\1: atendimento presencial ou on-line'),
    (r'(Advogad[oa][^<>"|.]{0,40}?) em %s e on-line' % C_, r'\1, presencial e on-line'),

    (r'(?<=>)em %s e (?=<span class="nq">on-line)' % C_, 'presencial e '),
    (r'(?<=>)em %s e (?=on-line)' % C_, ''), (r'(?<=>)em %s ou (?=on-line)' % C_, ''),
    (r'(?<=>)Escritório em %s(?=<)' % C_, 'Escritório'),
    (r'(?<=>)Presencial em %s, (?=<em>on-line)' % C_, 'Presencial ou '),
    (r'\s*·\s*%s(?=<)' % C_, ''), (r'(?<=>)%s\s*·\s*' % C_, ''),
    (r',?\s+(?:em|de|no|na|para|até)\s+%s(?![%s])' % (C_, L), ''),
    (r'(?<=>)em %s(?=<)' % C_, ''),
    (r'(?<=>)Em %s(?=<)' % C_, 'Na prática'),                        # rótulo "Em Cidade" dos quadros de prazo
    (r'\s*\|\s*%s(?=")' % C_, ''),
    (r'<span class="olho">%s</span>' % C_, ''),
    (r'<small></small>', ''),
    (r'\s*%s\s*·' % E(CID.upper()), ''),
    # estado (leis estaduais dos modelos)
    (r'\b(?:de|do|da) %s\b' % E(EST), 'do estado'), (r'\bEm %s\b' % E(EST), 'No estado'), (r'\bem %s\b' % E(EST), 'no estado'),
]
def frases(t):
    for _ in range(2):  # duas voltas: tirar a cidade pode deixar a frase do bairro pronta para a regra dela
        for a, b in FR: t = re.sub(a, b, t)
    return t
# no codigo (JavaScript e CSS) a cidade so aparece no mapa, que saiu: vira um nome neutro
def codigo(t):
    t = re.sub(r'\s*%s\s*·' % E(CID.upper()), '', t)  # selo em maiusculas: "... ADVOCACIA · CIDADE ·"
    t = re.sub(r'const LADO = \{[^}]*\};', 'const LADO = {};', t)
    t = re.sub(r'const CURTO = \{[^}]*\};', 'const CURTO = {};', t)
    for c in sorted(TODAS, key=len, reverse=True):
        t = re.sub(r'(?<![%s])%s(?![%s])' % (L, E(c), L.lower()), 'cidade', t)
        t = re.sub(r'(?<![%s])%s(?![%s])' % (L, E(c.upper()), L), 'CIDADE', t)
    t = re.sub(r'(?<![a-z])%s(?![a-z])' % E(slug(CID)), 'cidade', t)
    return t if t.startswith('<style') else frases(t)  # CSS (com as fontes dentro) não tem frase: passar por aqui levava mais de 1 minuto
# texto e atributos (fora de <style>, dos scripts de codigo e das imagens embutidas)
partes = re.split(r'(<style[^>]*>.*?</style>|<script(?![^>]*(?:id="dados"|application/ld\+json))[^>]*>.*?</script>|data:[a-z/+;]+base64,[A-Za-z0-9+/=]+)', s, flags=re.S)
s = ''.join((p if p.startswith('data:') else codigo(p)) if i % 2 else frases(p) for i, p in enumerate(partes))
# mensagens prontas do WhatsApp e links com texto codificado
s = re.sub(r'([?&](?:text|body|subject)=)((?:[A-Za-z0-9._~-]|%[0-9A-Fa-f]{2})+)', lambda m: m.group(1) + q(frases(urllib.parse.unquote(m.group(2)))), s)
# OAB sem estado (o estado da inscricao nao e conhecido)
s = s.replace('OAB/%s ' % UF, 'OAB ').replace('OAB%%2F%s%%20' % UF, 'OAB%20').replace('OAB/%s' % UF, 'OAB')
# titulo quebrado em palavras: "em" e a cidade em spans separados
GAP = r'(\s*(?:<span class="dest">)?\s*)'
WD = r'<span class="pw"><span class="pi" style="--i:(\d+)">'
TIT = re.compile(r'(<span class="pw"><span class="pi" style="--i:\d+">)([^<]*?)( ?</span></span>)' + GAP + WD + r'em </span></span>' + GAP + WD + C_ + r'([:,.;!?]?) </span></span>'
                 r'(?=(' + GAP + WD + r'(?:e|ou) </span></span>' + GAP + WD + r'on-line)?)')
def tit(m):
    if m.group(9) and m.group(2).strip().lower() != 'presencial':  # "... em Cidade e on-line" -> "..., presencial e on-line"
        return f'{m.group(1)}{m.group(2)},{m.group(3)}{m.group(4)}<span class="pw"><span class="pi" style="--i:{m.group(5)}">presencial </span></span>{m.group(6)}'
    return f'{m.group(1)}{m.group(2)}{m.group(8)}{m.group(3)}{m.group(4)}{m.group(6)}'
s, log['titulos'] = TIT.subn(tit, s)
s = re.sub(r'<span class="ln" style="--k:\d+"><span>(?:em %s|\s*)</span></span>' % C_, '', s)
open(ARQ, 'w', encoding='utf-8').write(s)
print({k: v for k, v in log.items() if v})
# ---------- 5. o que sobrou ----------
t = re.sub(r'data:[a-z/+;]+base64,[A-Za-z0-9+/=]+', 'DATA', s)
t = re.sub(r'<script[^>]*id="cr-geo"[^>]*>.*?</script>', '', t, flags=re.S)
t = re.sub(r'<style[^>]*>.*?</style>', '', t, flags=re.S)
sob = 0
for k in TODAS + [c.upper() for c in TODAS] + [EST, '[endereço]', '[bairro]', '[CEP]', '%5Bbairro%5D', '%5Bendere%C3%A7o%5D', 'OAB/' + UF]:
    for m in re.finditer(r'(?<![%s])%s(?![%s])' % (L, E(k), L.lower()), t):
        sob += 1
        if sob <= 40: print('FICOU', k, '|', t[max(0, m.start() - 90):m.end() + 50].replace('\n', ' '))
tn = norm(t)
for k in sorted({norm(CID), slug(CID), q(CID).lower(), '[endereco]', '[cep]'}):  # a cidade escrita de qualquer jeito (o estado sem acento, ex. 'para', e palavra comum)
    for m in re.finditer(r'(?<![a-z])%s(?![a-z])' % E(k), tn):
        sob += 1
        if sob <= 40: print('FICOU', k, '|', t[max(0, m.start() - 90):m.end() + 50].replace('\n', ' '))
print('CIDADE/ENDERECO', sob)
