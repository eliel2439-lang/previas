# recorta a pessoa da foto (fundo transparente), com borda suavizada.
# Se sobrar objeto atras da pessoa (ex.: encosto de cadeira) acima da linha dos ombros e fora da coluna da cabeca, corta.
import sys, os, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
sess = new_session('u2net_human_seg')
_src = Image.open(sys.argv[1])
if _src.mode == 'RGBA' and np.array(_src.getchannel('A')).min() < 250:  # ja vem recortada: usa como esta
    _src.save(sys.argv[2]); print(_src.size, 'recorte pronto'); sys.exit(0)
im = Image.open(sys.argv[1]).convert('RGB')
m = np.array(remove(im, session=sess, only_mask=True)).astype(np.float32)
m = cv2.GaussianBlur(m, (0, 0), 2.2)
m = np.clip((m - 40) * 255.0 / 175.0, 0, 255)
cc = cv2.CascadeClassifier(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref', 'haar.xml'))
fs = cc.detectMultiScale(cv2.cvtColor(np.array(im), cv2.COLOR_RGB2GRAY), 1.08, 6, minSize=(60, 60))
if len(fs) and not os.environ.get('FOTO_DUPLA'):  # dupla/casal: a outra pessoa nao e objeto atras
    x, y, w, h = max(fs, key=lambda r: r[2]); cx = x + w / 2
    ombro, c0, c1 = int(y + h * 1.55), int(cx - w * 1.15), int(cx + w * 1.15)
    fora = np.zeros_like(m); fora[:ombro, :max(c0, 0)] = 1; fora[:ombro, max(c1, 0):] = 1
    if (m * fora).sum() / max(m.sum(), 1) > 0.03:  # tem objeto grande ao lado da cabeca
        k = cv2.GaussianBlur(1 - fora, (0, 0), 12); m = m * k; print('objeto atras cortado')
out = im.convert('RGBA'); out.putalpha(Image.fromarray(m.astype(np.uint8)))
out.save(sys.argv[2]); print(out.size)
