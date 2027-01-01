# robo.py — prévia automática feita pelo robô do GitHub (sem Claude): o cliente pediu o site no WhatsApp,
# a extensão "ES Avisos" mandou os dados do painel, e aqui o site é montado, conferido, testado e publicado.
# uso: python3 robo.py pedido.json [--sem-push]
#   pedido.json = {"pedido": "<id da extensão>", "item": {<item do painel>}, "origem": "WhatsApp 11 (+55 11 ...)"}
# Resultado em <previas>/auto/<pedido>.json (público, sem telefone):
#   {"ok": true, "slug", "link", "nome", "confira": [...]}      site no ar (falta só o Pages publicar)
#   {"ok": false, "ja": "<slug>", "link"}                       esse telefone já recebeu site antes: não manda de novo
#   {"ok": false, "erro": "..."}                                não deu: a extensão só avisa o Eliel
import sys, os, re, json, subprocess, time, urllib.request
KIT = os.path.dirname(os.path.abspath(__file__))
PREV = os.environ.get('PREVIAS', '/home/claude/previas')
SEM_PUSH = '--sem-push' in sys.argv
P = json.load(open(sys.argv[1], encoding='utf-8'))
PID = re.sub(r'[^a-z0-9-]', '', str(P.get('pedido', '')).lower())[:40] or ('p' + str(int(time.time())))
ITEM = P['item'] if isinstance(P['item'], dict) else json.loads(P['item'])
ORIGEM = str(P.get('origem', ''))[:60] or 'Extensão'
DESC = re.sub(r'\s+', ' ', str(P.get('desc', '') or ''))[:800]          # descrição do perfil do Google (escolhe a área)
SEG = re.sub(r'\s+', ' ', str(P.get('segmento', '') or ''))[:200]          # o que o vendedor escreveu junto do número (se disser a área, ela manda)
FOTO_WA = str(P.get('foto_wa', '') or '')                                  # foto de perfil do WhatsApp, enviada pela extensão (fila/<pedido>.jpg)
FOTOS_G = [u for u in (P.get('fotos_google') or []) if isinstance(u, str) and u.startswith('https://')][:4]
if FOTO_WA and not re.fullmatch(r'fila/[a-z0-9-]+\.jpg', FOTO_WA): FOTO_WA = ''
TEL = re.sub(r'\D', '', ITEM.get('telefone', ''))[-11:]
# Cadastro com colunas trocadas no painel: o nome vem como endereço ("R. 1011") e o nome de verdade
# fica no fim do endereço ("..., Brazil, Jamila Moura Advogados"). Destroca; se não der, não monta.
END_RX = r'^(R\.|Rua|Av\.?|Avenida|Rod\.|Rodovia|Al\.|Alameda|Tv\.|Travessa|Estr\.|Estrada|Pç\.|Praça|Q\.|Quadra)\s'
_n, _e = ITEM.get('nome', '').strip(), ITEM.get('endereco', '')
_m = re.search(r',\s*(Brazil|Brasil),\s*([^,]{4,})$', _e)
NOME_TROCADO = bool(re.match(END_RX, _n, re.I) or re.fullmatch(r'[\d\s.,/-]+', _n))
if NOME_TROCADO and _m and not re.match(END_RX, _m.group(2).strip(), re.I):
    ITEM['nome'] = _m.group(2).strip()
    ITEM['endereco'] = _n + ', ' + _e[:_m.start()].strip() + ', Brasil'
    NOME_TROCADO = False
# Sinais no nome que quebram o site (barra, parênteses etc.): "A / B" vira "A e B" e o resto sai.
_n0 = ITEM.get('nome', '')
ITEM['nome'] = re.sub(r'\s+', ' ', re.sub(r'[()\[\]{}+*?|\\^$<>"]', ' ', re.sub(r'\s*/\s*', ' e ', _n0))).strip()
NOME_MEXIDO = ITEM['nome'] != _n0.strip()
URL = 'https://eliel2439-lang.github.io/previas/%s/'
t0 = time.time()

def roda(cmd, cwd=KIT, timeout=400):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout + r.stderr

def git(*a):
    return subprocess.run(['git', '-c', 'user.name=eliel2439-lang', '-c', 'user.email=eliel2439-lang@users.noreply.github.com', *a],
                          cwd=PREV, capture_output=True, text=True)

def publica(res, arquivos):
    os.makedirs(f'{PREV}/auto', exist_ok=True)
    res['em'] = time.strftime('%Y-%m-%d %H:%M'); res['segundos'] = round(time.time() - t0)
    json.dump(res, open(f'{PREV}/auto/{PID}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('RESULTADO', json.dumps(res, ensure_ascii=False))
    if SEM_PUSH: return
    if FOTO_WA and os.path.exists(f'{PREV}/{FOTO_WA}'): git('rm', '-q', '--cached', FOTO_WA); os.remove(f'{PREV}/{FOTO_WA}')
    git('add', f'auto/{PID}.json', *arquivos)
    git('commit', '-q', '-m', ('Prévia automática: ' + res['nome']) if res.get('ok') else ('Pedido automático: ' + PID))
    empurra(res)

def empurra(res):
    meu = git('rev-parse', 'HEAD').stdout.strip()                         # o commit deste pedido
    for _ in range(5):
        if git('push', '-q', 'origin', 'HEAD:main').returncode == 0 and no_ar(): print('PUSH ok'); return
        # Outro pedido publicou antes: recomeça em cima do que está no GitHub e reaplica só o que é deste pedido.
        git('rebase', '--abort'); git('cherry-pick', '--abort')
        if git('fetch', '-q', 'origin', 'main').returncode != 0: time.sleep(3); continue
        git('checkout', '-q', '--detach', 'FETCH_HEAD')
        if git('cherry-pick', '-n', meu).returncode != 0:
            # só o registro (enviados.json) pode bater: junta os dois, sem perder o que o outro pedido gravou
            try:
                deles = json.loads(git('show', 'FETCH_HEAD:enviados.json').stdout or '{}')
                meus = json.loads(git('show', meu + ':enviados.json').stdout or '{}')
                deles.update({k: v for k, v in meus.items() if k not in deles})
                json.dump(deles, open(f'{PREV}/enviados.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
                git('add', 'enviados.json')
            except Exception: pass
            if git('diff', '--name-only', '--diff-filter=U').stdout.strip(): git('cherry-pick', '--abort'); time.sleep(3); continue
        git('commit', '-q', '-m', ('Prévia automática: ' + res['nome']) if res.get('ok') else ('Pedido automático: ' + PID))
        time.sleep(2)
    print('PUSH FALHOU'); sys.exit(1)

def no_ar():
    # Só vale como publicado se o resultado deste pedido está mesmo no GitHub.
    git('fetch', '-q', 'origin', 'main')
    return git('cat-file', '-e', f'FETCH_HEAD:auto/{PID}.json').returncode == 0

def falha(msg):
    publica({'ok': False, 'erro': msg}, []); sys.exit(0)

def _quebrou(tipo, valor, tb):   # erro inesperado: a extensão recebe o aviso em vez de ficar esperando
    import traceback
    onde = [f'{os.path.basename(f.filename)}:{f.lineno}' for f in traceback.extract_tb(tb)]
    try: publica({'ok': False, 'erro': f'erro interno do robô ({tipo.__name__} em {" > ".join(onde[-3:])})'}, [])
    except BaseException: pass
    sys.__excepthook__(tipo, valor, tb)
sys.excepthook = _quebrou

if len(TEL) < 10: falha('telefone do painel inválido')
if NOME_TROCADO: falha('o nome no painel parece endereço ("' + _n[:40] + '"), confira o cadastro')

# 1. Já recebeu site? Não monta outro.
rc, o = roda(['python3', f'{KIT}/registro.py', 'checa', TEL], cwd=PREV)
m = re.match(r'JA_ENVIADO (\S+)', o.strip())
if m:
    publica({'ok': False, 'ja': m.group(1), 'link': URL % m.group(1)}, []); sys.exit(0)

# 2. Ficha do cliente direto do item do painel (área pelo nome; sem área no nome = modelo geral).
# Foto do advogado: primeiro a do WhatsApp, depois as do perfil do Google. Só vale foto com UM rosto grande
# (logo, fachada, desenho, foto de grupo ou foto pequena não entram; aí o site sai com as iniciais).
def escolhe_foto():
    cands = []
    if FOTO_WA and os.path.exists(f'{PREV}/{FOTO_WA}'): cands.append(('WhatsApp', f'{PREV}/{FOTO_WA}'))
    for i, u in enumerate(FOTOS_G):
        try:
            dado = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read()
            open(f'/tmp/foto-g{i}.jpg', 'wb').write(dado); cands.append(('Google', f'/tmp/foto-g{i}.jpg'))
        except Exception:
            pass
    if not cands: return '', ''
    try:
        import cv2
        cc = cv2.CascadeClassifier(f'{KIT}/ref/haar.xml')
    except Exception as e:
        print('FOTO sem detector de rosto:', type(e).__name__); return '', ''
    for origem, arq in cands:
        try:
            img = cv2.imread(arq)
            if img is None: continue
            h, w = img.shape[:2]
            if min(w, h) < 300: continue
            m = max(60, min(w, h) // 8)
            fs = cc.detectMultiScale(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 1.08, 6, minSize=(m, m))
            if len(fs) == 1: return origem, arq
        except Exception as e:
            print('FOTO erro no rosto:', type(e).__name__)
    return '', ''
FOTO_DE, FOTO = escolhe_foto()

extra = (['--desc', DESC] if DESC else []) + (['--seg=' + SEG] if SEG else []) + (['--foto', FOTO] if FOTO else [])
rc, o = roda(['python3', 'cliente.py', json.dumps(ITEM, ensure_ascii=False), '--origem', ORIGEM, '--pasta', '/tmp/clientes'] + extra)
arq = re.search(r'^ARQUIVO (.+)$', o, re.M)
if rc or not arq: falha('ficha do cliente: ' + (o.strip().splitlines() or ['?'])[-1][:150])
CJ = arq.group(1).strip(); C = json.load(open(CJ, encoding='utf-8')); SLUG = C['slug']; HTML = CJ[:-5] + '.html'
def confira(t):   # avisos do cliente.py em linguagem do Eliel
    t = re.sub(r'^sem descrição do Google: modelo geral$', 'saiu no modelo geral (o nome no painel não diz a área)', t)
    t = re.sub(r'^gênero pelo nome "(.*)": feminino$', r'tratei como advogada pelo nome "\1"', t)
    t = re.sub(r'^gênero pelo nome "(.*)": masculino$', r'tratei como advogado pelo nome "\1"', t)
    return re.sub(r'^pessoa ou escritório\? \(usei pessoa: (.*)\)$', r'tratei como pessoa: \1 (pode ser escritório)', t)
CONFIRA = [confira(l[8:]) for l in o.splitlines() if l.startswith('CONFIRA ')]
if NOME_MEXIDO: CONFIRA.append('o nome no painel tinha barra ou parênteses; ficou "' + ITEM['nome'][:90] + '"')

# 3. Monta, tira endereço se não tiver, confere sobras (só "sao paulo" = textos de lei do modelo, pode ficar).
rc, o = roda(['python3', 'monta.py', CJ, HTML])
if rc: falha('montagem: ' + o.strip().splitlines()[-1][:150])
if C.get('sem_endereco'):
    rc, o = roda(['python3', 'semendereco.py', CJ, HTML])
    n = re.search(r'CIDADE/ENDERECO (\d+)', o)
    if rc or not n or n.group(1) != '0': falha('tirar endereço: sobrou cidade/endereço')
rc, o = roda(['python3', 'confere.py', CJ, HTML])
sobras = [l for l in o.splitlines() if l.startswith('SOBRA ')]
n = re.search(r'SOBRAS (\d+)', o)
if not n: falha('conferência não rodou')
if n.group(1) != '0' and not all(l.startswith('SOBRA sao paulo |') for l in sobras):
    falha('sobras do modelo: ' + ' | '.join(l.split('|')[0].strip() for l in sobras)[:200])

# 4. Fotos (iniciais), cartão do WhatsApp e versão de prévia em <previas>/<slug>/index.html.
rc, o = roda(['python3', 'finaliza.py', CJ, HTML])
if rc and C.get('foto'):            # a foto deu problema no recorte: o site sai com as iniciais
    C['foto'] = None; FOTO_DE = ''
    json.dump(C, open(CJ, 'w', encoding='utf-8'), ensure_ascii=False)
    rc, o = roda(['python3', 'finaliza.py', CJ, HTML])
if rc: falha('finalização: ' + o.strip().splitlines()[-1][:150])
IDX = f'{PREV}/{SLUG}/index.html'

# 5. Ajustes de texto que a conferência não pega (os mesmos da rodada manual).
s = open(IDX, encoding='utf-8').read(); s0 = s
b = C.get('bairro', '')
if ' ' in b and not b.startswith('['):
    # bairro com %20 no texto visível (fora de links)
    s = re.sub(r'(>[^<]*?)' + re.escape(b.replace(' ', '%20')), lambda mm: mm.group(1) + b, s)
if C.get('genero') == 'f' and not C.get('escritorio'):
    for a, z in [('Contato: advogado', 'Contato: advogada'), ('análise do advogado', 'análise da advogada'), ('com o advogado', 'com a advogada')]:
        s = s.replace(a, z)
if s != s0: open(IDX, 'w', encoding='utf-8').write(s)

# 6. Teste do site (PC e celular, todas as páginas).
rc, o = roda(['node', 'teste.js', IDX])
n = re.search(r'ERROS (\d+)', o)
if not n or n.group(1) != '0': falha('teste do site: ' + o.strip()[-150:])

# 7. O nome do cliente tem que estar na página (é o que a extensão confere antes de mandar o link).
NOME = next((x for x in [C.get('pessoa'), C.get('marca'), C.get('pessoa_curta')] if x and x in s), '')
if not NOME: falha('nome do cliente não apareceu no site')

# 8. Registro (telefone só como código) e publicação.
roda(['python3', f'{KIT}/registro.py', 'marca', TEL, SLUG, ORIGEM], cwd=PREV)
TIT = re.search(r'<title>(.*?)</title>', s, re.S)
publica({'ok': True, 'slug': SLUG, 'link': URL % SLUG, 'nome': NOME, 'titulo': TIT.group(1).strip()[:120] if TIT else '',
         'foto': FOTO_DE, 'descricao': bool(DESC),
         'recebeu': {'foto_wa': bool(P.get('foto_wa')), 'fotos_google': len(P.get('fotos_google') or []), 'desc': bool(P.get('desc')), 'campos_novos': 'foto_wa' in P},
         'modelo': C.get('modelo'), 'confira': CONFIRA}, [SLUG, 'enviados.json'])
