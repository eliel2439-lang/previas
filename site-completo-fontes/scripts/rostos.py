#!/usr/bin/env python3
"""rostos.py - diz quais fotos de banco (Unsplash) mostram rosto de pessoa, para o cliente que pediu "imagens ilustrativas, sem rostos".
uso: python3 scripts/rostos.py photo-123-abc [photo-...]     (ou importar: com_rosto(ids) -> {id: True/False})
Baixa a foto pequena, procura rosto de frente e de perfil (etapa1/dados/rosto.xml e rosto-perfil.xml) e guarda o resultado em
etapa1/dados/rostos-fotos.json. O detector não pega tudo (rosto pequeno, de lado, de costas): a folha das fotos continua sendo vista;
foto com rosto que passou vai à mão no mesmo arquivo ("id": true) e vale para todo site."""
import json, os, sys, urllib.request
import numpy as np, cv2

AQUI = os.path.dirname(os.path.abspath(__file__)); DADOS = os.path.join(os.path.dirname(AQUI), 'etapa1', 'dados')
CACHE = os.path.join(DADOS, 'rostos-fotos.json')

def _det():
    fr = cv2.CascadeClassifier(os.path.join(DADOS, 'rosto.xml'))
    pf = cv2.CascadeClassifier(os.path.join(DADOS, 'rosto-perfil.xml')) if os.path.exists(os.path.join(DADOS, 'rosto-perfil.xml')) else None
    return fr, pf

def com_rosto(ids, salvar=True):
    try: cache = json.load(open(CACHE, encoding='utf-8'))
    except Exception: cache = {}
    falta = [i for i in dict.fromkeys(ids) if i and i not in cache]
    if falta:
        fr, pf = _det()
        for i in falta:
            try:
                req = urllib.request.Request(f'https://images.unsplash.com/{i}?auto=format&fit=crop&w=640&q=70&fm=jpg', headers={'User-Agent': 'Mozilla/5.0'})
                dados = urllib.request.urlopen(req, timeout=25).read()
                im = cv2.imdecode(np.frombuffer(dados, np.uint8), cv2.IMREAD_GRAYSCALE)
                if im is None: continue
                im = cv2.equalizeHist(im); h, w = im.shape; mn = max(22, int(min(h, w) * .06))
                n = len(fr.detectMultiScale(im, 1.08, 6, minSize=(mn, mn)))
                if pf is not None and not n:
                    n = len(pf.detectMultiScale(im, 1.08, 6, minSize=(mn, mn))) + len(pf.detectMultiScale(cv2.flip(im, 1), 1.08, 6, minSize=(mn, mn)))
                cache[i] = bool(n)
            except Exception as e:
                print('rosto: não deu para ver', i, e)
        if salvar: json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    return {i: cache.get(i) for i in ids}

if __name__ == '__main__':
    r = com_rosto(sys.argv[1:])
    for k, v in r.items(): print(('COM ROSTO ' if v else ('sem rosto ' if v is False else '?         ')) + k)
