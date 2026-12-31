#!/usr/bin/env python3
"""Cria os arquivos que o Google usa para mostrar a logo: favicon.ico, favicon.png (192),
apple-touch-icon.png (180), logo-<slug>.png (512) e og-<slug>.jpg (1200x630).

uso: python3 icones.py LOGO SAIDA --slug nome-do-cliente --fundo "#0A0A0B" --brilho "#3C3012"
        --nome "Nome do Escritório" [--destaque "Advocacia"] --linha1 "Advogado em Curitiba" [--linha2 "OAB/PR 00.000"]
        [--cor-texto "#F5F0E4"] [--cor-destaque "#FFCB32"] [--fonte-titulo fonte.ttf] [--fonte-texto fonte.ttf]

LOGO: de preferência com fundo transparente (PNG/WebP). Se a logo tiver fundo próprio, usar a cor dele em --fundo.
Fontes: usar as do próprio site (extrair o woff2 e converter com fontTools: TTFont(x).flavor=None; save .ttf; precisa de `pip install brotli`).
Avisa quando a logo é pequena (menos de 400 px de largura): pedir a original ao cliente.
"""
import argparse, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('logo'); ap.add_argument('saida'); ap.add_argument('--slug', required=True)
ap.add_argument('--fundo', default='#0A0A0B'); ap.add_argument('--brilho', default=None)
ap.add_argument('--nome', required=True); ap.add_argument('--destaque', default='')
ap.add_argument('--linha1', default=''); ap.add_argument('--linha2', default='')
ap.add_argument('--cor-texto', default='#F5F0E4'); ap.add_argument('--cor-destaque', default='#FFCB32')
ap.add_argument('--fonte-titulo', default=None); ap.add_argument('--fonte-texto', default=None)
ap.add_argument('--ocupa', type=float, default=0.84, help='fração do quadrado que a logo ocupa')
a = ap.parse_args()

def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
BG = rgb(a.fundo); BR = rgb(a.brilho) if a.brilho else None
logo = Image.open(a.logo).convert('RGBA')
# apara sobras transparentes e pontos soltos (sujeira de recorte)
arr = np.array(logo)
try:
    from scipy import ndimage
    lab, n = ndimage.label(arr[:, :, 3] > 20)
    if n > 1:
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        small = [i + 1 for i, s in enumerate(sz) if s < max(60, 0.0004 * arr.shape[0] * arr.shape[1])]
        if small and len(small) < n:
            mask = ndimage.binary_dilation(np.isin(lab, small), iterations=2); arr[mask, 3] = 0
except Exception: pass
logo = Image.fromarray(arr); bb = logo.getbbox()
if bb: logo = logo.crop(bb)
if logo.width < 400: print('AVISO: logo com só %d px de largura. A de 512 px vai sair menos nítida: pedir a original ao cliente.' % logo.width)

def fundo(w, h, cx=0.5, raio=0.42):
    c = Image.new('RGB', (w, h), BG)
    if BR:
        g = Image.new('L', (w, h), 0); r = raio * min(w, h)
        ImageDraw.Draw(g).ellipse((w * cx - r, h / 2 - r, w * cx + r, h / 2 + r), fill=70)
        c = Image.composite(Image.new('RGB', (w, h), BR), c, g.filter(ImageFilter.GaussianBlur(min(w, h) / 7)))
    return c

def quad(sz, frac):
    c = fundo(sz, sz); m = int(sz * frac)
    k = min(m / logo.width, m / logo.height); l = logo.resize((max(1, int(logo.width * k)), max(1, int(logo.height * k))), Image.LANCZOS)
    c.paste(l, ((sz - l.width) // 2, (sz - l.height) // 2), l); return c

o = a.saida.rstrip('/') + '/'
quad(512, a.ocupa).save(o + 'logo-%s.png' % a.slug, optimize=True)
quad(192, min(.92, a.ocupa + .06)).save(o + 'favicon.png', optimize=True)
quad(180, min(.9, a.ocupa + .04)).save(o + 'apple-touch-icon.png', optimize=True)
quad(256, min(.96, a.ocupa + .1)).save(o + 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])

# imagem de compartilhamento 1200x630: logo à esquerda, nome e linhas à direita
W, H = 1200, 630; c = fundo(W, H, cx=0.27, raio=0.46)
k = min(470 / logo.width, 400 / logo.height); l = logo.resize((int(logo.width * k), int(logo.height * k)), Image.LANCZOS)
c.paste(l, (80 + (470 - l.width) // 2, (H - l.height) // 2), l)
d = ImageDraw.Draw(c)
def fonte(p, t, peso=None):
    try:
        f = ImageFont.truetype(p, t) if p else ImageFont.truetype('DejaVuSans.ttf', t)
        if peso:
            try: f.set_variation_by_axes([peso] + [x.get('default', 0) for x in f.get_variation_axes()[1:]])
            except Exception: pass
        return f
    except Exception: return ImageFont.load_default()
x = 600; larg = W - x - 60; tam = 60
ft = fonte(a.fonte_titulo, tam, 600)
while tam > 34 and max(d.textlength(a.nome, font=ft), d.textlength(a.destaque, font=ft)) > larg:
    tam -= 2; ft = fonte(a.fonte_titulo, tam, 600)
fx = fonte(a.fonte_texto, 30)
linhas = [(a.nome, ft, rgb(a.cor_texto))] + ([(a.destaque, ft, rgb(a.cor_destaque))] if a.destaque else [])
alt = len(linhas) * (tam + 12) + 50 + (42 if a.linha1 else 0) + (42 if a.linha2 else 0)
y = (H - alt) // 2
for t, f, cor in linhas: d.text((x, y), t, font=f, fill=cor); y += tam + 12
y += 16; d.line((x, y, x + 120, y), fill=rgb(a.cor_destaque), width=3); y += 26
if a.linha1: d.text((x, y), a.linha1, font=fx, fill=rgb(a.cor_texto)); y += 42
if a.linha2: d.text((x, y), a.linha2, font=fx, fill=tuple(int(v * .72) for v in rgb(a.cor_texto)))
c.save(o + 'og-%s.jpg' % a.slug, quality=86)
print('criados em', o, ': favicon.ico, favicon.png, apple-touch-icon.png, logo-%s.png, og-%s.jpg' % (a.slug, a.slug))
print('ABRIR o og e a logo de 512 para conferir antes de seguir (texto cortado, logo sumindo no fundo).')
