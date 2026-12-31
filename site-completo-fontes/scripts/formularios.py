#!/usr/bin/env python3
"""formularios.py - lê os formulários do cliente (.docx) e monta o entrada.json da skill.
uso: python3 scripts/formularios.py SAIDA.json arquivo1.docx [arquivo2.docx ...] [--logo L] [--foto F] [--dominio D] [--telefone T]

Reconhece pelo conteúdo (não pelo nome do arquivo):
- Formulário de Informações para a Criação do Site: nome, advogado, OAB, endereço, WhatsApp, e-mail, redes, horário, desde quando advoga,
  formação, história e as áreas escritas em texto
- Áreas de Atuação e Serviços: uma área por linha ("Civil – consumidor, indenizações, família"), serviços e destaques
- Formulário de Estruturação do Site: as linhas marcadas com SIM (tamanho, destaque das áreas, quantidade de texto, páginas, partes da
  página inicial, cores, fundo, estilo, efeitos, fotos, botão do WhatsApp) e os campos escritos (área principal, outras cores, site de
  referência, o que não quer, observações)
Imprime o que entendeu e o que ficou faltando. Tudo o que o cliente escreveu vai para a entrada; nada é inventado.
--telefone: quando o número certo é outro (ex.: o cliente corrigiu depois do formulário). Prevalece sobre o do formulário."""
import json, re, sys, unicodedata
import docx

def norm(t): return unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower().strip()
def limpa(t): return re.sub(r'\s+', ' ', (t or '').replace('\u00a0', ' ')).strip(' .;:-–')
def sim(t): return norm(t) in ('sim', 's', 'x', 'yes', 'ok')

def paragrafos(d):
    out = [p.text for p in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            for c in r.cells: out += [p.text for p in c.paragraphs]
    return [x for x in out if x is not None]

def campo(ps, *chaves):
    """valor depois de 'Chave: valor' (ou na linha seguinte, quando a linha da chave termina em ':')"""
    for i, p in enumerate(ps):
        n = norm(p)
        for k in chaves:
            k = norm(k)
            if n.startswith(k):
                resto = re.split(r'[:?]', p, maxsplit=1)[1] if re.search(r'[:?]', p) else ''
                resto = limpa(resto)
                if resto: return resto
    return ''

def bloco_depois(ps, inicio, fim_rx):
    """linhas depois de um título até o próximo título"""
    out, dentro = [], False
    for p in ps:
        n = norm(p)
        if not dentro and n.startswith(norm(inicio)): dentro = True; continue
        if dentro:
            if re.search(fim_rx, n): break
            if limpa(p): out.append(limpa(p))
    return out

def le_informacoes(d, E):
    ps = paragrafos(d)
    v = campo(ps, 'Nome da empresa')
    v = re.sub(r'\bAdv\.?$', 'Advogado', v.strip())   # "Fulano Adv." -> "Fulano Advogado" (o gênero acerta depois)
    E['nome'] = E['marca'] = v or E.get('nome', '')
    v = campo(ps, 'Nome completo do advogado');             E['pessoa'] = v or E.get('pessoa', '')
    v = campo(ps, 'Número da OAB', 'Numero da OAB', 'OAB')
    if v:
        m = re.search(r'([A-Z]{2})\s*[-/ ]?\s*([\d.]{3,})|([\d.]{3,})\s*[-/ ]?\s*([A-Z]{2})', v)
        E['oab'] = (m.group(2) or m.group(3)) if m else v
        if m and (m.group(1) or m.group(4)): E['oab_uf'] = m.group(1) or m.group(4)
    v = campo(ps, 'Endereço completo', 'Endereco completo', 'Endereço');  E['endereco_form'] = v; E['endereco'] = endereco(v) if v else ''
    v = campo(ps, 'WhatsApp');                              E['telefone'] = fone(v)
    v = campo(ps, 'Telefone fixo');                         E['telefone_fixo'] = fone(v) if re.search(r'\d{4}', v) else ''
    v = campo(ps, 'E-mail oficial', 'E-mail', 'Email');     E['email'] = v.lower() if '@' in v else ''
    for k, rot in (('instagram', 'Instagram'), ('facebook', 'Nome do Facebook'), ('linkedin', 'LinkedIn')):
        v = campo(ps, rot)
        if v and not re.match(r'(?i)^(n[aã]o|n tem|-)', v): E[k] = v
    # horário
    seg = campo(ps, 'Horário de segunda', 'Horario de segunda'); sex = campo(ps, 'Horário de sexta', 'Horario de sexta')
    sab = campo(ps, 'Horário de sábado', 'Horario de sabado'); alm = campo(ps, 'Horário de almoço', 'Horario de almoco')
    def hh(t): return re.sub(r'\s*hs?\b', 'h', re.sub(r'(\d+)\s*(?:h|hs)?\s*(?:às|as|a|-)\s*(\d+)\s*(?:h|hs)?', r'\1h às \2h', t, flags=re.I))
    if seg:
        h = f'Segunda a sexta, das {hh(seg)}' if (not sex or norm(hh(sex)) == norm(hh(seg))) else f'Segunda a quinta, das {hh(seg)}; sexta, das {hh(sex)}'
        if sab and re.search(r'\d', sab): h += f'; sábado, das {hh(sab)}'
        E['horario'] = h.replace('das das', 'das')
        if alm and re.search(r'\d', alm): E['almoco'] = hh(alm)
    v = campo(ps, 'Necessário fazer agendamento', 'Necessario fazer agendamento')
    if norm(v).startswith('sim') and E.get('horario'): E['horario'] += ', com horário marcado'
    v = campo(ps, 'Funcionamento 24h');  E['whatsapp_24h'] = 'whats' in norm(v) or norm(v).startswith('sim')
    v = campo(ps, 'Atende também online', 'Atende tambem online');  E['online'] = norm(v).startswith('sim') if v else True
    v = campo(ps, 'Advoga desde');  m = re.search(r'(19|20)\d\d', v); E['desde'] = int(m.group(0)) if m else None
    forma = bloco_depois(ps, 'Formação', r'^-?\s*breve historia|^areas de atuacao|^5\.')
    forma = [y for x in forma for y in re.split(r'\s+(?=\d+\s*-\s)', x)]   # dois itens na mesma linha
    E['formacao'] = [re.sub(r'^\d+\s*[-.)]\s*', '', x) for x in forma if re.match(r'^\d+\s*[-.)]', x)]
    hist = bloco_depois(ps, '-Breve história', r'^areas de atuacao|^5\.') or bloco_depois(ps, 'Breve história', r'^areas de atuacao|^5\.')
    E['sobre'] = ' '.join(hist)
    txt = bloco_depois(ps, 'Áreas de atuação', r'^5\.|^atendimento$')
    if txt: E['areas_texto'] = ' '.join(txt)
    for k, rot in (('cartao_credito', 'Aceita cartão de crédito'), ('cartao_debito', 'Aceita cartão de débito'), ('dinheiro', 'Aceita dinheiro'), ('pix', 'Aceita Pix'),
                   ('estacionamento', 'Tem estacionamento'), ('acessibilidade', 'Tem entrada com acessibilidade')):
        v = campo(ps, rot)
        if v: E.setdefault('atendimento', {})[k] = norm(v).startswith('sim')

def le_areas(d, E):
    ps = paragrafos(d)
    def lista(titulo, fim):
        out = []
        for x in bloco_depois(ps, titulo, fim):
            m = re.match(r'^\d+\s*[.)-]\s*(.*)$', x)
            if m and limpa(m.group(1)): out.append(limpa(m.group(1)))
        return out
    areas = []
    for x in lista('Áreas de atuação', r'^servicos$'):
        nome, _, inc = re.split(r'\s+[–—-]\s+|\s*[–—]\s*', x, maxsplit=1)[0], None, ''
        partes = re.split(r'\s*[–—]\s*|\s+-\s+', x, maxsplit=1)
        nome = limpa(partes[0]); inc = partes[1] if len(partes) > 1 else ''
        if not re.match(r'(?i)^direito', nome): nome = 'Direito ' + {'trabalho': 'Trabalhista', 'familia': 'de Família', 'consumidor': 'do Consumidor'}.get(norm(nome), ('de ' + nome) if norm(nome).startswith('familia') else nome)
        areas.append({'nome': nome, 'inclui': [limpa(i) for i in re.split(r',|\be\b', inc) if limpa(i)]})
    if areas: E['areas'] = areas
    s = lista('Serviços', r'^destaques$')
    if s: E['servicos'] = s
    dz = lista('Destaques', r'^observacoes$')
    if dz: E['destaques'] = dz
    ob = bloco_depois(ps, 'Observações', r'^$x')
    ob = [x for x in ob if not norm(x).startswith('alguma informacao')]
    if ob: E['observacoes'] = ' '.join(ob)

GRUPOS = [  # (chave, [(palavra que reconhece a opção, valor)])
    ('tamanho', [('site enxuto', 'enxuto'), ('site completo', 'completo')]),
    ('destaque_areas', [('mesmo destaque', 'iguais'), ('area principal em destaque', 'principal')]),
    ('texto', [('pouco', 'pouco'), ('medio', 'medio'), ('completo: explicacao', 'completo')]),
    ('cores', [('seguir as cores da logo', 'logo'), ('outras cores', 'outras')]),
    ('fundo', [('claro', 'claro'), ('escuro', 'escuro'), ('sem preferencia', 'auto')]),
    ('estilo', [('classico', 'classico'), ('moderno', 'moderno'), ('minimalista', 'minimalista')]),
    ('efeitos', [('discretos', 'discretos'), ('marcantes', 'marcantes')]),
    ('wa', [('abre a conversa diretamente', 'direto'), ('pergunta qual e o caso', 'funil')]),
]
def le_estrutura(d, E):
    X = E.setdefault('estrutura', {})
    for t in d.tables:
        linhas = [[c.text.strip() for c in r.cells] for r in t.rows]
        if not linhas: continue
        cab = norm(' '.join(linhas[0]))
        if cab.startswith('sim ou nao'):
            corpo = linhas[1:]; ops = [(sim(r[0]), norm(r[1] if len(r) > 1 else ''), r) for r in corpo]
            txt = ' '.join(o for _, o, _ in ops)
            if 'o escritorio' in txt and 'contato' in txt:   # páginas
                X['paginas'] = []
                for s_, o, r in ops:
                    if not s_: continue
                    if 'outra pagina' in o: X['paginas'] += [limpa(x) for x in re.split(r',|;| e ', r[2] if len(r) > 2 else '') if limpa(x)]
                    elif 'escritorio' in o: X['paginas'].append('escritorio')
                    elif 'cidade' in o: X['paginas'].append('area-na-cidade')
                    elif 'contato' in o: X['paginas'].append('contato')
                continue
            if 'qual e o seu caso' in txt or 'sobre o advogado' in txt:   # partes da página inicial
                mapa = [('qual e o seu caso', 'sit'), ('areas de atuacao', 'areas'), ('sobre o advogado', 'prof'), ('como funciona', 'etapas'), ('mapa', 'onde'),
                        ('artigos', 'art'), ('perguntas', 'faq'), ('depoimentos', 'dep')]
                X['home'] = [v for s_, o, _ in ops if s_ for k, v in mapa if o.startswith(k)]
                continue
            if 'vou enviar fotos' in txt or 'imagens ilustrativas' in txt:
                X['fotos'] = [('proprias' if 'vou enviar' in o else 'ilustrativas-sem-rosto' if 'sem rosto' in o else 'ilustrativas') for s_, o, _ in ops if s_]
                continue
            for chave, opcoes in GRUPOS:
                if all(any(k in o for _, o, _ in ops) for k, _ in opcoes[:2]):
                    for s_, o, _ in ops:
                        if s_:
                            for k, v in opcoes:
                                if k in o: X[chave] = v; break
                    break
        else:   # campos escritos: rótulo na primeira coluna, valor na segunda
            for r in linhas:
                if len(r) < 2 or not limpa(r[1]): continue
                n = norm(r[0])
                if n.startswith('area principal'): X['area_principal'] = limpa(r[1])
                elif n.startswith('outras cores'): X['cores_obs'] = limpa(r[1])
                elif n.startswith('site de que voce gosta'): X['referencia'] = re.sub(r'\?.*$', '', limpa(r[1]))
                elif n.startswith('o que voce nao quer'): X['nao_quer'] = limpa(r[1])
                elif n.startswith('mais alguma coisa'): X['obs'] = limpa(r[1])

def fone(t):
    d = re.sub(r'\D', '', t or '')
    if d.startswith('55') and len(d) > 11: d = d[2:]
    if len(d) == 11: return f'({d[:2]}) {d[2:7]}-{d[7:]}'
    if len(d) == 10: return f'({d[:2]}) {d[2:6]}-{d[6:]}'
    return limpa(t)

def endereco(t):
    """'Rua X, 670, sala 02, Bairro Cidade Nova, CEP: 31.170-200 – Belo Horizonte/MG' -> 'Rua X, 670, sala 02 - Cidade Nova - Belo Horizonte - MG, 31170-200'"""
    t = limpa(t)
    cep = re.search(r'(\d{2})\.?(\d{3})-?(\d{3})', t); cep_s = f'{cep.group(1)}{cep.group(2)}-{cep.group(3)}' if cep else ''
    s = re.sub(r'(?i)cep:?\s*\d{2}\.?\d{3}-?\d{3}', ' ', t)
    m = re.search(r'([A-ZÀ-Úa-zà-ú\' ]+?)\s*[/-]\s*([A-Z]{2})\b', s)
    cidade, uf = (limpa(m.group(1)), m.group(2)) if m else ('', '')
    if m: s = s[:m.start()] + s[m.end():]
    b = re.search(r'(?i)\bbairro:?\s+([^,–-]+)', s); bairro = limpa(b.group(1)) if b else ''
    if b: s = s[:b.start()] + s[b.end():]
    rua = limpa(re.sub(r'\s*[,–-]\s*$', '', re.sub(r'(\s*,\s*)+', ', ', s)).strip(' ,–-'))
    rua = re.sub(r'\bDr\.\s*', 'Doutor ', rua)
    partes = [rua] + [x for x in (bairro, cidade, uf) if x]
    return ' - '.join(partes) + (f', {cep_s}' if cep_s else '')

def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    saida = sys.argv[1]; args = sys.argv[2:]
    opc = {}
    for k in ('--logo', '--foto', '--dominio', '--telefone'):
        if k in args: i = args.index(k); opc[k[2:]] = args[i + 1]; del args[i:i + 2]
    E = {'origem': 'Formulário'}
    for f in args:
        d = docx.Document(f); tudo = norm(' '.join(paragrafos(d))[:3000])
        if 'formulario de estruturacao' in tudo or 'tamanho do site' in tudo: le_estrutura(d, E); print('estruturação:', f)
        elif 'areas de atuacao e servicos' in tudo: le_areas(d, E); print('áreas e serviços:', f)
        else: le_informacoes(d, E); print('informações:', f)
    if opc.get('telefone'): E['telefone_formulario'] = E.get('telefone'); E['telefone'] = fone(opc['telefone'])
    for k in ('logo', 'foto', 'dominio'):
        if opc.get(k): E[k] = opc[k]
    # descrição (define o modelo) e o que falta
    if E.get('areas'):
        E['descricao'] = '; '.join(a['nome'] + (' (' + ', '.join(a['inclui']) + ')' if a['inclui'] else '') for a in E['areas'])
        if len(E['areas']) > 1: E['modelo'] = 'geral'
    elif E.get('areas_texto'): E['descricao'] = E['areas_texto']
    if E.get('pessoa') and not E.get('genero'):
        E['genero'] = 'f' if re.search(r'(?i)\badvogada\b|\bdra\b', json.dumps(E, ensure_ascii=False)) else 'm'
    if E.get('genero') == 'f': E['nome'] = E['marca'] = re.sub(r'Advogado$', 'Advogada', E.get('nome', ''))
    print('CONFIRA: nome e acento do nome (o formulário pode vir sem acento):', E.get('nome'), '/', E.get('pessoa'))
    falta = [k for k in ('nome', 'telefone', 'endereco', 'oab', 'logo') if not E.get(k)]
    json.dump(E, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(E, ensure_ascii=False, indent=1))
    print('FALTA:', ', '.join(falta) if falta else 'nada obrigatório')

if __name__ == '__main__': main()
