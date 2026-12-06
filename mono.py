# mono.py — imagens com as iniciais (cliente sem foto) para os 17 espacos de foto do site, no tamanho de cada um.
# uso: python3 mono.py site.html "GM" "Gustavo Molonha" pasta_saida
import re, sys, os, io, base64, random
from PIL import Image
from playwright.sync_api import sync_playwright
SITE, INI, NOME, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
s = open(SITE, encoding='utf-8').read()
fontes = '\n'.join(re.findall(r'@font-face\{[^}]*Fraunces[^}]*\}', s))
slots = []
for m in re.finditer(r'data:image/(?:webp|jpeg|png);base64,([A-Za-z0-9+/=]+)', s):
    im = Image.open(io.BytesIO(base64.b64decode(m.group(1)))); slots.append((im.size, im.mode == 'RGBA'))
random.seed(INI + NOME)
HTML = '''<!doctype html><html><head><meta charset="utf-8"><style>{f}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:{bg}}}
.c{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:{g}px;padding-top:{pt}px}}
.i{{font-family:Fraunces,serif;font-style:italic;font-weight:500;font-size:{fs}px;line-height:1;color:#D9B878;letter-spacing:.01em}}
.n{{font-family:Fraunces,serif;font-weight:400;font-size:{fn}px;color:#ECE3D0;margin-top:{mt}px}}
.a{{font-family:Fraunces,serif;font-size:{fa}px;letter-spacing:.42em;color:#B8975A;text-transform:uppercase}}
</style></head><body><div class="c"><div class="i">{ini}</div><div class="n">{nome}</div><div class="a">Advocacia</div></div></body></html>'''
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    for k, ((w, h), alfa) in enumerate(slots):
        if alfa: bg = 'transparent'
        else:
            x, y = random.randint(20, 80), random.randint(10, 45)
            bg = f'radial-gradient(70% 45% at {x}% {y}%, rgba(201,160,70,.26), transparent 70%), linear-gradient(180deg,#1b1b1d 0%,#0c0c0d 100%)'
        fs = int(w * .26); pg.set_viewport_size({'width': w, 'height': h})
        pg.set_content(HTML.format(f=fontes, w=w, h=h, bg=bg, g=int(h * .012), pt=int(h * .04), fs=fs, fn=max(14, int(w * .042)), mt=int(h * .06), fa=max(9, int(w * .017)), ini=INI, nome=NOME))
        pg.wait_for_timeout(60)
        png = pg.screenshot(omit_background=alfa, type='png')
        im = Image.open(io.BytesIO(png)); im = im.convert('RGBA' if alfa else 'RGB')
        im.save(f'{OUT}/{k:02d}.webp', quality=82)
    b.close()
print('mono', len(slots))
