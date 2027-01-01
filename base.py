# base.py — escolhe o modelo (geral M/F ou modelo por area) e o perfil com os dados de exemplo dele
import json, os
KIT = os.path.dirname(os.path.abspath(__file__))
AREAS = ['familia-e-sucessoes', 'trabalhista', 'tributario', 'consumidor', 'criminal', 'previdenciario', 'bancario', 'imobiliario', 'transito', 'empresarial', 'saude']
def carrega(C):
    mod = C.get('modelo') or 'geral'
    if mod == 'geral':
        B = json.load(open(f"{KIT}/bases/base-{C['genero']}.json", encoding='utf-8'))
        return B, f"{KIT}/bases/{B['arquivo']}", mod
    partes = list(dict.fromkeys(mod.split('+')))          # varios segmentos: "criminal+familia-e-sucessoes" (o primeiro e o principal)
    for x in partes: assert x in AREAS, f'modelo desconhecido: {x} (use geral ou {AREAS})'
    B = json.load(open(f"{KIT}/bases/base-area.json", encoding='utf-8'))
    if len(partes) > 1:
        import tempfile
        arq = f"{tempfile.gettempdir()}/junta-{os.getpid()}-{'+'.join(partes)}.html"
        if not os.path.exists(arq):
            from junta import junta
            open(arq, 'w', encoding='utf-8').write(junta(partes))
        return B, arq, mod
    mod = partes[0]
    return B, f"{KIT}/modelos/modelo-{mod}.html", mod
