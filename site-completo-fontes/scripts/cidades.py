#!/usr/bin/env python3
"""cidades.py - SEO local: uma página para cada cidade em volta do escritório (as mesmas da área de atendimento do perfil Google),
cada uma com dados que só valem para ela, para o Google não tratar como página repetida:
- distância real até o escritório (em linha reta, pelas coordenadas do IBGE) e para que lado fica;
- botão "Como chegar" com a rota saindo daquela cidade até o endereço do escritório;
- as cidades vizinhas dela que o escritório também atende (links);
- perguntas com resposta de verdade (precisa ir até o escritório? como marcar? quais assuntos?), montadas com os dados do cliente;
- as áreas do cliente em quadros com foto e a chamada.
Nada é inventado: o que não se sabe (tempo de viagem, fórum, população) não entra.
Lista de cidades: entrada "cidades_atendidas" (a lista do perfil Google) ou, sem ela, as cidades vizinhas que a etapa 1 pôs no site.
As páginas de cidade que já vêm do modelo ganham o mesmo bloco de distância e vizinhas."""
import math, random, re, sys, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'motor'))
from comum import geo, slug

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))
def lado(de, para):
    """para que lado 'para' fica de 'de' (oito direções)"""
    ang = (math.degrees(math.atan2(para[1] - de[1], para[0] - de[0])) + 360) % 360
    return ['norte', 'nordeste', 'leste', 'sudeste', 'sul', 'sudoeste', 'oeste', 'noroeste'][int((ang + 22.5) // 45) % 8]
def lista_e(xs): return (', '.join(xs[:-1]) + ' e ' + xs[-1]) if len(xs) > 1 else (xs[0] if xs else '')

def gera(M, E, semente, maximo=8):
    c = M['cli']; cid, uf = c.get('cidade'), c.get('uf')
    if not cid or not uf: return 0, 0
    base = geo(cid, uf)
    if not base: return 0, 0
    nomes = [x.strip() for x in (E.get('cidades_atendidas') or c.get('cidades') or []) if isinstance(x, str) and x.strip() and x.strip().lower() != cid.lower()]
    nomes = list(dict.fromkeys(nomes))
    pontos = {n: geo(n, uf) for n in nomes}; pontos = {n: g for n, g in pontos.items() if g}
    rnd = random.Random(str(semente) + 'cidades')
    areas = [a for a in M.get('areas') or []]
    ns = [a.get('curto') or a['nome'] for a in areas]
    rotas_cid = {x['nome']: x['rota'] for x in M.get('cidades') or []}
    site = (c.get('site') or '').rstrip('/')
    end = ', '.join(x for x in (c.get('rua'), c.get('bairro'), f'{cid} - {uf}', c.get('cep')) if x)
    online = bool(c.get('online') or (M.get('online') or {}).get('paineis'))
    novas = 0; marcadas = 0
    # páginas novas
    for n in sorted(pontos, key=lambda n: km(base, pontos[n]))[:maximo]:
        if n in rotas_cid: continue
        r = 'advogado-em-' + slug(n)
        if any(p['rota'] == r for p in M['paginas']): continue
        d = km(base, pontos[n]); dk = max(1, round(d))
        h1 = [f'Advogado para quem mora em {n}', f'Atendimento jurídico para {n}', f'Advogado perto de {n}'][rnd.randrange(3)]
        lead = (f'O escritório fica em {cid}, a cerca de {dk} km de {n} em linha reta. '
                + (f'A conversa pode ser presencial, com hora marcada, ou on-line, sem sair de {n}.' if online else f'O atendimento é presencial, com hora marcada.'))
        desc = f'{c["nome"]}: escritório em {cid}, a cerca de {dk} km de {n}' + (', com atendimento on-line' if online else '') + (f'. {lista_e(ns)}.' if ns else '.')
        if len(desc) < 122: desc += f' Atendimento presencial com hora marcada em {cid}' + (' ou on-line.' if online else '.')   # nome curto de escritório e de cidade deixava a descrição com menos de 120 letras (reprovava no SEO)
        if len(desc) < 122: desc += ' Fale com o escritório pelo WhatsApp.'
        faq = [{'q': f'Quem mora em {n} precisa ir até {cid}?',
                'a': (f'<p>Não necessariamente. A conversa pode ser on-line, por vídeo ou telefone, e os documentos podem ser enviados pelo WhatsApp' + (' ou por e-mail' if c.get('email') else '') + '. '
                      if online else '<p>') + (f'Para o atendimento presencial, o endereço do escritório é {end}, a cerca de {dk} km de {n} em linha reta.</p>' if c.get('rua') else f'O escritório fica em {cid}, a cerca de {dk} km de {n} em linha reta.</p>')},
               {'q': f'Como marcar o atendimento estando em {n}?',
                'a': f'<p>Pelo WhatsApp {c.get("tel_fmt") or ""}: você conta em poucas linhas o que aconteceu e o escritório combina o dia e o horário' + (f' ({c["horario"][0].lower() + c["horario"][1:]})' if c.get('horario') else '') + '.</p>'}]
        if ns: faq.append({'q': f'Quais assuntos o escritório atende para quem mora em {n}?', 'a': f'<p>{lista_e([x if x.lower().startswith(("direito", "advocacia")) or " " in x else "Direito " + ("do " if x.lower() in ("consumidor", "trabalho") else "") + x for x in ns])}, com a mesma atenção dada a quem é de {cid}.</p>'})
        blocos = [{'k': 'cidade-dados', 'olho': 'Distância e acesso', 'h2': f'De {n} até o escritório', 'cidade': n, 'ps': [], 'lis': [], 'faq': [], 'html': ''},
                  {'k': 'cartoes', 'olho': 'Áreas de atuação', 'h2': f'O que o escritório atende para quem mora em {n}', 'ps': [], 'lis': [], 'faq': [], 'html': '',
                   'itens': [{'t': a['nome'], 'd': a.get('lead') or '', 'rota': a['rota']} for a in areas]},
                  {'k': 'funil', 'olho': 'Comece por aqui', 'h2': f'Qual é a sua situação?', 'ps': ['Escolha a frase que mais se parece com o seu caso. Em poucas respostas, a mensagem para o escritório já sai pronta.'], 'lis': [], 'faq': [], 'html': ''},
                  {'k': 'faq', 'olho': 'Dúvidas', 'h2': f'Dúvidas de quem mora em {n}', 'ps': [], 'lis': [], 'faq': faq, 'html': ''},
                  {'k': 'chamada', 'olho': 'Atendimento', 'h2': f'Fale com o escritório sem sair de {n}' if online else f'Fale com o escritório', 'ps': [f'Conte em poucas linhas o que aconteceu. O escritório responde e combina a conversa' + (' presencial em ' + cid + ' ou on-line.' if online else ' em ' + cid + '.')], 'lis': [], 'faq': [], 'html': ''}]
        p = {'tipo': 'cidade', 'rota': r, 'h1': h1, 'title': (lambda t_, c_: t_ if len(t_) <= 60 else (f'Advogado para {n} | {c_.get("curta") or c_["nome"]}' if len(f'Advogado para {n} | {c_.get("curta") or c_["nome"]}') <= 60 else (f'Advogado para {n}: atendimento presencial e on-line' if len(f'Advogado para {n}: atendimento presencial e on-line') <= 60 else f'Advogado para {n}: presencial e on-line'[:60].rsplit(' ', 1)[0])))(f'Advogado para {n} | {c["nome"]}', c), 'desc': desc[:158], 'lead': lead, 'olho': 'Onde atende',
             'pontos': [f'{dk} km até o escritório, em linha reta'] + (['Atendimento on-line por vídeo ou telefone'] if online else []) + ['Documentos pelo WhatsApp'],
             'foto': None, 'blocos': blocos, 'gerada': True, 'wa': f'{c.get("ola") or "Olá!"} Moro em {n} e gostaria de falar com o escritório.'}
        fp = next((x.get('foto') for x in M['paginas'] if x['tipo'] == 'cidade' and x.get('foto')), None)
        p['foto'] = fp
        M['paginas'].append(p); M.setdefault('cidades', []).append({'nome': n, 'rota': r, 'h1': h1})
        url = f'{site}/#/{r}'
        M['ld'][r] = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'WebPage', 'name': p['title'], 'url': url, 'description': p['desc'], 'about': {'@type': 'City', 'name': n}},
            {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', q['a'])}} for q in faq]},
            {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': f'{site}/#/'},   # caminho da página, como nas outras
                                                            {'@type': 'ListItem', 'position': 2, 'name': f'Advogado em {n}', 'item': url}]}]}
        novas += 1
    # todas as páginas de cidade vizinha (as novas e as do modelo) ganham distância, lado e vizinhas
    rotas_cid = {x['nome']: x['rota'] for x in M.get('cidades') or []}
    for p in M['paginas']:
        if p['tipo'] != 'cidade': continue
        n = next((x['nome'] for x in M.get('cidades') or [] if x['rota'] == p['rota']), None)
        if not n or n.lower() == cid.lower() or n not in pontos and not geo(n, uf): continue
        g = pontos.get(n) or geo(n, uf); d = km(base, g)
        viz = sorted([(km(g, pontos[o]), o) for o in pontos if o != n], key=lambda t: t[0])[:3]
        info = {'cidade': n, 'km': max(1, round(d)), 'lado': lado(base, g), 'sede': cid, 'uf': uf, 'end': end,
                'vizinhas': [{'nome': o, 'km': max(1, round(k)), 'rota': rotas_cid.get(o)} for k, o in viz]}
        b = next((b for b in p['blocos'] if b['k'] == 'cidade-dados'), None)
        if b is None:
            b = {'k': 'cidade-dados', 'olho': 'Distância e acesso', 'h2': f'De {n} até o escritório', 'ps': [], 'lis': [], 'faq': [], 'html': ''}
            p['blocos'].insert(0, b)
        b['dados'] = info; marcadas += 1
    return novas, marcadas
