#!/usr/bin/env python3
"""Versão para COLOCAR NO AR (Google indexa cada página): recorta o index.html da site-completo em uma página por endereço.
uso: python3 scripts/no_ar.py SITE.html SAIDA --dominio https://dominio.com.br [--hospedagem github|hostinger|hostgator]
        [--logo logo.png] [--nota] [--zip "/caminho/Nome - site no ar com SEO.zip"]
O que faz (só recorta; nada muda na tela):
- index.html + um arquivo por página, direto na raiz (último trecho da rota + .html); sem 404 (rota desconhecida cai no início);
- título, descrição, canônico, og, twitter e dados para o Google de cada página já no <head> (não só pelo JavaScript);
- links #/rota viram arquivo.html; links antigos com # (de fora) trocam de arquivo sozinhos; cortina na troca de arquivo;
- fontes em fonts/, imagens embutidas em img/ (WebP, nome que descreve), fotos de banco seguem por link;
- favicon.ico, favicon.png 192, apple-touch-icon 180, logo 512 e imagem de compartilhamento 1200x630 (icones.py), mais uma
  imagem de compartilhamento por página (img/compartilhar-*.jpg) com o título dela;
- logo e imagem nos dados do escritório; privacidade e termos com noindex; sitemap.xml, robots.txt, CNAME ou .htaccess;
- confere: auditoria de SEO (auditoria.py), cada arquivo abre sem erro com um H1, todo link interno existe, link antigo com #
  cai no arquivo certo; --nota roda a nota do Google (Lighthouse) no início e numa página de área.
Sai com código 1 se algo falhar."""
import sys, os, re, json, html as H, base64, hashlib, shutil, subprocess, argparse, unicodedata, io, datetime, threading, http.server, functools, zipfile
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('site'); ap.add_argument('saida'); ap.add_argument('--dominio', required=True)
ap.add_argument('--hospedagem', default='github', choices=['github', 'hostinger', 'hostgator']); ap.add_argument('--logo'); ap.add_argument('--nota', action='store_true'); ap.add_argument('--zip')
o = ap.parse_args()
DOM = o.dominio.strip().rstrip('/'); DOM = DOM if DOM.startswith('http') else 'https://' + DOM; HOST = DOM.split('//')[1]
S = o.saida; shutil.rmtree(S, ignore_errors=True); os.makedirs(f'{S}/img'); os.makedirs(f'{S}/fonts'); TMP = S + '.tmp'; shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
s = open(o.site, encoding='utf-8').read()
def slug(t): t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower(); return re.sub(r'[^a-z0-9]+', '-', t).strip('-')
def meta_val(h, pat):
    m = re.search(r'<meta\b[^>]*' + pat + r'[^>]*>', h); c = re.search(r'content="([^"]*)"', m.group(0)) if m else None; return H.unescape(c.group(1)) if c else ''
mD = re.search(r'(<script id="dados" type="application/json">)(.*?)(</script>)', s, re.S); D = json.loads(mD.group(2))
ANT = (D.get('site') or '').rstrip('/')
MARCA = meta_val(s, r'property="og:site_name"') or re.search(r'<title>(.*?)</title>', s).group(1)
SL = slug(MARCA)[:40]
cor = lambda n, pad: (re.search(r'--' + n + r':\s*(#[0-9A-Fa-f]{6})', s) or [None, pad])[1]
BG, AC, INK = cor('bg', '#0B0B0C'), cor('ac', '#C9A24B'), cor('ink', '#F3EEE4')

# ---------- 1. páginas (seção .pg, com seções aninhadas) ----------
mi = re.search(r'<main\b[^>]*>', s); mf = s.rfind('</main>')
def fim_secao(ini):
    n = 0
    for t in re.finditer(r'<section\b|</section>', s[ini:]):
        n += 1 if t.group(0) == '<section' else -1
        if n == 0: return ini + t.end()
    raise SystemExit('seção sem fim')
pags = []; pos = mi.end()
for m in re.finditer(r'<section class="pg"[^>]*>', s[mi.end():mf]):
    a = mi.end() + m.start(); b = fim_secao(a); tag = m.group(0)
    assert not s[pos:a].strip(), 'sobra entre páginas'; pos = b
    rota = H.unescape(re.search(r'data-rota="([^"]*)"', tag).group(1))
    pags.append(dict(rota=rota, a=a, b=b, tag=tag, title=H.unescape((re.search(r'data-title="([^"]*)"', tag) or [0, ''])[1]), desc=H.unescape((re.search(r'data-desc="([^"]*)"', tag) or [0, ''])[1])))
assert not s[pos:mf].strip(), 'sobra depois das páginas'
pags = [p for p in pags if p['rota'] != '404']
ARQ = {}
for p in pags:
    r = p['rota']; f = 'index.html' if r == '' else r.split('/')[-1] + '.html'
    if f in ARQ.values(): f = r.replace('/', '-') + '.html'
    assert f not in ARQ.values(), 'arquivo repetido ' + f; ARQ[r] = f
NOIDX = {r for r in ARQ if re.search(r'privacidade|termos', r)}
LINK = {r: ('./' if f == 'index.html' else f) for r, f in ARQ.items()}
def arq_de(r):
    x = r
    if x and x not in ARQ and D.get('redir', {}).get(x): x = D['redir'][x][0]
    while x and x not in ARQ: x = x.rsplit('/', 1)[0] if '/' in x else ''
    return ARQ.get(x, 'index.html')
URL = lambda f: DOM + '/' + ('' if f == 'index.html' else f)

# ---------- 2. domínio e endereços com # no texto inteiro ----------
def troca_enderecos(t):
    if ANT and ANT != DOM:
        t = t.replace(ANT, DOM); t = t.replace(ANT.replace(':', '%3A').replace('/', '%2F'), DOM.replace(':', '%3A').replace('/', '%2F'))
    t = re.sub(re.escape(DOM) + r'/#/([^"\'\s<)]*)', lambda m: URL(arq_de(m.group(1).rstrip('/'))), t)
    enc = DOM.replace(':', '%3A').replace('/', '%2F')
    t = re.sub(re.escape(enc) + r'%2F%23%2F([A-Za-z0-9%\-]*)', lambda m: URL(arq_de(m.group(1).replace('%2F', '/'))).replace(':', '%3A').replace('/', '%2F'), t)
    t = t.replace(DOM + '/#/', DOM + '/')
    return t
# ---------- 3. fontes para fonts/ ----------
NOMEF = {'T': 'titulo', 'X': 'texto'}; PRE = []
def fonte(m):
    bloco = m.group(0); fam = re.search(r"font-family:'?([^';]+)'?", bloco).group(1); est = 'italico' if 'font-style:italic' in bloco else 'normal'
    nome = f'{NOMEF.get(fam, slug(fam))}-{est}.woff2'; dados = re.search(r'base64,([A-Za-z0-9+/=]+)', bloco).group(1)
    open(f'{S}/fonts/{nome}', 'wb').write(base64.b64decode(dados))
    if est == 'normal' or NOMEF.get(fam) == 'titulo': PRE.append(nome)   # o itálico do título também: sem ele, o título muda de tamanho quando a fonte chega (CLS)
    return re.sub(r'url\(data:font/woff2;base64,[A-Za-z0-9+/=]+\)', f'url(fonts/{nome})', bloco).replace('font-display:block', 'font-display:swap')   # no arquivo único a fonte vem embutida (block não pisca nem pula); no ar ela é arquivo pré-carregado (swap)
s = re.sub(r'@font-face\{[^}]*data:font/woff2;base64,[^}]*\}', fonte, s)
s = re.sub(r'<style>\.sf body\{visibility:hidden\}</style><script>/\*espera-fonte\*/.*?</script>', '', s, flags=re.S)   # no ar a fonte é arquivo pré-carregado: a página não espera
assert 'data:font' not in s
# ---------- 4. imagens embutidas para img/ (WebP) ----------
VISTAS = {}; N = [0]
def grava_img(b64, mime, dica):
    raw = base64.b64decode(b64); h = hashlib.md5(raw).hexdigest()
    if h in VISTAS: return VISTAS[h]
    im = Image.open(io.BytesIO(raw)); nome = slug(dica)[:50] or f'imagem-{N[0]}'; N[0] += 1
    while any(v == f'img/{nome}.webp' for v in VISTAS.values()): nome += '-2'
    if im.mode not in ('RGB', 'RGBA'): im = im.convert('RGBA')
    im.save(f'{S}/img/{nome}.webp', 'WEBP', quality=86, method=5); VISTAS[h] = f'img/{nome}.webp'; return VISTAS[h]
def img_tag(m):
    t = m.group(0); alt = H.unescape((re.search(r'\balt="([^"]*)"', t) or [0, ''])[1]); cls = (re.search(r'\bclass="([^"]*)"', t) or [0, ''])[1]
    dica = alt or ('logo ' + MARCA if re.search(r'logo|mono|marca', cls) else MARCA + ' imagem')
    t = re.sub(r'data:image/(png|jpe?g|webp);base64,([A-Za-z0-9+/=]+)', lambda x: grava_img(x.group(2), x.group(1), dica), t)
    # retrato grande: versão de 560 px para o celular (antes o celular baixava a de 1000 px)
    mm = re.search(r'\bsrc="(img/[^"]+)\.webp"', t)
    if mm and 'srcset=' not in t and not re.search(r'logo|mono|marca', cls):
        try:
            im = Image.open(f'{S}/{mm.group(1)}.webp')
            if im.width >= 800:
                if not os.path.exists(f'{S}/{mm.group(1)}-560.webp'):
                    im2 = im.copy(); im2.thumbnail((560, 560 * im.height // im.width)); im2.save(f'{S}/{mm.group(1)}-560.webp', 'WEBP', quality=82, method=5)
                t = t.replace(mm.group(0), mm.group(0) + f' srcset="{mm.group(1)}-560.webp 560w, {mm.group(1)}.webp {im.width}w" sizes="(max-width:860px) 80vw, 42vw"', 1)
        except Exception as e: print('retrato menor:', e)
    return t
s = re.sub(r'<img\b[^>]*data:image/(?:png|jpe?g|webp);base64,[^>]*>', img_tag, s)
s = re.sub(r'url\((["\']?)data:image/(png|jpe?g|webp);base64,([A-Za-z0-9+/=]{2000,})\1\)', lambda x: f'url({grava_img(x.group(3), x.group(2), MARCA + " fundo")})', s)
s = troca_enderecos(s)

# ---------- 4b. fotos de banco baixadas para img/fotos (WebP): o site no ar não depende do Unsplash ----------
import concurrent.futures as _cf, urllib.request as _ur
RX_UN = r'https://images\.unsplash\.com/(photo-[0-9a-f]+-[0-9a-f]+)\?auto=format(?:&amp;|&)fit=crop(?:&amp;|&)w=(\d+)((?:(?:&amp;|&)h=\d+)?)(?:&amp;|&)q=(\d+)'
pedidos = {(m.group(1), m.group(2), m.group(3), m.group(4)) for m in re.finditer(RX_UN, s)}
os.makedirs(f'{S}/img/fotos', exist_ok=True); FOTO_OK = {}
def _baixa(k):
    fid, w, hh, q = k; hpar = re.sub(r'&amp;', '&', hh)
    nome = f'img/fotos/{fid[6:]}-{w}' + (('x' + hpar.split('=')[1]) if hpar else '') + '.webp'
    if os.path.exists(f'{S}/{nome}'): return k, nome
    u = f'https://images.unsplash.com/{fid}?auto=format&fit=crop&w={w}{hpar}&q=80&fm=jpg'
    for _ in range(3):
        try:
            raw = _ur.urlopen(u, timeout=40).read(); im = Image.open(io.BytesIO(raw)).convert('RGB')
            im.save(f'{S}/{nome}', 'WEBP', quality=int(q) if int(q) >= 60 else 72, method=5); return k, nome
        except Exception: pass
    return k, None
with _cf.ThreadPoolExecutor(10) as _ex:
    for k, nome in _ex.map(_baixa, sorted(pedidos)): FOTO_OK[k] = nome
def _troca_un(m):
    k = (m.group(1), m.group(2), m.group(3), m.group(4)); return FOTO_OK.get(k) or m.group(0)
s = re.sub(RX_UN, _troca_un, s)
falhas = [k for k, v in FOTO_OK.items() if not v]
print(f'fotos de banco baixadas: {sum(1 for v in FOTO_OK.values() if v)} arquivos em img/fotos' + (f' | {len(falhas)} não baixaram (ficam no link do Unsplash)' if falhas else ''))
if not falhas: s = s.replace('<link rel="preconnect" href="https://images.unsplash.com">', '')

# ---------- 5. ícones, logo 512 e imagem de compartilhamento principal ----------
def ttf(nome):
    from fontTools.ttLib import TTFont
    src = f'{S}/fonts/{nome}'
    if not os.path.exists(src): return None
    f = TTFont(src); f.flavor = None; out = f'{TMP}/{nome}.ttf'; f.save(out); return out
logo = o.logo
if not logo:
    lg = [v for v in VISTAS.values() if v.startswith('img/logo')]
    if lg: logo = f'{TMP}/logo.png'; Image.open(f'{S}/{lg[0]}').save(logo)
if not logo:   # sem logo: monograma com as iniciais na fonte do site
    from PIL import ImageDraw, ImageFont
    ini = ''.join(w[0] for w in re.findall(r'[A-Za-zÀ-ÿ]+', MARCA) if w.lower() not in ('de', 'da', 'do', 'e', 'advocacia', 'advogados', 'associados'))[:3].upper() or MARCA[:2].upper()
    im = Image.new('RGBA', (800, 800), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ft = ttf('titulo-italico.woff2') or ttf('titulo-normal.woff2')
    fnt = ImageFont.truetype(ft, 420) if ft else ImageFont.load_default(); d.ellipse((40, 40, 760, 760), outline=AC, width=10)
    d.text((400, 410), ini, font=fnt, fill=AC, anchor='mm'); logo = f'{TMP}/logo.png'; im.save(logo)
def secoes(t):   # onde cada página começa e termina no texto ATUAL (posições antigas erram depois de qualquer troca)
    a0 = re.search(r'<main\b[^>]*>', t); a1 = t.rfind('</main>'); out = {}
    for m in re.finditer(r'<section class="pg"[^>]*>', t[a0.end():a1]):
        a = a0.end() + m.start(); n = 0
        for k in re.finditer(r'<section\b|</section>', t[a:]):
            n += 1 if k.group(0) == '<section' else -1
            if n == 0: out[H.unescape(re.search(r'data-rota="([^"]*)"', m.group(0)).group(1))] = (a, a + k.end()); break
    return out
SEC = secoes(s); a_, b_ = SEC['']
h1_ini = re.sub(r'<[^>]+>', ' ', re.search(r'<h1\b[^>]*>(.*?)</h1>', s[a_:b_], re.S).group(1)); h1_ini = re.sub(r'\s+', ' ', H.unescape(h1_ini)).strip()
oab = (re.search(r'OAB/[A-Z]{2}\s*[\d.]+', s) or [''])[0]
cmd = [sys.executable, f'{AQUI}/icones.py', logo, S, '--slug', SL, '--fundo', BG, '--nome', MARCA, '--linha1', h1_ini[:60], '--cor-texto', INK, '--cor-destaque', AC]
if oab: cmd += ['--linha2', oab]
for k, n in (('--fonte-titulo', 'titulo-normal.woff2'), ('--fonte-texto', 'texto-normal.woff2')):
    t = ttf(n)
    if t: cmd += [k, t]
r = subprocess.run(cmd, capture_output=True, text=True); print(r.stdout.strip()[-300:])
if r.returncode: print(r.stderr[-800:]); sys.exit(1)
OG_PRINC = f'og-{SL}.jpg'; LOGO512 = f'logo-{SL}.png'
# ---------- 6. imagem de compartilhamento de cada página (título da página, fontes e cores do site) ----------
def og_paginas():
    from playwright.sync_api import sync_playwright
    fu = lambda n: 'data:font/woff2;base64,' + base64.b64encode(open(f'{S}/fonts/{n}', 'rb').read()).decode()
    css = (f"@font-face{{font-family:T;src:url({fu('titulo-normal.woff2')})}}@font-face{{font-family:T;font-style:italic;src:url({fu('titulo-italico.woff2')})}}"
           f"@font-face{{font-family:X;src:url({fu('texto-normal.woff2')})}}*{{margin:0;box-sizing:border-box}}"
           f"body{{width:1200px;height:630px;background:{BG};color:{INK};font-family:X,sans-serif;position:relative;overflow:hidden}}"
           f".g{{position:absolute;width:1000px;height:1000px;right:-380px;top:-430px;background:radial-gradient(circle,{AC}55,transparent 62%)}}"
           f".g2{{position:absolute;inset:auto auto -300px -200px;width:700px;height:700px;background:radial-gradient(circle,{AC}22,transparent 65%)}}"
           f".lg{{position:absolute;left:76px;top:56px;height:104px;max-width:320px;object-fit:contain;border-radius:6px}}"
           f".o{{position:absolute;left:78px;top:206px;font:600 21px X;letter-spacing:.24em;text-transform:uppercase;color:{AC}}}"
           f"h1{{position:absolute;left:76px;right:110px;top:248px;font-family:T,serif;font-weight:400;line-height:1.03;letter-spacing:-.02em}}h1 em{{font-style:italic;color:{AC}}}"
           f".fio{{position:absolute;left:78px;right:78px;bottom:112px;height:1px;background:linear-gradient(90deg,{AC},transparent)}}"
           f".p{{position:absolute;left:78px;bottom:58px;font:500 23px X;opacity:.85}}.d{{position:absolute;right:78px;bottom:58px;font:500 21px X;color:{AC}}}")
    lg = 'data:image/png;base64,' + base64.b64encode(open(f'{S}/{LOGO512}', 'rb').read()).decode(); out = {}; SEC = secoes(s)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page(viewport={'width': 1200, 'height': 630})
        for q in pags:
            if q['rota'] == '' or q['rota'] in NOIDX: continue
            a_, b_ = SEC[q['rota']]; m = re.search(r'<h1\b[^>]*>(.*?)</h1>', s[a_:b_], re.S); tit = m.group(1) if m else H.escape(q['title'].split(' | ')[0])
            tit = re.sub(r'<(?!/?em\b)[^>]+>', '', tit); tit = re.sub(r'\s+', ' ', tit).strip(); tam = 70 if len(re.sub('<[^>]+>', '', tit)) < 46 else 58 if len(tit) < 72 else 48
            ol = re.search(r'<p class="olho[^"]*"[^>]*>(.*?)</p>', s[a_:b_], re.S); ol = re.sub(r'<[^>]+>', '', ol.group(1)).strip() if ol else MARCA
            pg.set_content(f'<html><head><style>{css}</style></head><body><div class="g"></div><div class="g2"></div><img class="lg" src="{lg}">'
                           f'<p class="o">{ol}</p><h1 style="font-size:{tam}px">{tit}</h1><div class="fio"></div><p class="p">{H.escape(MARCA)}{" · " + oab if oab else ""}</p><p class="d">{HOST}</p></body></html>')
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150); nome = f'img/compartilhar-{ARQ[q["rota"]][:-5]}.jpg'; pg.screenshot(path=f'{S}/{nome}', type='jpeg', quality=86); out[q['rota']] = nome
        b.close()
    return out
OGP = og_paginas()

# ---------- 7. dados do escritório: logo e imagem; endereço do site ----------
def org_ld(t):
    def f(m):
        try: o_ = json.loads(m.group(2))
        except Exception: return m.group(0)
        def mexe(x):
            if isinstance(x, dict) and re.search(r'Service|Business|Attorney|Organization|Accounting|Legal', str(x.get('@type', ''))):
                x['logo'] = {'@type': 'ImageObject', 'url': f'{DOM}/{LOGO512}', 'width': 512, 'height': 512}; x['image'] = f'{DOM}/{OG_PRINC}'; x['url'] = DOM + '/'
            return x
        o_ = [mexe(x) for x in o_] if isinstance(o_, list) else {**o_, '@graph': [mexe(x) for x in o_['@graph']]} if '@graph' in o_ else mexe(o_)
        return m.group(1) + json.dumps(o_, ensure_ascii=False).replace('</', '<\\/') + m.group(3)
    return re.sub(r'(<script type="application/ld\+json"(?! id="ld-pagina")[^>]*>)(.*?)(</script>)', f, t, flags=re.S)
s = org_ld(s)
# ---------- 8. links: #/rota -> arquivo ----------
def link(m):
    r = H.unescape(m.group(1)).split('?')[0].rstrip('/')
    if r in ARQ: return f'href="{LINK[r]}"'
    f = arq_de(r); return f'href="{"./" if f == "index.html" else f}#/{m.group(1)}"' if r else 'href="./"'
s = re.sub(r'href="#/([^"]*)"', link, s)
# ---------- 9. montar cada arquivo ----------
ICONES = ('<link rel="icon" href="favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="192x192" href="favicon.png">'
          '<link rel="apple-touch-icon" href="apple-touch-icon.png">' + ''.join(f'<link rel="preload" href="fonts/{n}" as="font" type="font/woff2" crossorigin>' for n in PRE[:2]))
s = re.sub(r'<link rel="(?:icon|shortcut icon|apple-touch-icon)"[^>]*>', '', s)
# segurança: política de conteúdo (o que a página pode carregar) e referência; vale no GitHub (que não deixa pôr cabeçalho) e na Hostinger
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' https://www.googletagmanager.com https://www.google-analytics.com; "
       "style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:; "
       "connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com; "
       "frame-src https://maps.google.com https://www.google.com; object-src 'none'; base-uri 'self'; "
       "form-action 'self' https://wa.me https://api.whatsapp.com")
s = s.replace('</title>', '</title>' + ICONES + f'<meta http-equiv="Content-Security-Policy" content="{CSP}"><meta name="referrer" content="strict-origin-when-cross-origin">'
              # NAVEGAÇÃO INSTANTÂNEA (29/dez/2026, web-quality-skills): o Chrome já busca a próxima página quando a pessoa pousa o mouse ou encosta o dedo no link.
              # É só busca antecipada (prefetch), não abre a página escondida: nenhum clique é medido antes da hora. Navegador que não conhece ignora.
              + '<script type="speculationrules">{"prefetch":[{"where":{"and":[{"href_matches":"/*"},{"not":{"selector_matches":"[target=_blank],[download]"}}]},"eagerness":"moderate"}]}</script>', 1)
# recalcula onde cada página começa e termina, depois de tudo que mudou no texto
mi = re.search(r'<main\b[^>]*>', s); mf = s.rfind('</main>'); ini = {}
for m in re.finditer(r'<section class="pg"[^>]*>', s[mi.end():mf]):
    a = mi.end() + m.start(); ini[H.unescape(re.search(r'data-rota="([^"]*)"', m.group(0)).group(1))] = (a, fim_secao(a))
antes, depois = s[:mi.end()], s[mf:]
def troca_meta(h, pat, val):
    val = H.escape(val, quote=True)
    if re.search(r'<meta\b[^>]*' + pat, h): return re.sub(r'(<meta\b[^>]*' + pat + r'[^>]*content=")[^"]*(")', lambda m: m.group(1) + val + m.group(2), h, count=1)
    return h.replace('</title>', '</title><meta ' + pat.replace('\\', '') + f' content="{val}">', 1)
hoje = datetime.date.today().isoformat(); mapa = []
for q in pags:
    r = q['rota']; f = ARQ[r]; a, b = ini[r]; pg = s[a:b]
    pg = re.sub(r'^<section class="pg([^"]*)"', lambda m: '<section class="pg atual' + m.group(1).replace(' atual', '') + '"', pg, count=1).replace(' hidden', '', 1) if pg.startswith('<section') else pg
    cab = antes; u = URL(f); og = f'{DOM}/{OGP.get(r, OG_PRINC)}'
    cab = re.sub(r'<title>.*?</title>', '<title>' + H.escape(q['title']) + '</title>', cab, count=1, flags=re.S)
    for pat, val in (('name="description"', q['desc']), ('property="og:title"', q['title']), ('property="og:description"', q['desc']), ('property="og:url"', u),
                     ('property="og:image"', og), ('name="twitter:card"', 'summary_large_image'), ('name="twitter:title"', q['title']), ('name="twitter:description"', q['desc']), ('name="twitter:image"', og)):
        cab = troca_meta(cab, pat, val)
    cab = re.sub(r'<meta property="og:image:(?:width|height)"[^>]*>', '', cab).replace(f'content="{H.escape(og)}">', f'content="{H.escape(og)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">', 1)
    cab = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + u + m.group(2), cab, count=1)
    if r in NOIDX: cab = re.sub(r'<meta name="robots"[^>]*>', '', cab).replace('</title>', '</title><meta name="robots" content="noindex,follow">', 1)
    ld = D.get('ld', {}).get(r)
    ldtxt = troca_enderecos(json.dumps(ld, ensure_ascii=False)).replace('</', '<\\/') if ld else '{}'
    cab = re.sub(r'(<script type="application/ld\+json" id="ld-pagina">).*?(</script>)', lambda m: m.group(1) + ldtxt + m.group(2), cab, count=1, flags=re.S)
    cab = cab.replace('<html lang="pt-BR"', f'<html lang="pt-BR" data-pag="{H.escape(r)}"', 1)
    dd = {k: v for k, v in D.items() if k != 'ld'}; dd['arq'] = LINK; dd['site'] = DOM
    fim = re.sub(r'(<script id="dados" type="application/json">).*?(</script>)', lambda m: m.group(1) + json.dumps(dd, ensure_ascii=False).replace('</', '<\\/') + m.group(2), depois, count=1, flags=re.S)
    open(f'{S}/{f}', 'w', encoding='utf-8').write(cab + pg + fim)
    if r not in NOIDX: mapa.append(f'<url><loc>{u}</loc><lastmod>{hoje}</lastmod></url>')
open(f'{S}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(mapa) + '\n</urlset>\n')
open(f'{S}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {DOM}/sitemap.xml\n')
if o.hospedagem == 'github': open(f'{S}/CNAME', 'w').write(HOST + '\n')
else: open(f'{S}/.htaccess', 'w').write(
    'RewriteEngine On\nRewriteCond %{HTTPS} off\nRewriteRule ^(.*)$ https://%{HTTP_HOST}/$1 [L,R=301]\n'
    'RewriteCond %{HTTP_HOST} ^www\\.(.+)$ [NC]\nRewriteRule ^(.*)$ https://%1/$1 [L,R=301]\nErrorDocument 404 /index.html\n'
    '<IfModule mod_headers.c>\nHeader always set Strict-Transport-Security "max-age=31536000"\nHeader always set X-Content-Type-Options "nosniff"\n'
    'Header always set X-Frame-Options "SAMEORIGIN"\nHeader always set Referrer-Policy "strict-origin-when-cross-origin"\n'
    'Header always set Permissions-Policy "camera=(), microphone=(), geolocation=(), payment=(), usb=()"\n'
    f'Header always set Content-Security-Policy "{CSP}; frame-ancestors \'self\'; upgrade-insecure-requests"\n</IfModule>\n'
    '<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml text/xml\n</IfModule>\n'
    '<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp "access plus 1 year"\nExpiresByType image/jpeg "access plus 1 year"\nExpiresByType image/png "access plus 1 year"\nExpiresByType font/woff2 "access plus 1 year"\n</IfModule>\n')
json.dump({'dominio': DOM, 'arquivos': ARQ, 'fora_da_busca': sorted(NOIDX)}, open(f'{S}.mapa.json', 'w'), ensure_ascii=False, indent=1)
shutil.rmtree(TMP, ignore_errors=True)

# ---------- 10. conferências ----------
falhas = []
r = subprocess.run([sys.executable, f'{AQUI}/auditoria.py', S, DOM, '--hospedagem', o.hospedagem], capture_output=True, text=True); print(r.stdout.strip())
if r.returncode: falhas.append('auditoria de SEO')
from playwright.sync_api import sync_playwright
class _Gz(http.server.SimpleHTTPRequestHandler):
    """serve como o GitHub Pages e a Hostinger: texto comprimido (gzip); sem isso a nota do Google sai mais baixa do que a real"""
    def log_message(self, *a): pass
    def send_head(self):
        import gzip as _g
        path = self.translate_path(self.path)
        if os.path.isdir(path): path = os.path.join(path, 'index.html')
        if os.path.splitext(path)[1] in ('.html', '.css', '.js', '.svg', '.json', '.xml', '.txt') and os.path.isfile(path) and 'gzip' in (self.headers.get('Accept-Encoding') or ''):
            d = _g.compress(open(path, 'rb').read(), 6)
            self.send_response(200); self.send_header('Content-Type', self.guess_type(path)); self.send_header('Content-Encoding', 'gzip')
            self.send_header('Content-Length', str(len(d))); self.end_headers(); return io.BytesIO(d)
        return super().send_head()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(_Gz, directory=S))
threading.Thread(target=srv.serve_forever, daemon=True).start(); BASE = f'http://127.0.0.1:{srv.server_port}/'
ok = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for modo in ({'width': 1366, 'height': 860}, {'width': 390, 'height': 844}):
        ctx = b.new_context(viewport=modo, reduced_motion='reduce'); ctx.route(lambda u: not (u.startswith(BASE) or 'images.unsplash.com' in u), lambda rq: rq.abort())
        for r_, f in ARQ.items():
            pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e)[:150])); pg.on('response', lambda x: x.status >= 400 and x.url.startswith(BASE) and 'favicon' not in x.url and er.append(f'{x.status} {x.url}'))
            pg.goto(BASE + f); pg.wait_for_timeout(500)
            d = pg.evaluate("""()=>({h1:[...document.querySelectorAll('h1')].filter(e=>e.offsetParent!==null&&e.getBoundingClientRect().height>0).length,
              pg:document.querySelectorAll('section.pg').length,links:[...document.querySelectorAll('a[href]')].map(a=>a.href).filter(h=>h.startsWith(location.origin)).map(h=>h.split('#')[0])})""")
            faltam = sorted({l for l in d['links'] if not os.path.exists(os.path.join(S, (l[len(BASE):] or 'index.html')))})
            if er or d['h1'] != 1 or d['pg'] != 1 or faltam: falhas.append(f'{f} ({modo["width"]}px): erros {er[:2]} h1={d["h1"]} páginas={d["pg"]} links sem arquivo={faltam[:3]}')
            else: ok += 1
            pg.close()
        ctx.close()
    # link antigo com # cai no arquivo certo
    ctx = b.new_context(); pg = ctx.new_page(); outra = next((r_ for r_ in ARQ if r_ and r_ not in NOIDX), None)
    if outra:
        pg.goto(BASE + 'index.html#/' + outra); pg.wait_for_timeout(800)
        if not pg.url.split('#')[0].endswith(ARQ[outra]): falhas.append(f'link antigo #/{outra} não levou a {ARQ[outra]} (foi para {pg.url})')
    b.close()
srv.shutdown()
print(f'Navegação: {ok} aberturas certas (PC e celular), {len(ARQ)} arquivos')
# LIMITE DE PESO (29/dez/2026, web-quality-skills): o que a primeira visita baixa antes de ver a página. É aviso, não falha: serve para eu ver quando um site engordou
try:
    import gzip as _gz
    _tam = lambda f: len(_gz.compress(open(f, 'rb').read())) if f.endswith(('.html', '.css', '.js', '.svg')) else os.path.getsize(f)
    _pg = sorted(((_tam(os.path.join(S, f)), f) for f in os.listdir(S) if f.endswith('.html')), reverse=True)
    _css = sum(_tam(os.path.join(S, f)) for f in os.listdir(S) if f.endswith('.css')); _js = sum(_tam(os.path.join(S, f)) for f in os.listdir(S) if f.endswith('.js'))
    _ft = sum(os.path.getsize(os.path.join(S, 'fonts', f)) for f in os.listdir(os.path.join(S, 'fonts'))) if os.path.isdir(os.path.join(S, 'fonts')) else 0
    _k = lambda b: f'{b / 1024:.0f} KB'
    _av = [m for c, m in ((_pg and _pg[0][0] > 150 * 1024, f'página mais pesada passa de 150 KB comprimida ({_pg[0][1] if _pg else ""})'), (_css > 100 * 1024, 'CSS passa de 100 KB'), (_js > 300 * 1024, 'JavaScript passa de 300 KB'), (_ft > 160 * 1024, 'fontes passam de 160 KB')) if c]
    print(f'Peso (comprimido): página mais pesada {_k(_pg[0][0]) if _pg else "-"} · CSS {_k(_css)} · JS {_k(_js)} · fontes {_k(_ft)}' + (' · AVISO: ' + '; '.join(_av) if _av else ' · dentro do limite'))
except Exception as _e: print('Peso: não medido', str(_e)[:80])
if o.nota:
    area = next((f for r_, f in ARQ.items() if r_ and '/' not in r_ and r_ not in NOIDX), 'index.html')
    env = dict(os.environ, PATH=os.environ.get('PATH', '') + ':/home/claude/npmlh/node_modules/.bin', NODE_PATH='/home/claude/npmlh/node_modules:' + os.environ.get('NODE_PATH', ''))
    r = subprocess.run(['bash', f'{AQUI}/nota_google.sh', os.path.abspath(S), 'index.html', area], capture_output=True, text=True, env=env, cwd='/tmp')
    print('Nota do Google (celular):\n' + r.stdout.strip())
    if not re.search(r'seo:\d+', r.stdout): falhas.append('nota do Google não rodou: ' + (r.stderr or r.stdout).strip()[-200:])
    for lin in r.stdout.splitlines():
        for cat, v in re.findall(r'(seo|accessibility|best-practices):(\d+)', lin):
            if int(v) < 90: falhas.append(f'nota {cat} {v} em {lin.split()[0]}')
if o.zip:
    with zipfile.ZipFile(o.zip, 'w', zipfile.ZIP_DEFLATED) as z:
        for raiz, _, fs in os.walk(S):
            for fn in fs: z.write(os.path.join(raiz, fn), os.path.relpath(os.path.join(raiz, fn), S))
    print('zip:', o.zip)
print('FALHAS:' if falhas else 'VERSÃO NO AR SEM FALHA', *falhas, sep='\n - ' if falhas else '')
sys.exit(1 if falhas else 0)
