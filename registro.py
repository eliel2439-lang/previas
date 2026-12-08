# registro.py — controle das rodadas e dos clientes que ja receberam a previa (arquivo no repositorio previas).
# O telefone e guardado so como codigo (hash), para o numero do cliente nao ficar publico no GitHub.
# uso:
#   python3 registro.py trava            -> TRAVADO (outra rodada comecou ha menos de 50 min) ou OK (trava gravada)
#   python3 registro.py trava --manual   -> o mesmo, mas passa pela pausa (SO quando o proprio Eliel pediu a rodada na conversa)
#   python3 registro.py solta
#   python3 registro.py pausa | libera     -> pausa: nenhuma rodada automatica comeca (TRAVADO pausado)
#   python3 registro.py checa 31999511172 -> JA_ENVIADO <slug> <data> | NOVO
#   python3 registro.py marca 31999511172 <slug> <whatsapp>
#   python3 registro.py preco 31999511172          -> assuntos ja respondidos (JA preco,dominio...) e PODE | VENCIDO
#   python3 registro.py preco-marca 31999511172 <whatsapp> <assunto>
#   python3 registro.py fu 31999511172            -> estado do follow-up: SLUG <slug> SITE_EM <data> PRECO_EM <data|-> FU_SITE <n> <data|-> FU_PRECO <n> <data|-> PARADO <data|->
#   python3 registro.py fu-marca 31999511172 site|preco <n>   (n = 1, 2 ou 3, o passo que acabou de ir)
#   python3 registro.py parar 31999511172         (cliente respondeu ou o Eliel assumiu: nunca mais follow-up automático)
import sys, json, hashlib, time, os, re
REPO = os.environ.get('PREVIAS', '/home/claude/previas')
ARQ = f'{REPO}/enviados.json'; TRAVA = f'{REPO}/rodada.json'
dig = lambda t: re.sub(r'\D', '', t)[-11:]
h = lambda t: hashlib.sha256(('es-previa:' + dig(t)).encode()).hexdigest()[:20]
def le(p, d): return json.load(open(p)) if os.path.exists(p) else d
cmd = sys.argv[1]
if cmd == 'trava':
    t = le(TRAVA, {})
    if t.get('pausado') and '--manual' not in sys.argv: print('TRAVADO pausado: rodada so quando o Eliel pedir na conversa'); sys.exit(1)
    if t.get('ativa') and time.time() - t.get('inicio', 0) < 50 * 60: print('TRAVADO', t); sys.exit(1)
    json.dump({'ativa': True, 'inicio': time.time(), 'pausado': bool(t.get('pausado'))}, open(TRAVA, 'w')); print('OK')
elif cmd == 'solta':
    t = le(TRAVA, {}); json.dump({'ativa': False, 'fim': time.time(), 'pausado': bool(t.get('pausado'))}, open(TRAVA, 'w')); print('OK')
elif cmd in ('pausa', 'libera'):
    t = le(TRAVA, {}); t['pausado'] = cmd == 'pausa'; json.dump(t, open(TRAVA, 'w')); print('OK', 'pausado' if t['pausado'] else 'liberado')
elif cmd == 'checa':
    r = le(ARQ, {}).get(h(sys.argv[2]))
    print(f"JA_ENVIADO {r['slug']} {r['data']}" if r else 'NOVO')
elif cmd == 'marca':
    d = le(ARQ, {}); d[h(sys.argv[2])] = {'slug': sys.argv[3], 'whatsapp': sys.argv[4] if len(sys.argv) > 4 else '', 'data': time.strftime('%Y-%m-%d %H:%M')}
    json.dump(d, open(ARQ, 'w'), ensure_ascii=False, indent=0); print('OK', len(d))
elif cmd == 'preco':
    val = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'precos', 'validade.txt')).read().strip()
    r = le(ARQ, {}).get(h(sys.argv[2]), {})
    ja = r.get('respondido', {})
    print('JA ' + (','.join(sorted(ja)) or '-'), 'PRECO_VENCIDO ' + val if time.strftime('%Y-%m-%d') > val else 'PRECO_PODE')
elif cmd == 'preco-marca':
    d = le(ARQ, {}); r = d.setdefault(h(sys.argv[2]), {'slug': '', 'whatsapp': sys.argv[3] if len(sys.argv) > 3 else '', 'data': ''})
    r.setdefault('respondido', {})[sys.argv[4] if len(sys.argv) > 4 else 'preco'] = time.strftime('%Y-%m-%d %H:%M')
    json.dump(d, open(ARQ, 'w'), ensure_ascii=False, indent=0); print('OK')
elif cmd == 'fu':
    r = le(ARQ, {}).get(h(sys.argv[2]), {})
    fs = r.get('fu_site', {}); fp = r.get('fu_preco', {})
    print('SLUG', r.get('slug') or '-', 'SITE_EM', (r.get('data') or '-').replace(' ', '_'), 'PRECO_EM', r.get('respondido', {}).get('preco', '-').replace(' ', '_'),
          'FU_SITE', fs.get('n', 0), fs.get('data', '-').replace(' ', '_'), 'FU_PRECO', fp.get('n', 0), fp.get('data', '-').replace(' ', '_'),
          'PARADO', r.get('parado', '-').replace(' ', '_'))
elif cmd == 'fu-marca':
    d = le(ARQ, {}); r = d.setdefault(h(sys.argv[2]), {'slug': '', 'whatsapp': '', 'data': ''})
    r['fu_' + sys.argv[3]] = {'n': int(sys.argv[4]), 'data': time.strftime('%Y-%m-%d %H:%M')}
    json.dump(d, open(ARQ, 'w'), ensure_ascii=False, indent=0); print('OK')
elif cmd == 'parar':
    d = le(ARQ, {}); r = d.setdefault(h(sys.argv[2]), {'slug': '', 'whatsapp': '', 'data': ''})
    r['parado'] = time.strftime('%Y-%m-%d %H:%M'); json.dump(d, open(ARQ, 'w'), ensure_ascii=False, indent=0); print('OK')
