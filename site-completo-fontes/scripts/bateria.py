#!/usr/bin/env python3
"""Bateria de testes da skill: monta os 5 clientes fixos de testes/ (várias áreas com logo azul e foto, uma área com logo escura e foto,
uma área sem foto, sem endereço e sem logo, só o número do Painel) e mostra uma tabela só. Rodar depois de QUALQUER mudança na skill,
antes de entregar: o que funciona num cliente pode quebrar em outro (ex.: o zoom do celular só apareceu num site com fileira de chips).

uso: python3 bateria.py [--so 1,3] [--saida /home/claude/sites/bateria] [--juntos 2]
- Prévia rápida (--sem-reescrita, sem versão no ar): o que se testa é a montagem, o layout, os tamanhos e as conferências.
- Dois clientes por vez. A rolagem medida (fps) com dois sites montando ao mesmo tempo pode sair mais baixa: ela aparece na tabela,
  mas só conta como falha da bateria se ficar abaixo de 30 no PC.
Sai: tabela na tela e <saida>/bateria.md
"""
import argparse, concurrent.futures as cf, glob, json, os, re, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); TESTES = os.path.join(RAIZ, 'testes')


def prepara(f, saida):
    E = json.load(open(f, encoding='utf-8'))
    for k in ('foto', 'logo'):
        if E.get(k) and not os.path.isabs(E[k]): E[k] = os.path.join(RAIZ, E[k])
    E.pop('dominio', None)
    nome = os.path.splitext(os.path.basename(f))[0]
    os.makedirs(os.path.join(saida, nome), exist_ok=True)
    fe = os.path.join(saida, nome, 'entrada.json'); json.dump(E, open(fe, 'w', encoding='utf-8'), ensure_ascii=False)
    return nome, fe


def roda(nome, fe, saida):
    S = os.path.join(saida, nome, 'site'); t0 = time.time()
    r = subprocess.run([sys.executable, '-W', 'ignore', os.path.join(AQUI, 'fazer.py'), fe, '--saida', S, '--sem-reescrita'], capture_output=True, text=True, timeout=1500, env=dict(os.environ, SITE_BATERIA='1'))
    out = r.stdout + r.stderr
    res = open(f'{S}/resumo.md', encoding='utf-8').read() if os.path.exists(f'{S}/resumo.md') else ''
    lin = {'nome': nome, 'tempo': round(time.time() - t0), 'final': (res.strip().splitlines() or ['não rodou'])[-1] if res else 'PAROU: ' + out.strip()[-200:]}
    m = re.search(r'## Nota de design: ([\d.]+)/10', res); lin['design'] = m.group(1) if m else '-'
    lin['gosto'] = 'OK' if re.search(r'## Gosto[^\n]*: OK', res) else ('FALHOU' if '## Gosto' in res else '-')
    m = re.search(r'## Tamanhos[^\n]*: (OK|FALHOU \(\d+\))', res); lin['tamanhos'] = m.group(1) if m else '-'
    lin['conf'] = f"{len(re.findall(r'^- OK \d+\.', res, re.M))}/11"
    lin['falhas'] = [l[2:] for l in res.splitlines() if re.match(r'- (FALHOU|NÃO CONFERIDO) \d+\.', l) or re.match(r'- FALHA ', l)][:6]
    fps = re.findall(r'(PC|celular): rolagem ([\d.]+) quadros', res); lin['fps'] = ' '.join(f'{a} {b}' for a, b in fps) or '-'
    lin['pagina_inicial_telas'] = (re.search(r'inicio \| celular 390 \| ([\d.]+) telas', res) or [0, '≤9'])[1]
    # o que depende de gente (ver a folha de fotos novas; aceitar ou corrigir palavra na revisão de texto) não é defeito da skill
    secoes_falhas = re.findall(r'^## [^\n]*: FALHOU[^\n]*', res, re.M) + re.findall(r'^Etapa 1[^\n]*FALHOU[^\n]*', res, re.M)
    confs = [l for l in res.splitlines() if re.match(r'- (FALHOU|NÃO CONFERIDO) \d+\.', l)]
    humanas = [l for l in confs if re.match(r'- NÃO CONFERIDO 7\.', l) or (re.match(r'- FALHOU 9\.', l) and not re.search(r'repetida|espaço|marca que sobrou|gramática|diferente', l))]
    efx_f = [l for l in res.splitlines() if re.match(r'- FALHOU (PC|celular):', l)]
    lin['ok'] = lin['final'] == 'SEM PONTO ABERTO' or (bool(res) and not secoes_falhas and len(confs) == len(humanas) and not efx_f and not lin['final'].startswith('PAROU'))
    lin['so_humano'] = lin['ok'] and lin['final'] != 'SEM PONTO ABERTO'
    return lin


def main():
    a = argparse.ArgumentParser(); a.add_argument('--so', default=''); a.add_argument('--saida', default='/home/claude/sites/bateria'); a.add_argument('--juntos', type=int, default=2)
    o = a.parse_args()
    fs = sorted(glob.glob(os.path.join(TESTES, '*.json')))
    if o.so: fs = [f for f in fs if os.path.basename(f).split('-')[0] in o.so.split(',')]
    jobs = [prepara(f, o.saida) for f in fs]
    t0 = time.time(); res = []
    with cf.ThreadPoolExecutor(o.juntos) as ex:
        for lin in ex.map(lambda j: roda(j[0], j[1], o.saida), jobs):
            res.append(lin); print(f"{'OK ' if lin['ok'] else 'X  '} {lin['nome']}: {lin['final']} ({lin['tempo']} s)", flush=True)
    L = ['# Bateria de testes da skill site-completo', '', f'{sum(r["ok"] for r in res)} de {len(res)} sem ponto aberto - {round(time.time() - t0)} s no total', '',
         '| cliente de teste | resultado | conferências | design | gosto | tamanhos | página inicial no celular | rolagem | tempo |', '|---|---|---|---|---|---|---|---|---|']
    for r in res:
        L.append(f"| {r['nome']} | {('OK (falta só ver fotos/revisar texto)' if r.get('so_humano') else 'OK') if r['ok'] else 'PONTO ABERTO'} | {r['conf']} | {r['design']} | {r['gosto']} | {r['tamanhos']} | {r['pagina_inicial_telas']} telas | {r['fps']} | {r['tempo']} s |")
    for r in res:
        if r['falhas']: L += ['', f"## {r['nome']}"] + ['- ' + x for x in r['falhas']]
    open(os.path.join(o.saida, 'bateria.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
    sys.exit(0 if all(r['ok'] for r in res) else 1)


if __name__ == '__main__': main()
