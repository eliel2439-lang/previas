#!/usr/bin/env python3
"""varredura.py - VARREDURA COMPLETA DE LAYOUT: todas as páginas, todos os blocos, sete tamanhos de tela, sem amostra e sem exceção.

Nasceu em 28/dez/2026: o Eliel abriu o site de teste num notebook de tela baixa e achou o texto dos quadros da galeria de áreas
cortado, com o "Ver o assunto" sumido. A conferência antiga (vida.py) tinha deixado passar porque olhava uma amostra de páginas,
em um tamanho de tela, e ignorava a galeria. Aqui nada é ignorado. O site só fecha com a varredura em ZERO.

O que procura, em cada página e em cada tela:
  cortado      texto, link ou botão cortado pela borda de um quadro (em cima, embaixo ou de lado)
  estourou     texto maior que a própria caixa (escondido sem reticências)
  fora         texto para fora da tela
  sobreposto   dois textos um em cima do outro
  buraco       grade com a última linha incompleta (quadros que não fecham a linha)
  vazio        seção alta sem conteúdo, quadro de foto sem foto, foto com tamanho zero
  simples      bloco de cartões só com ícone e texto (sem foto e sem destaque): reprovado
  links        lista de links solta ou com o mesmo link repetido
  repetido     o mesmo título em dois quadros do mesmo bloco
  botao        botão quebrando em linhas demais
  titulo       título de página em linhas demais
  miudo        letra menor que 12 px
  largo        página mais larga que a tela
uso: python3 varredura.py <index.html> [--json saida.json] [--so rota1,rota2] [--telas nb-baixo,cel]
"""
import sys, json, asyncio, collections
from playwright.async_api import async_playwright

TELAS = [('nb-baixo', 1280, 560, False), ('nb', 1366, 650, False), ('pc', 1440, 810, False), ('pc-g', 1920, 960, False),
         ('tab', 820, 1100, True), ('cel', 390, 780, True), ('cel-p', 360, 640, True)]
PARADO = "*,*::before,*::after{transition-duration:0s!important;transition-delay:0s!important;animation-duration:0s!important;animation-delay:0s!important}.cortina,.abertura,.ck{display:none!important}"

JS = r"""()=>{
const pg=[...document.querySelectorAll('section.pg')].find(e=>!e.hidden)||document.body;const VW=innerWidth,VH=innerHeight;const F=[];
const R=e=>e.getBoundingClientRect();
const vis=e=>{if(!e||e.closest('[hidden],script,style,template,[aria-hidden="true"],.sr'))return false;const dt=e.closest('details:not([open])');if(dt&&!e.closest('summary'))return false;const c=getComputedStyle(e);if(c.display==='none'||c.visibility==='hidden')return false;const b=R(e);return b.width>1&&b.height>1};
const opac=e=>{let o=1;while(e&&e!==document.body){o*=parseFloat(getComputedStyle(e).opacity);e=e.parentElement}return o};
const nome=e=>{const c=(e.className&&e.className.baseVal!==undefined?e.className.baseVal:e.className||'').toString().trim().split(/\s+/)[0];return c?'.'+c:e.tagName.toLowerCase()};
const onde=e=>{const s=e.closest('section:not(.pg),header.pcab,footer')||e;const q=e.closest('li,article,.cartao,a,button')||e;return nome(s)+(q!==e&&q!==s?' '+nome(q):'')};
const txt=e=>e.textContent.replace(/\s+/g,' ').trim().slice(0,34);
const add=(t,e,d)=>F.push({t,d:(d||txt(e))+' ['+onde(e)+']'});
/* folhas de texto: elementos com texto direto */
const folhas=[];const w=document.createTreeWalker(pg,NodeFilter.SHOW_TEXT);let n;const vistos=new Set();
while(n=w.nextNode()){if(n.textContent.trim().length<2)continue;let e=n.parentElement;if(!e)continue;
  const pal=e.closest('.w');if(pal)e=pal.closest('h1,h2,h3,h4,p,a,span:not(.w):not(.w span)')||pal.parentElement;   /* título quebrado em palavras conta como um texto só */
  if(vistos.has(e)||!vis(e))continue;vistos.add(e);
  const rg=document.createRange();rg.selectNodeContents(e);const cl_=getComputedStyle(e).webkitLineClamp;const b=((cl_&&cl_!=='none')||e.matches('[data-split],[data-hl]'))?R(e):rg.getBoundingClientRect();if(b.width<2||b.height<2)continue;
  let fechado=false;for(let p=e.parentElement;p&&p!==pg;p=p.parentElement){const c=getComputedStyle(p);if((/hidden|clip/.test(c.overflowY)&&R(p).height<12)||parseFloat(c.opacity)<.05||p.matches('[role=tabpanel]:not(.on):not([aria-hidden=false])')&&R(p).height<4){fechado=true;break}}
  if(fechado)continue;folhas.push({e,b})}
const trilho=p=>p.scrollWidth>p.clientWidth*1.25||p.matches('[data-car],.hs-pista,.ag-janela')||/auto|scroll/.test(getComputedStyle(p).overflowX);
for(const {e,b} of folhas){
  const cs=getComputedStyle(e);const fs=parseFloat(cs.fontSize);
  if(fs<12&&e.textContent.trim().length>3)add('miudo',e,txt(e)+' ('+fs.toFixed(1)+' px)');
  const clamp=cs.webkitLineClamp&&cs.webkitLineClamp!=='none';
  if(!clamp&&/hidden|clip/.test(cs.overflowY)&&e.scrollHeight>e.clientHeight+3&&e.clientHeight>8&&!e.matches('.tx-corta'))add('estourou',e);
  if(/hidden|clip/.test(cs.overflowX)&&e.scrollWidth>e.clientWidth+3&&cs.textOverflow!=='ellipsis'&&!clamp&&cs.display!=='inline')add('estourou',e);
  let p=e.parentElement,achou=false,noTrilho=false;
  while(p&&p!==pg.parentElement&&!achou){const c=getComputedStyle(p);const q=R(p);
    if(p.hasAttribute('data-cena3d'))break;   /* cena em 3D (parede curva, cartão que vira): o quadro é medido contra ele mesmo; o que fica de fora da cena sai da tela de propósito */
    if(trilho(p))noTrilho=true;
    if(q.height>=12&&/hidden|clip/.test(c.overflowY)&&!(p.classList.contains('tx-corta')||p.hasAttribute('data-fecha'))){
      if(b.bottom>q.bottom+3||b.top<q.top-3){add('cortado',e,txt(e)+' (passa '+Math.round(Math.max(b.bottom-q.bottom,q.top-b.top))+' px de '+nome(p)+')');achou=true}}
    if(!achou&&!noTrilho&&q.width>=12&&/hidden|clip/.test(c.overflowX)&&!trilho(p)){
      if((b.right>q.right+3&&b.left<q.right-6)||(b.left<q.left-3&&b.right>q.left+6)){add('cortado',e,txt(e)+' (de lado, em '+nome(p)+')');achou=true}}
    p=p.parentElement}
  if(!noTrilho&&!achou&&(b.right>VW+3||b.left<-3)&&b.width<VW*1.5&&opac(e)>.2&&!e.closest('header.topo,.mn,[data-cena3d]'))add('fora',e);
}
/* textos um em cima do outro */
const porSec=new Map();folhas.forEach(f=>{const s=f.e.closest('section:not(.pg),header.pcab,footer')||pg;(porSec.get(s)||porSec.set(s,[]).get(s)).push(f)});
for(const fs of porSec.values()){if(fs.length>260)continue;for(let i=0;i<fs.length;i++)for(let j=i+1;j<fs.length;j++){const a=fs[i],c=fs[j];
  if(a.e.contains(c.e)||c.e.contains(a.e))continue;if(a.e.closest('[data-cena3d]')||c.e.closest('[data-cena3d]'))continue;   /* quadros em perspectiva se cruzam na projeção, não na tela */
  const x=Math.min(a.b.right,c.b.right)-Math.max(a.b.left,c.b.left),y=Math.min(a.b.bottom,c.b.bottom)-Math.max(a.b.top,c.b.top);
  if(x<=4||y<=4)continue;const ar=x*y,me=Math.min(a.b.width*a.b.height,c.b.width*c.b.height);if(ar<me*.3)continue;
  const ba=a.e.closest('h1,h2,h3,h4,p,li,a,button'),bc=c.e.closest('h1,h2,h3,h4,p,li,a,button');if(ba&&ba===bc)continue;
  if(opac(a.e)<.25||opac(c.e)<.25)continue;if(a.e.closest('.tx-corta,[data-mais]')||c.e.closest('.tx-corta,[data-mais]')||a.e.matches('.tx-mais,.tx-bt')||c.e.matches('.tx-mais,.tx-bt'))continue;
  const fa=parseFloat(getComputedStyle(a.e).fontSize),fc=parseFloat(getComputedStyle(c.e).fontSize);if(Math.max(fa,fc)>90&&Math.min(fa,fc)<40)continue;   /* número gigante de fundo atrás do texto é de propósito */
  add('sobreposto',a.e,txt(a.e)+' × '+txt(c.e)+' ('+nome(a.e.parentElement)+' / '+nome(c.e.parentElement)+')')}}
/* grades com buraco, cartões simples, títulos repetidos */
const conts=[...pg.querySelectorAll('*')].filter(c=>{if(!vis(c)||c.children.length<3)return false;const s=getComputedStyle(c);return s.display==='grid'||(s.display==='flex'&&s.flexWrap==='wrap')});
for(const c of conts){const ks=[...c.children].filter(k=>vis(k)&&R(k).width>120&&R(k).height>90);if(ks.length<3)continue;
  const linhas=[];ks.forEach(k=>{const tr=(getComputedStyle(k).translate||'').split(' ');const t=Math.round(R(k).top-(parseFloat(tr[1])||0));const l=linhas.find(x=>Math.abs(x.t-t)<12);if(l)l.k.push(k);else linhas.push({t,k:[k]})});
  if(linhas.length>=2&&VW>=700){const u=linhas[linhas.length-1],pr=linhas[0];const cw=R(c).width;const lw=Math.max(...u.k.map(k=>R(k).right))-Math.min(...u.k.map(k=>R(k).left));
    const gcol=getComputedStyle(c).gridTemplateColumns.split(' ').length;const desigual=new Set(linhas.map(l=>l.k.length)).size>1;
    const hs=ks.map(k=>R(k).height);const mosaico=Math.max(...hs)>Math.min(...hs)*1.5;
    if(!mosaico&&u.k.length<pr.k.length&&lw<cw*.72&&pr.k.length>=2&&!(desigual&&linhas.length>2&&getComputedStyle(c).display==='grid'&&gcol>pr.k.length))add('buraco',c,nome(c)+': última linha com '+u.k.length+' de '+pr.k.length+' quadros e '+Math.round(100*lw/cw)+'% da largura')}
  const ts=ks.map(k=>{const h=k.querySelector('h3,h4,strong,b');return h?h.textContent.replace(/\s+/g,' ').trim().toLowerCase():''}).filter(Boolean);
  const rep=ts.filter((t,i)=>ts.indexOf(t)!==i&&!/^[\d.,]+\s*(%|km|dias?|anos?|h)?$/i.test(t));if(rep.length)add('repetido',c,'"'+rep[0].slice(0,30)+'" em mais de um quadro');
  if(!c.closest('footer,.rodape,header.topo,nav,[data-dq]')){
    const simples=ks.filter(k=>!k.querySelector('img,.foto,picture,video,canvas,iframe,button,details,input,form,[data-dq]')&&!k.matches('button,label,[data-dq],a[href^="tel:"],a[href^="mailto:"],a[href*="wa.me"],details')&&!k.querySelector('a[href^="tel:"],a[href^="mailto:"],a[href*="wa.me"]')
      &&k.textContent.trim().length>15&&k.textContent.trim().length<340&&R(k).height<380&&(k.querySelector('svg')||/^\s*0?\d\b/.test(k.textContent))&&!getComputedStyle(k).backgroundImage.includes('url('));
    if(simples.length>=3&&simples.length>=ks.length*.75)add('simples',c,nome(c)+': '+simples.length+' cartões só com ícone ou número e texto')}}
/* listas de links */
for(const l of pg.querySelectorAll('ol,ul')){if(!vis(l)||l.closest('footer,.rodape,nav,header.topo,.mn'))continue;const li=[...l.children].filter(vis);if(li.length<3)continue;
  const as=li.map(x=>{const a=x.querySelector('a');return a&&a.textContent.trim().length>=x.textContent.trim().length*.9?a.textContent.replace(/\s+/g,' ').trim().toLowerCase():null});
  if(as.every(Boolean)){const rep=as.filter((t,i)=>as.indexOf(t)!==i);const a0=l.querySelector('a');const ca=getComputedStyle(a0);const chip=parseFloat(ca.paddingLeft)>=8||ca.boxShadow!=='none'||parseFloat(ca.borderTopWidth)>0;
  if(rep.length)add('links',l,'link repetido na lista: "'+rep[0].slice(0,30)+'"');else if(li.length>=4&&!chip&&!l.closest('[data-dq],.rd-col,.liga'))add('links',l,'lista de '+li.length+' links soltos')}}
/* vazios e fotos */
for(const s of pg.querySelectorAll('section:not(.pg),header.pcab')){if(!vis(s))continue;const b=R(s);
  if(b.height>VH*.55&&s.textContent.trim().length<14&&!s.querySelector('img,svg,canvas,iframe,video'))add('vazio',s,'seção de '+Math.round(b.height)+' px sem conteúdo')}
for(const f of pg.querySelectorAll('.foto')){if(!vis(f.parentElement||f))continue;if(!f.querySelector('img')&&!getComputedStyle(f).backgroundImage.includes('url('))add('vazio',f,'quadro de foto sem foto')}
for(const i of pg.querySelectorAll('img')){if(i.closest('[hidden],[aria-hidden="true"]'))continue;const c=getComputedStyle(i);if(c.display==='none'||i.offsetParent===null)continue;const b=R(i);
  /* foto que ainda não carregou (internet lenta, carregamento adiado) tem altura zero só até chegar: não é defeito de layout. Conta a que já carregou e ficou sem tamanho (bateria, 28/dez) */
  if((b.width<4||b.height<4)&&i.complete&&i.naturalWidth>0)add('vazio',i,'foto com tamanho zero: '+(i.alt||'').slice(0,26));
  else if(i.complete&&i.naturalWidth===0&&(i.currentSrc||i.src))add('vazio',i,'foto que não abriu: '+(i.alt||'').slice(0,26))}
/* botões e títulos */
const linhasDe=e=>{const rg=document.createRange();rg.selectNodeContents(e);const tops=[];for(const r of rg.getClientRects()){if(r.width<2)continue;if(!tops.some(t=>Math.abs(t-r.top)<r.height*.6))tops.push(r.top)}return tops.length};
for(const b of pg.querySelectorAll('a.bt,button.bt,.bt')){if(!vis(b))continue;if(!(b.innerText||'').trim())continue;/* botão só de ícone (WhatsApp redondo): não tem linha de texto para contar */const c=getComputedStyle(b);const lh=parseFloat(c.lineHeight)||parseFloat(c.fontSize)*1.3;
  /* linhas contadas no próprio texto (caixas de linha dos nós de texto), não pela altura: botão alto de uma linha só não é botão em duas linhas (bateria, 28/dez) */
  const tops=[];const tw=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);let nd;while(nd=tw.nextNode()){if(!nd.nodeValue.trim())continue;const rg=document.createRange();rg.selectNodeContents(nd);for(const q of rg.getClientRects())if(q.width>2&&q.height>4&&!tops.some(v=>Math.abs(v-q.top)<lh*.5))tops.push(q.top)}
  const l=tops.length||1;if(l>(VW>=700?1:2)&&R(b).height>lh*2.2&&!/^(.+?)\s*\1$/.test((b.innerText||'').trim())&&!b.querySelector('.bt-r'))add('botao',b,(b.getAttribute('aria-label')||b.innerText||'').trim().slice(0,30)+' em '+l+' linhas')}
const h1=[...pg.querySelectorAll('h1')].find(vis);if(h1){const l=linhasDe(h1);if(l>(VW>=700?4:6))add('titulo',h1,'título da página em '+l+' linhas')}
if(document.documentElement.scrollWidth>VW+2)F.push({t:'largo',d:'página com '+document.documentElement.scrollWidth+' px numa tela de '+VW});
return F}"""


async def varre_tela(b, url, rotas, nome, vw, vh, cel):
    pg = await b.new_page(viewport={'width': vw, 'height': vh}, is_mobile=cel, has_touch=cel)
    await pg.add_init_script("try{sessionStorage.setItem('ab','1');localStorage.setItem('ck','1')}catch(e){}")
    await pg.goto(url); await pg.add_style_tag(content=PARADO); await pg.wait_for_timeout(500)
    res = []
    for r in rotas:
        await pg.evaluate("r=>{location.hash='#/'+r}", r); await pg.wait_for_timeout(160)
        await pg.evaluate("""()=>{document.querySelectorAll('section.pg:not([hidden]) [data-rev],section.pg:not([hidden]) [data-split]').forEach(e=>e.classList.add('vis'));
          dispatchEvent(new Event('resize'));dispatchEvent(new Event('scroll'))}""")
        await pg.wait_for_timeout(90)
        # parte presa à rolagem (data-presa): medida no estado final, com o texto à mostra (etapas viradas, câmera dentro da foto)
        await pg.evaluate("()=>document.querySelectorAll('section.pg:not([hidden]) [data-presa]').forEach(s=>s.style.setProperty('--q','1'))")
        try: fs = await pg.evaluate(JS)
        except Exception as ex: fs = [{'t': 'erro', 'd': str(ex)[:120]}]
        for f in fs: res.append(dict(f, tela=nome, rota=r))
    await pg.close(); return res


async def roda(arq, so=None, telas=None):
    url = arq if '://' in arq else 'file://' + arq
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(); await pg.goto(url)
        rotas = await pg.evaluate("()=>[...document.querySelectorAll('section.pg[data-rota]')].map(e=>e.dataset.rota)")
        await pg.close()
        if so: rotas = [r for r in rotas if r in so]
        ts = [t for t in TELAS if not telas or t[0] in telas]
        sem = asyncio.Semaphore(2)
        async def um(t):
            async with sem: return await varre_tela(b, url, rotas, *t)
        partes = await asyncio.gather(*[um(t) for t in ts])
        await b.close()
    achados = [a for p_ in partes for a in p_]
    return rotas, ts, achados


NOMES = dict(cortado='texto cortado pela borda do quadro', estourou='texto maior que a caixa', fora='texto para fora da tela', sobreposto='textos um em cima do outro',
             buraco='grade com linha incompleta', vazio='vazio ou foto faltando', simples='cartões simples (só ícone e texto)', links='lista de links solta ou repetida',
             repetido='título repetido no mesmo bloco', botao='botão em linhas demais', titulo='título em linhas demais', miudo='letra menor que 12 px', largo='página mais larga que a tela', erro='erro ao medir')


def resumo(rotas, ts, achados):
    """agrupa o mesmo defeito (tipo + onde) e diz em quantas páginas e telas aparece"""
    g = collections.OrderedDict()
    for a in achados:
        k = (a['t'], a['d'].split('[')[-1].rstrip(']') if '[' in a['d'] else a['d'])
        x = g.setdefault(k, dict(t=a['t'], onde=k[1], ex=a['d'], rotas=set(), telas=set(), n=0))
        x['rotas'].add(a['rota']); x['telas'].add(a['tela']); x['n'] += 1
    linhas = [f"{NOMES.get(x['t'], x['t'])}: {x['ex']} | {len(x['rotas'])} página(s), ex. #/{sorted(x['rotas'])[0]} | telas: {', '.join(sorted(x['telas']))}" for x in g.values()]
    por = collections.Counter(a['t'] for a in achados)
    return dict(paginas=len(rotas), telas=[t[0] for t in ts], medidas=len(rotas) * len(ts), total=len(achados), grupos=len(g), por_tipo=dict(por), falhas=linhas)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    so = a[a.index('--so') + 1].split(',') if '--so' in a else None
    tl = a[a.index('--telas') + 1].split(',') if '--telas' in a else None
    import os
    rotas, ts, ach = asyncio.run(roda(os.path.abspath(a[0]), so, tl)); R = resumo(rotas, ts, ach)
    if '--json' in a: json.dump(dict(R, achados=ach), open(a[a.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"varredura: {R['paginas']} páginas x {len(R['telas'])} telas = {R['medidas']} medidas; {R['total']} achados em {R['grupos']} grupos; por tipo: {R['por_tipo']}")
    for l in R['falhas'][:80]: print(' -', l)
    sys.exit(1 if R['total'] else 0)
