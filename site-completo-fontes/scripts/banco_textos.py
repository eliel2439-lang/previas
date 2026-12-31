#!/usr/bin/env python3
"""banco_textos.py - BANCO DE TEXTOS APROVADOS: cada reescrita que passou na conferência (textos.py) fica guardada, por texto do modelo,
com os dados do cliente trocados por marcadores ({cidade}, {nome}, {pessoa}...). Fica no kit (repositório previas, ramo kit,
pasta textos/), que a skill baixa em toda conversa: o banco cresce a cada site, de uma conversa para a outra.

Para que serve:
1. na primeira passada, cada texto de para-reescrever.json vem com até 3 versões já aprovadas para outros clientes ("banco"):
   a reescrita vira ajuste (juntar, trocar a ordem, mudar palavras), não um texto do zero;
2. a conferência recusa texto quase igual a uma versão do banco (mesma regra do modelo: no máximo metade dos trechos de 3 palavras iguais),
   então cada cliente continua com texto próprio no Google.
uso: python3 banco_textos.py guardar PARA-REESCREVER.json REESCRITO.json MODELO.json [--kit /home/claude/kit] [--enviar]"""
import hashlib, json, os, re, subprocess, sys, unicodedata
KIT = '/home/claude/kit'
def arq(kit=KIT): return os.path.join(kit, 'textos', 'banco.json')
def carrega(kit=KIT):
    try: return json.load(open(arq(kit), encoding='utf-8'))
    except Exception: return {}
def _tokens(cli):
    t = [('{nome}', cli.get('nome')), ('{pessoa}', cli.get('pessoa')), ('{curta}', cli.get('curta')), ('{bairro}', cli.get('bairro')), ('{cidade}', cli.get('cidade')), ('{uf}', cli.get('uf'))]
    return sorted([(k, v) for k, v in t if v and len(v) > 2 or (k == '{uf}' and v)], key=lambda kv: -len(kv[1]))
def marca(t, cli):
    for k, v in _tokens(cli): t = re.sub(r'(?<![\wÀ-ÿ])' + re.escape(v) + r'(?![\wÀ-ÿ])', k, t)
    return t
def desmarca(t, cli):
    for k, v in _tokens(cli): t = t.replace(k, v)
    return t if '{' not in t else ''
def chave(orig_marcado, tipo): return hashlib.sha1((tipo + '|' + re.sub(r'\s+', ' ', orig_marcado.strip().lower())).encode()).hexdigest()[:16]

def quem(cli): return re.sub(r'\D', '', cli.get('tel') or '') or cli.get('nome', '')
def versoes(item, cli, B=None, n=3):
    """versões aprovadas para OUTROS clientes (a do próprio cliente, de uma montagem anterior, não conta)"""
    B = carrega() if B is None else B
    e = B.get(chave(marca(item['texto'], cli), item['tipo']))
    vs = [v for v, c in (e or {}).get('versoes', []) if c != quem(cli)]
    return [x for x in (desmarca(v, cli) for v in vs[-n:]) if x]

def guardar(para, reesc, cli, kit=KIT):
    B = carrega(kit); n = 0
    if __import__('re').fullmatch(r'\d{2}90000\d{4}', str(quem(cli) or '')[-11:]): return 0, len(B)   # telefone de teste (DDD + 90000 + 4 números)   # cliente fictício de teste: os textos dele não entram no banco dos clientes de verdade
    for it in para:
        novo = (reesc.get(it['id']) or '').strip()
        if not novo or novo == it['texto']: continue
        k = chave(marca(it['texto'], cli), it['tipo']); e = B.setdefault(k, {'tipo': it['tipo'], 'orig': marca(it['texto'], cli), 'versoes': []})
        v = marca(novo, cli); eu = quem(cli)
        e['versoes'] = [x for x in e['versoes'] if x[1] != eu]   # o mesmo cliente montado de novo: fica só a versão mais nova dele
        e['versoes'] = (e['versoes'] + [[v, eu]])[-12:]; n += 1
    os.makedirs(os.path.dirname(arq(kit)), exist_ok=True)
    json.dump(B, open(arq(kit), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return n, len(B)

def enviar(kit=KIT, msg='banco de textos: reescritas aprovadas'):
    """commit e push no ramo kit (o banco fica para as próximas conversas); falha de rede não para o site"""
    try:
        subprocess.run(['git', '-C', kit, 'add', 'textos/banco.json'], capture_output=True, timeout=60)
        r = subprocess.run(['git', '-C', kit, 'commit', '-q', '-m', msg], capture_output=True, text=True, timeout=60)
        if r.returncode and 'nothing to commit' in (r.stdout + r.stderr): return 'sem mudança'
        r = subprocess.run(['git', '-C', kit, 'push', '-q', 'origin', 'HEAD:kit'], capture_output=True, text=True, timeout=240)
        if r.returncode:   # alguém mexeu no kit: traz e tenta de novo uma vez
            subprocess.run(['git', '-C', kit, 'pull', '-q', '--rebase', 'origin', 'kit'], capture_output=True, timeout=240)
            r = subprocess.run(['git', '-C', kit, 'push', '-q', 'origin', 'HEAD:kit'], capture_output=True, text=True, timeout=240)
        return 'enviado' if r.returncode == 0 else 'não enviou: ' + (r.stderr or r.stdout)[-160:]
    except Exception as e: return f'não enviou: {e}'

if __name__ == '__main__':
    if len(sys.argv) < 5 or sys.argv[1] != 'guardar': print(__doc__); sys.exit(2)
    kit = sys.argv[sys.argv.index('--kit') + 1] if '--kit' in sys.argv else KIT
    para = json.load(open(sys.argv[2], encoding='utf-8')); reesc = json.load(open(sys.argv[3], encoding='utf-8')); M = json.load(open(sys.argv[4], encoding='utf-8'))
    n, tot = guardar(para, reesc, M.get('cli') or {}, kit)
    st = enviar(kit, f'banco de textos: +{n} reescritas ({(M.get("cli") or {}).get("nome", "")})') if '--enviar' in sys.argv and n else 'não enviado'
    print(f'banco de textos: {n} versões novas guardadas ({tot} textos do modelo no banco); kit: {st}')
