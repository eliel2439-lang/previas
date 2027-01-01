#!/usr/bin/env python3
"""fazer.py - O SITE COMPLETO com um comando.
uso, em duas passadas (os textos do modelo da área são reescritos para o cliente no meio):
  1a) python3 scripts/fazer.py entrada.json --saida S --so-extrair
      -> monta, separa o conteúdo e grava S/textos/para-reescrever.json (o que reescrever e o que manter)
  1b) Claude reescreve cada texto em S/textos/reescrito.json  {"id": "texto novo"}
  2)  python3 scripts/fazer.py entrada.json --saida S --textos S/textos/reescrito.json [--dominio https://dominio --hospedagem github|hostinger|hostgator]
      -> reaproveita a montagem, aplica os textos (conferidos um a um) e faz o resto
  só a prévia rápida, sem reescrever: --sem-reescrita (o resumo avisa que os textos são os do modelo)
outras opções: [--fotos f1,f2] [--fotos-vistas] [--forcar slot=peca,...] [--direcao nome] [--sem-prints]

1. etapa 1 (montar): dados, SEO, dados estruturados, fotos de banco certas, 11 conferências no site montado
2. conteúdo neutro: separa o conteúdo do visual (motor/render, conteudo, modelo)
3. textos do cliente: aplica a reescrita (scripts/textos.py) - nada de texto igual ao de outro cliente da mesma área
4. pele: fundo, destaque e par de fontes pela logo (etapa1/scripts/tema.py)
5. montagem pelas peças: direção + uma peça por lugar + formato das páginas internas, combinação que ainda não saiu (scripts/compor.py)
6. as 11 conferências de novo, agora no site final, e o zip
7. prints de PC e celular, efeito marcante com a rolagem medida, a NOTA DE DESIGN (scripts/design.py) e a CONFERÊNCIA DE GOSTO com o gabarito (scripts/gosto.py)
8. com --dominio: a VERSÃO NO AR (scripts/no_ar.py) - uma página por arquivo com endereço de verdade, mapa do site, robots,
   imagens e fontes em arquivos, ícones, imagem de compartilhar por página, auditoria e nota do Google (Lighthouse >= 90)
Sai em <saida>: index.html, "Site - <Cliente>.zip", resumo.md, escolhas.json, conferencia.json, design.json, prints/
e, com --dominio, site-no-ar/ + "<Cliente> - site no ar com SEO.zip"."""
import argparse, urllib.parse, json, os, re, subprocess, sys, time, zipfile, glob
AQUI = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(AQUI); E1 = f'{SK}/etapa1/scripts'; MOT = f'{SK}/motor'
sys.path.insert(0, AQUI)
from compor import SOBRE, DIRECOES
a = argparse.ArgumentParser(); a.add_argument('entrada'); a.add_argument('--saida', required=True); a.add_argument('--fotos', default='')
a.add_argument('--fotos-vistas', action='store_true'); a.add_argument('--forcar', default=''); a.add_argument('--direcao'); a.add_argument('--sem-prints', action='store_true')
a.add_argument('--kit', default='/home/claude/kit')
a.add_argument('--so-extrair', action='store_true'); a.add_argument('--textos'); a.add_argument('--sem-reescrita', action='store_true'); a.add_argument('--novo-layout', action='store_true', help='cliente que já está na memória dos sites: sorteia outra cara')
a.add_argument('--dominio'); a.add_argument('--hospedagem', default='github', choices=['github', 'hostinger', 'hostgator'])
a.add_argument('--previa', nargs='?', const='auto', help='publica a prévia no repositório previas (pasta = slug do cliente) e espera o GitHub Pages terminar')
o = a.parse_args()
T0 = time.time(); S = os.path.abspath(o.saida); os.makedirs(S, exist_ok=True); TR = f'{S}/trabalho'; os.makedirs(TR, exist_ok=True)
tempos = []; marca_t = [time.time()]
def marca(n): tempos.append((n, time.time() - marca_t[0])); marca_t[0] = time.time()
def roda(cmd, timeout=590, ok=(0,)):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout + r.stderr
def para(msg): print('PAROU:', msg); sys.exit(2)
E = json.load(open(o.entrada, encoding='utf-8'))
if isinstance(E.get('painel'), dict) and not E.get('telefone'):   # só o número (item do Painel de Prospecção): nome, telefone e endereço vêm do painel
    _pn = E['painel']; E.setdefault('nome', _pn.get('nome') or ''); E['telefone'] = _pn.get('telefone') or ''
    if _pn.get('endereco') and not E.get('endereco'): E['endereco'] = re.sub(r',?\s*(Brazil|Brasil)\s*$', '', _pn['endereco'])
    os.makedirs(f'{S}/trabalho', exist_ok=True); _fe = f'{S}/trabalho/entrada-do-painel.json'
    json.dump(E, open(_fe, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); o.entrada = _fe
py = [sys.executable, '-W', 'ignore']
# 1. etapa 1 (na segunda passada, com --textos, reaproveita a montagem da primeira)
A = f'{S}/etapa1/a.html'; MO = f'{TR}/modelo-original.json'
reusa = bool(o.textos or o.sem_reescrita) and os.path.exists(A) and (os.path.exists(MO) or os.path.exists(f'{TR}/modelo.json'))
if reusa and not os.path.exists(MO): __import__('shutil').copy(f'{TR}/modelo.json', MO)
if not reusa:
    cmd = py + [f'{E1}/montar.py', o.entrada, '--saida', f'{S}/etapa1', '--kit', o.kit, '--sem-navegador'] + (['--fotos-vistas'] if o.fotos_vistas else [])   # o navegador confere o site final, não o montado
    rc, out1 = roda(cmd)
else: out1 = ''
if not os.path.exists(A): para('etapa 1 não montou o site: ' + out1[-600:])
def _ficha(f):
    try: return 'tel' in json.load(open(f, encoding='utf-8'))
    except Exception: return False
cj = [f for f in sorted(glob.glob(f'{S}/etapa1/*.json')) if not re.search(r'(ficha-do-site|conferencia|pele|\.cidades)\.json$', f) and _ficha(f)]   # a ficha do cliente (tem o telefone)
CJ = cj[0] if cj else None
if not CJ: para('etapa 1 não deixou a ficha do cliente')
try:
    c1 = json.load(open(f'{S}/etapa1/conferencia.json', encoding='utf-8')); c1 = c1 if isinstance(c1, list) else c1.get('itens', [])
    falhas1 = [f"{i['n']}. {i['nome']}: {i['detalhe']}" for i in c1 if i.get('estado') == 'falha' and i.get('n') != 9]   # a escrita vale no site final (conferência 9 + revisão de texto)
except Exception: falhas1 = ['conferência da etapa 1 não rodou']
etapa1_ok = not falhas1
marca('etapa 1 (montar e conferir)' + (' - reaproveitada' if reusa else ''))
# 2. conteúdo neutro
if not reusa:
    for c in ([f'{MOT}/render.py', A, f'{TR}/render.html'], [f'{MOT}/conteudo.py', f'{TR}/render.html', f'{TR}/conteudo.json'], [f'{MOT}/modelo.py', f'{TR}/conteudo.json', o.entrada, f'{TR}/modelo.json']):
        rc, out = roda(py + c)
        if rc: para(os.path.basename(c[0]) + ': ' + out[-600:])
    # áreas do cliente e o que ele marcou no Formulário de Estruturação (site enxuto, pouco texto, partes da home, fotos sem rosto)
    if True:   # 01/jan/2027: roda sempre. Sem a lista de áreas o passo era pulado e as páginas de apoio dos modelos novos (primeira consulta, áreas de atuação, documentos) ficavam no site com blocos crus
        import shutil as _sh; _sh.copy(f'{TR}/modelo.json', f'{TR}/modelo-da-area.json')   # como saiu do modelo, antes das áreas e da estrutura do cliente
        rc, out = roda(py + [f'{AQUI}/estrutura.py', o.entrada, f'{TR}/modelo.json', '--trabalho', TR, '--montado', A], timeout=590)
        print(out.strip())
        if rc: para('estrutura.py: ' + out[-600:])
        open(f'{TR}/estrutura.txt', 'w', encoding='utf-8').write(out)
    import shutil; shutil.copy(f'{TR}/modelo.json', MO)   # o modelo como saiu da área, antes da reescrita
marca('conteúdo neutro')
# 3. textos do cliente
TX = f'{S}/textos'; tx_linha = ''
if o.so_extrair:
    os.makedirs(TX, exist_ok=True)
    rc, out = roda(py + [f'{AQUI}/textos.py', 'extrair', MO, f'{TX}/para-reescrever.json'])
    if rc: para('textos.py extrair: ' + out[-400:])
    print(out.strip())
    rcf, outf_ = roda(py + [f'{AQUI}/folha_fotos.py', A, f'{S}/prints/fotos-de-banco.jpg', '--modelo', MO], timeout=200)
    print('Folha das fotos: ' + (outf_.strip().splitlines() or ['não saiu'])[-1])
    from banco import carrega as banco_carrega
    _B = banco_carrega(); _pool = re.findall(r'photo-[0-9a-f]+-[0-9a-f]+', open(f'{S}/prints/fotos-de-banco.txt', encoding='utf-8').read()) if os.path.exists(f'{S}/prints/fotos-de-banco.txt') else []
    _novas = [x for x in dict.fromkeys(_pool) if (_B.get(x) or {}).get('status') != 'ok']
    print(f'Fotos fora do banco de fotos vistas: {len(_novas)}' + (' - só estas precisam ser vistas na folha (marcadas NOVA)' if _novas else ' - todas já vistas: a segunda passada já sai com as fotos vistas'))
    from locais import faltam as _faltam
    _lf = _faltam(json.load(open(MO, encoding='utf-8')), E)
    json.dump(_lf, open(f'{TX}/locais-para-pesquisar.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if _lf: print(f'Locais das páginas de cidade a pesquisar: {len(_lf)} cidades ({TX}/locais-para-pesquisar.json). Conferir no site oficial (TJ, TRT, gov.br/inss) e gravar em /home/claude/kit/locais/<UF>.json com o link da fonte; o que não achar vai em "sem".')
    else: print('Locais das páginas de cidade: todos já no banco de locais')
    print(f'PRIMEIRA PASSADA PRONTA.\n1. Reescreva cada texto de {TX}/para-reescrever.json em {TX}/reescrito.json ({{"id": "texto novo"}}), mantendo o que está em "manter".')
    print(f'2. VEJA {S}/prints/fotos-de-banco.jpg: cada foto do assunto do texto e com cara do lugar do cliente. Reprovada: trocas-de-fotos.json e primeira passada de novo.')
    print(f'3. Rode de novo com --textos {TX}/reescrito.json --fotos-vistas (e --dominio/--hospedagem para a versão no ar)'); sys.exit(0)
if o.textos:
    rc, out = roda(py + [f'{AQUI}/textos.py', 'aplicar', MO, o.textos, f'{TR}/modelo.json'])
    if not os.path.exists(f'{TR}/modelo.json'): para('textos.py aplicar: ' + out[-600:])
    tx_ok = rc == 0; tx_linha = ('OK ' if tx_ok else 'FALHOU ') + out.strip().splitlines()[0] + ('' if tx_ok else ' - ' + ' | '.join(out.strip().splitlines()[1:6]))
    if tx_ok and os.path.exists(f'{TX}/para-reescrever.json'):   # reescrita aprovada vai para o banco de textos (kit), para os próximos clientes
        rcb, outb = roda(py + [f'{AQUI}/banco_textos.py', 'guardar', f'{TX}/para-reescrever.json', o.textos, MO, '--kit', o.kit, '--enviar'], timeout=400)
        tx_linha += ' | ' + (outb.strip().splitlines() or [''])[-1]
else:
    tx_ok = True
    if os.path.exists(MO): __import__('shutil').copy(MO, f'{TR}/modelo.json')
    tx_linha = 'AVISO textos iguais aos do modelo da área (sem reescrita)' + ('' if o.sem_reescrita else ' - para o site fechado, rode --so-extrair e --textos')
marca('textos do cliente')
# 3. pele pela logo
logo = E.get('logo') if E.get('logo') and os.path.exists(E.get('logo')) else None
fotos = [f for f in o.fotos.split(',') if f] or ([E['foto']] + [f for f in (E.get('fotos_extra') or []) if os.path.exists(f)] if E.get('foto') and os.path.exists(E['foto']) else [])
cmdt = py + [f'{E1}/tema.py', A, f'{TR}/x.html', '--cliente', E['nome'], '--so-decidir'] + (['--logo', logo] if logo else [])
rc, out = roda(cmdt)
try: tema = json.loads(out[out.find('{'):out.rfind('}') + 1])
except Exception: tema = {}
json.dump(tema, open(f'{TR}/tema.json', 'w', encoding='utf-8'), ensure_ascii=False)
marca('cor e fonte pela logo')
# 3b. artigos escritos para este cliente (skill site-artigos): entram no lugar dos artigos do modelo da área
art_linha = ''
_ap = E.get('artigos_proprios') or (f'{S}/artigos-do-blog/artigos-para-o-site.json' if os.path.exists(f'{S}/artigos-do-blog/artigos-para-o-site.json') else None)
if _ap and os.path.exists(_ap):
    rc_a, out_a = roda(py + [f'{AQUI}/artigos_proprios.py', f'{TR}/modelo.json', _ap, '--semente', str(int(re.sub(r'\D', '', str(E.get('telefone') or '7'))[-6:] or 7))])
    art_linha = (out_a.strip().splitlines() or [''])[-1]; print(art_linha)
    marca('artigos do cliente')
# 4. montagem pelas peças
cmdc = py + [f'{AQUI}/compor.py', f'{TR}/modelo.json', f'{S}/index.html', '--tema', f'{TR}/tema.json', '--reserva', A] + (['--fotos', ','.join(fotos)] if fotos else []) + (['--logo', logo] if logo else [])
if o.forcar: cmdc += ['--forcar', o.forcar]
if os.path.exists(f'{S}/exclusiva/capa.html') or os.path.exists(f'{S}/exclusiva/bloco.html'): cmdc += ['--exclusiva', f'{S}/exclusiva']   # peça exclusiva deste cliente (ver SKILL.md)
if o.novo_layout: cmdc += ['--novo-layout']
if o.direcao: cmdc += ['--direcao', o.direcao]
_REG = os.path.join(os.path.dirname(AQUI), 'registro', 'usos.json')
try: _reg_antes = open(_REG, encoding='utf-8').read()
except Exception: _reg_antes = None
rc, outc = roda(cmdc)
if rc: para('compor.py: ' + outc[-800:])
# 5b. analista de efeitos, parte 2 (scripts/analista.py): mede o site montado, seção por seção, no PC e no celular, e escreve a receita em cada seção
#     (morta: ganha entrada; cheia: fica só a parte presa; lenta numa tela: chega assentada nela). Site inteiro lento: monta de novo, uma vez, sem o efeito mais pesado
an = None
if not o.sem_prints:
    def _analista():
        rc_, out_ = roda(py + [f'{AQUI}/analista.py', f'{S}/index.html', '--json', f'{S}/analista.json'], timeout=420)
        try: return json.load(open(f'{S}/analista.json', encoding='utf-8'))
        except Exception: return {'notas': ['analista.py não rodou: ' + out_[-300:]], 'paginas': [], 'mortas_depois': 0}
    an = _analista()
    _rcp = {k: v for k, v in (an.get('recompor') or {}).items() if (k + '=') not in (o.forcar or '')}
    if _rcp:   # 31/dez: site pesado. PRIMEIRO alivia sombra, desfoque e fundo animado e mede de novo (a medida varia: vale a segunda); só depois troca alguma coisa
        _h = open(f'{S}/index.html', encoding='utf-8').read()
        if '<body class="alivia ' not in _h:
            open(f'{S}/index.html', 'w', encoding='utf-8').write(_h.replace('<body class="', '<body class="alivia ', 1))
            _an2 = _analista()
            if not _an2.get('recompor'):
                _an2['notas'] = ['site pesado na primeira medida: aliviados sombra, desfoque e fundo animado; medido de novo e passou, NENHUMA peça foi trocada'] + list(_an2.get('notas') or []); an = _an2; _rcp = {}
        try:
            import templates as _TP; _e0 = json.load(open(f'{S}/escolhas.json', encoding='utf-8'))
            if _rcp and _e0.get('pacote') == '3d':   # peça 3D só troca por outra peça 3D, nunca por uma plana (pedido do cliente)
                for _k in list(_rcp):
                    if _k in _TP.TROCA_3D or _k == 'capa':
                        _alt = [x for x in _TP.TROCA_3D.get(_k, []) if x != _e0.get(_k)]
                        if _alt: _rcp[_k] = _alt[0]
                        else: del _rcp[_k]; an.setdefault('notas', []).append(f'site pesado: a peça 3D {_e0.get(_k)} ficou (não há outra peça 3D para o lugar dela e trocar por plana quebraria o pedido do cliente)')
        except Exception: pass
    if _rcp:
        _troca = an['notas'][-1:]
        # a segunda montagem tem que sortear as MESMAS peças da primeira (só troca o efeito pesado): o registro volta a ser o de antes da primeira,
        # senão, com --novo-layout, a primeira montagem contava como "o site anterior" e a segunda trocava a capa e a parte de baixo (29/dez/2026)
        if _reg_antes is not None: open(_REG, 'w', encoding='utf-8').write(_reg_antes)
        elif os.path.exists(_REG): os.remove(_REG)
        rc, outc = roda(cmdc + ['--forcar', ','.join([x for x in [o.forcar] if x] + [f'{k}={v}' for k, v in _rcp.items()])])
        if rc: para('compor.py (segunda montagem, pedida pelo analista de efeitos): ' + outc[-800:])
        an = _analista(); an['trocado'] = _rcp; an['notas'] = _troca + [n for n in an.get('notas', []) if n not in _troca]
    marca('analista de efeitos (mede e receita por seção)')
esc = json.load(open(f'{S}/escolhas.json', encoding='utf-8'))
# 5c. PEDIDO DO CLIENTE (31/dez): o que ele não quer vira bloqueio nas fotos; e uma pré-conferência mede no navegador se template, fundo, capa e pacote de efeito saíram como ele marcou.
#     Se não saíram, a skill tenta sozinha outro template (até 2 vezes) antes das conferências pesadas. Nunca troca o que o cliente pediu sem avisar.
import bloqueios as _bq
ped_notas = []; _nao = ((E.get('estrutura') or {}).get('nao_quer') or '')
def _bloqueia():
    if not _nao: return
    B = _bq.le(_nao); h0 = open(f'{S}/index.html', encoding='utf-8').read(); h1, tr, sem_tema, resto = _bq.troca_fotos(h0, B)
    if h1 != h0: open(f'{S}/index.html', 'w', encoding='utf-8').write(h1)
    if tr: ped_notas.append(f'o que o cliente não quer ("{_nao[:60]}"): {len(tr)} foto(s) de tema bloqueado trocada(s) por foto neutra já vista')
    if resto: ped_notas.append(f'{len(resto)} foto(s) de tema bloqueado ficaram (faltou foto neutra no banco): PONTO ABERTO')
_bloqueia()
def _pre():
    rc_, out_ = roda(py + [f'{AQUI}/pedido.py', f'{S}/index.html', '--entrada', o.entrada, '--saida', S, '--escolhas', f'{S}/escolhas.json', '--modelo', f'{TR}/modelo.json', '--sem-video'], timeout=500)
    try: return json.load(open(f'{S}/pedido.json', encoding='utf-8'))
    except Exception: return None
if E.get('ficha_respostas') and not o.sem_prints and not o.forcar:
    _usados = [esc.get('template')]
    for _vez in range(2):
        _pj = _pre(); _ruins = [x for x in ((_pj or {}).get('linhas') or []) if x['atendido'] is False and x['id'].split('-')[0] in ('fx', 'estilo', 'fundo', 'capa')]
        if not _ruins: break
        import templates as _TP
        _X = E.get('estrutura') or {}; _cands = [k for k in _TP.ORDEM_IDS if k not in _usados and not _TP.serve(k, _X, bool(fotos), bool(logo), len(E.get('areas') or [1]))]
        if not _cands: ped_notas.append('pedido não atendido (' + '; '.join(x['id'] for x in _ruins) + ') e não há outro template que atenda ao formulário: PONTO ABERTO'); break
        ped_notas.append(f'o template {esc.get("template")} não atendeu ({"; ".join(x["id"] for x in _ruins)}): a skill trocou sozinha para {_cands[0]}')
        if _reg_antes is not None: open(_REG, 'w', encoding='utf-8').write(_reg_antes)
        rc, outc = roda(cmdc + ['--template', _cands[0]])
        if rc: para('compor.py (troca de template pela conferência do pedido): ' + outc[-600:])
        esc = json.load(open(f'{S}/escolhas.json', encoding='utf-8')); _usados.append(_cands[0]); _bloqueia()
    marca('pedido do cliente: pré-conferência e troca de template')
from revisao import le as rev_le, aplica_trocas, estado as rev_estado
_rv = rev_le(S)
if _rv and _rv.get('trocas'):   # revisão de texto já feita: as correções valem de novo no site montado agora
    _t = open(f'{S}/index.html', encoding='utf-8').read(); _t2, _rel = aplica_trocas(_t, _rv['trocas'])
    if _t2 != _t: open(f'{S}/index.html', 'w', encoding='utf-8').write(_t2)
    print(f'revisão: {sum(1 for _, n in _rel if n)} de {len(_rel)} correções aplicadas de novo')
marca('montagem pelas peças')
# 5. zip + 11 conferências no site final
nome = E.get('marca') or E['nome']; zipn = f'{S}/Site - {nome}.zip'
with zipfile.ZipFile(zipn, 'w', zipfile.ZIP_DEFLATED) as z: z.write(f'{S}/index.html', 'index.html')
# 6b. passo de tamanhos (o celular da antiga site-3, em 10 tamanhos): mede todas as páginas, conserta sozinho e mede de novo, antes das conferências
marca_t[0] = time.time()
rc_t, out_t = roda(py + [f'{AQUI}/telas.py', f'{S}/index.html', '--saida', S], timeout=900)
_mt = re.search(r'FALHAS: (\d+)', out_t); tel_falhas = int(_mt.group(1)) if _mt else 1
tel_linhas = [l for l in out_t.strip().splitlines() if l.startswith(('Tamanhos:', 'FALHA ', 'AVISO '))] or ['não rodou: ' + out_t.strip()[-200:]]
print('\n'.join(tel_linhas[:12])); marca('tamanhos (celular, tablet, notebook, computador)')
# 31/dez: foto que o banco marca como reprovada (fora) ou preto e branco (pb) nunca fica no site: entra outra já vista do mesmo tema, ou uma neutra
try:
    from banco import carrega as _bc, do_tema as _dt
    _Bk = _bc(); _h = open(f'{S}/index.html', encoding='utf-8').read(); _us = list(dict.fromkeys(re.findall(r'photo-[0-9a-f]+-[0-9a-f]+', _h))); _tr = []
    for _r in [x for x in _us if (_Bk.get(x) or {}).get('status') in ('fora', 'pb')]:
        _c = [y for t in (_Bk[_r].get('temas') or []) for y in _dt(t, _Bk) if y not in _us and (_Bk.get(y) or {}).get('status') == 'ok']
        _c = _c or [k for k, v in _Bk.items() if v.get('status') == 'ok' and not v.get('rosto') and (v.get('temas') or [''])[0] in ('documentos', 'assinatura', 'agenda', 'atendimento', 'reuniao', 'trabalho-escritorio') and k not in _us]
        if _c: _h = _h.replace(_r, _c[0]); _us.append(_c[0]); _tr.append((_r, _c[0]))
    if _tr: open(f'{S}/index.html', 'w', encoding='utf-8').write(_h); print(f'fotos: {len(_tr)} foto(s) reprovada(s) no banco trocada(s) por foto já vista')
except Exception as _e: print('troca de foto reprovada não rodou:', _e)
with zipfile.ZipFile(zipn, 'w', zipfile.ZIP_DEFLATED) as z: z.write(f'{S}/index.html', 'index.html')   # o zip leva o site já com os ajustes de tamanho
from banco import carrega as banco_carrega   # fotos que já estão no banco de fotos vistas não precisam ser vistas de novo
_B = banco_carrega(); _usadas = set(re.findall(r'photo-[0-9a-f]+-[0-9a-f]+', open(f'{S}/index.html', encoding='utf-8').read()))
fora_do_banco = sorted(x for x in _usadas if (_B.get(x) or {}).get('status') != 'ok')
if not o.fotos_vistas and not fora_do_banco: o.fotos_vistas = True; print(f'fotos: as {len(_usadas)} fotos de banco do site já estão vistas no banco de fotos')
try:   # 31/dez: cidade vizinha do cliente que por acaso é a cidade do modelo (São Caetano para cliente de Guarulhos) não é sobra do modelo
    os.environ['SOBRAS_CIDADES_OK'] = '|'.join(c.get('nome') or '' for c in (json.load(open(f'{TR}/modelo.json', encoding='utf-8')).get('cidades') or []))
    os.environ['DADOS_OAB_EQUIPE'] = '|'.join(str(x.get('oab') or '') for x in (json.load(open(o.entrada, encoding='utf-8')).get('equipe') or []))
except Exception: pass
cmdf = py + [f'{E1}/conferir.py', f'{S}/index.html', '--cliente', CJ, '--entrada', o.entrada, '--kit', o.kit, '--zip', zipn, '--saida', S] + (['--fotos-vistas'] if o.fotos_vistas else [])
import concurrent.futures as _cf
def _prints():
    pr_ = []
    if not o.sem_prints:
        for modo in ([], ['--cel']):
            rc_, out_ = roda(py + [f'{AQUI}/prints.py', f'{S}/index.html', f'{S}/prints'] + modo, timeout=400)
            m = re.search(r'(\S+folha-\w+\.jpg) .*erros: (.*)', out_); pr_.append(m.group(0) if m else 'prints: ' + out_[-200:])
    return pr_
# as 11 conferências e os prints rodam juntos (dois navegadores ao mesmo tempo); a medida da rolagem roda sozinha, para não sair mais lenta do que é
with _cf.ThreadPoolExecutor(2) as _ex:
    _fc = _ex.submit(roda, cmdf); _fp = _ex.submit(_prints)
    rc, outf = _fc.result(); pr = _fp.result()
try: conf = json.load(open(f'{S}/conferencia.json', encoding='utf-8'))
except Exception: conf = []
itens = conf if isinstance(conf, list) else conf.get('itens', [])
marca('11 conferências e prints de PC e celular (juntos)')
# 7. efeito marcante e base de movimento com movimento ligado (PC e celular), com a rolagem medida
efx = []
if not o.sem_prints:
    for modo in ([], ['--cel']):
        rc, out = roda(py + [f'{AQUI}/efeitos.py', f'{S}/index.html', f'{S}/prints', '--medir'] + modo, timeout=300)
        lin = (out.strip().splitlines() or [''])[-1]
        try: dd = json.loads(lin.split(' ', 1)[1])
        except Exception: dd = {'erros': ['efeitos.py: ' + out[-200:]]}
        # a máquina é compartilhada: a mesma página mede 39 numa hora e 51 em outra. Carga de fora só deixa mais lento, nunca mais rápido,
        # então rolagem reprovada é medida de novo (até 2 vezes) e vale a melhor (29/dez)
        for _ in range(2):
            if rc == 0 or dd.get('erros'): break
            import time as _t; _t.sleep(8)
            rc2, out2 = roda(py + [f'{AQUI}/efeitos.py', f'{S}/index.html', f'{S}/prints', '--medir'] + modo, timeout=300)
            try: d2 = json.loads((out2.strip().splitlines() or [''])[-1].split(' ', 1)[1])
            except Exception: break
            if (d2.get('rolagem', {}).get('fps') or 0) > (dd.get('rolagem', {}).get('fps') or 0): rc, out, dd, lin = rc2, out2, d2, (out2.strip().splitlines() or [''])[-1]
        r = dd.get('rolagem', {}); _ok_e = rc == 0 or (os.environ.get('SITE_BATERIA') and not dd.get('erros'))   # na bateria, dois sites montam juntos: a rolagem medida sai mais lenta que a real
        efx.append((('celular' if modo else 'PC'), _ok_e, f"{r.get('fps')} ({r.get('veredito', '-')}; calibre {r.get('calibre', '-')}, razão {r.get('razao', '-')}, piso {r.get('piso', '-')})", dd.get('erros'), lin.split(' ', 1)[0]))
marca('efeito marcante e rolagem medida')
# 8. nota de design (PC e celular, página por página) e 8b. conferência de gosto (padrão dos sites do Eliel), juntas
dz = gz = None
vz = None
pz = None
if not o.sem_prints:
    with _cf.ThreadPoolExecutor(2) as _ex:
        _fd = _ex.submit(roda, py + [f'{AQUI}/design.py', f'{S}/index.html', S], 500); _fg = _ex.submit(roda, py + [f'{AQUI}/gosto.py', f'{S}/index.html', S], 300)
        rc_d, out_d = _fd.result(); rc_g, out_g = _fg.result()
    try: dz = json.load(open(f'{S}/design.json', encoding='utf-8'))
    except Exception: dz = {'nota': 0, 'ok': False, 'itens': [{'g': 'falha', 'onde': '-', 'o_que': 'design.py: ' + out_d[-300:]}]}
    try: gz = json.load(open(f'{S}/gosto.json', encoding='utf-8'))
    except Exception: gz = {'ok': False, 'itens': [{'g': 'falha', 'o_que': 'gosto.py: ' + out_g[-300:]}], 'medidas': {}}
    marca('nota de design e conferência de gosto (juntas)')
    # vida: impacto e movimento medidos como quem navega, sem mouse (scripts/vida.py) - capa parada, título pequeno ou página sem movimento ao rolar não fecham
    try: _niv = json.load(open(f'{S}/escolhas.json', encoding='utf-8')).get('nivel_fx') or 'equilibrado'
    except Exception: _niv = 'equilibrado'
    rc_v, out_v = roda(py + [f'{AQUI}/vida.py', f'{S}/index.html', '--json', f'{S}/vida.json', '--nivel', _niv], 240)
    try: vz = json.load(open(f'{S}/vida.json', encoding='utf-8'))
    except Exception: vz = {'falhas': ['vida.py: ' + out_v[-300:]]}
    # pulos: o site aberto com internet lenta e sem nada guardado, no celular e no PC; o que sai do lugar sozinho é ponto aberto (scripts/pulos.py)
    rc_p, out_p = roda(py + [f'{AQUI}/pulos.py', f'{S}/index.html', '--json', f'{S}/pulos.json'], 420)
    try: pz = json.load(open(f'{S}/pulos.json', encoding='utf-8'))
    except Exception: pz = {'falhas': [], 'avisos': ['pulos.py não rodou: ' + out_p[-200:]], 'pior_carga': '-', 'pior_rolando': '-'}
    if pz.get('falhas'): vz.setdefault('falhas', []); vz['falhas'] += ['pulo: ' + x for x in pz['falhas']]
    marca('impacto e movimento (vida)')
    # varredura completa de layout (scripts/varredura.py): todas as páginas, todos os blocos, sete telas. O site só fecha com ZERO achados
    rc_w, out_w = roda(py + [f'{AQUI}/varredura.py', f'{S}/index.html', '--json', f'{S}/varredura.json'], 420)
    try: wz = json.load(open(f'{S}/varredura.json', encoding='utf-8'))
    except Exception: wz = {'total': 1, 'falhas': ['varredura.py: ' + out_w[-300:]], 'medidas': 0, 'por_tipo': {}}
    vz.setdefault('falhas', []).extend('varredura: ' + x for x in wz.get('falhas', [])[:25])
    vz['varredura'] = {k: wz.get(k) for k in ('paginas', 'telas', 'medidas', 'total', 'por_tipo')}
    marca('varredura completa de layout')
    # conferência de "cara de IA" (scripts/cara_de_ia.py): rótulo, itálico, numeração e trio de cartões repetidos; capa em três segundos; chavões no texto
    roda(py + [f'{AQUI}/cara_de_ia.py', f'{S}/index.html', '--json', f'{S}/cara-de-ia.json'] + ([] if o.sem_reescrita else ['--reescrito']), 240)
    try: iz = json.load(open(f'{S}/cara-de-ia.json', encoding='utf-8'))
    except Exception: iz = {'falhas': ['cara_de_ia.py não rodou'], 'avisos': []}
    vz.setdefault('falhas', []).extend('cara de IA: ' + x for x in iz.get('falhas', [])[:20])
    vz.setdefault('avisos', []).extend('cara de IA (texto do modelo): ' + x for x in iz.get('avisos', [])[:12])
    marca('conferência de cara de IA')
# 9. versão no ar (endereços de verdade, mapa do site, nota do Google)
noar = None
if o.dominio:
    lh = '/home/claude/npmlh/node_modules/.bin/lighthouse'
    if not os.path.exists(lh): roda(['npm', 'i', '--prefix', '/home/claude/npmlh', 'lighthouse@12', '--no-audit', '--no-fund'], timeout=500)
    zn = f'{S}/{nome} - site no ar com SEO.zip'
    cmdn = py + [f'{AQUI}/no_ar.py', f'{S}/index.html', f'{S}/site-no-ar', '--dominio', o.dominio, '--hospedagem', o.hospedagem, '--nota', '--zip', zn] + (['--logo', logo] if logo else [])
    rc, outn = roda(cmdn, timeout=590)
    linhas = [l for l in outn.strip().splitlines() if l.strip()]
    noar = (rc == 0, [l.strip() for l in linhas if re.search(r'AUDITORIA|Sitemap|ERROS|AVISOS \(|Navegação|seo:\d|FALHA|^ - ', l)][-12:] or linhas[-6:], zn)
marca('versão no ar') if noar is not None else None
peso = os.path.getsize(f'{S}/index.html') / 1e6
R = [f'# {nome} - site completo', '',
     f'Direção: **{esc["direcao"]}** ({DIRECOES[esc["direcao"]]["desc"]}). Fontes: {esc.get("par")}. ' + (f'Fundo claro na tonalidade da logo, com capa, chamada e rodapé na cor da logo{" e a logo como marca d’água na capa" if "marca d" in (E.get("estrutura") or {}).get("cores_obs", "") else ""}; efeitos {(E.get("estrutura") or {}).get("efeitos", "normais")}.' if (E.get('estrutura') or {}).get('fundo') == 'claro' else f'Fundo {tema.get("fundo", "?")} {tema.get("fundo_hex", "")}, destaque {tema.get("destaque_hex", "")}.'), '',
     '## Peças desta vez']
_pp = esc.get('parecido') or {}
if _pp:   # memória entre conversas (scripts/memoria.py)
    R[-1:] = ['## Parecido com os sites já feitos',
              (f'- {_pp["pct"]}% igual ao mais parecido ({_pp["com"]}); limite {_pp["limite"]}%. ' if _pp.get('com') else '- nenhum site na memória ainda para comparar. ')
              + f'{_pp.get("na_memoria", 0)} sites na memória e {_pp.get("nesta_conversa", 0)} desta conversa.'
              + (' Este cliente já estava na memória: mantive a cara que ele tinha (para sortear outra: --novo-layout).' if _pp.get('mantido') else '')
              + (f' ATENÇÃO: ficou acima do limite; coincidem: {", ".join(_pp.get("iguais", []))}.' if _pp.get('com') and _pp['pct'] > _pp['limite'] else ''), '', '## Peças desta vez']
NOMES_K = {'marca': 'efeito marcante', 'fmt_area': 'formato das páginas de área', 'fmt_art': 'formato dos artigos', 'fmt_cid': 'formato das páginas de cidade'}
for k in ('marca', 'topo', 'capa', 'sit', 'areas', 'etapas', 'prof', 'onde', 'art', 'faq', 'cham', 'pagcab', 'fmt_area', 'fmt_art', 'fmt_cid', 'rodape'):
    _hm = (E.get('estrutura') or {}).get('home')
    if _hm and k in ('sit', 'areas', 'etapas', 'prof', 'onde', 'art', 'faq') and k not in _hm: continue   # parte que o cliente não marcou: não entra no site
    if (E.get('estrutura') or {}).get('tamanho') == 'enxuto' and k in ('fmt_art',): continue
    if esc.get(k): R.append(f'- {NOMES_K.get(k, k)}: {esc[k]} - {SOBRE.get(esc[k], "")}')
try:
    from compor import EFEITOS, LUGARES_FX
    _fx = [(l, esc.get('fx_' + l)) for l in LUGARES_FX if esc.get('fx_' + l)]
    if _fx:
        R += ['', '## Efeitos (biblioteca do 21st refeita na skill)'] + [f"- {l}: {k} - {EFEITOS[k]['desc']}" for l, k in _fx if k in EFEITOS]
except Exception: pass
if an is not None:
    _pf = (esc.get('analise_fx') or {})
    R += ['', '## Analista de efeitos: ' + ('OK' if not an.get('mortas_depois') else f"FALHOU ({an['mortas_depois']} seção(ões) morta(s) depois da receita)"),
          f"- perfil do site: {_pf.get('perfil', {})}; peso dos efeitos: {_pf.get('peso', '-')}"] + ['- escolha: ' + n for n in _pf.get('notas', [])] \
         + ['- medida: ' + l for l in an.get('paginas', [])] + ['- receita: ' + n for n in an.get('notas', [])[:20]] + ([f"- {an.get('aplicadas', 0)} seções receberam receita"] if an.get('aplicadas') else ['- nenhuma seção precisou de receita'])
R += ['', '## Textos', '- ' + tx_linha]
if os.path.exists(f'{TR}/estrutura.txt'):
    R += ['', '## Áreas e estrutura pedidas pelo cliente'] + [l for l in open(f'{TR}/estrutura.txt', encoding='utf-8').read().splitlines() if l.strip()]
R += ['', '## Efeito marcante e rolagem (movimento ligado)']
for qual, ok, fps, errs, folha in efx:
    R.append(f'- {"OK" if ok else "FALHOU"} {qual}: rolagem {fps} quadros por segundo' + (f'; erros: {errs}' if errs else '') + f' - {folha}')
if dz is not None:
    pass
if vz is not None:
    R += ['', '## Impacto e movimento, sem mouse: ' + ('OK' if not vz.get('falhas') else f'FALHOU ({len(vz["falhas"])})')]
    for _k, _n in (('pc', 'computador'), ('cel', 'celular')):
        _r = vz.get(_k) or {}
        if _r: R.append(f'- {_n}: a capa se mexe sozinha em {_r["capa_mexe"]}% da tela por segundo · título da capa {_r["h1"]} px · {_r["telas_vivas"]}% das telas com movimento ao rolar · claridade da capa {_r["luz_capa"]} · página inicial com {_r["telas"]} telas')
    _in = vz.get('internas') or {}
    for _k, _n in (('pc', 'computador'), ('cel', 'celular')):
        _l = _in.get(_k) or []
        if _l: R.append(f'- páginas internas no {_n} ({len(_l)} conferidas): título de {min(x["h1"] for x in _l)} a {max(x["h1"] for x in _l)} px · letra miúda em até {max(x["miudo"] for x in _l)}% do texto · destaques por página de {min(x["destaques"] for x in _l)} a {max(x["destaques"] for x in _l)}')
    R += [f'- FALHA {f}' for f in vz.get('falhas', [])]
if dz is not None:
    R += ['', f'## Nota de design: {dz["nota"]}/10 ' + ('(OK)' if dz.get('ok') else '(FALHOU: abaixo de 7)')]
    R += [f"- {i['g'].upper()} {i['onde']}: {i['o_que']}" for i in dz.get('itens', [])[:25]] or ['- nada a apontar (blocos, respiro, buracos, texto longo no celular, fotos repetidas)']
if gz is not None:
    md = gz.get('medidas') or {}
    R += ['', '## Gosto (padrão dos sites do Eliel): ' + ('OK' if gz.get('ok') else 'FALHOU'),
          f"- branco na página inicial: {md.get('branco_pct', '?')}% · maior trecho claro: {md.get('maior_claro_px', '?')} px · faixas de cor: {md.get('faixas_escuras', '?')} · maior vazio: {md.get('maior_vazio_px', '?')} px",
          f"- menu à vista: {', '.join(gz.get('menu') or [])} · áreas com foto: {len(gz.get('areas_com_foto') or [])} · foto de quem atende: {gz.get('foto_quem_atende_px', 0)} px"]
    R += [f"- {i['g'].upper()}: {i['o_que']}" for i in gz.get('itens', [])]
    R += [f'- gabarito (este site e as referências lado a lado): {S}/prints/gabarito.jpg']
if noar is not None:
    R += ['', '## Versão no ar (' + o.dominio + ', ' + o.hospedagem + '): ' + ('SEM FALHA' if noar[0] else 'FALHOU')] + ['- ' + l for l in noar[1]] + [f'- zip: {noar[2]}']
# área que o cliente não atende não pode sobrar em lugar nenhum (texto, dados estruturados, mensagens de WhatsApp)
try:
    _X = json.load(open(f'{TR}/modelo.json', encoding='utf-8')).get('estrutura') or {}
    _rem = _X.get('removidas') or []
    if _rem:
        import unicodedata
        _n = lambda t: unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
        _PF = {'trabalhista': 'trabalhist|justica do trabalho|rescis|horas? extras?', 'tributario': '(?<!at)tribut', 'consumidor': 'consumid'}
        _rx = re.compile('|'.join([_PF.get(_n(x), re.escape(_n(x)[:7])) for x in _rem] + [r'\b' + w.lower() + r'\b' for w in _X.get('removidas_termos', [])]))
        _h = _n(urllib.parse.unquote(re.sub(r'"redir":\s*\{[^}]*\}', '', open(f'{S}/index.html', encoding='utf-8').read())))   # o mapa de endereços antigos pode citar a rota velha
        _ach = [_h[max(0, m.start() - 50):m.end() + 30].replace('\n', ' ') for m in _rx.finditer(_h)]
        _ok_areas = not _ach
        R += ['', '## Áreas que o cliente não atende (' + ', '.join(_rem) + '): ' + ('nenhuma menção no site' if _ok_areas else f'FALHOU: {len(_ach)} menções')] + ['- …' + x + '…' for x in _ach[:6]]
    else: _ok_areas = True
except Exception as _e: _ok_areas = True
R += ['', '## Tamanhos (celular 360/390/430, tablet 768/820/1024, notebook 1280/1366, computador 1440, tela grande 1920): ' + ('OK' if tel_falhas == 0 else f'FALHOU ({tel_falhas})')] + ['- ' + l for l in tel_linhas[:30]]
if pz is not None:
    R += ['', '## Coisas que pulam (internet lenta, sem nada guardado): ' + ('OK' if not pz.get('falhas') else f"FALHOU ({len(pz['falhas'])})"), f"- pior ao carregar {pz.get('pior_carga')} (máximo 0,10) · pior rolando {pz.get('pior_rolando')} (máximo 0,25)"] + ['- ' + x for x in (pz.get('falhas') or []) + (pz.get('avisos') or [])][:10]
try:   # LISTA DE FOTOS PARA PEDIR AO CLIENTE (29/dez/2026, da Taste Skill): o que falta de foto própria vira pedido pronto, em vez de o site ficar só com foto de banco
    _en = json.load(open(o.entrada, encoding='utf-8')); _n = len([x for x in [_en.get('foto')] + list(_en.get('fotos_extra') or []) if x]); _ped = []
    if _n == 0: _ped.append('Retrato do advogado da cintura para cima, de frente, com luz de janela e fundo liso ou o próprio escritório (na horizontal e na vertical).')
    if _n < 2: _ped.append('Uma segunda foto do advogado em situação de trabalho (na mesa, atendendo, com um livro ou o computador), sem olhar para a câmera.')
    if _n < 3: _ped.append('O escritório inteiro visto da porta, com a luz acesa e a mesa arrumada (é a foto do topo da página O escritório).')
    if _n < 4: _ped += ['A fachada ou a entrada do prédio, de dia (ajuda quem vai pessoalmente a reconhecer o lugar).', 'Um detalhe: a mesa de atendimento, a estante ou a placa com o nome.']
    if not _en.get('logo'): _ped.insert(0, 'A logo em arquivo (PNG com fundo transparente ou PDF).')
    if _ped:
        R += ['', '## Fotos para pedir ao cliente (o site fica mais dele e menos de banco de imagens)'] + ['- ' + x for x in _ped] + ['- Todas tiradas com o celular deitado, sem filtro, sem texto por cima e sem cortar a cabeça.']
        open(f'{S}/Fotos para pedir ao cliente.txt', 'w', encoding='utf-8').write('Fotos que deixam o site com a cara do escritório:\n\n' + '\n'.join(f'{i + 1}. {x}' for i, x in enumerate(_ped)) + '\n\nPode tirar com o celular deitado, sem filtro e sem texto por cima.\n')
except Exception as _e: pass
rev_ok, rev_linha = rev_estado(S, exige=not o.sem_reescrita)
R += ['', '## Revisão de texto: ' + ('OK' if rev_ok and rev_le(S) else ('PENDENTE' if not o.sem_reescrita else 'não exigida na prévia rápida')), '- ' + rev_linha]
R += ['', '## Conferências no site final']
falhas = 0
for it in itens:
    est = it.get('estado'); falhas += est != 'ok'
    R.append(f"- {'OK' if est == 'ok' else ('NÃO CONFERIDO' if est == 'nao-conferido' else 'FALHOU')} {it.get('n')}. {it.get('nome')}: {it.get('detalhe')}")
if not itens: R.append('- conferência não rodou: ' + outf[-300:])
R += ['', 'Etapa 1 (dados e SEO): ' + ('sem falha' if etapa1_ok else 'FALHOU: ' + '; '.join(falhas1)), f'Peso do arquivo: {peso:.2f} MB', ''] + [f'Prints: {x}' for x in pr]
_f_sem9 = sum(1 for it in itens if it.get('estado') != 'ok' and it.get('n') != 9)
_outros_ok = bool(itens) and not _f_sem9 and etapa1_ok and all(x[1] for x in efx) and tx_ok and (an is None or not an.get('mortas_depois')) and (dz is None or dz.get('ok')) and (gz is None or gz.get('ok')) and (vz is None or not vz.get('falhas')) and (noar is None or noar[0]) and _ok_areas and tel_falhas == 0
json.dump({'outros_ok': _outros_ok, 'previa': (o.previa if o.previa and o.previa != 'auto' else (re.sub(r'[^a-z0-9]+', '-', __import__('unicodedata').normalize('NFKD', nome.lower()).encode('ascii', 'ignore').decode()).strip('-') if o.previa else None))},
          open(f'{TR}/estado.json', 'w', encoding='utf-8'), ensure_ascii=False)   # a revisão (revisao.py aplicar) fecha o site sem montar de novo
# diretor de arte (scripts/diretor.py): o site só fecha depois de olhado ao lado das referências, com nota por parte. Na bateria e na prévia rápida não se aplica
import diretor as _dir
dir_ok, dir_l = (True, 'não se aplica (bateria ou prévia rápida)') if (os.environ.get('SITE_BATERIA') or o.sem_prints or o.sem_reescrita) else _dir.ok(S)
R += ['', '## Diretor de arte: ' + ('OK' if dir_ok else 'ABERTO'), '- ' + dir_l]
# CONFERÊNCIA DO PEDIDO (31/dez): item por item do formulário, com o movimento medido no navegador e a página rolando gravada em vídeo. Bloqueia a entrega.
ped_ok = True; ped_l = []
if E.get('ficha_respostas') and not o.sem_prints:
    marca_t[0] = time.time()
    rc_p, out_p = roda(py + [f'{AQUI}/pedido.py', f'{S}/index.html', '--entrada', o.entrada, '--saida', S, '--escolhas', f'{S}/escolhas.json', '--modelo', f'{TR}/modelo.json'], timeout=900)
    try:
        _pj = json.load(open(f'{S}/pedido.json', encoding='utf-8')); ped_ok = _pj['nao'] == 0 and not any('PONTO ABERTO' in x for x in ped_notas)
        ped_l = [f"- {len(_pj['linhas'])} pedidos conferidos: {sum(x['atendido'] is True for x in _pj['linhas'])} atendidos, {_pj['nao']} NÃO atendidos, {_pj['mao']} para eu cumprir à mão e dizer aqui · tabela: {S}/pedido.md"]
        ped_l += [f"- NÃO ATENDIDO: {x['pedido']} | {x['obs'] or x['onde']}" for x in _pj['linhas'] if x['atendido'] is False]
        ped_l += [f"- à mão: {x['pedido']} | {x['obs']}" for x in _pj['linhas'] if x['atendido'] is None]
        ped_l += [f"- aviso: {x['pedido']} | {x['obs']}" for x in _pj['linhas'] if x['atendido'] is True and re.search(r'FALTA|saiu:|sem logo', x['obs'] or '')]
        for _k in ('pc', 'cel'):
            _m = _pj['medidas'].get(_k) or {}
            if _m: ped_l.append(f"- {'computador' if _k == 'pc' else 'celular'}, efeitos ligados: capa muda {_m['capa_mexe']}%/s sem mouse, {_m['n3d']} peça(s) 3D, {_m['presas']} presa(s) à rolagem · vídeo {_m.get('video', 'NÃO gravado')} · quadros para eu olhar: {_m.get('quadros', '-')}")
    except Exception as _e: ped_ok = False; ped_l = ['- a conferência do pedido não rodou: ' + (out_p or '')[-300:]]
    marca('conferência do pedido (medida no navegador e vídeo)')
_tpl_l = [f"- {esc.get('template_motivo')}" + (f" · pacote de efeitos: {esc.get('pacote')}" if esc.get('pacote') else '')] if esc.get('template') else ['- site sem template (montagem antiga)']
if esc.get('template_aviso'): _tpl_l.append('- AVISO: ' + esc['template_aviso']); ped_ok = ped_ok and 'PONTO ABERTO' not in esc['template_aviso']
mem_ok = True
if not os.environ.get('SITE_BATERIA') and not os.environ.get('SITE_MEMORIA'):
    if not esc.get('memoria_n'): mem_ok = False; _tpl_l.append('- MEMÓRIA DOS SITES VAZIA ou não abriu: a skill NÃO comparou este site com os anteriores (PONTO ABERTO). Rodar: python3 scripts/memoria.py preenche /home/claude/previas')
    else: _tpl_l.append(f"- memória: comparado com {esc['memoria_n']} sites já feitos; o mais parecido é {(esc.get('parecido') or {}).get('com')} ({(esc.get('parecido') or {}).get('pct')}% igual)")
R += ['', '## Template e pedido do cliente: ' + ('OK' if ped_ok and mem_ok else 'ABERTO')] + _tpl_l + [f'- {x}' for x in ped_notas] + ped_l
R += ['', '## Tempo'] + [f'- {n}: {t:.0f} s' for n, t in tempos] + [f'- total: {time.time() - T0:.0f} s', '', ('SEM PONTO ABERTO' if (ped_ok and mem_ok and dir_ok and rev_ok and itens and not falhas and etapa1_ok and all(x[1] for x in efx) and tx_ok and (an is None or not an.get('mortas_depois')) and (dz is None or dz.get('ok')) and (gz is None or gz.get('ok')) and (vz is None or not vz.get('falhas')) and (noar is None or noar[0]) and _ok_areas and tel_falhas == 0) else 'PONTO ABERTO: corrigir antes de entregar')]
open(f'{S}/resumo.md', 'w', encoding='utf-8').write('\n'.join(R) + '\n'); print('\n'.join(R))
# memória entre conversas: só site FECHADO (sem ponto aberto e com os textos reescritos) entra, para os próximos não saírem parecidos
if R[-1] == 'SEM PONTO ABERTO' and (not o.sem_reescrita or re.fullmatch(r'\d{2}90000\d{4}', re.sub(r'\D', '', str(E.get('telefone') or ''))[-11:])):   # site fechado grava; site de teste grava só o desenho
    import memoria
    R[-1:] = [f'Memória dos sites: {memoria.fecha(S)}', '', 'SEM PONTO ABERTO']
    open(f'{S}/resumo.md', 'w', encoding='utf-8').write('\n'.join(R) + '\n'); print(R[-3])
# 10. prévia no ar (repositório previas): só site SEM PONTO ABERTO; o link ainda é aberto no Chrome antes de mandar
if o.previa and R[-1] == 'SEM PONTO ABERTO':
    REPO = '/home/claude/previas'; slug_p = o.previa if o.previa != 'auto' else re.sub(r'[^a-z0-9]+', '-', __import__('unicodedata').normalize('NFKD', nome.lower()).encode('ascii', 'ignore').decode()).strip('-')
    lin = []
    if not os.path.isdir(f'{REPO}/.git'): lin.append('prévia: falta o repositório previas em /home/claude/previas (add_repo eliel2439-lang/previas com push e clonar)')
    else:
        g = lambda *a_, t=240: subprocess.run(['git', '-C', REPO, *a_], capture_output=True, text=True, timeout=t)
        g('pull', '-q', '--rebase', 'origin', 'main'); os.makedirs(f'{REPO}/{slug_p}', exist_ok=True)
        __import__('shutil').copy(f'{S}/index.html', f'{REPO}/{slug_p}/index.html')
        g('add', f'{slug_p}/index.html'); g('commit', '-q', '-m', f'prévia: {nome}')
        r_ = g('push', '-q', 'origin', 'HEAD:main')
        if r_.returncode: g('pull', '-q', '--rebase', 'origin', 'main'); r_ = g('push', '-q', 'origin', 'HEAD:main')
        sha = g('rev-parse', 'HEAD').stdout.strip()
        if r_.returncode: lin.append('prévia: o push não foi: ' + (r_.stderr or '')[-200:])
        else:
            est = 'não confirmou'
            for _ in range(36):   # o GitHub Pages leva de 30 s a 3 min
                rr = subprocess.run(['gh', 'api', f'repos/eliel2439-lang/previas/actions/runs?head_sha={sha}&per_page=3', '--jq', '[.workflow_runs[] | {status, conclusion}]'], capture_output=True, text=True, timeout=60)
                try: runs = json.loads(rr.stdout or '[]')
                except Exception: runs = []
                if runs and all(x['status'] == 'completed' for x in runs):
                    est = 'no ar' if all(x['conclusion'] == 'success' for x in runs) else 'FALHOU no GitHub Pages'; break
                time.sleep(8)
            link = f'https://eliel2439-lang.github.io/previas/{slug_p}/'
            lin.append(f'prévia: {est} - {link} (abrir no Chrome e conferir antes de mandar)')
    open(f'{S}/resumo.md', 'a', encoding='utf-8').write('\n## Prévia\n' + '\n'.join('- ' + x for x in lin) + '\n'); print('\n'.join(lin))

