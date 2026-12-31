#!/usr/bin/env python3
"""ficha.py - transforma a ficha do formulário online (Gestão 360) na entrada.json da skill, sem perder nenhuma resposta.

uso:  python3 scripts/ficha.py <ficha.json> <entrada.json> [--logo arquivo] [--foto arquivo] [--fotos f2,f3,f4]

A ficha é o JSON que o Gestão 360 entrega em /api/site?k=...: cliente, servico, logo, fotos, formulario (texto) e
respostas (campo por campo, com os mesmos nomes do formulário). Aceita também só o objeto de respostas.

Regra: TODA resposta do cliente tem um destino. Cada campo cai em um de três lugares, e os três saem no relatório
(<entrada>.ficha.md), que eu leio antes de montar:
  1. USADO      virou campo da entrada e a skill aplica sozinha;
  2. À MÃO      a skill não aplica sozinha; eu aplico na montagem e confirmo no resumo (o que o cliente não quer, site de
                que gosta, perguntas dos clientes, outra página, cores escritas);
  3. NÃO É DO SITE  respostas da parte do Google (vão para a skill do perfil Google).
Campo que o formulário ganhar e este arquivo não conhecer sai como DESCONHECIDO e é ponto aberto: a skill para de fingir que leu.
"""
import sys, os, re, json, argparse, unicodedata

def norm(t): return unicodedata.normalize('NFKD', str(t or '')).encode('ascii', 'ignore').decode().lower().strip()
def cheio(v): return bool(v) if isinstance(v, list) else bool(str(v or '').strip())
def linhas(t): return [x.strip(' -•\t') for x in re.split(r'[\n;]+', str(t or '')) if x.strip(' -•\t')]
def fone(t):
    n = re.sub(r'\D', '', str(t or '')); n = n[2:] if len(n) > 11 and n.startswith('55') else n
    return f'({n[:2]}) {n[2:-4]}-{n[-4:]}' if len(n) in (10, 11) else str(t or '').strip()
def hora(t):
    m = re.match(r'^(\d{1,2}):(\d{2})$', str(t or '').strip())
    return (f'{int(m.group(1))}h' + (m.group(2) if m.group(2) != '00' else '')) if m else str(t or '').strip()

HOME = {'qual e o seu caso?': 'sit', 'areas de atuacao': 'areas', 'sobre voce': 'prof', 'equipe': 'equipe', 'numeros do escritorio': 'numeros',
        'como funciona': 'etapas', 'perguntas frequentes': 'faq', 'mapa e onde atende': 'onde', 'avaliacoes do google': 'aval'}
PAGS = {'o escritorio': 'escritorio', 'perguntas frequentes': 'faq', 'contato': 'contato', 'blog': 'blog'}
GOOGLE = ['gtem', 'glink', 'gacesso', 'gmail', 'gprinc', 'gabriu', 'gend', 'gestr', 'gaces', 'gmais', 'gfer']
INTERNOS = ['p', 'max', 'tipo', 'env', 'vm']


def converte(ficha, logo=None, foto=None, fotos=None):
    S = dict(ficha.get('respostas') or ficha); E = {'origem': 'Formulário online (Gestão 360)'}; X = {}; usado = {}; mao = []; visto = set(INTERNOS)
    def g(k):
        visto.add(k); return S.get(k)
    def usa(k, destino):
        if cheio(S.get(k)): usado[k] = destino
    # ---------- quem é
    E['nome'] = E['marca'] = str(g('empresa') or ficha.get('cliente') or '').strip(); usa('empresa', 'nome do escritório')
    E['pessoa'] = str(g('resp') or '').strip(); usa('resp', 'nome do advogado')
    gen = norm(g('gen'))
    if gen: E['genero'] = 'f' if gen.startswith('advogada') else 'm'; usa('gen', 'gênero dos textos')
    m = re.search(r'([A-Za-z]{2})\s*[-/ ]?\s*([\d.]{3,})|([\d.]{3,})\s*[-/ ]?\s*([A-Za-z]{2})', str(g('reg') or ''))
    if m: E['oab'] = m.group(2) or m.group(3); E['oab_uf'] = (m.group(1) or m.group(4)).upper(); usa('reg', 'OAB')
    elif cheio(S.get('reg')): E['oab'] = str(S['reg']).strip(); mao.append(('reg', f'OAB sem o estado: "{S["reg"]}". Conferir com o cliente.'))
    for k, d in (('razao', 'razao_social'), ('cnpj', 'cnpj')):
        if cheio(g(k)): E[d] = str(S[k]).strip(); usado[k] = 'rodapé e política de privacidade'
    # ---------- sócios e equipe
    eq = []
    if norm(g('temsoc')) == 'sim':
        for i in range(1, int(g('nsoc') or 0) + 1):
            k = f's{i}'; p = {}
            for campo, d in (('nome', 'nome'), ('oab', 'oab'), ('cargo', 'cargo'), ('desde', 'desde'), ('form', 'formacao'), ('hist', 'sobre')):
                v = g(k + campo)
                if cheio(v): p[d] = linhas(v) if d == 'formacao' else str(v).strip(); usado[k + campo] = 'equipe'
            if p.get('nome'): eq.append(p)
    else: visto.update(['nsoc'] + [f's{i}{c}' for i in range(1, 9) for c in ('nome', 'oab', 'cargo', 'desde', 'form', 'hist')])
    if eq: E['equipe'] = eq
    usa('temsoc', 'equipe'); usa('nsoc', 'equipe')
    # ---------- contato e endereço
    E['telefone'] = fone(g('zap')); usa('zap', 'WhatsApp do site')
    E['telefone_fixo'] = fone(g('fixo')) if cheio(g('fixo')) else ''; usa('fixo', 'telefone fixo')
    em = str(g('email') or '').strip().lower(); E['email'] = em if '@' in em else ''; usa('email', 'e-mail')
    if norm(g('temend')) == 'sim':
        cep = re.sub(r'\D', '', str(g('cep') or '')); cep = f'{cep[:5]}-{cep[5:]}' if len(cep) == 8 else str(S.get('cep') or '')
        rua, num, compl, bai, cid, uf = (str(g(k) or '').strip() for k in ('rua', 'num', 'compl', 'bairro', 'cidade', 'uf'))
        E['endereco'] = f'{rua}, {num}' + (f', {compl}' if compl else '') + f' - {bai} - {cid} - {uf.upper()}, {cep}'
        E['endereco_form'] = E['endereco']
        for k in ('cep', 'rua', 'num', 'compl', 'bairro', 'cidade', 'uf'): usa(k, 'endereço')
    else:
        E['endereco'] = ''; E['sem_endereco'] = True; visto.update(['cep', 'rua', 'num', 'compl', 'bairro', 'cidade', 'uf'])
    usa('temend', 'mostrar ou não o endereço')
    for k, d in (('insta', 'instagram'), ('face', 'facebook'), ('linkedin', 'linkedin')):
        v = str(g(k) or '').strip()
        if v and not re.match(r'(?i)^(n[aã]o|n tem|-)', v): E[d] = v; usado[k] = d
    # ---------- onde e quando
    onde = [norm(x) for x in (g('onde') or [])]
    E['online'] = any('online' in x for x in onde)
    if any('escolher' in x for x in onde) and cheio(g('cidades')): E['cidades_atendidas'] = [x.strip() for x in re.split(r'[\n,;]+', str(S['cidades'])) if x.strip()]; usado['cidades'] = 'páginas de cidade'
    else: visto.add('cidades')
    usa('onde', 'onde atende (on-line, redondeza ou cidades escolhidas)')
    h24 = norm(g('h24'))
    def par(a, b): return f'das {hora(g(a))} às {hora(g(b))}' if cheio(S.get(a)) else ''
    if h24.startswith('sim'):
        E['horario'] = 'Atendimento 24 horas, todos os dias'; E['whatsapp_24h'] = True; visto.update(['abre', 'fecha', 'sexta', 'sexa', 'sexf', 'sab', 'saba', 'sabf', 'dom7', 'doma', 'domf', 'almoco'])
    else:
        seg = par('abre', 'fecha'); igual = norm(g('sexta')) != 'nao'; sex = par('sexa', 'sexf') if not igual else ''
        h = (f'Segunda a sexta, {seg}' if igual or not sex else f'Segunda a quinta, {seg}; sexta, {sex}') if seg else ''
        if norm(g('sab')) == 'sim' and par('saba', 'sabf'): h += f'; sábado, {par("saba", "sabf")}'
        else: visto.update(['saba', 'sabf'])
        if norm(g('dom7')) == 'sim' and par('doma', 'domf'): h += f'; domingo, {par("doma", "domf")}'
        else: visto.update(['doma', 'domf'])
        if igual: visto.update(['sexa', 'sexf'])
        E['horario'] = h; E['whatsapp_24h'] = 'urgencia' in h24
        if cheio(g('almoco')) and re.search(r'\d', str(S['almoco'])): E['almoco'] = str(S['almoco']).strip(); usado['almoco'] = 'pausa do almoço no selo de aberto ou fechado'
        for k in ('abre', 'fecha', 'sexta', 'sexa', 'sexf', 'sab', 'saba', 'sabf', 'dom7', 'doma', 'domf'): usa(k, 'horário')
    usa('h24', 'selo de WhatsApp 24h')
    at = [norm(x) for x in (g('atend') or [])]
    if any('agendamento' in x for x in at) and E.get('horario') and '24 horas' not in E['horario']: E['horario'] += ', com horário marcado'
    E['atendimento'] = {'agendamento': any('agendamento' in x for x in at), 'estacionamento': any('estacionamento' in x for x in at), 'acessibilidade': any('acessib' in x for x in at)}
    usa('atend', 'agendamento no horário; estacionamento e acessibilidade no cartão de endereço')
    # ---------- sobre
    m = re.search(r'(19|20)\d\d', str(g('desde') or '')); E['desde'] = int(m.group(0)) if m else None; usa('desde', 'ano em que começou')
    E['formacao'] = linhas(g('form')); usa('form', 'formação')
    E['sobre'] = ' '.join(linhas(g('hist'))); usa('hist', 'história em Quem atende')
    if cheio(g('frase')): E['frase'] = str(S['frase']).strip(); usado['frase'] = 'frase do cliente em destaque em Quem atende'
    # ---------- áreas e serviços
    areas = [str(a).strip() for a in (g('areas') or []) if str(a).strip()]; serv = [str(s).strip() for s in (g('serv') or [])]; dest = [a for a in (g('dest') or []) if a in areas]
    sa = g('servArea'); por = dict(ficha.get('servicos_por_area') or {})
    if isinstance(sa, dict):
        for k_, v_ in sa.items(): por[str(k_).strip()] = [str(x).strip() for x in (v_ if isinstance(v_, list) else re.split(r'[\n,;]+', str(v_))) if str(x).strip()]
        usado['servArea'] = 'serviços dentro da página de cada área (nunca uma página por serviço)'
    elif isinstance(sa, list):
        for it in sa:
            if isinstance(it, dict) and (it.get('area') or it.get('nome')): por[str(it.get('area') or it.get('nome')).strip()] = [str(x).strip() for x in (it.get('servicos') or it.get('serv') or []) if str(x).strip()]
        usado['servArea'] = 'serviços dentro da página de cada área (nunca uma página por serviço)'
    por = {**{norm(k_): v_ for k_, v_ in por.items()}, **por}
    A = []
    for a in dest + [x for x in areas if x not in dest]:
        A.append({'nome': a, 'inclui': list(por.get(a) or por.get(norm(a)) or []), 'destaque': a in dest})
    E['areas'] = A; E['servicos'] = serv; E['destaques'] = dest
    if A: E['descricao'] = '; '.join(a['nome'] for a in A)
    usa('areas', 'uma página por área'); usa('serv', 'serviços dentro da página de cada área'); usa('dest', 'áreas que aparecem primeiro')
    if dest: X['destaque_areas'] = 'principal'; X['area_principal'] = dest[0]
    if cheio(g('perg')):
        E['perguntas_cliente'] = linhas(S['perg'])
        mao.append(('perg', 'Perguntas que os clientes dele mais fazem. Pôr na frente as perguntas do modelo que respondem a elas; a que o modelo não responde eu respondo só com o que a lei diz (citando o artigo) ou deixo como pergunta para o cliente. Nunca inventar resposta: ' + ' | '.join(E['perguntas_cliente'])))
    # ---------- estruturação
    tam = norm(g('tam'))
    if tam: X['tamanho'] = 'enxuto' if tam.startswith('essencial') else 'completo'; X['texto'] = 'pouco' if tam.startswith('essencial') else 'completo'; usa('tam', 'Essencial = site enxuto, com pouco texto e só as páginas marcadas; Completo = todas as páginas das áreas, menos as desmarcadas')
    pags = g('pags')
    if isinstance(pags, list): X['nomes_paginas'] = {PAGS[norm(p)]: str(p).strip() for p in pags if norm(p) in PAGS}
    if isinstance(pags, list): X['paginas'] = [PAGS[norm(p)] for p in pags if norm(p) in PAGS]; X['paginas_fora'] = [v for k, v in PAGS.items() if v not in X['paginas']]; usado['pags'] = 'páginas do site (as desmarcadas saem)'
    if cheio(g('outrap')): X['outra_pagina'] = str(S['outrap']).strip(); mao.append(('outrap', f'Página a mais pedida: "{S["outrap"]}". Criar com o conteúdo que ele deu; sem conteúdo, perguntar.'))
    if norm(g('temdom')) == 'sim' and cheio(g('dom')):
        d = re.sub(r'^https?://|^www\.|/.*$', '', str(S['dom']).strip().lower()); E['dominio'] = 'https://' + d; usado['dom'] = 'domínio (versão no ar)'
    else: visto.add('dom')
    usa('temdom', 'domínio')
    home = g('home')
    if isinstance(home, list):
        X['home'] = [HOME[norm(h)] for h in home if norm(h) in HOME and (HOME[norm(h)] != 'equipe' or eq)]
        usado['home'] = 'partes da página inicial (as desmarcadas saem)'
        nd = [h for h in home if norm(h) not in HOME]
        if nd: mao.append(('home', 'Parte da página inicial que este arquivo não conhece: ' + ', '.join(nd)))
    capa = norm(g('capa'))
    if capa: X['capa'] = 'foto' if 'foto' in capa else 'logo' if 'logo' in capa else 'area' if 'area' in capa else 'auto'; usa('capa', 'o que aparece na capa')
    ef = norm(g('efeitos'))
    if ef: X['efeitos'] = 'discretos' if ef.startswith('discreto') else '3d' if '3d' in ef or 'bastante' in ef else 'marcantes'; usa('efeitos', 'pacote de efeitos: discretos, marcantes ou bastante 3D (três pacotes separados)')
    fu = norm(g('fundo'))
    if fu: X['fundo'] = 'claro' if fu.startswith('claro') else 'escuro' if fu.startswith('escuro') else 'auto'; usa('fundo', 'fundo claro ou escuro')
    es = norm(g('estilo'))
    if es: X['estilo'] = 'classico' if es.startswith('classico') else 'moderno' if es.startswith('moderno') else 'minimalista' if es.startswith('minimal') else 'auto'; usa('estilo', 'estilo')
    co = norm(g('cores'))
    if co: X['cores'] = 'logo' if 'logo' in co else 'outras' if 'outras' in co else 'auto'; usa('cores', 'cores')
    if co.startswith('outras') and cheio(g('quais')): X['cores_obs'] = str(S['quais']).strip(); mao.append(('quais', f'Cores pedidas por escrito: "{S["quais"]}". Passar como --cor na montagem e conferir no print.'))
    else: visto.add('quais')
    if cheio(g('ref')): X['referencia'] = str(S['ref']).strip(); mao.append(('ref', f'Site de que ele gosta: {S["ref"]}. Abrir, ver o que ele tem de diferente e levar o NÍVEL, nunca copiar.'))
    if cheio(g('nao')): X['nao_quer'] = str(S['nao']).strip(); mao.append(('nao', f'O QUE ELE NÃO QUER NO SITE: "{S["nao"]}". Conferir no site pronto, página por página, e escrever no resumo como foi atendido.'))
    if cheio(g('mais')): X['obs'] = str(S['mais']).strip(); mao.append(('mais', f'Pedido livre do cliente: "{S["mais"]}". Atender ou explicar no resumo por que não deu.'))
    X['wa'] = 'funil'
    E['estrutura'] = X
    # ---------- Google (não é do site, menos o link do perfil)
    fora = []
    for k in GOOGLE:
        v = g(k)
        if cheio(v): fora.append((k, v))
    gl = str(S.get('glink') or '').strip()
    if gl.startswith('http'): E['google'] = gl; usado['glink'] = 'botão de avaliações e ligação do site ao perfil'
    # ---------- arquivos
    if logo or ficha.get('logo_arquivo'): E['logo'] = logo or ficha['logo_arquivo']
    E['logos_ficha'] = [x for x in ([ficha.get('logo')] + list(ficha.get('logos') or [])) if x]; E['fotos_ficha'] = list(ficha.get('fotos') or [])
    fs = ([foto] if foto else []) + list(fotos or [])
    if fs: E['foto'] = fs[0]; E['fotos_extra'] = fs[1:]
    desc = sorted(k for k in S if k not in visto and cheio(S[k]))
    # resposta que o leitor não conhece nunca some em silêncio: vale a regra mais próxima (pedido livre do cliente) e isso vai escrito no resumo
    if desc:
        extra = '; '.join(f'{k}: {S[k] if not isinstance(S[k], list) else ", ".join(map(str, S[k]))}' for k in desc)
        X['obs'] = (X.get('obs', '') + ' | ' if X.get('obs') else '') + extra
        for k in desc: mao.append((k, f'Campo que o leitor não conhece ("{k}" = {str(S[k])[:120]}): aplicada a regra mais próxima (tratado como pedido livre do cliente). Atender e dizer no resumo; depois ensinar o campo em scripts/ficha.py e em scripts/regras.json.'))
    E['ficha_respostas'] = {k: v for k, v in S.items() if k not in INTERNOS and k not in GOOGLE and cheio(v)}   # a conferência do pedido (pedido.py) lê daqui o que o cliente marcou
    return E, dict(usado=usado, mao=mao, google=fora, desconhecido=[(k, S[k]) for k in desc], sem_logo=not E.get('logo'), sem_foto=not E.get('foto'))


def relatorio(E, R):
    L = [f'# Ficha do formulário: {E.get("nome") or "(sem nome)"}', '',
         f'- respostas usadas sozinhas pela skill: {len(R["usado"])}', f'- respostas que eu aplico à mão e confirmo no resumo: {len(R["mao"])}',
         f'- respostas da parte do Google (não são do site): {len(R["google"])}', f'- campos que este arquivo não conhece: {len(R["desconhecido"])}', '']
    if R['desconhecido']: L += ['## Campo novo no formulário: aplicada a regra mais próxima (vai no resumo)'] + [f'- {k}: {str(v)[:120]}' for k, v in R['desconhecido']] + ['Ensinar em scripts/ficha.py antes de dizer que o formulário foi atendido.', '']
    L += ['## Aplicar à mão (cada linha tem que aparecer no resumo final com o que foi feito)'] + ([f'- [{k}] {t}' for k, t in R['mao']] or ['- nada']) + ['']
    if R['sem_logo']: L += ['## Sem logo', '- Usar o nome do escritório como marca, sem inventar símbolo, e uma cor sóbria provisória. Dizer no resumo que falta a logo.', '']
    if R['sem_foto']: L += ['## Sem foto do advogado', '- Nenhuma foto de pessoa no lugar dele. Se ele marcou "Minha foto" na capa, dizer no resumo que falta a foto.', '']
    L += ['## Usado sozinho'] + [f'- {k}: {v}' for k, v in R['usado'].items()] + ['']
    if R['google']: L += ['## Parte do Google (guardar para a skill do perfil)'] + [f'- {k}: {v if not isinstance(v, list) else ", ".join(v)}' for k, v in R['google']]
    return '\n'.join(L)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('ficha'); ap.add_argument('entrada'); ap.add_argument('--logo'); ap.add_argument('--foto'); ap.add_argument('--fotos')
    o = ap.parse_args()
    F = json.load(open(o.ficha, encoding='utf-8'))
    # serviços por área: o formulário guarda uma lista só; a lista de cada área vem junto na ficha (servicos_por_area) ou do texto organizado
    if not F.get('servicos_por_area') and F.get('formulario'):
        m = re.search(r'Serviços \(dentro da página de cada área[^\n]*\n(.*?)\nDestaques:', F['formulario'], re.S)
        if m: F['servicos_por_area'] = {a.strip(): [x.strip() for x in s.split(',') if x.strip()] for a, s in (l.split(':', 1) for l in m.group(1).splitlines() if ':' in l) if norm(a) != 'outros'}
    E, R = converte(F, o.logo, o.foto, o.fotos.split(',') if o.fotos else None)
    json.dump(E, open(o.entrada, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    rel = relatorio(E, R); open(o.entrada + '.ficha.md', 'w', encoding='utf-8').write(rel); print(rel)
    sys.exit(0)
