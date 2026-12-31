#!/usr/bin/env python3
"""Banco de locais públicos por cidade (fórum da comarca, Vara do Trabalho, agência do INSS), para as páginas de cidade.

Fica no kit, em /home/claude/kit/locais/<UF>.json, e vale para todos os clientes daquela região: cada cidade é pesquisada uma vez só.
Só entra o que foi conferido no site oficial (TJ, TRT, INSS/gov.br), com o link da fonte. O que não foi achado não entra.

Formato de cada cidade:
  "Contagem": {
    "forum":    {"nome": "Fórum da Comarca de Contagem", "endereco": "Rua ..., 000 - Bairro", "fonte": "https://..."},
    "trabalho": {"nome": "Varas do Trabalho de Contagem", "endereco": "...", "fonte": "https://..."},
    "inss":     {"nome": "Agência da Previdência Social Contagem", "endereco": "...", "fonte": "https://..."},
    "conferido": "2026-12"
  }
Um tipo que não existe na cidade pode trazer o órgão que atende a cidade, com "obs": "atende Raposos" (sempre conferido na fonte).
Tipo pesquisado e não achado: "sem": ["inss"] (para não pesquisar de novo).

uso: python3 locais.py faltam modelo.json entrada.json   -> lista o que falta pesquisar (JSON)
     python3 locais.py enviar                         -> grava o banco no repositório do kit
"""
import json, os, re, sys, unicodedata, subprocess
KIT = '/home/claude/kit'
NOMES = {'forum': 'Fórum', 'trabalho': 'Justiça do Trabalho', 'inss': 'INSS'}


def norm(t): return unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower().strip()


def arquivo(uf, kit=KIT): return os.path.join(kit, 'locais', f'{(uf or "").upper()}.json')


def carrega(uf, kit=KIT):
    try: return json.load(open(arquivo(uf, kit), encoding='utf-8'))
    except Exception: return {}


def da_cidade(nome, uf, kit=KIT):
    B = carrega(uf, kit)
    return next((v for k, v in B.items() if norm(k) == norm(nome)), None)


def tipos_do_site(areas):
    """que órgãos interessam, pelas áreas do escritório: Vara do Trabalho (trabalhista), INSS (previdenciário), fórum (o resto)"""
    t = norm(' '.join(areas))
    out = []
    if re.search(r'civil|famil|consum|crimin|penal|imobil|banc|transit|saude|empresa|sucess|invent', t) or not t: out.append('forum')
    if re.search(r'trabalh', t): out.append('trabalho')
    if re.search(r'previd|inss|aposent|bpc|loas', t): out.append('inss')
    return out or ['forum']


def faltam(M, E):
    uf = (M.get('cli') or {}).get('uf') or E.get('uf') or ''
    if not uf:
        m = re.search(r'\b([A-Z]{2})\b(?:,|\s|$)', E.get('endereco') or ''); uf = m.group(1) if m else ''
    tipos = tipos_do_site([a.get('nome', '') for a in (M.get('areas') or [])] + [x for a in (E.get('areas') or []) for x in a.get('inclui', [])])
    out = []
    for c in M.get('cidades') or []:
        d = da_cidade(c['nome'], uf) or {}
        f = [t for t in tipos if not d.get(t) and t not in (d.get('sem') or [])]
        if f: out.append({'cidade': c['nome'], 'uf': uf, 'pesquisar': [NOMES[t] for t in f], 'tipos': f})
    return out


def enviar(kit=KIT, msg='banco de locais: fóruns, varas do trabalho e INSS conferidos'):
    try:
        subprocess.run(['git', '-C', kit, 'add', 'locais'], capture_output=True, timeout=60)
        r = subprocess.run(['git', '-C', kit, 'commit', '-m', msg], capture_output=True, text=True, timeout=60)
        if 'nothing to commit' in (r.stdout + r.stderr): return 'nada novo'
        r = subprocess.run(['git', '-C', kit, 'push', 'origin', 'HEAD:kit'], capture_output=True, text=True, timeout=120)
        return 'enviado' if r.returncode == 0 else 'não enviou: ' + (r.stderr or r.stdout)[-200:]
    except Exception as e: return f'não enviou: {e}'


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == 'faltam':
        print(json.dumps(faltam(json.load(open(sys.argv[2], encoding='utf-8')), json.load(open(sys.argv[3], encoding='utf-8'))), ensure_ascii=False, indent=1))
    elif len(sys.argv) >= 2 and sys.argv[1] == 'enviar': print(enviar())
    else: print(__doc__)
