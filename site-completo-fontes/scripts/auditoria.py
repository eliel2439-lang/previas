#!/usr/bin/env python3
"""Auditoria final de SEO da pasta já separada. Sai com código 1 se houver erro.
uso: python3 auditoria.py PASTA_SITE https://dominio-do-cliente.com.br [--hospedagem github|hostgator|hostinger]
Confere em TODOS os arquivos: título (até 60, sem repetir), descrição (120 a 160, sem frase cortada, sem repetir),
canônico = og:url no domínio certo, ícones, logo 512 nos dados para o Google, imagem 1200x630, um H1, uma página por
arquivo, sobras de outro domínio, imagem/fonte ainda embutida, sitemap, robots, noindex, CNAME ou .htaccess."""
import sys, os, re, json, html
from PIL import Image
P = sys.argv[1].rstrip('/'); DOM = sys.argv[2].rstrip('/'); HOSP = (sys.argv[sys.argv.index('--hospedagem') + 1] if '--hospedagem' in sys.argv else 'github')
host = DOM.split('//')[1]; erros = []; avisos = []
E = erros.append
CORT = re.compile(r'(?:^|\s)(a|o|as|os|de|do|da|dos|das|e|em|no|na|nos|nas|para|por|com|que|onde|ao|à|ou)\.(\s|$)', re.I)
arqs = sorted(f for f in os.listdir(P) if f.endswith('.html'))
tit, des, noidx, tl, dl = {}, {}, set(), [], []
def meta(h, pat):
    for m in re.finditer(r'<meta\b[^>]*>', h):
        if re.search(pat, m.group(0)):
            c = re.search(r'content="([^"]*)"', m.group(0)); return html.unescape(c.group(1)) if c else ''
    return None
for f in arqs:
    s = open(os.path.join(P, f), encoding='utf-8').read(); h = s[:s.find('</head>')]
    t = re.search(r'<title>(.*?)</title>', h, re.S); t = html.unescape(t.group(1)).strip() if t else ''
    d = meta(h, r'name="description"') or ''
    cm = re.search(r'<link\b[^>]*rel="canonical"[^>]*>', h); c = re.search(r'href="([^"]*)"', cm.group(0)).group(1) if cm else ''
    og = meta(h, r'property="og:url"') or ''; ogi = meta(h, r'property="og:image"') or ''; rb = meta(h, r'name="robots"') or ''
    esperado = DOM + '/' + ('' if f == 'index.html' else f)
    tl.append(len(t)); dl.append(len(d)); tit.setdefault(t, []).append(f); des.setdefault(d, []).append(f)
    if 'noindex' in rb: noidx.add(f)
    if not t or len(t) > 60: E('%s: título com %d caracteres (máx. 60): %s' % (f, len(t), t))
    if not (120 <= len(d) <= 160): E('%s: descrição com %d caracteres (120 a 160)' % (f, len(d)))
    elif CORT.search(d) or re.search(r'[,;:]\s*$', d.strip()): E('%s: descrição com frase cortada: …%s' % (f, d[-70:]))
    if c != esperado: E('%s: canônico "%s" (esperado %s)' % (f, c, esperado))
    if og != esperado: E('%s: og:url "%s" (esperado %s)' % (f, og, esperado))
    if not ogi.startswith(DOM + '/'): E('%s: imagem de compartilhamento fora do domínio: %s' % (f, ogi))
    elif not os.path.exists(os.path.join(P, ogi[len(DOM) + 1:])): E('%s: arquivo da imagem de compartilhamento não existe: %s' % (f, ogi))
    for need in ('favicon.ico', 'apple-touch-icon'):
        if need not in h: E('%s: falta %s no <head>' % (f, need))
    temlogo = False
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', s, re.S):
        try: o = json.loads(m.group(1))
        except Exception as e: E('%s: dados estruturados com JSON inválido' % f); continue
        if '"logo"' in m.group(1): temlogo = True
    if f == 'index.html' and not temlogo: E('index.html: logo fora dos dados para o Google')
    corpo = re.sub(r'<script\b.*?</script>|<template\b.*?</template>', '', s[s.find('<body'):], flags=re.S)
    n1 = len(re.findall(r'<h1\b', corpo))
    if n1 != 1: avisos.append('%s: %d <h1> no código (conferir se só 1 fica visível; o testar.js mede o visível)' % (f, n1))
    if re.search(r'<img[^>]*src="data:image/(?:webp|png|jpe?g)[^"]{3000,}', s): E('%s: ainda tem imagem embutida no HTML' % f)
    if re.search(r'url\(data:(?:font|application/font)', s): E('%s: ainda tem fonte embutida' % f)
    if 'data:video' in s: E('%s: ainda tem vídeo embutido' % f)
    outros = set(x.lower() for x in re.findall(r'"(?:url|@id|item)"\s*:\s*"https?://([a-z0-9.-]+)', s, re.I)) - {host}
    outros = {x for x in outros if not re.search(r'schema\.org|google|instagram|facebook|linkedin|youtube|wa\.me|unsplash', x)}
    if outros: E('%s: outro domínio nos dados para o Google: %s' % (f, ', '.join(sorted(outros))))
    if re.search(r'href="#/[a-z0-9]', corpo): avisos.append('%s: sobrou link com #/ no HTML (tudo bem se for montado por JavaScript e redirecionar)' % f)
for t, l in tit.items():
    if len(l) > 1: E('título repetido em %s' % ', '.join(l[:5]))
for d, l in des.items():
    if len(l) > 1: E('descrição repetida em %s' % ', '.join(l[:5]))
# arquivos de imagem
for fn, tam in (('favicon.png', (192, 192)), ('apple-touch-icon.png', (180, 180))):
    p = os.path.join(P, fn)
    if not os.path.exists(p): E('falta ' + fn)
    elif Image.open(p).size != tam: E('%s com %s (esperado %s)' % (fn, Image.open(p).size, tam))
p = os.path.join(P, 'favicon.ico')
if not os.path.exists(p): E('falta favicon.ico')
logos = [x for x in os.listdir(P) if x.startswith('logo-') and x.endswith('.png')]
if not logos or Image.open(os.path.join(P, logos[0])).size != (512, 512): E('falta a logo de 512 x 512 (logo-<cliente>.png) na raiz')
ogs = [x for x in os.listdir(P) if x.startswith('og-') and x.endswith(('.jpg', '.png'))]
if not ogs or Image.open(os.path.join(P, ogs[0])).size != (1200, 630): E('falta a imagem de compartilhamento 1200 x 630 (og-<cliente>.jpg) na raiz')
# sitemap e robots
sm = os.path.join(P, 'sitemap.xml')
if not os.path.exists(sm): E('falta sitemap.xml')
else:
    locs = re.findall(r'<loc>(.*?)</loc>', open(sm).read()); vistos = set()
    for l in locs:
        if not l.startswith(DOM + '/'): E('sitemap com endereço fora do domínio: ' + l); continue
        f = l[len(DOM) + 1:] or 'index.html'; vistos.add(f)
        if f not in arqs: E('sitemap aponta para arquivo que não existe: ' + f)
        if f in noidx: E('sitemap inclui página fora da busca: ' + f)
    fora = [f for f in arqs if f not in vistos and f not in noidx]
    if fora: E('páginas fora do sitemap: ' + ', '.join(fora[:8]))
rb = os.path.join(P, 'robots.txt')
if not os.path.exists(rb) or (DOM + '/sitemap.xml') not in open(rb).read(): E('robots.txt ausente ou sem o endereço do sitemap')
if os.path.exists(os.path.join(P, '404.html')): avisos.append('existe 404.html (o padrão é não ter)')
if HOSP == 'github':
    cn = os.path.join(P, 'CNAME')
    if not os.path.exists(cn) or open(cn).read().strip() != host: E('CNAME ausente ou diferente de ' + host)
else:
    if not os.path.exists(os.path.join(P, '.htaccess')): E('falta o .htaccess (hospedagem %s)' % HOSP)
    if os.path.exists(os.path.join(P, 'CNAME')): avisos.append('CNAME só serve para GitHub: tirar')
sub = [d for d in os.listdir(P) if os.path.isdir(os.path.join(P, d)) and d not in ('img', 'fonts', 'video')]
if sub: avisos.append('pastas fora do padrão: ' + ', '.join(sub))
print('=== AUDITORIA DE SEO: %d páginas (%d fora da busca) ===' % (len(arqs), len(noidx)))
print('Títulos: %d a %d caracteres | Descrições: %d a %d' % (min(tl), max(tl), min(dl), max(dl)))
print('Sitemap: %d endereços' % (len(locs) if os.path.exists(sm) else 0))
print('ERROS (%d):' % len(erros)); [print(' -', e) for e in erros]
print('AVISOS (%d):' % len(avisos)); [print(' -', e) for e in avisos[:15]]
sys.exit(1 if erros else 0)
