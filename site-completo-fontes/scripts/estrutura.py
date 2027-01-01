#!/usr/bin/env python3
"""estrutura.py - aplica no conteúdo neutro (modelo.json) as ÁREAS do cliente e o que ele marcou no Formulário de Estruturação.
uso: python3 scripts/estrutura.py ENTRADA.json MODELO.json [--trabalho DIR] [--montado a.html]   (grava por cima do MODELO.json)

Áreas (entrada["areas"], vindas do formulário de Áreas de Atuação: [{"nome": "Direito Civil", "inclui": ["consumidor", "família"]}, ...]):
- cada área do cliente fica com UMA página de área: a do modelo com o mesmo nome; as áreas do modelo que caem dentro dela
  (ex.: Consumidor dentro de Civil) viram assuntos dela, e a página delas sai (o link antigo leva à página da área)
- área do cliente que o modelo não tem (ex.: Previdenciário no modelo de várias áreas) vem do modelo daquela área: página da área,
  assuntos, situações, perguntas e artigos, montados com os dados deste cliente
- área do modelo que o cliente não atende sai inteira: página, assuntos, situações, perguntas, artigos, páginas de cidade
- os quadros de área da página inicial passam a ser uma por área do cliente, levando à página dela
Estrutura (entrada["estrutura"]):
- tamanho "enxuto": só início, as páginas de área, o escritório, contato, privacidade, termos, 404 e as páginas pedidas em "paginas"
  ("localização" = página da cidade do escritório, com o mapa); sem páginas de assunto, de cidade, artigos, perguntas e ferramentas
- texto "pouco": cada página fica só com o essencial (sem documentos, prazos, perguntas e artigos; no máximo 3 pontos no topo);
  "medio": sai prazo e artigos
- home: só as partes marcadas aparecem na página inicial (o compor lê M["estrutura"]["home"])
- formação, história e desde quando advoga vão para "Quem atende" no escritório, com as palavras do cliente
- fotos "ilustrativas-sem-rosto": foto de banco com rosto de pessoa (scripts/rostos.py) é trocada por uma da área sem pessoa
Todo link para página que saiu é refeito (vai para a página da área ou para o início) e entra em M["redir"]."""
import json, os, re, subprocess, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
def norm(t): return unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower()
def slug(t): return re.sub(r'[^a-z0-9]+', '-', norm(t)).strip('-')
GENERICAS = {'direito', 'advogado', 'advogada', 'advocacia', 'de', 'do', 'da', 'e', 'para', 'em', 'pessoa', 'fisica', 'juridica', 'empresas', 'assessoria', 'e', 'dos', 'das'}
CURTO = {'civil': 'Civil', 'trabalhista': 'Trabalhista', 'previdenciario': 'Previdenciário', 'consumidor': 'Consumidor', 'familia': 'Família', 'tributario': 'Tributário',
         'criminal': 'Criminal', 'imobiliario': 'Imobiliário', 'bancario': 'Bancário', 'empresarial': 'Empresarial', 'saude': 'Saúde', 'transito': 'Trânsito'}
MODELO_DE = [('familia-e-sucessoes', r'familia|divorcio|pensao|guarda|inventario|heranca|sucesso'), ('trabalhista', r'trabalhist|trabalho|rescis'),
             ('tributario', r'tributari|imposto|fiscal'), ('consumidor', r'consumidor'), ('criminal', r'criminal|penal\b'),
             ('previdenciario', r'previdenci|\binss\b|aposentadoria|\bbpc\b|\bloas\b'), ('bancario', r'bancari|revisional|superendivid'),
             ('imobiliario', r'imobiliari|imove|usucapi|condomin'), ('transito', r'transito|\bcnh\b|multas'), ('empresarial', r'empresarial|societari'), ('saude', r'saude|erro medico')]

def corta(t, n=175):
    """resumo do cartão sem cortar palavra no meio: até o fim da frase que cabe; se nenhuma cabe, até a última palavra, com reticências"""
    t = re.sub(r'\s+', ' ', t or '').strip()
    if len(t) <= n: return t
    fr = [m.end() for m in re.finditer(r'[.!?](?=\s)', t) if m.end() <= n]
    if fr: return t[:fr[-1]].strip()
    return t[:n].rsplit(' ', 1)[0].rstrip(',;:') + '…'
def palavras(t): return {w for w in slug(t).split('-') if len(w) > 2 and w not in GENERICAS}
def chave(nome):
    """'Direito Previdenciário' -> 'previdenciario' (a palavra que define a área)"""
    ws = [w for w in slug(nome).split('-') if w not in GENERICAS]
    return ws[0] if ws else slug(nome)

def casa(area_m, termos):
    alvo = palavras(area_m.get('rota', '')) | palavras(area_m.get('nome', '')) | palavras(area_m.get('h1', ''))
    for t in termos:
        ws = palavras(t)
        if ws and any(any(a.startswith(w[:6]) or w.startswith(a[:6]) for a in alvo) for w in ws): return True
    return False

# 29/dez/2026: 'trabalh' acusava "limitação para o trabalho" e "não consigo trabalhar" no site de quem atende Previdenciário e não atende Trabalhista
PREF_CONT = {'consumidor': 'consum|golpe|negativa|banco|plano de saude', 'tributario': 'tribut|imposto|irpf|isenc', 'trabalhista': 'trabalhist|rescis|horas? extras?|justica do trabalho|demiss', 'civil': 'contratos? civi|avaliar um contrato'}
PREF_FORA = {'trabalhista': 'trabalhist|justica do trabalho|rescis|horas? extras?', 'tributario': '(?<!at)tribut', 'consumidor': 'consumid'}

def casa_chave(area_m, termos):
    k = chave(area_m.get('rota', '') or area_m.get('nome', ''))[:6]
    return bool(k) and any(any(w[:6] == k for w in palavras(t_)) for t_ in termos)

def modelo_da_area(area):
    termos = norm(' '.join([area['nome']] + area.get('inclui', [])))
    return next((m for m, rx in MODELO_DE if re.search(rx, norm(area['nome']))), None) or next((m for m, rx in MODELO_DE if re.search(rx, termos)), None)

def rasa(P, rota):
    """página de área fraca (só funil e cartões, pouco texto): o site de várias áreas troca pela página do modelo próprio da área"""
    pg = P.get(rota) or {}; ks = {b['k'] for b in pg.get('blocos', [])}
    pal = len(re.sub(r'<[^>]+>', ' ', json.dumps(pg.get('blocos', []), ensure_ascii=False)).split())
    return not ({'docs', 'faq', 'prazo', 'abas'} & ks) or pal < 450

def area_de_outro_modelo(E, area, trab, py):
    """monta (sem foto, sem logo) o modelo da área que falta e devolve o conteúdo neutro dele"""
    k = chave(area['nome']); termos = norm(' '.join([area['nome']] + area.get('inclui', [])))
    mod = next((m for m, rx in MODELO_DE if re.search(rx, norm(area['nome']))), None) or next((m for m, rx in MODELO_DE if re.search(rx, termos)), None)
    if not mod: return None, None
    d = os.path.join(trab, f'area-{mod}'); os.makedirs(d, exist_ok=True)
    e = {x: v for x, v in E.items() if x not in ('foto', 'logo', 'fotos_extra', 'estrutura', 'areas', 'fotos')}; e['modelo'] = mod
    fe = os.path.join(d, 'entrada.json'); json.dump(e, open(fe, 'w', encoding='utf-8'), ensure_ascii=False)
    if not os.path.exists(os.path.join(d, 'modelo.json')):
        for c in ([f'{RAIZ}/etapa1/scripts/montar.py', fe, '--saida', d, '--sem-navegador', '--sem-conferir'], [f'{RAIZ}/motor/render.py', f'{d}/a.html', f'{d}/render.html'],
                  [f'{RAIZ}/motor/conteudo.py', f'{d}/render.html', f'{d}/conteudo.json'], [f'{RAIZ}/motor/modelo.py', f'{d}/conteudo.json', fe, f'{d}/modelo.json']):
            r = subprocess.run(py + c, capture_output=True, text=True, timeout=590)
            if not os.path.exists(c[-1]) and not (c[0].endswith('montar.py') and os.path.exists(f'{d}/a.html')):
                print('AVISO: não montou a área', area['nome'], (r.stdout + r.stderr)[-300:]); return None, None
    return json.load(open(os.path.join(d, 'modelo.json'), encoding='utf-8')), mod

def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    E = json.load(open(sys.argv[1], encoding='utf-8')); fm = sys.argv[2]; M = json.load(open(fm, encoding='utf-8'))
    trab = sys.argv[sys.argv.index('--trabalho') + 1] if '--trabalho' in sys.argv else os.path.dirname(os.path.abspath(fm))
    py = [sys.executable, '-W', 'ignore']
    X = dict(E.get('estrutura') or {}); areas_cli = E.get('areas') or []; log = []
    # 31/dez: o formulário online tem áreas separadas que caem no MESMO modelo ("Direito de Família" e "Inventário e Sucessões" são o modelo de Família e Sucessões):
    # antes saíam duas páginas com o mesmo texto, o mesmo título e a mesma descrição. Agora viram uma área só, com o nome das duas e os serviços somados.
    if len(areas_cli) > 1:
        grupos, ordem_ = {}, []
        for a_ in areas_cli:
            m_ = modelo_da_area({'nome': a_.get('nome', ''), 'inclui': []}) or ('nome:' + norm(a_.get('nome', '')))
            if m_ not in grupos: grupos[m_] = []; ordem_.append(m_)
            grupos[m_].append(a_)
        if any(len(g) > 1 for g in grupos.values()):
            nova = []
            for m_ in ordem_:
                g = grupos[m_]
                if len(g) == 1: nova.append(g[0]); continue
                ns = [re.sub(r'^(Direito|Advocacia)\s+(d[aeo]s?\s+)?', '', x.get('nome', ''), flags=re.I).strip() if i_ else x.get('nome', '') for i_, x in enumerate(g)]
                NOME_DO_MODELO = {'familia-e-sucessoes': 'Direito de Família e Sucessões'}
                nome_ = ns[0] + ''.join((' e ' if i_ == len(ns) - 1 else ', ') + re.sub(r'^[A-ZÀ-Ý]', lambda z: z.group(0), n_) for i_, n_ in enumerate(ns) if i_)
                nome_ = NOME_DO_MODELO.get(m_, nome_)
                inc = []
                for x in g: inc += [y for y in (x.get('inclui') or []) if y not in inc]
                nova.append(dict(g[0], nome=nome_, inclui=inc, destaque=any(x.get('destaque') for x in g)))
                log.append('áreas do formulário que são o mesmo modelo viraram uma só: ' + ' + '.join(x.get('nome', '') for x in g) + ' = ' + nome_)
            areas_cli = nova; E['areas'] = nova
    redir = dict(M.get('redir') or {}); P = {p['rota']: p for p in M['paginas']}
    # 01/jan/2027: os 11 modelos por área ganharam páginas de apoio (primeira consulta, áreas de atuação, documentos) que o motor lê como área.
    # Com a lista de áreas do cliente elas já saíam; sem a lista (cliente só com o número ou a descrição) ficavam no site com blocos crus (texto colado, link repetido).
    # O site tem o funil, a lista de documentos e os quadros de área dele: as páginas de apoio saem sempre.
    APOIO = ('primeira-consulta', 'areas-de-atuacao', 'documentos')
    ap_ = [r for r in P if r in APOIO or r.split('/')[0] in APOIO]
    if ap_:
        for r in ap_: redir[r] = ''
        M['areas'] = [a for a in M.get('areas', []) if a['rota'] not in ap_]
        M['assuntos'] = [x for x in M.get('assuntos', []) if not (isinstance(x, dict) and x.get('rota') in ap_)]
        log.append('páginas de apoio do modelo saíram: ' + ', '.join(ap_))
    removidas = []   # nomes curtos das áreas que saíram (para conferir que não sobrou no texto)

    # ---------------- 1. áreas ----------------
    if areas_cli:
        dono = {}   # rota da área do modelo -> índice da área do cliente
        for ma in M['areas']:   # o nome da área do cliente manda; "inclui" só pega o que sobrou
            # 29/dez/2026 (cliente de teste Família + Previdenciário + Imobiliário): o casamento frouxo punha o Consumidor do modelo dentro do Imobiliário
            # (a palavra "compra" do cliente batia com "compras on-line") e deixava a página de Direito Civil, com contratos, para quem só atende Família.
            # Agora a área do modelo só é do cliente quando a palavra que DEFINE a área (civil, consumidor, trabalhista...) está no nome ou nos assuntos dele.
            i = next((i for i, a in enumerate(areas_cli) if casa_chave(ma, [a['nome']])), None)
            if i is None: i = next((i for i, a in enumerate(areas_cli) if casa_chave(ma, a.get('inclui', []))), None)
            if i is not None: dono[ma['rota']] = i
        principal = {}
        for i, a in enumerate(areas_cli):
            cands = [ma for ma in M['areas'] if dono.get(ma['rota']) == i]
            cands.sort(key=lambda ma: (0 if casa(ma, [a['nome']]) else 1, 0 if '/' not in ma['rota'] and P.get(ma['rota'], {}).get('blocos') and len(P[ma['rota']]['blocos']) > 3 else 1))
            if cands: principal[i] = cands[0]
        renomes = {}
        def traz(a, curto, Mk, mod, sit=True):
            """traz do modelo próprio da área: página da área, assuntos, 2 artigos, situações, perguntas e documentos"""
            ak = Mk['areas'][0]; ak['nome'] = a['nome']; ak['curto'] = curto
            orig = ak['rota']; rota = orig
            if rota in P:   # 29/dez/2026: o modelo de Família usa a rota direito-civil, a mesma do modelo geral. Antes só a área mudava de rota e as páginas dela ficavam para trás (a área saía sem página)
                rota = slug(a['nome'])
                def _r(v): return rota + v[len(orig):] if isinstance(v, str) and (v == orig or v.startswith(orig + '/')) else v
                for p_ in Mk['paginas']:
                    if p_['rota'] != _r(p_['rota']):
                        nr = _r(p_['rota']); renomes[p_['rota']] = nr
                        if p_['rota'] in Mk['ld']: Mk['ld'][nr] = Mk['ld'].pop(p_['rota'])
                        p_['rota'] = nr
                for lst in (ak.get('assuntos') or [], Mk.get('docs') or [], Mk.get('situacoes') or [], Mk.get('artigos') or []):
                    for x_ in lst:
                        if isinstance(x_, dict) and 'rota' in x_: x_['rota'] = _r(x_['rota'])
                ak['rota'] = rota
            levar = [p for p in Mk['paginas'] if p['tipo'] in ('area', 'assunto') and (p['rota'] == Mk['areas'][0]['rota'] or p['rota'].startswith(Mk['areas'][0]['rota'] + '/'))]
            levar += [p for p in Mk['paginas'] if p['tipo'] == 'artigo'][:max(2, min(4, -(-12 // max(1, len(areas_cli)))))]   # 28/dez: o site sai com 10 a 15 artigos (eram 2 por área)
            for p in levar:
                if p['rota'] not in P: M['paginas'].insert(next((j for j, q in enumerate(M['paginas']) if q['tipo'] not in ('area', 'assunto')), len(M['paginas'])), p); P[p['rota']] = p
                M['ld'][p['rota']] = Mk['ld'].get(p['rota'], [])
            M['artigos'] += [x for x in Mk['artigos'] if x['rota'] in P and x['rota'] not in {y['rota'] for y in M['artigos']}]
            if sit:
                sk = [s_ for s_ in Mk['situacoes'] if norm(s_.get('area') or '') not in ('atendimento',)][:3]
                for s_ in sk: s_['area'] = curto; s_['id'] = s_['id'] + '-' + chave(a['nome'])[:4]
                M['situacoes'] = [s_ for s_ in M['situacoes'] if norm(s_.get('area') or '') != 'atendimento'] + sk + [s_ for s_ in M['situacoes'] if norm(s_.get('area') or '') == 'atendimento']
            ja = {norm(f.get('q', '')) for f in M['faq']}
            M['faq'] += [f for f in (Mk.get('faq') or []) if norm(f.get('q', '')) not in ja][:3]
            M['docs'] += [d for d in (Mk.get('docs') or []) if d.get('rota', '').startswith(Mk['areas'][0]['rota'])]
            return ak
        # várias áreas: a página fraca do modelo geral dá lugar à página do modelo próprio da área (documentos, prazo, perguntas, assuntos)
        enxuto = X.get('texto') == 'pouco' or X.get('tamanho') == 'enxuto'   # o cliente pediu pouco texto ou site enxuto: a escolha dele manda, nada de páginas a mais
        troca = set() if enxuto else {i for i, a in enumerate(areas_cli) if i in principal and len(areas_cli) > 1 and rasa(P, principal[i]['rota']) and modelo_da_area(a)}
        montar = {}
        for i, a in enumerate(areas_cli):
            if (i not in principal or i in troca) and modelo_da_area(a): montar.setdefault(modelo_da_area(a), a)
        for a in ([] if enxuto else areas_cli):   # assunto que o cliente listou e que é de outro modelo (ex.: consumidor dentro de Direito Civil)
            for t_ in a.get('inclui', []):
                m_ = modelo_da_area({'nome': t_}) if len(norm(t_)) > 3 else None
                if m_ and m_ != modelo_da_area(a) and m_ not in {modelo_da_area(x) for x in areas_cli}: montar.setdefault(m_, {'nome': t_, 'inclui': []})
        if len(montar) > 1:   # os modelos das áreas são montados dois de cada vez (cada um leva uns 20 s)
            import concurrent.futures as _cf
            with _cf.ThreadPoolExecutor(2) as _ex: list(_ex.map(lambda a: area_de_outro_modelo(E, a, trab, py), montar.values()))
        novas = []
        for i, a in enumerate(areas_cli):
            curto = CURTO.get(chave(a['nome']), a['nome'].replace('Direito ', '').strip())
            if i in principal:
                pa = principal[i]; pa['nome'] = a['nome']; pa['curto'] = curto
                for ma in M['areas']:
                    if ma is not pa and dono.get(ma['rota']) == i:   # área do modelo que cai dentro desta: vira assunto dela
                        pa.setdefault('assuntos', []).extend(ma.get('assuntos') or [{'t': ma['nome'], 'rota': ma['rota'], 'lead': ma.get('lead', '')}])
                        velho = CURTO.get(chave(ma['rota']), '')
                        for s_ in M['situacoes']:
                            if velho and norm(s_.get('area') or '') == norm(velho): s_['area'] = curto
                        redir[ma['rota']] = pa['rota']; log.append(f'área do modelo {ma["nome"]} ficou dentro de {a["nome"]}')
                        for r in list(P):
                            if r.startswith(ma['rota'] + '/'): redir[r] = pa['rota']
                for s_ in M['situacoes']:
                    if norm(s_.get('area') or '') == norm(CURTO.get(chave(pa['rota']), '#')): s_['area'] = curto
                if i in troca:
                    Mk, mod = area_de_outro_modelo(E, a, trab, py)
                    if Mk:
                        velho = pa['rota']
                        tirar = [q for q in M['paginas'] if q['rota'] == velho or q['rota'].startswith(velho + '/')]
                        M['paginas'] = [q for q in M['paginas'] if q not in tirar]
                        for q in tirar: P.pop(q['rota'], None); M['ld'].pop(q['rota'], None)
                        ak = traz(a, curto, Mk, mod, sit=False)
                        ak['assuntos'] = (ak.get('assuntos') or []) + [x for x in (pa.get('assuntos') or []) if x.get('rota') in P]
                        if ak['rota'] != velho:
                            redir[velho] = ak['rota']
                            for k_, v_ in list(redir.items()):
                                if v_ == velho: redir[k_] = ak['rota']
                        if ak.get('foto') is None and (P.get(ak['rota']) or {}).get('foto'): ak['foto'] = P[ak['rota']]['foto']
                        novas.append(ak); log.append(f'área {a["nome"]}: a página fraca do modelo geral deu lugar à do modelo {mod}'); continue
                novas.append(pa)
            else:   # área que o modelo não tem: vem do modelo dela
                Mk, mod = area_de_outro_modelo(E, a, trab, py)
                if not Mk: log.append(f'AVISO: área {a["nome"]} sem modelo para trazer'); continue
                ak = traz(a, curto, Mk, mod)
                novas.append(ak); log.append(f'área {a["nome"]} trazida do modelo {mod}')
        # 28/dez/2026: todo site sai com 10 a 15 artigos. Faltando, cada área do cliente traz mais artigos do modelo próprio dela (já conferidos), até 12
        if not enxuto and X.get('texto') != 'medio' and len(M['artigos']) < 10:
            for rod_ in (1, 2):
                for a in areas_cli:
                    if len(M['artigos']) >= 12: break
                    try: Mk, mod = area_de_outro_modelo(E, a, trab, py)
                    except Exception: Mk = None
                    if not Mk: continue
                    n0 = len(M['artigos'])
                    for p_ in [q for q in Mk['paginas'] if q['tipo'] == 'artigo']:
                        if len(M['artigos']) - n0 >= 2 or len(M['artigos']) >= 12: break
                        art = next((x for x in Mk['artigos'] if x['rota'] == p_['rota']), None)
                        if p_['rota'] in P or not art or any(norm(x['t']) == norm(art['t']) for x in M['artigos']): continue
                        M['paginas'].insert(next((j for j, q in enumerate(M['paginas']) if q['tipo'] not in ('area', 'assunto', 'artigo')), len(M['paginas'])), p_); P[p_['rota']] = p_
                        M['ld'][p_['rota']] = Mk['ld'].get(p_['rota'], []); M['artigos'].append(art)
            log.append(f'artigos: {len(M["artigos"])} (completados com os dos modelos das áreas do cliente)')
        # assunto listado pelo cliente que é de outro modelo: a página principal daquele modelo vira página de assunto dentro da área
        for a in ([] if enxuto else areas_cli):
            ak = next((x for x in novas if x.get('nome') == a['nome']), None)
            if not ak: continue
            for t_ in a.get('inclui', []):
                m_ = modelo_da_area({'nome': t_}) if len(norm(t_)) > 3 else None
                if not m_ or m_ == modelo_da_area(a) or m_ in {modelo_da_area(x) for x in areas_cli}: continue
                ja = [x for x in (ak.get('assuntos') or []) if casa({'nome': x.get('t', ''), 'rota': x.get('rota', '')}, [t_])]
                if ja: continue
                Mk2, mod2 = area_de_outro_modelo(E, {'nome': t_, 'inclui': []}, trab, py)
                if not Mk2: continue
                p0 = next((q for q in Mk2['paginas'] if q['rota'] == Mk2['areas'][0]['rota']), None)
                if not p0: continue
                nova_r = ak['rota'] + '/' + slug(t_)
                if nova_r in P: continue
                q = json.loads(json.dumps(p0)); q['rota'] = nova_r; q['tipo'] = 'assunto'
                q['blocos'] = [b_ for b_ in q['blocos'] if b_['k'] in ('docs', 'prazo', 'faq', 'abas', 'texto', 'chamada')
                               or (b_['k'] == 'cartoes' and not any(isinstance(x, dict) and x.get('rota') for x in (b_.get('itens') or [])))]
                pos = max([j for j, x in enumerate(M['paginas']) if x['rota'] == ak['rota'] or x['rota'].startswith(ak['rota'] + '/')] or [len(M['paginas']) - 1]) + 1
                M['paginas'].insert(pos, q); P[nova_r] = q; M['ld'][nova_r] = Mk2['ld'].get(p0['rota'], [])
                M['docs'] += [dict(d, rota=nova_r) for d in (Mk2.get('docs') or []) if d.get('rota') == p0['rota']]
                ak.setdefault('assuntos', []).append({'t': (q.get('h1') or t_).split(':')[0].strip(), 'rota': nova_r, 'lead': q.get('lead', '')})
                log.append(f'assunto {t_} ({a["nome"]}): página trazida do modelo {mod2}')
        civil_saiu = False
        fora = [ma for ma in M['areas'] if ma['rota'] not in dono and ma not in novas]
        for ma in fora:
            nm = CURTO.get(chave(ma['rota']), chave(ma['nome']))
            if norm(nm) in ('primeira', 'areas', 'area', 'documentos', 'orientacao', 'atendimento', 'servicos', 'situacoes', 'ferramentas', 'conteudos', 'duvidas', 'contato'): pass   # página de apoio do modelo listada como área: sai, mas o nome dela é palavra comum e não vira filtro de texto (dava 257 menções falsas no modelo de consumidor)
            elif nm not in removidas and nm != 'Civil': removidas.append(nm)   # 'civil' não vira filtro de texto: Código Civil, estado civil e registro civil aparecem em Família e em Imobiliário
            if nm == 'Civil': civil_saiu = True
            redir[ma['rota']] = renomes.get(ma['rota'], '')
            for r in list(P):
                if r == ma['rota'] or r.startswith(ma['rota'] + '/') or r.startswith(ma['rota'] + '-em-'): redir[r] = renomes.get(r, '')
            log.append(f'área do modelo {ma["nome"]} saiu (o cliente não atende)')
        for ma in M['areas']:   # cidade da área que saiu ou ficou dentro de outra
            if ma not in novas:
                for r in list(P):
                    if r.startswith(ma['rota'] + '-em-'): redir[r] = ''
        rem_n = {norm(x) for x in removidas}
        if civil_saiu: rem_n = rem_n | {'civil'}
        M['situacoes'] = [s_ for s_ in M['situacoes'] if norm(s_.get('area') or '') not in rem_n]
        M['areas'] = novas
        # páginas de área na ordem do cliente
        ordem = {a['rota']: i for i, a in enumerate(novas)}
        pas = sorted([p for p in M['paginas'] if p['rota'] in ordem], key=lambda p: ordem[p['rota']])
        it = iter(pas); M['paginas'] = [next(it) if p['rota'] in ordem else p for p in M['paginas']]
        # quadros da página inicial: um por área do cliente
        M['assuntos'] = [{'t': a['nome'], 'rota': a['rota'], 'd': a.get('lead', ''), 'lead': a.get('lead', ''), 'foto': (P.get(a['rota']) or {}).get('foto')} for a in novas]
        M['assuntos_h2'] = 'Áreas de atuação: ' + ', '.join(a['curto'] for a in novas[:-1]) + (' e ' if len(novas) > 1 else '') + novas[-1]['curto']
        # perguntas e artigos de área que saiu
        termos_fora = sorted({w for ma in fora for q in ma.get('assuntos', []) for w in re.findall(r'\b[A-Z]{3,5}\b', q.get('t', '')) if w not in ('INSS', 'OAB', 'CLT', 'BPC', 'LOAS')})
        X['removidas_termos'] = termos_fora
        if removidas:
            # perguntas e artigos: termos do assunto de cada área que saiu (a pergunta não diz de que área é)
            rx = re.compile('|'.join(sorted({PREF_CONT.get(norm(x), norm(x)[:6]) for x in removidas} | ({PREF_CONT['civil']} if civil_saiu else set()) | {w.lower() for w in termos_fora})))
            M['faq'] = [f for f in M['faq'] if not rx.search(norm(f.get('q', '') + ' ' + re.sub('<[^>]+>', ' ', f.get('a', ''))))]
            M['artigos'] = [x for x in M['artigos'] if not rx.search(norm(x.get('t', '') + ' ' + x['rota'])) and norm(x.get('area') or '') not in rem_n]
            def _ld_faq(o_):   # dados para o Google: pergunta de área que saiu não fica
                if isinstance(o_, list): return [_ld_faq(x) for x in o_ if not (isinstance(x, dict) and x.get('@type') == 'Question' and rx.search(norm(json.dumps(x, ensure_ascii=False))))]
                if isinstance(o_, dict): return {k: _ld_faq(v) for k, v in o_.items()}
                return o_
            M['ld'] = {k: _ld_faq(v) for k, v in M['ld'].items()}
            for p_ in M['paginas']:   # página de conteúdos e de perguntas: título e descrição sem a área que saiu
                if p_['tipo'] in ('conteudos', 'faq') and rx.search(norm((p_.get('title') or '') + ' ' + (p_.get('desc') or ''))):
                    nm = M['cli']['nome']; ar_ = ', '.join(a.get('curto') or a['nome'] for a in novas)
                    if p_['tipo'] == 'conteudos': p_['title'] = (f'Artigos jurídicos | {nm}' if len(f'Artigos jurídicos | {nm}') <= 60 else 'Artigos jurídicos do escritório'); p_['desc'] = f'Artigos do escritório {nm} sobre Direito {ar_}: o que observar, quais documentos separar e quando procurar um advogado.'[:158]
                    else: p_['title'] = (f'Perguntas frequentes | {nm}' if len(f'Perguntas frequentes | {nm}') <= 60 else 'Perguntas frequentes sobre o atendimento'); p_['desc'] = f'Respostas do escritório {nm} às dúvidas mais comuns sobre atendimento, documentos, prazos e Direito {ar_}.'[:158]
                    for x in (M['ld'].get(p_['rota']) or []) if isinstance(M['ld'].get(p_['rota']), list) else []:
                        if isinstance(x, dict) and x.get('@type') in ('WebPage', 'CollectionPage', 'Blog'): x['name'] = p_['title']; x['description'] = p_['desc']
            for p_ in M['paginas']:   # dentro das páginas também: perguntas, quadros e links que falam da área que saiu
                for b_ in p_.get('blocos') or []:
                    if b_.get('faq'): b_['faq'] = [f for f in b_['faq'] if not rx.search(norm(f.get('q', '') + ' ' + re.sub('<[^>]+>', ' ', f.get('a', ''))))]
                    if b_.get('itens') and isinstance(b_['itens'], list): b_['itens'] = [x for x in b_['itens'] if not (isinstance(x, dict) and rx.search(norm(str(x.get('t', '')) + ' ' + str(x.get('rota', '') or x.get('area', '')))))]
                    if b_.get('html') and b_.get('k') in ('assuntos', 'artigos'):
                        b_['html'] = re.sub(r'<a [^>]*>.*?</a>', lambda m_: '' if rx.search(norm(re.sub('<[^>]+>', ' ', m_.group(0)) + ' ' + m_.group(0)[:120])) else m_.group(0), b_['html'], flags=re.S)
            for x in M['artigos']: pass
            for p in M['paginas']:
                if p['tipo'] == 'artigo' and rx.search(norm(p['rota'] + ' ' + p.get('h1', ''))): redir[p['rota']] = 'conteudos'

    # textos de sistema que citam as áreas (dados estruturados do escritório e mensagens de WhatsApp): com as áreas do cliente
    if areas_cli and removidas:
        rxf = re.compile('|'.join([PREF_FORA.get(norm(x), re.escape(norm(x)[:7])) for x in removidas] + [r'\b' + w.lower() + r'\b' for w in X.get('removidas_termos', [])]))
        nomes_a = [a.get('curto') or a['nome'] for a in M['areas']]
        lista = (', '.join(nomes_a[:-1]) + ' e ' + nomes_a[-1]) if len(nomes_a) > 1 else nomes_a[0]
        cidade = M['cli'].get('cidade')
        for o_ in M.get('ld_site') or []:
            if isinstance(o_, dict) and rxf.search(norm(o_.get('description') or '')):
                o_['description'] = f'Advocacia em Direito {lista}, com atendimento presencial em {cidade} e on-line.' if cidade else f'Advocacia em Direito {lista}, com atendimento on-line.'
        ola = M['cli'].get('ola') or f'Olá! Vim pelo site da {M["cli"]["nome"]}.'
        # 29/dez/2026: a chamada da capa do modelo geral fala de isenção, imposto, banco e golpe. Se o cliente não atende essas áreas, ela não pode sobrar nem quando a reescrita falha
        try:
            if rx.search(norm(M['home'].get('lead') or '')): M['home']['lead'] = (f'Atendimento em Direito {lista}, presencial em {cidade} e on-line.' if cidade else f'Atendimento em Direito {lista}, on-line.')
        except NameError: pass
        for o_ in [M['home']] + M['paginas']:
            if rxf.search(norm(o_.get('wa') or '')): o_['wa'] = f'{ola[:-1]} e quero falar sobre Direito {lista}.'
        def limpa_ld(o_, p_):
            if isinstance(o_, list): return [limpa_ld(x, p_) for x in o_]
            if isinstance(o_, dict):
                o_ = {k: limpa_ld(v, p_) for k, v in o_.items()}
                if isinstance(o_.get('name'), str) and rxf.search(norm(o_['name'])): o_['name'] = p_.get('title') or o_['name']
                if isinstance(o_.get('description'), str) and rxf.search(norm(o_['description'])): o_['description'] = p_.get('desc') or o_['description']
                return o_
            return o_
        for p_ in [dict(M['home'], rota='')] + M['paginas']:
            if p_['rota'] in M['ld']: M['ld'][p_['rota']] = limpa_ld(M['ld'][p_['rota']], p_)
        # listas de áreas do modelo nos títulos e descrições ("Tributário, Consumidor, Civil e Trabalhista"): viram as áreas do cliente
        AREA_W = r'(?:Tribut[aá]rio|Consumidor|Civil|Trabalhista|Previdenci[aá]rio|Fam[ií]lia|Criminal|Penal|Imobili[aá]rio|Banc[aá]rio|Empresarial|Tr[aâ]nsito|Sa[uú]de|Sucess[õo]es)'
        RX_L = re.compile(r'(?i)(Direito )?\b((?:d[oa] |de )?' + AREA_W + r'(?:(?:, (?:d[oa] |de )?' + AREA_W + r')+(?: e (?:d[oa] |de )?' + AREA_W + r')?| e (?:d[oa] |de )?' + AREA_W + r'))')
        def troca_lista(t):
            if not isinstance(t, str): return t
            t = RX_L.sub(lambda m: (m.group(1) or '') + (lista if m.group(2)[:1].isupper() else lista.lower()) if rxf.search(norm(m.group(0))) else m.group(0), t)
            if rxf.search(norm(t)) and ':' in t and len(t.split(':')[0]) > 25:   # exemplos de área que saiu depois dos dois-pontos
                t = t.split(':')[0].rstrip() + (f', com atendimento presencial em {cidade} e on-line.' if cidade and cidade not in t.split(':')[0] else ', com atendimento presencial e on-line pelo WhatsApp.')
            return t
        for k_ in list((M.get('meta') or {}).keys()):
            if isinstance(M['meta'][k_], str): M['meta'][k_] = troca_lista(M['meta'][k_])
        CURTA_T = {'Trabalhista': 'Trabalho', 'Previdenciário': 'Previdência', 'Imobiliário': 'Imóveis', 'Tributário': 'Tributos', 'Bancário': 'Bancos', 'Empresarial': 'Empresas'}
        def titulo_curto(t):   # título do Google até 60 letras: nomes curtos das áreas e, se ainda passar, menos áreas
            if not isinstance(t, str) or len(t) <= 60: return t
            for k_, v_ in CURTA_T.items(): t = t.replace(k_, v_)
            while len(t) > 60 and re.search(r', [^,|]+ e [^,|]+$', t): t = re.sub(r', ([^,|]+) e ([^,|]+)$', r' e \1', t)
            return t
        for k_ in ('og:title', 'twitter:title', 'title'):
            if isinstance((M.get('meta') or {}).get(k_), str): M['meta'][k_] = titulo_curto(M['meta'][k_])
        def lista_tudo(o_):   # títulos e textos curtos da página inicial e das páginas (capa, títulos de seção): a lista de áreas do modelo vira a do cliente
            if isinstance(o_, dict): return {k: (troca_lista(v) if isinstance(v, str) and len(v) < 400 else lista_tudo(v)) for k, v in o_.items()}
            if isinstance(o_, list): return [lista_tudo(x) for x in o_]
            return o_
        M['home'] = lista_tudo(M['home'])
        if isinstance(M['home'].get('title'), str): M['home']['title'] = titulo_curto(M['home']['title'])
        for o_ in M['paginas']:
            for k_ in ('title', 'desc', 'h1', 'lead'):
                if isinstance(o_.get(k_), str): o_[k_] = troca_lista(o_[k_])
            if isinstance(o_.get('title'), str): o_['title'] = titulo_curto(o_['title'])
            for b_ in o_.get('blocos') or []:
                for k_ in ('h2', 'olho'):
                    if isinstance(b_.get(k_), str): b_[k_] = troca_lista(b_[k_])
        def lista_ld(o_):
            if isinstance(o_, list): return [lista_ld(x) for x in o_ if not (isinstance(x, str) and rxf.search(norm(x)))]   # knowsAbout: tira o que é de área que saiu
            if isinstance(o_, dict): return {k: (troca_lista(v) if isinstance(v, str) else lista_ld(v)) for k, v in o_.items()}
            return o_
        M['ld'] = {k: lista_ld(v) for k, v in M['ld'].items()}
        if M.get('ld_site'): M['ld_site'] = lista_ld(M['ld_site'])

    # ---------------- 2. páginas (site enxuto) ----------------
    pedidas = [norm(x) for x in (X.get('paginas') or [])]
    if X.get('tamanho') == 'enxuto':
        manter_tipos = {'area', 'legal', '404', 'contato'} | ({'o-escritorio'} if (not pedidas or 'escritorio' in pedidas) else set())
        if 'faq' in pedidas: manter_tipos |= {'faq'}   # 31/dez: o formulário online marca as páginas uma a uma
        if 'blog' in pedidas: manter_tipos |= {'conteudos', 'artigo'}
        local = None
        if any(re.search(r'localiza|como chegar|mapa', x) for x in pedidas) and M['cli'].get('cidade'):
            cs = [p for p in M['paginas'] if p['tipo'] == 'cidade' and slug(M['cli']['cidade']) in p['rota'] and not any(p['rota'].startswith(a['rota']) for a in M['areas'])]
            local = cs[0]['rota'] if cs else None
        cid_area = 'area-na-cidade' in pedidas
        for p in M['paginas']:
            r = p['rota']
            if r in redir: continue
            ok = p['tipo'] in manter_tipos and (p['tipo'] != 'area' or any(a['rota'] == r for a in M['areas']))
            if r == local: ok = True; p['menu'] = 'Localização'
            if cid_area and p['tipo'] == 'cidade' and any(r.startswith(a['rota'] + '-em-') for a in M['areas']): ok = True
            if not ok:
                dest = next((a['rota'] for a in M['areas'] if r.startswith(a['rota'] + '/')), '')
                redir[r] = dest if p['tipo'] != 'artigo' else ''
        if 'blog' not in pedidas: M['artigos'] = []
        if not cid_area and not local: M['cidades'] = []
        log.append('site enxuto: ' + ', '.join(p['rota'] or 'início' for p in M['paginas'] if p['rota'] not in redir))
        if local:   # localização: a página da cidade do escritório ganha o mapa de "Como chegar"
            onde = next((b for b in (P.get('contato') or {}).get('blocos', []) if b['k'] == 'onde'), None)
            if onde: P[local]['blocos'].insert(1, dict(onde))
    # 31/dez: páginas que o cliente DESMARCOU no formulário online (site completo): saem, e quem apontava para elas vai para o início. Contato nunca sai: é para onde os botões levam
    fora_ = [norm(x) for x in (X.get('paginas_fora') or [])]
    if fora_ and X.get('tamanho') != 'enxuto':
        tira = ({'o-escritorio'} if 'escritorio' in fora_ else set()) | ({'faq'} if 'faq' in fora_ else set()) | ({'conteudos', 'artigo'} if 'blog' in fora_ else set())
        for p in M['paginas']:
            if p['tipo'] in tira and p['rota'] not in redir: redir[p['rota']] = ''
        if 'blog' in fora_: M['artigos'] = []
        if tira: log.append('páginas desmarcadas no formulário: ' + ', '.join(sorted(tira)))
    # tira as páginas que saíram
    M['paginas'] = [p for p in M['paginas'] if p['rota'] not in redir]
    vivas = {p['rota'] for p in M['paginas']} | {''}
    for r in list(redir):   # destino que também saiu: vai para o início
        d = redir[r]
        while d and d not in vivas: d = redir.get(d, '')
        redir[r] = d
    M['cidades'] = [c for c in M.get('cidades', []) if c.get('rota') in vivas or not c.get('rota')]
    M['artigos'] = [x for x in M['artigos'] if x['rota'] in vivas]
    for k in list(M['ld']):
        if k not in vivas: M['ld'].pop(k, None)

    # ---------------- 3. quantidade de texto ----------------
    tx = X.get('texto')
    if tx in ('pouco', 'medio'):
        fora_k = {'pouco': {'docs', 'prazo', 'faq', 'artigos', 'montador', 'como', 'trilhas'}, 'medio': {'prazo', 'artigos'}}[tx]
        for p in M['paginas']:
            if p['tipo'] == 'legal': continue
            antes = len(p['blocos'])
            p['blocos'] = [b for b in p['blocos'] if b['k'] not in fora_k]
            if tx == 'pouco':
                if p['tipo'] in ('o-escritorio', 'contato', 'cidade'): p['blocos'] = [b for b in p['blocos'] if b['k'] != 'funil' and not (b['k'] == 'assuntos' and p['tipo'] == 'contato')]
                p['pontos'] = (p.get('pontos') or [])[:3]
            if len(p['blocos']) < antes: pass
        log.append(f'texto {tx}: sem ' + ', '.join(sorted(fora_k)))

    # ---------------- 4. links para página que saiu ----------------
    def troca(h):
        def f(m):
            r = m.group(1)
            if r in vivas or r.split('#')[0] in vivas: return m.group(0)
            return f'href="#/{redir.get(r, "")}"' if redir.get(r, '') else 'href="#/"'
        return re.sub(r'href="#/([^"]*)"', f, h or '')
    rotas_area = {a['rota'] for a in M['areas']}
    def eh_area(r): return r in rotas_area or r in redir and '/' not in r and not r.startswith('conteudos')
    for p in M['paginas']:
        area_p = next((a for a in M['areas'] if a['rota'] == p['rota']), None)
        for b in p['blocos']:
            alvos = re.findall(r'href="#/([^"]*)"', b.get('html') or '')
            if b['k'] == 'assuntos' and area_p:   # assuntos da área: cartões com o que ela atende (com link só se a página existe)
                b['k'] = 'cartoes'; b['itens'] = [{'t': q['t'], 'd': corta(q.get('lead')), 'rota': q.get('rota') if q.get('rota') in vivas and q.get('rota') != p['rota'] else None} for q in area_p.get('assuntos') or []]
                continue
            if b['k'] == 'assuntos' and alvos and sum(eh_area(r) for r in alvos) >= len(alvos) / 2:   # lista de áreas: as do cliente
                b['html'] = ''.join(f'<a href="#/{a["rota"]}"><b>{a["nome"]}</b> {a.get("lead", "")}</a>' for a in M['areas'])
                continue
            if b['k'] == 'cartoes' and p['tipo'] == 'cidade' and areas_cli:   # áreas atendidas na cidade: as do cliente
                b['itens'] = [{'t': a['nome'], 'd': '', 'area': a['rota'], 'rota': a['rota']} for a in M['areas']]   # o resumo vem da área na hora de montar (já reescrito)
                continue
            if b['k'] in ('assuntos', 'artigos', 'trilhas') and b.get('html'):   # link para página que saiu: o item sai
                b['html'] = re.sub(r'<a href="#/([^"]*)"[^>]*>.*?</a>', lambda m: m.group(0) if (m.group(1) in vivas and m.group(1)) else '', b['html'], flags=re.S)
            if b.get('html'): b['html'] = troca(b['html'])
            for it in b.get('itens') or []:
                if isinstance(it, dict) and it.get('rota') and it['rota'] not in vivas: it['rota'] = redir.get(it['rota']) or None
    for x in M['situacoes']:
        res = x.get('resultado') or {}
        if res.get('rota') and res['rota'] not in vivas: res['rota'] = redir.get(res['rota'], '')
    for d in M.get('docs', []):
        if d.get('rota') and d['rota'] not in vivas: d['rota'] = redir.get(d['rota'], '')
    for a in M['areas']:
        for q in a.get('assuntos') or []:
            if q.get('rota') and q['rota'] not in vivas: q['rota'] = None
    M['assuntos'] = [x for x in M['assuntos'] if not x.get('rota') or x['rota'] in vivas]

    # ---------------- 5. quem atende: as palavras do cliente ----------------
    c = M['cli']
    for k in ('formacao', 'sobre', 'desde', 'telefone_fixo', 'almoco', 'whatsapp_24h', 'online', 'google', 'avaliacoes', 'cidades_atendidas', 'frase', 'equipe', 'razao_social', 'cnpj', 'atendimento', 'facebook', 'linkedin'):   # 31/dez: o que o formulário online traz a mais
        if E.get(k): c[k] = E[k]
    if E.get('sobre'):
        for p in M['paginas']:
            for b in p['blocos']:
                if b['k'] == 'quem':
                    b['ps'] = [x.strip() for x in re.split(r'(?<=[.!?])\s+', E['sobre'].strip()) if x.strip()]
                    b['cliente'] = True   # texto do cliente: a reescrita não mexe
    # ---------------- 5b. fotos variadas pelo banco de fotos já vistas (scripts/banco.py): o mesmo tema, outra foto para cada cliente ----------------
    sys.path.insert(0, AQUI); from banco import varia
    nv = varia(M, re.sub(r'\D', '', E.get('telefone') or E.get('nome') or ''))
    if nv: log.append(f'fotos variadas pelo banco: {nv} fotos do modelo trocadas por outras do mesmo tema, já vistas')
    from cidades import gera as gera_cidades   # SEO local: uma página por cidade em volta, com distância, vizinhas e perguntas próprias
    try:
        nc, mc = gera_cidades(M, E, re.sub(r'\D', '', E.get('telefone') or ''))
        if nc or mc: log.append(f'SEO local: {nc} páginas novas de cidades em volta; {mc} páginas de cidade com distância, lado e vizinhas')
    except Exception as ex: log.append(f'SEO local: não gerou ({ex})')
    # ---------------- 6. fotos de banco sem rosto (cliente pediu "imagens ilustrativas, sem rostos de pessoas") ----------------
    sem_rosto = any('sem-rosto' in x for x in (X.get('fotos') or []))
    if sem_rosto:
        sys.path.insert(0, AQUI); from rostos import com_rosto
        kit = E.get('kit') or '/home/claude/kit'
        try: TROCAS = json.load(open(os.path.join(RAIZ, 'etapa1', 'dados', 'trocas-de-fotos.json'), encoding='utf-8'))
        except Exception: TROCAS = {}
        def tr(x): t = TROCAS.get(x[6:]) if x else None; return ('photo-' + t['por']) if isinstance(t, dict) and t.get('por') else x
        def do_modelo(mod):
            f = os.path.join(kit, 'modelos', f'modelo-{mod}.html')
            if not os.path.exists(f): return []
            t = re.sub(r'<script\b.*?</script>', '', open(f, encoding='utf-8').read(), flags=re.S)
            return [tr(x) for x in dict.fromkeys(re.findall(r'photo-[0-9a-f]+-[0-9a-f]+', t))]
        def mods_da(a):   # modelos do kit que falam desta área (Civil com consumidor e família -> família e consumidor)
            txt = norm(' '.join([a.get('nome', '')] + list(a.get('inclui') or [])))
            return [m for m, rx in MODELO_DE if re.search(rx, txt)]
        cli_por_rota = {}
        for a in M['areas']:
            ac = next((x for x in areas_cli if x['nome'] == a['nome']), {'nome': a['nome']})
            cli_por_rota[a['rota']] = ac
        pool = {r: list(dict.fromkeys(x for m in mods_da(ac) for x in do_modelo(m))) for r, ac in cli_por_rota.items()}
        def fotos_de(M):
            out = [q.get('foto') for q in M['assuntos']] + [q.get('foto') for q in M['situacoes']] + [p.get('foto') for p in M['paginas']] + [a.get('foto') for a in M['artigos']]
            out += [b.get('foto') for p in M['paginas'] for b in p['blocos'] if isinstance(b.get('foto'), str)]
            return [x for x in dict.fromkeys(out) if x and x.startswith('photo-')]
        todas = list(dict.fromkeys(fotos_de(M) + [x for v in pool.values() for x in v]))
        R = com_rosto(todas)
        for r in pool: pool[r] = [x for x in pool[r] if R.get(x) is False]
        geral = list(dict.fromkeys([x for x in fotos_de(M) if R.get(x) is False] + [x for v in pool.values() for x in v]))
        usos = {}
        from banco import foto_por_texto
        def nova(x, rota_area, texto=None):
            if texto:   # primeiro, uma foto já vista e ligada ao texto daquele quadro (banco de fotos), sem repetir no site
                y = foto_por_texto(texto, re.sub(r'\D', '', E.get('telefone') or ''), tirar={k for k, v in usos.items() if v})
                if y and R.get(y) is not True: usos[y] = usos.get(y, 0) + 1; return y
            cands = [y for y in (pool.get(rota_area) or []) if R.get(y) is False] or geral
            if not cands: return x
            y = min(cands, key=lambda c: (usos.get(c, 0), cands.index(c))); usos[y] = usos.get(y, 0) + 1; return y
        def area_de_rota(r):
            return next((a['rota'] for a in M['areas'] if r and (r == a['rota'] or r.startswith(a['rota'] + '/'))), None)
        trocadas = 0
        for x in fotos_de(M):
            if R.get(x) is False: usos[x] = usos.get(x, 0) + 1
        try: POR_PAG = json.load(open(os.path.join(RAIZ, 'etapa1', 'dados', 'fotos-por-pagina.json'), encoding='utf-8'))
        except Exception: POR_PAG = {}
        for p in M['paginas']:
            ar = area_de_rota(p['rota'])
            if R.get(p.get('foto')):
                cands = [y for y in POR_PAG.get(p['tipo'], []) if y != p.get('foto')]
                if cands and not ar:   # topo de página de contato, escritório ou cidade: foto ligada a ela (telefone, documentos), já vista
                    y = min(cands, key=lambda c: (usos.get(c, 0), cands.index(c))); usos[y] = usos.get(y, 0) + 1; p['foto'] = y
                else: p['foto'] = nova(p['foto'], ar, p.get('h1'))
                trocadas += 1
            for b in p['blocos']:
                if isinstance(b.get('foto'), str) and R.get(b['foto']): b['foto'] = nova(b['foto'], ar); trocadas += 1
        for q in M['assuntos']:
            if R.get(q.get('foto')): q['foto'] = nova(q['foto'], area_de_rota(q.get('rota')), q.get('t')); trocadas += 1
        por_tag = {norm(a.get('curto', '')): a['rota'] for a in M['areas']}
        for q in M['situacoes']:
            if R.get(q.get('foto')): q['foto'] = nova(q['foto'], por_tag.get(norm(q.get('area') or '')), q.get('titulo')); trocadas += 1
        for q in M['artigos']:
            if R.get(q.get('foto')): q['foto'] = nova(q['foto'], area_de_rota(q.get('rota')), q.get('t')); trocadas += 1
        M['fotos_extra'] = geral   # fotos da área sem pessoa: o compor usa no lugar de foto repetida
        log.append(f'fotos sem rosto: {trocadas} trocadas por fotos da mesma área sem pessoa ({len(geral)} fotos sem rosto disponíveis)')
    M['redir'] = {k: v for k, v in redir.items()}
    M['estrutura'] = dict(X, areas=[a['nome'] for a in M['areas']], removidas=removidas, sem_rosto=sem_rosto,
                          servicos_area={a.get('nome', ''): [x for x in (a.get('inclui') or []) if x] for a in (E.get('areas') or []) if isinstance(a, dict)})
    # 31/dez: a mesma situação trazida duas vezes (do modelo geral e do modelo da área) saía repetida no funil ("Quero me divorciar" em dois quadros)
    _v = set(); _s = []
    for x_ in M.get('situacoes') or []:
        k_ = norm(x_.get('titulo') or '')
        if k_ and k_ in _v: continue
        _v.add(k_); _s.append(x_)
    if len(_s) != len(M.get('situacoes') or []): log.append(f"situações repetidas tiradas: {len(M['situacoes']) - len(_s)}"); M['situacoes'] = _s
    json.dump(M, open(fm, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for l in log: print('-', l)
    print(f'ESTRUTURA OK: {len(M["paginas"])} páginas, {len(M["areas"])} áreas, {len(M["situacoes"])} situações, {len(M["faq"])} perguntas, {len(M["artigos"])} artigos'
          + (f'; saíram as áreas {", ".join(removidas)}' if removidas else ''))

if __name__ == '__main__': main()
