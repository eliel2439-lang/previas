#!/usr/bin/env python3
"""vida.py - mede o IMPACTO e o MOVIMENTO de um site como quem navega, sem mexer o mouse.

Nasceu do site de teste que o Eliel reprovou ("muito simples, praticamente nenhum efeito, coisa muito grande,
capa feia") e que tinha passado em todas as outras conferências. Mede, no PC (1440x810) e no celular (390x780):
  capa_mexe    % da capa que muda sozinha em 1 s, sem mouse (capa parada = 0)
  telas_vivas  % das telas da página inicial em que algo se move ao chegar rolando
  h1 / h2      tamanho do título da capa e do maior título de seção (o da capa tem que ser o maior)
  luz_capa     claridade média da foto da capa (0 a 255): abaixo de 40 a foto está escura demais
  telas        altura da página inicial em telas; maior_secao = a seção mais alta, em telas
uso: python3 vida.py <index.html> [--json saida.json] [--folha folha.jpg] [--nivel discreto|equilibrado|marcante]
"""
import sys, json, asyncio, io
from playwright.async_api import async_playwright
from PIL import Image, ImageChops

LIM = dict(capa_mexe=0.25, telas_vivas=55, luz_capa=24, h1_pc=60, h1_cel=32)   # calibrado nos seis sites de referência do Eliel (CBA, Joel, Anieli, Carolina, Cyrillo, CH): ver referencias/vida.md


def mudou(a, b, lim=14):
    """% dos pixels que mudaram entre dois quadros (reduzidos, para ignorar ruído)."""
    a = a.convert('L').resize((240, 135)); b = b.convert('L').resize((240, 135))
    d = ImageChops.difference(a, b).point(lambda v: 255 if v > lim else 0)
    return round(sum(1 for v in d.get_flattened_data() if v) * 100 / (240 * 135), 1)


async def mede(pg, vw, vh):
    await pg.add_init_script("try{sessionStorage.setItem('ab','1')}catch(e){}")
    shot = lambda: pg.screenshot(type='jpeg', quality=70)
    im = lambda b: Image.open(io.BytesIO(b))
    await asyncio.sleep(3.0)
    a = im(await shot()); qs = [a]
    for _ in range(3): await asyncio.sleep(1.0); qs.append(im(await shot()))
    ds = sorted(mudou(qs[i], qs[i + 1]) for i in range(3))
    R = {'capa_mexe': ds[1]}   # a mediana de três segundos seguidos: um clarão de vez em quando não conta como capa viva
    R.update(await pg.evaluate("""(()=>{const vis=e=>e&&e.offsetParent!==null;const px=e=>parseFloat(getComputedStyle(e).fontSize);
      const h1=[...document.querySelectorAll('h1')].find(vis); const h2=[...document.querySelectorAll('h2')].filter(vis).map(px);
      const H=document.documentElement.scrollHeight, vh=innerHeight;
      const raiz=document.querySelector('section.pg:not([hidden])')||document.querySelector('main')||document.body;
      let secs=[...raiz.querySelectorAll('section')].filter(s=>vis(s)&&!s.parentElement.closest('section:not(.pg)')).map(s=>s.getBoundingClientRect().height);
return {h1:h1?Math.round(px(h1)):0,h2:h2.length?Math.round(Math.max(...h2)):0,telas:+(H/vh).toFixed(1),maior_secao:secs.length?+(Math.max(...secs)/vh).toFixed(2):0,alt:H}})()"""))
    cinza = a.convert('L').crop((0, int(vh * .12), vw, int(vh * .85))); R['luz_capa'] = round(sum(cinza.resize((64, 36)).get_flattened_data()) / (64 * 36))
    vivas = 0; n = 0; quadros = [a]
    y = vh
    while y < R['alt'] - vh * .5 and n < 16:
        await pg.evaluate(f"window.scrollTo({{top:{int(y)},behavior:'instant'}})"); await asyncio.sleep(.18)
        q1 = im(await shot()); await asyncio.sleep(1.1); q2 = im(await shot())
        m = mudou(q1, q2)
        if m < 1.5:   # 31/dez: tela dentro de uma parte PRESA à rolagem (galeria que anda de lado, etapas que viram) só se mexe enquanto a pessoa rola; parada depois do salto ela parecia morta e o site com duas partes presas era reprovado por ter movimento demais
            try: presa = await pg.evaluate("(()=>{const e=document.elementFromPoint(innerWidth/2,innerHeight/2);return !!(e&&e.closest('[data-presa],[data-hs]'))})()")
            except Exception: presa = False
            if presa: m = 1.5
        n += 1; vivas += 1 if m >= 1.5 else 0; quadros.append(q2); y += vh
    R['telas_vivas'] = round(vivas * 100 / n) if n else 0; R['telas_medidas'] = n
    del R['alt']
    return R, quadros


LIM_INT = dict(h1_pc=56, h1_cel=32, miudo=38)   # páginas internas: CBA e Cyrillo têm título de 62 a 78 px (35 a 46 no celular) e 31 a 37% do texto abaixo de 16 px
JS_INT = """()=>{const pg=[...document.querySelectorAll('section.pg')].find(e=>!e.hidden)||document.body;
const vis=e=>{const b=e.getBoundingClientRect();return b.width>2&&b.height>2&&getComputedStyle(e).visibility!='hidden'};
let tot=0,peq=0;const w=document.createTreeWalker(pg,NodeFilter.SHOW_TEXT);let n;
while(n=w.nextNode()){const t=n.textContent.trim();if(t.length<2)continue;const e=n.parentElement;if(!e||!vis(e)||e.closest('[hidden],script,style'))continue;
 const f=parseFloat(getComputedStyle(e).fontSize);tot+=t.length;if(f<15.5)peq+=t.length}
const h1=[...pg.querySelectorAll('h1')].filter(vis)[0];
const sum=[...pg.querySelectorAll('img')].filter(i=>(i.getAttribute('src')||i.getAttribute('srcset'))&&!i.closest('[hidden]')&&getComputedStyle(i).display!='none'&&i.offsetParent!==null&&i.getBoundingClientRect().width<4&&!i.closest('.mono-es,.mono-cl,[aria-hidden=true] .mono')).length;
// --- olhar crítico (28/dez/2026): texto cortado, quadro miúdo, quadro demais, letra pequena em quadro, bloco na cor da logo, nome gigante em contorno, efeito reprovado
const R=e=>e.getBoundingClientRect();const cort=[];
for(const e of pg.querySelectorAll('h1,h2,h3,h4,p,li,a,span,b,button,small')){if(!vis(e)||!e.textContent.trim()||e.closest('.marq,.marq-box,.sr,[aria-hidden=true],[hidden]'))continue;
 if(getComputedStyle(e).webkitLineClamp!='none')continue;const b=R(e);let p=e.parentElement,n=0;
 while(p&&p!==pg&&n++<6){if(p.hasAttribute('data-cena3d'))break;/* cena em 3D: o quadro é medido contra ele mesmo */const c=getComputedStyle(p);if(/hidden|clip/.test(c.overflowY)&&!p.matches('[data-car],.ag-janela,.ag-pista,.bk-tabs,.fn-abas,.tx-corta')){const q=R(p);if(q.height>40&&(b.bottom>q.bottom+3||b.top<q.top-3)&&b.height<q.height*1.5){cort.push((e.textContent.trim().slice(0,28))+' em .'+(p.className||p.tagName).toString().split(' ')[0]);break}}p=p.parentElement}}
const qs=[...pg.querySelectorAll('.foto')].map(f=>f.closest('.cartao,li,a,button,article')||f.parentElement).filter(q=>q&&vis(q)&&!q.closest('.rodape,.hl-cena,.pcab,.capa'));
const larg=innerWidth>900?qs.filter(q=>!q.closest("[data-cena3d]")&&R(q).width<250&&R(q).width>60).length:0;
const grupos=new Map();qs.forEach(q=>{const g=q.parentElement;grupos.set(g,(grupos.get(g)||0)+1)});const demais=Math.max(0,...grupos.values());
let tq=0,pq=0;qs.forEach(q=>{const w=document.createTreeWalker(q,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const t=n.textContent.trim();if(t.length<2||!vis(n.parentElement))continue;tq+=t.length;if(parseFloat(getComputedStyle(n.parentElement).fontSize)<13.5)pq+=t.length}});
const ac=getComputedStyle(document.body).getPropertyValue('--ac').trim().toLowerCase();const hex=c=>{const m=c.match(/[0-9]+/g);return m?'#'+m.slice(0,3).map(x=>(+x).toString(16).padStart(2,'0')).join(''):''};
const lumAc=(()=>{const m=ac.match(/^#([0-9a-f]{6})$/);if(!m)return 1;const v=[0,2,4].map(i=>parseInt(m[1].substr(i,2),16)/255).map(x=>x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4));return .2126*v[0]+.7152*v[1]+.0722*v[2]})();
const forte=lumAc<.2?0:[...pg.querySelectorAll('section,div,aside,nav')].filter(e=>vis(e)&&hex(getComputedStyle(e).backgroundColor)===ac&&getComputedStyle(e).backgroundColor.indexOf('rgba')<0&&R(e).width*R(e).height>innerWidth*innerHeight*.22).length;
const nomes=[...document.querySelectorAll('.rd-gig,.mk-letreiro,.cp-nomegig')].filter(vis).length+[...pg.querySelectorAll('*')].filter(e=>vis(e)&&parseFloat(getComputedStyle(e).fontSize)>130&&parseFloat(getComputedStyle(e).webkitTextStrokeWidth)>0&&e.textContent.trim().length>3).length;
const ruins=[...document.querySelectorAll('.mk-rev,canvas.mk-manchas,canvas.mk-liq,canvas.mk-part,.fx-grade,.fx-pontos,.pf-sum')].length+[...document.querySelectorAll('.cur')].filter(e=>getComputedStyle(e).display!='none').length+[...document.querySelectorAll('.cp-vida i:first-child')].filter(e=>getComputedStyle(e).display!='none').length;
const critica={cortados:cort.slice(0,4),ncort:cort.length,miudos:larg,demais,letra_quadro:tq?Math.round(100*pq/tq):0,forte,nomes,ruins};
return {critica,h1:h1?Math.round(parseFloat(getComputedStyle(h1).fontSize)):0,miudo:tot?Math.round(100*peq/tot):0,destaques:[...pg.querySelectorAll('[data-dq]')].filter(vis).length,
 secoes:[...pg.querySelectorAll('section,header.pcab')].filter(e=>e!==pg&&vis(e)&&e.getBoundingClientRect().height>160).length,sumidas:sum,lado:pg.querySelectorAll('.pf-sum').length,larg:document.documentElement.scrollWidth,vw:innerWidth}}"""
async def internas(b, arq, vw, vh, cel):
    """páginas internas (uma amostra de até 6: área, assunto, cidade, artigo...): título, letra miúda, destaque, foto sumida, largura"""
    pg = await b.new_page(viewport={'width': vw, 'height': vh}, is_mobile=cel, has_touch=cel, reduced_motion='reduce')
    url = arq if '://' in arq else 'file://' + arq
    await pg.goto(url); await pg.wait_for_timeout(900)
    rotas = await pg.evaluate("()=>[...document.querySelectorAll('section.pg[data-rota]')].map(e=>e.dataset.rota).filter(r=>r&&!/^(404|politica|termos|privacidade)/.test(r))")
    grupos = {}
    for r in rotas:
        g = 'cidade' if r.startswith(('advogad', 'advocacia')) or '-em-' in r else ('artigo' if r.startswith('conteudos/') else ('assunto' if '/' in r else ('area' if r.startswith('direito') else 'outra')))
        grupos.setdefault(g, []).append(r)
    am = [''] + [v[0] for v in grupos.values()] + [v[-1] for k_, v in grupos.items() if k_ in ('area', 'assunto') and len(v) > 1]
    res = []
    for r in am[:8]:
        await pg.goto(url.split('#')[0] + '#/' + r); await pg.wait_for_timeout(700)
        d = await pg.evaluate(JS_INT); d['rota'] = r; res.append(d)
    await pg.close(); return res

MIN_NIVEL = dict(discreto=0, equilibrado=2, marcante=2, tresd=3)   # 31/dez (regra nova do Eliel, vence a de 28/dez que pedia 4): marcantes = capa com movimento e pelo menos DOIS efeitos fortes ao rolar   # bastante 3D: as três peças fora a capa; quem prova o 3D é a medida do pedido.py   # partes da página inicial em 3D ou presas à rolagem, contando a capa
NOME_NIVEL = dict(discreto='discretos', equilibrado='equilibrados', marcante='marcantes', tresd='bastante 3D')
async def roda(arq, nivel=None):
    out = {}; folhas = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nome, vw, vh, cel in (('pc', 1440, 810, False), ('cel', 390, 780, True)):
            pg = await b.new_page(viewport={'width': vw, 'height': vh}, is_mobile=cel, has_touch=cel)
            await pg.goto(arq if '://' in arq else 'file://' + arq)
            out[nome], folhas[nome] = await mede(pg, vw, vh); await pg.close()
            out.setdefault('internas', {})[nome] = await internas(b, arq, vw, vh, cel)
        pg = await b.new_page(viewport={'width': 1440, 'height': 810}); await pg.goto(arq if '://' in arq else 'file://' + arq); await pg.wait_for_timeout(600)
        out['fx'] = await pg.evaluate("""()=>{const c=document.body.className;const t=new Set([...document.querySelectorAll('[data-fx]')].map(e=>e.dataset.fx));
          ['fx-ent-3d','fx-ent-leque','fx-ent-foto','fx-ent-escala','fx-ent-desfoque','fx-rl-zoom','fx-rl-fio','fx-rl-desliza','fx-rl-paralaxe','fx-rl-degraus','fx-rl-gira','fx-cn-folha','fx-cn-abre','fx-cn-inclina','fx-tx-acende'].forEach(k=>{if(c.includes(k))t.add(k)});
          if(document.querySelector('[data-hs]'))t.add('galeria-presa');if(document.querySelector('[data-hl]'))t.add('palavras');if(document.querySelector('[data-rev=clip]'))t.add('recorte');
          const home=document.querySelector('section.pg:not([hidden])')||document.body;
          const mom=[...home.querySelectorAll(':scope>section,:scope>footer')].filter(s=>s.matches('[data-fx="3d"],[data-presa],[data-hs]')||s.querySelector('[data-cena3d],[data-rev=vira],[data-hs],[data-presa]')||(s.getBoundingClientRect().height>innerHeight*1.4&&[...s.querySelectorAll('*')].slice(0,300).some(e=>getComputedStyle(e).position==='sticky'&&e.getBoundingClientRect().height>innerHeight*.5))).map(s=>(s.className||'').split(' ').filter(c=>/^[a-z]{1,2}-[a-z]/.test(c)&&!/^(tom|fx|rg)-/.test(c))[0]||s.className);
          const capa3d=!!document.querySelector('.capa[data-fx="3d"],body.pk-3d .capa.c-tpl');/* capa de template no pacote 3D: quem mede o 3D dela é o pedido.py */
          const tem3d=t.has('3d')||/fx-ent-3d|fx-ent-leque|fx-rl-gira|fx-cn-inclina/.test(c)||!!document.querySelector('[data-rev=vira],.cp3-cena,.cp-moeda');return {tipos:[...t],tem3d,momentos:mom,capa3d,retrato:!!document.querySelector('.capa .cp-ret,.capa .cp-fig-ret,.capa .cp-meia-ret')}}""")
        await pg.close()
        await b.close()
    F = []
    for k in ('pc', 'cel'):
        for r_ in out.get('internas', {}).get(k, []):
            n = f'{k} #/{r_["rota"]}'
            if r_['rota'] and r_['h1'] and r_['h1'] < LIM_INT['h1_' + k]: F.append(f'{n}: título da página pequeno ({r_["h1"]} px; mínimo {LIM_INT["h1_" + k]})')
            if r_['miudo'] > LIM_INT['miudo']: F.append(f'{n}: letra miúda demais ({r_["miudo"]}% do texto abaixo de 16 px; máximo {LIM_INT["miudo"]}%)')
            if r_['rota'] and r_['secoes'] >= 4 and r_['destaques'] < 1: F.append(f'{n}: página sem nenhum destaque (só informação empilhada)')
            if r_['sumidas']: F.append(f'{n}: {r_["sumidas"]} foto(s) sem tamanho na tela (sumiram)')
            if r_['lado']: F.append(f'{n}: sumário preso ao lado (reprovado)')
            if r_['larg'] > r_['vw'] + 2: F.append(f'{n}: página mais larga que a tela ({r_["larg"]} px)')
            c_ = r_.get('critica') or {}
            if c_.get('ncort'): F.append(f'{n}: {c_["ncort"]} texto(s) cortado(s) pela borda do quadro: ' + '; '.join(c_['cortados']))
            if c_.get('miudos'): F.append(f'{n}: {c_["miudos"]} quadro(s) com menos de 250 px de largura (quadradinho)')
            if c_.get('demais', 0) > 8: F.append(f'{n}: {c_["demais"]} quadros com foto de uma vez no mesmo bloco (máximo 8)')
            if c_.get('letra_quadro', 0) > 12: F.append(f'{n}: {c_["letra_quadro"]}% do texto dos quadros abaixo de 13,5 px')
            if c_.get('forte'): F.append(f'{n}: bloco grande inteiro na cor da logo (contraste forte demais)')
            if c_.get('nomes'): F.append(f'{n}: nome gigante no fundo (reprovado)')
            if c_.get('ruins'): F.append(f'{n}: efeito reprovado na página (feixe na capa, foto no mouse, grade ou pontos no fundo, sumário lateral)')
    for k in ('pc', 'cel'):
        r = out[k]
        if k == 'pc' and r['capa_mexe'] < LIM['capa_mexe'] and not out.get('fx', {}).get('retrato'): F.append(f'{k}: a capa fica parada sem o mouse ({r["capa_mexe"]}% muda em 1 s; mínimo {LIM["capa_mexe"]}%)')   # só no computador: no celular a capa começa pelo título e pelo botão, o enfeite vem depois ou sai (29/dez/2026)
        if r['telas_vivas'] < LIM['telas_vivas']: F.append(f'{k}: só {r["telas_vivas"]}% das telas têm movimento ao rolar (mínimo {LIM["telas_vivas"]}%)')
        if r['h1'] < LIM['h1_' + k]: F.append(f'{k}: título da capa pequeno ({r["h1"]} px; mínimo {LIM["h1_" + k]})')
        if r['luz_capa'] < LIM['luz_capa']: F.append(f'{k}: capa escura demais (claridade {r["luz_capa"]}; mínimo {LIM["luz_capa"]})')
    # biblioteca de efeitos (28/dez/2026): o site tem que ter efeito em 3D e mais de um tipo de efeito preso à rolagem
    fxs = out.get('fx') or {}
    if not fxs.get('tem3d'): F.append('site sem nenhum efeito em 3D (capa em camadas, quadro que vira, entrada em perspectiva)')
    if len(fxs.get('tipos') or []) < 3: F.append(f'pouco efeito ao rolar: só {len(fxs.get("tipos") or [])} tipo(s) na página inicial e nas internas (mínimo 3): {", ".join(fxs.get("tipos") or [])}')
    # NÍVEL DE EFEITO (29/dez/2026): o site tem que entregar o que o cliente marcou no formulário. Conta as partes da página inicial em 3D ou presas à rolagem
    if nivel in MIN_NIVEL:
        mom = fxs.get('momentos') or []; out['nivel'] = dict(pedido=nivel, minimo=MIN_NIVEL[nivel], momentos=mom)
        if len(mom) < MIN_NIVEL[nivel]: F.append(f'o cliente pediu efeitos {NOME_NIVEL[nivel]} e a página inicial só tem {len(mom)} parte(s) em 3D ou presa(s) à rolagem (mínimo {MIN_NIVEL[nivel]}): {", ".join(mom) or "nenhuma"}')
        if nivel == 'tresd' and not fxs.get('capa3d') and not fxs.get('capa_tpl'): F.append('o cliente pediu bastante 3D e a capa não é em 3D')   # 31/dez: capa 3D obrigatória só no pacote bastante 3D; no marcante a capa tem que se mexer (medido acima)
        if nivel == 'discreto' and len(mom) > 2: F.append(f'o cliente pediu efeitos discretos e a página inicial tem {len(mom)} partes em 3D ou presas à rolagem: {", ".join(mom)}')
    out['falhas'] = F
    return out, folhas


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    out, folhas = asyncio.run(roda(a[0], a[a.index('--nivel') + 1] if '--nivel' in a else None))
    if '--json' in a: json.dump(out, open(a[a.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if '--folha' in a:
        qs = [q.resize((480, 270)) for q in folhas['pc'][:8]]; S = Image.new('RGB', (480 * 4, 270 * 2), 'white')
        for i, q in enumerate(qs): S.paste(q, ((i % 4) * 480, (i // 4) * 270))
        S.save(a[a.index('--folha') + 1], quality=72)
    print(json.dumps(out, ensure_ascii=False))
