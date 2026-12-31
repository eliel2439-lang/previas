# finaliza.py — fotos (se houver), cartao do WhatsApp, versao de previa e zip. uso: python3 finaliza.py cliente.json site.html
import re, json, sys, os, base64, subprocess, shutil
KIT = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(sys.argv[1], encoding='utf-8')); SITE = sys.argv[2]
slug = C['slug']; W = f'/tmp/fin-{slug}'; os.makedirs(W, exist_ok=True)
s = open(SITE, encoding='utf-8').read()
if C.get('foto'):
    subprocess.run(['python3', f'{KIT}/corte.py', C['foto'], f'{W}/corte.png'], check=True)
    subprocess.run(['python3', f'{KIT}/gera_fotos.py', f'{KIT}/ref/ref-fotos.html', f'{W}/corte.png', f'{W}/fotos'], check=True)
else:  # sem foto: iniciais do cliente em todos os espacos de foto (nunca foto de outra pessoa)
    subprocess.run(['python3', f'{KIT}/mono.py', SITE, C['iniciais'], C.get('nome_mono') or C['pessoa_curta'], f'{W}/fotos'], check=True)
if True:
    it = iter(range(17))
    # com foto: cada imagem leva onde ficou o rosto (data-rosto), para o site enquadrar sem cortar nem cobrir o rosto no celular
    ros = json.load(open(f'{W}/fotos/rostos.json')) if C.get('foto') and os.path.exists(f'{W}/fotos/rostos.json') else {}
    s = re.sub(r' data-rosto="[^"]*"', '', s)
    def troca(m):
        k = next(it); r = ros.get(str(k)); u = 'data:image/webp;base64,' + base64.b64encode(open(f'{W}/fotos/{k:02d}.webp', 'rb').read()).decode()
        return (f'data-rosto="{r[0]},{r[1]},{r[2]}" ' if r and m.group(1) else '') + (m.group(1) or '') + u
    s = re.sub(r'(?<![\w-])(src=")?data:image/(?:webp|jpeg|png);base64,[A-Za-z0-9+/=]+', troca, s)
open(SITE, 'w', encoding='utf-8').write(s)
# zip do site (index.html na raiz)
os.makedirs(f'{W}/zip', exist_ok=True); shutil.copy(SITE, f'{W}/zip/index.html')
z = f'/mnt/user-data/outputs/{slug}.zip'
if os.path.exists(z): os.remove(z)
subprocess.run(['zip', '-q', '-9', '-j', z, f'{W}/zip/index.html'], check=True)
# versao de previa
U = f'https://eliel2439-lang.github.io/previas/{slug}/'
p = s
for pat, rep in [(r'(<meta content=")[^"]*("\s+property="og:image")', r'\g<1>' + U + r'og.jpg\2'), (r'(<meta content=")[^"]*("\s+name="twitter:image")', r'\g<1>' + U + r'og.jpg\2'),
                 (r'(<meta content=")[^"]*("\s+property="og:url")', r'\g<1>' + U + r'\2'), (r'(<link href=")[^"]*("\s+rel="canonical")', r'\g<1>' + U + r'\2'),
                 (r'(<meta content=")[^"]*("\s+name="robots")', r'\1noindex,nofollow\2')]:
    p = re.sub(pat, rep, p)
D = f'/home/claude/previas/{slug}'; os.makedirs(D, exist_ok=True)
open(f'{D}/index.html', 'w', encoding='utf-8').write(p)
subprocess.run(['python3', f'{KIT}/cartao_og.py', f'{D}/index.html', f'{D}/og.jpg', C['pessoa'], C['olho']], check=True)
print('zip', z, '| previa', D, '|', U)
