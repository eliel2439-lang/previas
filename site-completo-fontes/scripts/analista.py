#!/usr/bin/env python3
"""analista.py - ANALISTA DE EFEITOS, parte 2: mede o site montado e receita o efeito NECESSÁRIO em cada seção e em cada tela.

Nasceu em 28/dez/2026. O Eliel: "não é pouco por site, é o necessário para o site ficar bom. Tem que ter uma análise crítica."
A parte 1 (compor.py, escolhe_efeitos) escolhe os efeitos do site pelo perfil dele. Esta parte abre o site com o movimento ligado,
no computador e no celular (processador 4x mais lento), e olha seção por seção:

  MORTA    nada entra, nada se mexe ao rolar, nada preso e nenhuma animação  -> receita "mais": os blocos passam a entrar um depois do outro
  CHEIA    presa à rolagem E chegando inclinada em 3D ou com uma dúzia de coisas presas à chegada -> receita "calma": fica só a parte presa
  LENTA    a rolagem cai naquela seção, naquela tela (PC abaixo de 28 quadros por segundo, celular abaixo de 22) -> "menos-pc" ou "menos-cel"
  BOA      fica como está

A receita vai escrita na própria seção (data-fxa="mais" | "calma" | "menos" | "menos-cel" | "menos-pc") e vale para as seções iguais das outras páginas.
"menos" trava o progresso de chegada (--p) em 1: tudo o que é preso à chegada da seção fica assentado; entradas e partes presas continuam.
Se o site inteiro rola devagar, devolve "recompor": o efeito mais pesado a trocar por um leve (o fazer.py monta de novo, uma vez).

uso: python3 analista.py <index.html> [--json saida.json] [--so-medir] [--sem-fps]
"""
import sys, os, re, json, http.server, threading, functools, collections
from playwright.sync_api import sync_playwright

JS_SEC = r"""()=>{
const pg=[...document.querySelectorAll('section.pg')].find(e=>!e.hidden)||document.body;const VH=innerHeight;
const st=document.createElement('style');st.textContent='*,*::before,*::after{transition:none!important}';document.head.appendChild(st);
const cls=document.documentElement.className+' '+document.body.className;const ent3d=/fx-ent-3d|fx-ent-leque/.test(cls);
const out=[];
for(const s of pg.querySelectorAll('section[data-s]')){const b=s.getBoundingClientRect();if(b.height<8||getComputedStyle(s).display==='none')continue;
  const els=[s,...s.querySelectorAll('*')].filter(e=>!(e instanceof SVGElement)||e.tagName==='svg').slice(0,600);
  const snap=()=>els.map(e=>{const c=getComputedStyle(e);return c.transform+'|'+c.translate+'|'+c.scale+'|'+c.rotate+'|'+c.clipPath});
  const p0=s.style.getPropertyValue('--p'),q0=s.style.getPropertyValue('--q');
  s.style.setProperty('--p','0');s.style.setProperty('--q','0');const a=snap();
  s.style.setProperty('--p','1');const b1=snap();s.style.setProperty('--q','1');const c1=snap();
  s.style.setProperty('--p',p0||'1');s.style.setProperty('--q',q0||'0');
  let chegada=0,saida=0,cena=false,d3=false,d3c=false;
  els.forEach((e,i)=>{if(a[i]!==b1[i]){chegada++;if(e===s||e.parentElement===s)cena=true;if(/matrix3d|perspective/.test(a[i])){d3=true;if(e===s||e.parentElement===s)d3c=true}}if(b1[i]!==c1[i])saida++});
  const rev=s.querySelectorAll('[data-rev],[data-split],[data-stg]').length;
  const presa=b.height>VH*1.2&&[...s.querySelectorAll('*')].slice(0,220).some(e=>getComputedStyle(e).position==='sticky');
  let anim=0;try{anim=s.getAnimations({subtree:true}).filter(x=>x.playState==='running'&&x.effect&&x.effect.getComputedTiming().iterations===Infinity).length}catch(e){}
  const vira=!!s.querySelector('[data-rev=vira],[data-vira]')||s.matches('[data-fx="3d"]');
  let grade=null;for(const g of s.querySelectorAll('.fn-grade,.ac-grade,.cn-g,.lei-g,.arq-g,.bk-cart-grade,.bk-as-grade')){const ks=[...g.children].filter(k=>k.getBoundingClientRect().width>40);if(ks.length<3)continue;
    const cols=new Set(ks.map(k=>Math.round(k.getBoundingClientRect().left))).size;if(cols>=3){grade={cols,n:ks.length};break}}
  out.push({grade,n:+s.dataset.s,cls:s.className,h:Math.round(b.height),top:Math.round(b.top+scrollY),rev,chegada,saida,cena,presa,anim,d3c,
    d3:d3||vira||(ent3d&&!!s.querySelector('[data-stg]')),fxa:s.dataset.fxa||''})}
st.remove();return {secs:out,alt:document.documentElement.scrollHeight}}"""

JS_FPS = r"""async(passo)=>{const ts=[];let on=true;const f=t=>{ts.push([t,scrollY]);if(on)requestAnimationFrame(f)};requestAnimationFrame(f);
const H=document.documentElement.scrollHeight-innerHeight;const n=Math.max(20,Math.min(100,Math.ceil(H/passo)));
for(let i=0;i<=n;i++){scrollTo(0,H*i/n);await new Promise(r=>requestAnimationFrame(()=>r()))}
await new Promise(r=>setTimeout(r,250));on=false;const d=[];for(let i=1;i<ts.length;i++)d.push([ts[i][0]-ts[i-1][0],ts[i][1]+innerHeight/2]);scrollTo(0,0);return d}"""


JS_FUNDO = r"""()=>{const pg=[...document.querySelectorAll('section.pg')].find(e=>!e.hidden);if(!pg)return null;
const vis=el=>{const r=el.getBoundingClientRect();const c=getComputedStyle(el);return r.width>2&&r.height>2&&c.visibility!=='hidden'&&c.display!=='none'};
const secs=[...pg.querySelectorAll('section, header.pcab')].filter(s=>s!==pg&&!(s.parentElement.closest('section')!==pg&&s.parentElement.closest('section'))&&vis(s)&&s.getBoundingClientRect().height>220);
const tons=s=>{const o={},v=s.getAttribute('data-fxa');for(const t of ['tom-0','tom-a','tom-b']){s.setAttribute('data-fxa',t);o[t]=getComputedStyle(s).backgroundColor}if(v===null)s.removeAttribute('data-fxa');else s.setAttribute('data-fxa',v);return o};
return {secs:secs.map(s=>{const c=getComputedStyle(s);const bg=c.backgroundColor;return {n:s.dataset.s?+s.dataset.s:0,c:s.className,bg,tons:s.dataset.s?tons(s):{},
  foto:/url\(/.test(c.backgroundImage)||!!s.querySelector(':scope > .cp-fundo img, :scope > [class*="fundo"] img, :scope > .cf-f img, :scope > .pcab-f img, :scope > figure img, .chc-foto img, .chf-fundo img'),capa:s.matches('header, .capa')}})}}"""

def _lum(c):
    m = re.findall(r'[\d.]+', c or '')
    if len(m) < 3: return 0.0
    r, g, b = [float(x) / 255 for x in m[:3]]; return .2126 * r + .7152 * g + .0722 * b

def fundos(pg, rotas):
    """ANALISTA DE LAYOUT, fundo em faixas: abre todas as páginas e, onde duas seções vizinhas ficaram com o mesmo fundo (a regra das faixas perde o passo
    quando uma seção não aparece ou não entra no ciclo), dá a uma delas outro tom do próprio site, diferente das duas vizinhas e de claridade parecida (o texto continua legível)"""
    por_n, notas = {}, []
    for r in rotas:
        pg.evaluate("r=>{location.hash='#/'+r}", r); pg.wait_for_timeout(260)
        d = pg.evaluate(JS_FUNDO)
        if not d: continue
        S = d['secs']
        for i in range(1, len(S)):
            a, b = S[i - 1], S[i]
            if a['bg'] != b['bg'] or a['foto'] or b['foto'] or a['capa'] or b['capa'] or 'pcab' in a['c']: continue
            ok = lambda x: x['n'] and re.search(r'(^| )sec( |$)', x['c']) and not re.search(r'(^| )(ch-[a-z]+|capa)( |$)', x['c'])
            for alvo, j in ((b, i), (a, i - 1)):
                if not ok(alvo): continue
                viz = {S[j - 1]['bg'] if j > 0 else '', S[j + 1]['bg'] if j + 1 < len(S) else ''}
                t = next((t for t, cor in alvo['tons'].items() if cor not in viz and cor != alvo['bg'] and 'rgba(0, 0, 0, 0)' not in (cor, alvo['bg']) and abs(_lum(cor) - _lum(alvo['bg'])) < .3), None)
                if not t: continue
                por_n[alvo['n']] = t; alvo['bg'] = alvo['tons'][t]
                notas.append(f"LAYOUT: #/{r} tinha duas seções vizinhas com o mesmo fundo ({assinatura(a['c'])} e {assinatura(b['c'])}); a seção {alvo['n']} passou para outro tom do site"); break
    return por_n, notas

def classifica(x, cel):
    viva = x['rev'] or x['chegada'] or x['saida'] or x['presa'] or x['anim']
    if not viva and x['h'] > 260: return 'MORTA'
    # movimento em cima de movimento: parte presa à rolagem que ainda chega inclinada em 3D, ou com uma dúzia de coisas presas à chegada por dentro
    if x['presa'] and ((x['cena'] and x.get('d3c')) or x['chegada'] > 12): return 'CHEIA'
    return 'BOA'


def mede(arq, fps=True, fundo=True):
    raiz, nome = os.path.split(os.path.abspath(arq))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=raiz))
    threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_port}/{nome}'
    R = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for tela, vw, vh, cel in (('pc', 1440, 900, False), ('cel', 390, 844, True)):
            ctx = b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=2 if cel else 1, is_mobile=cel, has_touch=cel, reduced_motion='no-preference')
            ctx.route(lambda u: not (u.startswith('http://127.0.0.1') or 'images.unsplash.com' in u), lambda r: r.abort())
            pg = ctx.new_page(); pg.add_init_script("try{sessionStorage.setItem('ab','1');localStorage.setItem('ck','1')}catch(e){}")
            pg.goto(url); pg.wait_for_timeout(1500)
            rotas = pg.evaluate("""()=>{const t=new Set(['']);document.querySelectorAll('header a[href^="#/"],.rodape a[href^="#/"],footer a[href^="#/"]').forEach(a=>{const r=a.getAttribute('href').slice(2);
              if(document.querySelector('section.pg[data-rota="'+r+'"]'))t.add(r)});return [...t]}""")
            # página inicial + uma de cada tipo (pelo formato do nome da rota) até 6
            vistos, esc = set(), []
            for r in rotas:
                tipo = 'home' if r == '' else 'cidade' if r.startswith('advogad') else r if r in ('contato', 'o-escritorio', 'conteudos', 'perguntas-frequentes') else 'area' if r.startswith('direito') or '/' not in r else 'outra'
                if tipo in vistos: continue
                vistos.add(tipo); esc.append(r)
            esc = esc[:6]; pags = {}
            if cel and fps: cdp = ctx.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
            for r in esc:
                pg.evaluate("r=>{location.hash='#/'+r}", r); pg.wait_for_timeout(1000)
                m = pg.evaluate(JS_SEC); secs = m['secs']
                if fps and esc.index(r) < 3:   # a rolagem é medida na página inicial e em mais duas (o resto só recebe a análise parada)
                    geral = None   # duas passadas, vale a melhor: a primeira ainda está abrindo as fotos, e lentidão de verdade aparece nas duas
                    for _ in range(2):
                        d = pg.evaluate(JS_FPS, vh * .16); tot = [x[0] for x in d]
                        for s in secs:
                            fr = [x[0] for x in d if s['top'] <= x[1] < s['top'] + s['h']]
                            f1 = round(1000 / (sum(fr) / len(fr)), 1) if len(fr) >= 5 else None
                            s['fps'] = max(s.get('fps') or 0, f1 or 0) or None
                        g1 = round(1000 / (sum(tot) / len(tot)), 1) if tot else None
                        geral = max(geral or 0, g1 or 0) or None
                else: geral = None
                for s in secs: s['cls'] = assinatura(s['cls']); s['estado'] = classifica(s, cel)
                pags[r] = dict(secs=secs, fps=geral)
            if not cel and fundo:
                todas = pg.evaluate("()=>[...document.querySelectorAll('section.pg[data-rota]')].map(e=>e.dataset.rota)")
                R['_fundos'] = fundos(pg, todas)
            R[tela] = pags; ctx.close()
        b.close()
    srv.shutdown(); return R


LEVE = [('fx_cena', ('fx-cn-folha', 'fx-cn-inclina', 'fx-cn-abre'), 'fx-cn-nada'), ('fx_rolagem', ('fx-rl-gira', 'fx-rl-paralaxe', 'fx-rl-degraus', 'fx-rl-zoom', 'fx-rl-desliza'), 'fx-rl-fio'), ('fx_fundo', ('fx-fd-aurora',), ''), ('fx_entrada', ('fx-ent-3d', 'fx-ent-leque'), 'fx-ent-escala')]


def receita(R, escolhas=None, fps=True):
    """da medida para a receita: por assinatura da seção (as classes dela), para valer nas páginas que não foram abertas"""
    rc = collections.defaultdict(set); notas = []; lim = {'pc': 28, 'cel': 22}
    for tela, pags in R.items():
        for rota, P in pags.items():
            for s in P['secs']:
                onde = f"#/{rota} seção {s['n']} ({s['cls']})"
                if s['estado'] == 'MORTA': rc[s['cls']].add('mais'); notas.append(f'MORTA no {tela}: {onde}, {s["h"]} px sem nada entrando nem se mexendo -> os blocos passam a entrar um depois do outro')
                if s['estado'] == 'CHEIA': rc[s['cls']].add('calma'); notas.append(f'CHEIA no {tela}: {onde} está presa à rolagem e ainda chega inclinada ou com {s["chegada"]} coisas presas à chegada -> fica só a parte presa')
                if fps and s.get('fps') and s['fps'] < lim[tela] and (s['chegada'] or s['cena']) and not s['presa']:
                    rc[s['cls']].add('menos-' + tela); notas.append(f'LENTA no {tela}: {onde} rola a {s["fps"]} quadros por segundo com efeito preso à chegada -> nessa tela ela chega assentada')
    # ANALISTA DE LAYOUT (28/dez): três grades seguidas com o mesmo número de colunas viram uma página de quadradinhos.
    # A do meio ganha grade desigual (o primeiro quadro ocupa duas colunas), quando a conta fecha a última fileira.
    for rota, P in (R.get('pc') or {}).items():
        S = P['secs']
        for i in range(1, len(S) - 1):
            g = [S[j].get('grade') for j in (i - 1, i, i + 1)]
            if all(g) and g[0]['cols'] == g[1]['cols'] == g[2]['cols'] and (g[1]['n'] + 1) % g[1]['cols'] == 0:
                rc[S[i]['cls']].add('desigual'); notas.append(f"LAYOUT: #/{rota} tem três grades seguidas de {g[1]['cols']} colunas; a do meio (seção {S[i]['n']}, {S[i]['cls']}) passa a ter o primeiro quadro em duas colunas")
    for k, v in rc.items():
        if 'menos-pc' in v and 'menos-cel' in v: v -= {'menos-pc', 'menos-cel'}; v.add('menos')
        if 'menos' in v: v -= {'menos-pc', 'menos-cel'}
    recompor = {}
    if fps and escolhas:
        g = {t: (P.get('') or {}).get('fps') for t, P in R.items()}
        if (g.get('pc') and g['pc'] < 44) or (g.get('cel') and g['cel'] < 33):   # 10% de folga sobre o mínimo da conferência (40 e 30): site na beirada reprova numa medida e passa na outra
            for slot, pesados, leve in LEVE:
                if escolhas.get(slot) in pesados: recompor[slot] = leve; notas.append(f"página inicial rolando a {g.get('pc')} (PC) e {g.get('cel')} (celular) quadros por segundo: {escolhas[slot]} é o efeito mais pesado do site e dá lugar a {leve or 'nenhum'}"); break
    return {k: sorted(v) for k, v in rc.items()}, notas, recompor


SEC_RE = re.compile(r'<section data-s="(\d+)"(?: data-fxa="[^"]*")? class="([^"]*)"')
def assinatura(classes):
    """as classes que dizem QUE seção é (sem as de cor de faixa, as de efeito e as que o site põe ao rodar)"""
    return ' '.join([c for c in classes.split() if re.fullmatch(r'sec|capa|[a-z]{1,5}-[a-z0-9-]+', c) and not c.startswith(('fx-', 'faixa-', 'hs-', 'com-'))][:3])
def aplica(html, rc, por_n=None):
    n = [0]; por_n = por_n or {}
    def f(m):
        r = list(rc.get(assinatura(m.group(2))) or []) + ([por_n[int(m.group(1))]] if int(m.group(1)) in por_n else [])
        if r: n[0] += 1
        return f'<section data-s="{m.group(1)}"' + (f' data-fxa="{" ".join(r)}"' if r else '') + f' class="{m.group(2)}"'
    return SEC_RE.sub(f, html), n[0]


def resumo(R):
    L = []
    for tela, pags in R.items():
        for rota, P in pags.items():
            c = collections.Counter(s['estado'] for s in P['secs']); pr = sum(1 for s in P['secs'] if s['presa']); d3 = sum(1 for s in P['secs'] if s['d3'])
            L.append(f"{tela} #/{rota or '(início)'}: {len(P['secs'])} seções, {c.get('BOA', 0)} boas, {c.get('MORTA', 0)} mortas, {c.get('CHEIA', 0)} cheias, {pr} presas, {d3} com 3D" + (f", {P['fps']} quadros por segundo" if P.get('fps') else ''))
    return L


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    arq = os.path.abspath(a[0]); fps = '--sem-fps' not in a and not os.environ.get('SITE_BATERIA')
    try: esc = json.load(open(os.path.join(os.path.dirname(arq), 'escolhas.json'), encoding='utf-8'))
    except Exception: esc = {}
    R = mede(arq, fps); por_n, nf = R.pop('_fundos', ({}, [])); rc, notas, recompor = receita(R, esc, fps); notas += nf; aplicadas = 0; depois = None
    if '--so-medir' not in a:
        h = open(arq, encoding='utf-8').read(); h2, aplicadas = aplica(h, rc, por_n)
        if h2 != h:
            open(arq, 'w', encoding='utf-8').write(h2)
            D = mede(arq, False, False); depois = sum(1 for P in D.values() for X in P.values() for s in X['secs'] if classifica(s, False) == 'MORTA')
    linhas = resumo(R)
    saida = dict(paginas=linhas, receita=rc, notas=notas, recompor=recompor, aplicadas=aplicadas, mortas_depois=depois, perfil=(esc.get('analise_fx') or {}), medidas=R)
    if '--json' in a: json.dump(saida, open(a[a.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"analista de efeitos: {len(linhas)} páginas medidas, {len(notas)} achados, {aplicadas} seções com receita" + (f', {depois} mortas depois da receita' if depois is not None else '') + (f', recompor {recompor}' if recompor else ''))
    for l in linhas: print(' ', l)
    for n in notas[:30]: print(' -', n)
    sys.exit(1 if depois else 0)
