# Gera as 17 fotos do modelo a partir de uma foto recortada, usando as fotos de referencia (mesmo modelo) para posicao e fundo
import sys, re, io, base64, json, numpy as np, cv2
from PIL import Image, ImageFilter
from rembg import remove, new_session
ref_html, cut_png, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
import os; os.makedirs(out_dir, exist_ok=True)
sess = None
import os; cc = cv2.CascadeClassifier(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref', 'haar.xml'))
def face(img_rgb):
    g = cv2.cvtColor(np.array(img_rgb.convert('RGB')), cv2.COLOR_RGB2GRAY)
    fs = cc.detectMultiScale(g, 1.08, 6, minSize=(60, 60))
    return max(fs, key=lambda r: r[2]) if len(fs) else None
s = open(ref_html, encoding='utf-8').read()
refs = [Image.open(io.BytesIO(base64.b64decode(m.group(2)))) for m in re.finditer(r'data:image/(webp|jpeg|png);base64,([A-Za-z0-9+/=]+)', s)]
cut = Image.open(cut_png).convert('RGBA')
fx, fy, fw, fh = face(cut)
if os.environ.get('FOTO_DUPLA'):  # foto de dupla/casal: centra entre os rostos (todos os rostos de tamanho parecido)
    _g = cv2.cvtColor(np.array(cut.convert('RGB')), cv2.COLOR_RGB2GRAY)
    _fs = [f for f in cc.detectMultiScale(_g, 1.08, 6, minSize=(60, 60)) if f[2] >= 0.6 * fw]
    if len(_fs) >= 2:
        x0 = min(f[0] for f in _fs); y0 = min(f[1] for f in _fs)
        x1 = max(f[0] + f[2] for f in _fs); y1 = max(f[1] + f[3] for f in _fs)
        fx, fy, fw, fh = x0, y0, x1 - x0, y1 - y0
gcx, gcy = fx + fw / 2, fy + fh / 2
info = []; ros = {}
for i, r in enumerate(refs):
    W, H = r.size
    f = face(r)
    if f is None: f = (W * .2, H * .2, W * .6, W * .6)
    x, y, w, h = f
    s_ = min(max(w / fw * 0.5, 0.95), 1.4)
    cx, cy = x + w / 2, y + h / 2
    # fundo
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref', 'fundos', f'{i:02d}.png')
    if r.mode == 'RGBA':
        bg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    elif os.path.exists(cache):
        bg = Image.open(cache).convert('RGBA')
    else:
        rr = r.convert('RGB')
        sess = sess or new_session('u2net_human_seg'); m = np.array(remove(rr, session=sess, only_mask=True))
        m = cv2.dilate((m > 20).astype(np.uint8) * 255, np.ones((25, 25), np.uint8))
        sm = 4
        small = cv2.resize(np.array(rr), (W // sm, H // sm), interpolation=cv2.INTER_AREA)
        msm = cv2.resize(m, (W // sm, H // sm), interpolation=cv2.INTER_NEAREST)
        inp = cv2.inpaint(small, msm, 15, cv2.INPAINT_TELEA)
        inp = cv2.GaussianBlur(inp, (0, 0), 18)
        bg = Image.fromarray(cv2.resize(inp, (W, H), interpolation=cv2.INTER_CUBIC)).convert('RGBA')
        os.makedirs(os.path.dirname(cache), exist_ok=True); bg.convert('RGB').save(cache)
    # foto de busto curto (pouco corpo abaixo do rosto): o rosto fica na altura certa do quadro, nunca empurrado para baixo
    # (senao fica escondido atras do cartao do nome no celular). Aumenta a escala ate o rosto ocupar no maximo metade da
    # largura; se ainda faltar corpo, a base do recorte some em degrade em vez de descer a foto.
    abaixo = cut.height - gcy; curto = cy + abaixo * s_ < H
    if curto:
        if r.mode == 'RGBA': cy = min(cy, H * 0.34)  # topo do site: rosto bem acima do cartao do nome
        s_ = max(s_, min((H - cy) / abaixo, W * 0.5 / fw))
    nw, nh = int(cut.width * s_), int(cut.height * s_)
    pc = cut.resize((nw, nh), Image.LANCZOS)
    ox = int(round(cx - gcx * s_)); oy = int(round(cy - gcy * s_))
    if oy + nh < H * 0.92 and curto:
        a = np.array(pc.getchannel('A')).astype(np.float32); fade = int(nh * 0.16)
        a[nh - fade:] *= np.linspace(1, 0, fade)[:, None]; pc.putalpha(Image.fromarray(a.astype(np.uint8)))
    elif oy + nh < H: oy = H - nh  # corpo ate o fim do quadro
    bg.alpha_composite(pc, (ox, oy)) if (ox >= 0 and oy >= 0) else None
    if ox < 0 or oy < 0:
        tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        crop = pc.crop((max(0, -ox), max(0, -oy), max(0, -ox) + W, max(0, -oy) + H))
        tmp.paste(crop, (max(0, ox), max(0, oy)))
        bg.alpha_composite(tmp)
    outp = bg if r.mode == 'RGBA' else bg.convert('RGB')
    outp.save(f'{out_dir}/{i:02d}.webp', 'WEBP', quality=82, method=6)
    ros[i] = [round((ox + gcx * s_) / W, 4), round((oy + gcy * s_) / H, 4), round(fh * s_ / H, 4)]  # onde ficou o rosto: centro x, centro y e altura
    info.append((i, W, H, round(s_, 2)))
print(info)
json.dump(ros, open(f'{out_dir}/rostos.json', 'w'))
