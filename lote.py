# lote.py — monta, confere, finaliza e testa VARIOS clientes ao mesmo tempo e publica tudo num push so.
# uso: python3 lote.py /home/claude/clientes/a.json /home/claude/clientes/b.json ... [--origem "WhatsApp 7"] [--sem-push]
# Cada cliente: monta -> (semendereco, se "sem_endereco") -> confere (SOBRAS 0) -> finaliza -> teste (ERROS 0).
# Os que passam vao para o registro (registro.py marca) e para um commit/push unico. Saida: uma linha por cliente com o link.
import sys, os, re, json, time, subprocess, argparse
from concurrent.futures import ThreadPoolExecutor
KIT = os.path.dirname(os.path.abspath(__file__)); PREV = os.environ.get('PREVIAS', '/home/claude/previas')
ap = argparse.ArgumentParser(); ap.add_argument('jsons', nargs='+'); ap.add_argument('--origem', default=''); ap.add_argument('--sem-push', action='store_true'); ap.add_argument('--par', type=int, default=0)
A = ap.parse_args()
t0 = time.time()
def roda(cmd, timeout=400):
    r = subprocess.run(cmd, cwd=KIT, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr)
def um(cj):
    C = json.load(open(cj, encoding='utf-8')); html = cj[:-5] + '.html'; slug = C['slug']; t = time.time()
    try:
        rc, o = roda(['python3', 'monta.py', cj, html])
        if rc: return slug, C, 'ERRO monta: ' + o.strip().splitlines()[-1]
        if C.get('sem_endereco'):
            rc, o = roda(['python3', 'semendereco.py', cj, html])
            n = re.search(r'CIDADE/ENDERECO (\d+)', o)
            if rc or not n or n.group(1) != '0': return slug, C, 'ERRO sem endereço: ' + ' | '.join(l for l in o.splitlines() if l.startswith('FICOU'))[:300]
        rc, o = roda(['python3', 'confere.py', cj, html])
        n = re.search(r'SOBRAS (\d+)', o)
        if not n or n.group(1) != '0': return slug, C, 'ERRO sobras: ' + ' | '.join(l for l in o.splitlines() if l.startswith('SOBRA'))[:300]
        rc, o = roda(['python3', 'finaliza.py', cj, html])
        if rc: return slug, C, 'ERRO finaliza: ' + o.strip().splitlines()[-1]
        rc, o = roda(['node', 'teste.js', f'{PREV}/{slug}/index.html'])
        n = re.search(r'ERROS (\d+)', o)
        if not n or n.group(1) != '0': return slug, C, 'ERRO teste: ' + o.strip()[-300:]
        return slug, C, 'OK %.0fs' % (time.time() - t)
    except subprocess.TimeoutExpired as e:
        return slug, C, 'ERRO tempo esgotado: %s' % e.cmd[1]
with ThreadPoolExecutor(max_workers=A.par or min(5, len(A.jsons))) as ex:
    res = list(ex.map(um, A.jsons))
ok = [(s, C) for s, C, st in res if st.startswith('OK')]
for s, C, st in res:
    print(('OK   ' if st.startswith('OK') else 'ERRO ') + s + ' | ' + st + (' | https://eliel2439-lang.github.io/previas/%s/' % s if st.startswith('OK') else ''))
if ok and not A.sem_push:
    import fcntl  # trava: dois lotes rodando por tras nao publicam ao mesmo tempo
    _trava = open(f'{PREV}/.git/lote.lock', 'w'); fcntl.flock(_trava, fcntl.LOCK_EX)
    g = lambda *a: subprocess.run(['git', '-c', 'user.name=eliel2439-lang', '-c', 'user.email=eliel2439-lang@users.noreply.github.com', *a], cwd=PREV, capture_output=True, text=True)
    g('pull', '-q', '--rebase', 'origin', 'main')
    for s, C in ok:
        subprocess.run(['python3', f'{KIT}/registro.py', 'marca', C['tel'], s, C.get('origem') or A.origem], cwd=PREV, capture_output=True)
    g('add', *[s for s, _ in ok], 'enviados.json')
    msg = 'Prévias: ' + ', '.join(C['marca'] for _, C in ok) + '\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'
    g('commit', '-q', '-m', msg)
    r = g('push', '-q', 'origin', 'HEAD')
    if r.returncode:
        g('pull', '-q', '--rebase', 'origin', 'main'); r = g('push', '-q', 'origin', 'HEAD')
    print('PUSH', 'ok' if r.returncode == 0 else 'FALHOU ' + r.stderr[-200:], '| no ar em ~1 min')
print('TEMPO %.0fs' % (time.time() - t0))
