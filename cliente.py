# cliente.py — monta o JSON do cliente direto do resultado do painel (nome, telefone, endereco), sem digitar ficha a mao.
# uso: python3 cliente.py PAINEL.json [opcoes]   (PAINEL.json = resposta do painel, ou so o item; "-" le da entrada)
#   --foto CAMINHO  --desc "descricao do Google"  --genero m|f  --modelo AREA  --pessoa "Nome Completo"
#   --curta "Nome Curto"  --marca "Marca"  --escritorio  --origem "WhatsApp 7"  --tel 55999999999  --pasta /home/claude/clientes
# Saida: grava <pasta>/<slug>.json e imprime o caminho. Linhas "CONFIRA" pedem uma olhada (genero ou pessoa/escritorio incerto).
import re, sys, json, os, csv, unicodedata, argparse, urllib.parse
KIT = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('painel'); ap.add_argument('--foto'); ap.add_argument('--desc', default=''); ap.add_argument('--seg', default=''); ap.add_argument('--genero'); ap.add_argument('--modelo')
ap.add_argument('--pessoa'); ap.add_argument('--curta'); ap.add_argument('--marca'); ap.add_argument('--escritorio', action='store_true')
ap.add_argument('--origem', default=''); ap.add_argument('--tel'); ap.add_argument('--pasta', default='/home/claude/clientes')
ap.add_argument('--previas', default=os.environ.get('PREVIAS', '/home/claude/previas'))
A = ap.parse_args()
raw = sys.stdin.read() if A.painel == '-' else (open(A.painel, encoding='utf-8').read() if os.path.exists(A.painel) else A.painel)
P = json.loads(raw); P = P['items'][0] if isinstance(P, dict) and 'items' in P else (P[0] if isinstance(P, list) else P)
norm = lambda x: unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode().lower()
slug = lambda x: re.sub(r'[^a-z0-9]+', '-', norm(x)).strip('-')
LIG = {'de', 'da', 'do', 'das', 'dos', 'e'}
def tit(t):  # MAIUSCULAS -> Titulo, com de/da/do minusculos
    if t.upper() != t: return t
    return ' '.join(w.lower() if w.lower() in LIG and i else w.capitalize() for i, w in enumerate(t.lower().split()))
avisos = []
# ---------- telefone ----------
tel = re.sub(r'\D', '', A.tel or P.get('telefone', ''))[-11:]
# ---------- nome ----------
nome = tit(re.sub(r'\s+', ' ', P.get('nome', '')).strip())
PROF = r'(?:advogad[oa]s?|advocacia|escrit[oó]rio|sociedade|associad[oa]s|consultoria|assessoria|jur[ií]dic[oa]s?)'
AREA = r'(?:criminal|criminalista|previdenci[aá]ri[oa]|previdenciarista|trabalhista|tribut[aá]ri[oa]|empresarial|imobili[aá]ri[oa]|condominial|banc[aá]ri[oa]|c[ií]vel|de fam[ií]lia|familiar|do consumidor|de tr[aâ]nsito|da sa[uú]de|e consultoria|especializad[oa])'
segs = [s.strip() for s in re.split(r'\s+[-–—|]\s+|\s*\|\s*', nome) if s.strip()]
TITULO = re.compile(r'^(?:Dr|Dra|Doutor|Doutora)\.?\s+', re.I)
firma = bool(A.escritorio) or bool(re.search(r'&|\badvogados\b|associad|sociedade', nome, re.I))
pessoa, marca_seg, com_titulo = None, None, bool(TITULO.search(nome))
for s in segs:
    s0 = TITULO.sub('', s)
    m = re.match(r'(?i)%s(?:\s+%s)*\s+(.+)$' % (PROF, AREA), s0)  # "Advocacia Criminal Gabriely Bacon"
    cand = m.group(1) if m else re.split(r'(?i)\s+%s\b' % PROF, s0)[0]
    cand = re.sub(r'(?i)\s+%s$' % AREA, '', cand).strip(' ,.')
    pal = [w for w in cand.split() if w.lower() not in LIG]
    if re.search(r'(?i)\badvocacia\b', s0) and not marca_seg: marca_seg = s0
    if len(pal) >= 2 and not re.search(r'(?i)\b%s\b' % PROF, cand) and '&' not in cand:
        pessoa = cand; break
if A.pessoa: pessoa = A.pessoa
if pessoa and firma and not A.pessoa and not com_titulo: pessoa = None
if not pessoa: firma = True
if firma and not A.pessoa: pessoa = segs[0] if segs else nome
nomes = [w for w in (pessoa or '').split() if w.lower() not in LIG and not re.match(r'^\w\.?$', w) and not w.endswith('.')]
curta = A.curta or (' '.join(nomes[:2]) if not firma else re.sub(r'(?i)\s+%s.*$' % PROF, '', segs[0]).strip() or segs[0])
if not firma and not com_titulo and not re.search(r'(?i)\badvogad[oa]\b', nome) and not marca_seg:
    avisos.append('pessoa ou escritório? (usei pessoa: %s)' % pessoa)
# ---------- genero ----------
txt = norm(nome + ' ' + A.desc)
if A.genero: g = A.genero
elif re.search(r'\bdra\b|\badvogada\b|\bdoutora\b', txt): g = 'f'
elif firma: g = 'm'
elif re.search(r'\bdr\b|\badvogado\b|\bdoutor\b', txt): g = 'm'
else:
    p1 = norm(nomes[0]) if nomes else ''
    MASC_A = {'luca', 'nicola', 'joshua', 'jonatha', 'andrea', 'gianluca', 'mattia', 'elia', 'juca'}
    FEM = ('a', 'y', 'ely', 'eli', 'iele', 'ielle', 'ise', 'ice', 'ane', 'iane', 'ene', 'ine', 'one', 'ete', 'th', 'ah', 'ilde', 'iris', 'ruth', 'beatriz', 'raquel', 'isabel', 'ingrid', 'ester', 'mirian', 'miriam', 'carmen', 'ellen', 'karen', 'kelly', 'shirley', 'thais', 'lais', 'ines', 'lis', 'liz', 'luz', 'rute', 'dulce', 'cleide', 'neide', 'leide', 'aline', 'jaqueline', 'simone')
    if p1 in MASC_A: g = 'm'
    elif p1.endswith(FEM) and p1 not in {'jose', 'jorge', 'felipe', 'henrique', 'andre', 'guilherme', 'alexandre', 'davi', 'levi', 'eli', 'rene', 'renne', 'darcy', 'nathan', 'ronny'}: g = 'f'
    else: g = 'm'
    avisos.append('gênero pelo nome "%s": %s' % (nomes[0] if nomes else '?', 'feminino' if g == 'f' else 'masculino'))
titulo = '' if firma else ('Dra.' if g == 'f' else 'Dr.')
# ---------- modelo (area) ----------
AREAS = [('familia-e-sucessoes', r'familia|divorcio|pensao|guarda|inventario|heranca|sucesso'), ('trabalhista', r'trabalhist|trabalho|rescis|\bclt\b'),
         ('tributario', r'tributari|imposto|\birpf\b|fiscal'), ('consumidor', r'consumidor'), ('criminal', r'criminal|penal\b'),
         ('previdenciario', r'previdenci|\binss\b|aposentadoria|\bbpc\b|\bloas\b'), ('bancario', r'bancari|revisional|juros|financiamento|superendivid'),
         ('imobiliario', r'imobiliari|imove|usucapi|condomin|aluguel'), ('transito', r'transito|\bcnh\b|multas'),
         ('empresarial', r'empresarial|empresas|societari|marcas|licitac'), ('saude', r'saude|erro medico')]
# Areas ditas com todas as letras (nome + descricao). Mais de uma = o site junta os segmentos (junta.py); a primeira e a principal.
FORTES = [('familia-e-sucessoes', r'(?<!sua )(?<!da )(?<!uma )(?<!em )\bfamilia\b|familiarista|divorcio|inventario|pensao aliment|guarda (?:de|dos|e|compart)|\bsucess(?:oes|orio)'),
          ('trabalhista', r'trabalhist|direito do trabalho'), ('tributario', r'tributari|imposto de renda|\birpf\b'), ('consumidor', r'consumidor|consumerist'),
          ('criminal', r'criminal|\bpenal\b'), ('previdenciario', r'previdenci|\binss\b|aposentadoria|\bbpc\b|\bloas\b'), ('bancario', r'\bbancari[oa]s?\b|superendivid|revisional'),
          ('imobiliario', r'imobiliari|usucapi|condominial'), ('transito', r'\btransito\b(?! em julgado)|\bcnh\b'), ('empresarial', r'empresarial|societari'),
          ('saude', r'direito (?:da|a|medico e da) saude|plano de saude|planos de saude|direito medico|erro medico')]
def fortes(t): return [x for _, x in sorted((m.start(), a) for a, rx in FORTES for m in [re.search(rx, norm(t))] if m)]
if A.modelo: modelo = A.modelo
else:
    varias = list(dict.fromkeys(fortes(A.seg) or fortes(nome) + fortes(A.desc)))   # --seg: o que o vendedor escreveu no pedido manda
    if varias:
        if len(varias) > 4: avisos.append('atende %d áreas; o site juntou as 4 primeiras: %s' % (len(varias), ', '.join(varias[:4])))
        elif len(varias) > 1: avisos.append('o site juntou os segmentos: ' + ', '.join(varias))
        modelo = '+'.join(varias[:4])
    else:
        achou = sorted((m.start(), a) for a, rx in AREAS for m in [re.search(rx, re.sub(r'\b(?:sua|sua propria|uma|em|minha) familia\b', '', norm(A.desc)) or norm(nome))] if m)
        modelo = achou[0][1] if achou else 'geral'
        if not achou and A.desc == '': avisos.append('sem descrição do Google: modelo geral')
# ---------- endereco ----------
ABR = [(r'\bR\.\s*', 'Rua '), (r'\bAv\.\s*', 'Avenida '), (r'\bAl\.\s*', 'Alameda '), (r'\bTv\.\s*', 'Travessa '), (r'\bP[çc]a?\.\s*', 'Praça '),
       (r'\bEstr\.\s*', 'Estrada '), (r'\bRod\.\s*', 'Rodovia '), (r'\bDr\.\s*', 'Doutor '), (r'\bDra\.\s*', 'Doutora '), (r'\bProf\.\s*', 'Professor '),
       (r'\bProfa\.\s*', 'Professora '), (r'\bSen\.\s*', 'Senador '), (r'\bDes\.\s*', 'Desembargador '), (r'\bPres\.\s*', 'Presidente '), (r'\bCel\.\s*', 'Coronel '),
       (r'\bGen\.\s*', 'General '), (r'\bEng\.\s*', 'Engenheiro '), (r'\bSra\.\s*', 'Senhora '), (r'\bSto\.\s*', 'Santo '), (r'\bSta\.\s*', 'Santa '),
       (r'\bVer\.\s*', 'Vereador '), (r'\bDep\.\s*', 'Deputado '), (r'\bGov\.\s*', 'Governador '), (r'\bMal\.\s*', 'Marechal '), (r'\bCap\.\s*', 'Capitão '), (r'\bJd\.\s*', 'Jardim '), (r'\bVl\.\s*', 'Vila ')]
def longo(t):
    for a, b in ABR: t = re.sub(a, b, t)
    return re.sub(r'\s+', ' ', t).strip()
def curto(t): return re.sub(r'^Rua ', 'R. ', re.sub(r'^Avenida ', 'Av. ', re.sub(r'\bDoutor ', 'Dr. ', t)))
end = re.sub(r',?\s*Brasil\s*$', '', P.get('endereco', '') or '').strip()
sem_end = not end
cep = (re.search(r'\d{5}-?\d{3}', end) or [None])[0]
cep = (cep[:5] + '-' + cep[-3:]) if cep else '[CEP]'
pre = re.sub(r',?\s*\d{5}-?\d{3}.*$', '', end).strip(' ,')
mu = re.search(r'\s+-\s+([A-Z]{2})$', pre)
cidade = uf = None; antes = ''
if mu:
    uf, resto = mu.group(1), pre[:mu.start()]
    corte = max(resto.rfind(' - ') + 3 if ' - ' in resto else 0, resto.rfind(', ') + 2 if ', ' in resto else 0)
    cidade, antes = resto[corte:].strip(), resto[:corte].rstrip(' ,-').strip()
mc = cidade
rua = numero = bairro = None
if mc:
    partes = [p.strip() for p in re.split(r'\s+-\s+', antes) if p.strip()]
    COMP = r'(?i)^(?:sl|sala|salas|cj|conj|conjunto|andar|bloco|bl|loja|lj|apto|ap|casa|box|t[eé]rreo|\d+º? andar)\b'
    ir = next((i for i, p in enumerate(partes) if re.search(r'(?i)^(?:r|rua|av|avenida|al|alameda|tv|travessa|p[çc]a?|pra[çc]a|estr|estrada|rod|rodovia|largo|lgo|via|quadra|qd)\b', p)), None)
    if ir is None and partes: ir = 0 if re.search(r',\s*\d', partes[0]) or len(partes) > 1 else None
    comp = []
    if ir is not None:
        r0 = partes[ir]; mn = re.match(r'(.+?),\s*(.+)$', r0)
        rua, numero = (mn.group(1), mn.group(2)) if mn else (r0, None)
        for p in partes[ir + 1:]:
            if re.search(COMP, p): comp.append(re.sub(r'(?i)^sl\b\.?', 'sala', re.sub(r'(?i)^cj\b\.?', 'conjunto', p)))
            else: bairro = p
    elif partes: bairro = partes[-1]
    if numero and comp: numero = numero + ', ' + ', '.join(comp)
if not cidade:
    sem_end = True
if sem_end:
    # cidade so interna (o semendereco.py apaga tudo dela): a capital do DDD
    ddd = tel[:2]
    MUN = list(csv.DictReader(open(f'{KIT}/dados/municipios.csv', encoding='utf-8')))
    UFS = {r['codigo_uf']: r['uf'] for r in csv.DictReader(open(f'{KIT}/dados/estados.csv', encoding='utf-8-sig'))}
    cands = [m for m in MUN if m['ddd'] == ddd]
    m0 = next((m for m in cands if m.get('capital') == '1'), cands[0] if cands else MUN[0])
    cidade, uf = m0['nome'], UFS[m0['codigo_uf']]
    rua = numero = bairro = None; cep = '[CEP]'
rua_l = longo(rua) if rua else '[endereço]'
dados = {
    'genero': g, 'modelo': modelo, 'marca': A.marca or (tit(marca_seg) if (marca_seg and not firma) else (tit(segs[0]) if firma else f'{curta} Advocacia')),
    'pessoa': pessoa if not firma else (A.marca or tit(segs[0])), 'titulo': titulo, 'pessoa_curta': curta,
}
pn = [w for w in dados['pessoa'].split() if w]
dados['vcard_nome'] = urllib.parse.quote(pn[-1], safe='') + '%3B' + urllib.parse.quote(' '.join(pn[:-1]), safe='') if len(pn) > 1 else urllib.parse.quote(pn[0] if pn else 'Advocacia', safe='')
dados['dominio'] = slug(curta).replace('-', '') + '.adv.br'
ini = [w for w in curta.replace('&', ' ').split() if w.lower() not in LIG]
dados['letras'] = [ini[0][0].upper(), (ini[-1][0] if len(ini) > 1 else ini[0][1:2] or ini[0][0]).upper()]
dados['iniciais'] = ''.join(dados['letras'])
dados.update({'rua_longa': rua_l, 'rua_curta': curto(rua_l) if rua else '[endereço]', 'numero': longo(numero) if numero else '[número]',
              'bairro': longo(bairro) if bairro else '[bairro]', 'cep': cep, 'tel': tel, 'cidade': cidade, 'uf': uf})
if A.foto: dados['foto'] = A.foto
if firma: dados['escritorio'] = True
if sem_end:
    dados['sem_endereco'] = True; dados['olho'] = f"{curta} · {'Advocacia' if firma else ('Advogada' if g == 'f' else 'Advogado')}"
else:
    p1 = curta.split()[0]
    dados['olho'] = next(o for o in [f'{curta} · {cidade}, {uf}', f'{curta} · {cidade}', f'{titulo} {p1} · {cidade}, {uf}'.strip(), f'{p1} · {cidade}', curta] if len(o) <= 28)
s0 = slug(dados['marca'])
dados['slug'] = s0 if not os.path.exists(f'{A.previas}/{s0}') else f'{s0}-{slug(cidade)}'
if A.origem: dados['origem'] = A.origem
os.makedirs(A.pasta, exist_ok=True)
saida = f"{A.pasta}/{dados['slug']}.json"
json.dump(dados, open(saida, 'w', encoding='utf-8'), ensure_ascii=False)
print(json.dumps(dados, ensure_ascii=False))
for a in avisos: print('CONFIRA', a)
print('ARQUIVO', saida)
