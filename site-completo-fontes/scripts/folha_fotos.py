#!/usr/bin/env python3
"""folha_fotos.py - folha numerada com TODAS as fotos de banco de um site, cada uma com o texto que fica junto dela, para VER de olho.
uso: python3 scripts/folha_fotos.py SITE.html SAIDA.jpg [--modelo trabalho/modelo.json]
Com --modelo, a folha mostra exatamente as fotos que o site pode usar: as do cliente no modelo e as de reserva das páginas da área.
Na primeira passada do fazer.py ela sai do site montado pela etapa 1, que tem todas as fotos do modelo da área (as que o site usa e as
de reserva, que entram no lugar de foto repetida). Regra: a foto tem que ser do assunto do texto junto dela e parecer do lugar do cliente.
Foto reprovada: acrescentar em etapa1/dados/trocas-de-fotos.json (id reprovado -> id que entra, com o motivo) e rodar a primeira passada de novo.
Tudo aprovado: a segunda passada vai com --fotos-vistas (conferência 7 fica OK)."""
import html, os, re, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    site, saida = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    tmp = tempfile.mkdtemp(prefix='folha-fotos-')
    E1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'etapa1', 'scripts')
    subprocess.run([sys.executable, f'{E1}/fotos_folha.py', site, '--saida', tmp], capture_output=True, text=True)
    t = open(f'{tmp}/fotos-do-site.txt', encoding='utf-8').read() if os.path.exists(f'{tmp}/fotos-do-site.txt') else ''
    blocos = re.findall(r'^\s*(\d+)\s+(photo-[0-9a-f-]+)\s+(\d+) uso.*?\n((?:\s+\[.*\n?)+)', t, re.M)
    vistos = {b[1] for b in blocos}
    extra = []
    if '--modelo' in sys.argv:
        import json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from compor import reserva_de
        M = json.load(open(sys.argv[sys.argv.index('--modelo') + 1], encoding='utf-8'))
        banco = list(dict.fromkeys(x for x in ([a.get('foto') for a in M['assuntos']] + [x.get('foto') for x in M['situacoes']] + [p.get('foto') for p in M['paginas']] + [a.get('foto') for a in M['artigos']]) if x))
        pool = banco + reserva_de(open(site, encoding='utf-8').read(), M, banco)
        if (M.get('estrutura') or {}).get('sem_rosto'):   # cliente sem rosto nas fotos: só entra foto sem pessoa (e a folha diz)
            from rostos import com_rosto
            rr = com_rosto(pool); pool = [x for x in pool if rr.get(x) is False]
            pool = list(dict.fromkeys(pool + [x for x in (M.get('fotos_extra') or [])]))
        blocos = [b for b in blocos if b[1] in pool]; vistos = {b[1] for b in blocos}
        extra = [i for i in pool if i not in vistos]
    cards = []
    for n, i, u, ctx in blocos:
        linhas = [l.strip() for l in ctx.strip().splitlines()][:2]
        tx = ' / '.join(re.sub(r'^\[([^\]]*)\] alt: [^|]*\| junto: ', r'[\1] ', l)[:105] for l in linhas)
        cards.append((n, i, tx))
    for k, i in enumerate(extra, len(cards) + 1): cards.append((str(k), i, '(do modelo da área: entra no lugar de foto repetida)'))
    cards = [(str(k), i, tx) for k, (_, i, tx) in enumerate(cards, 1)]
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from banco import carrega
    B = carrega(); nova = lambda i: (B.get(i) or {}).get('status') != 'ok'
    cards.sort(key=lambda c: not nova(c[1]))   # as que ainda não estão no banco primeiro
    open(os.path.splitext(saida)[0] + '.txt', 'w', encoding='utf-8').write('\n'.join(f'{n} {i} {"NOVA" if nova(i) else "banco"}' for n, i, _ in cards))
    corpo = ''.join(f'<div class="c"><img src="https://images.unsplash.com/{i}?auto=format&fit=crop&w=360&h=240&q=60"><b>{n}</b><i>{i[6:19]}</i>{'<u>NOVA</u>' if nova(i) else '<s>✓ banco</s>'}<p>{html.escape(tx)}</p></div>' for n, i, tx in cards)
    page = ('<html><body style="margin:0;font:12px sans-serif;background:#fff"><style>.g{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;padding:8px}'
            '.c{position:relative}.c img{width:100%;aspect-ratio:3/2;object-fit:cover;display:block;background:#eee}.c b{position:absolute;top:4px;left:4px;background:#000;color:#fff;padding:1px 7px;font-size:17px}'
            '.c i{position:absolute;top:4px;right:4px;background:#fffc;font-style:normal;font-size:10px;padding:1px 4px}.c u,.c s{position:absolute;top:30px;right:4px;text-decoration:none;font-size:12px;padding:1px 6px;color:#fff}.c u{background:#d4145a}.c s{background:#1a7f37}.c p{margin:3px 0 0;line-height:1.2;height:3.6em;overflow:hidden}</style><div class="g">' + corpo + '</div></body></html>')
    open(f'{tmp}/folha.html', 'w', encoding='utf-8').write(page)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_PATH', '/usr/bin/google-chrome'), args=['--disable-background-networking', '--no-first-run'])
        pg = b.new_page(viewport={'width': 1700, 'height': 900})
        pg.goto('file://' + tmp + '/folha.html')
        try: pg.wait_for_load_state('networkidle', timeout=15000)
        except Exception: pass
        pg.wait_for_timeout(500)
        falhou = pg.evaluate("[...document.images].map((im, k) => im.naturalWidth ? 0 : k + 1).filter(Boolean)")
        os.makedirs(os.path.dirname(saida), exist_ok=True)
        pg.screenshot(path=saida, full_page=True, type='jpeg', quality=82); b.close()
    print(f'{len(cards)} fotos em {saida}' + (f' | NÃO ABRIRAM: {falhou}' if falhou else ' | todas abriram'))
    sys.exit(1 if falhou else 0)

if __name__ == '__main__': main()
