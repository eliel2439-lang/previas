#!/usr/bin/env python3
"""cara_de_ia.py - conferência de "cara de IA": conta, página por página, os vícios que fazem um site parecer feito por IA.

Nasceu em 28/dez/2026, do estudo da Taste Skill (Leonxlnx/taste-skill, versão 2.6, lida sem instalar: references/copy-tells.md,
writing.md, cards.md e craft.md). As regras foram reescritas para sites de advogado em português e para o padrão do Eliel:
o que briga com o padrão dele (proibir serifa, proibir efeito ao rolar) NÃO entrou. Nada do código dela foi copiado.

Um vício sozinho prova pouco; o que denuncia é a repetição. Por isso quase tudo aqui é LIMITE, não proibição.

LAYOUT (falha quando passa do limite, em cada página):
  rotulo      rótulo pequeno em cima do título em mais da metade das seções ("molde de seção": rótulo, título, texto, cartões)
  italico     itálico de destaque em mais da metade dos títulos de seção
  numeracao   numeração 01, 02, 03 em mais de um bloco da página
  trio        mais de um bloco com exatamente três cartões iguais
  capa        capa que não se lê em três segundos: mais de um parágrafo, parágrafo com mais de 34 palavras, mais de um botão principal
  botao       botão com mais de 5 palavras
TEXTO (falha quando os textos já foram reescritos para o cliente; aviso quando ainda são os do modelo):
  chavao      palavra ou frase de enchimento (inovador, de excelência, soluções sob medida, muito mais que, no mundo de hoje...)
  contraste   "não é só X, é Y", "mais do que", "em vez de": mais de 2 na página
  sem-sem     "Sem X, sem Y": mais de 1 na página
  dois-pontos título em dois pedaços "X. Y.": mais de 1 na página
  virtude     o site se elogiando (transparente, comprometido, dedicado, humanizado, de verdade): mais de 2 na página
  travessao   mais de 2 travessões na página; exclamação em texto corrido
  processo    a página falando dela mesma ("Nesta página", "Veja abaixo", "Aqui estão")
  eco         a mesma expressão de 3 palavras em três títulos da página
  fecho       o título do fecho repete as palavras do botão
uso: python3 cara_de_ia.py <index.html> [--json saida.json] [--reescrito] [--so rota1,rota2]
"""
import sys, json, re, asyncio, collections, os
from playwright.async_api import async_playwright

CHAVOES = [r'inovador\w*', r'revolucion\w+', r'tecnologia de ponta', r'de ponta', r'de excel[êe]ncia', r'excel[êe]ncia (no|em|jur[ií]dica)', r'refer[êe]ncia no mercado', r'solu[çc][õo]es? (sob medida|personalizadas?|completas?|inteligentes?|jur[ií]dicas? (completas?|personalizadas?))',
           r'sob medida', r'muito mais (que|do que)', r'n[ãa]o [ée] apenas', r'no mundo de hoje', r'nos dias de hoje', r'cada vez mais', r'na palma da m[ãa]o', r'em poucos cliques', r'descomplic\w+', r'sem complica[çc][ãa]o', r'potencializ\w+', r'alavanc\w+',
           r'robust[oa]s?', r'impec[áa]ve(l|is)', r'incompar[áa]ve(l|is)', r'(sua|nessa|nesta|essa) jornada', r'jornada do cliente', r'ecossistema', r'universo d[oa]s?', r'de forma (humanizada|[áa]gil|eficiente|transparente)', r'atendimento humanizado', r'seja qual for', r'conte conosco', r'estamos (aqui|prontos) para',
           r'transform(e|ar|amos) (sua|seu|a sua|o seu)', r'eleve', r'desbloque\w+', r'diferenciad[oa]s?', r'alto padr[ãa]o', r'compromisso com (a |o )?(excel[êe]ncia|qualidade|resultado)']
VIRTUDES = [r'transparentes?', r'comprometid[oa]s?', r'dedicad[oa]s?', r'humanizad[oa]s?', r'de verdade', r'realmente', r'genuinamente', r'verdadeiramente', r'cuidados[oa]s?', r'[ée]tic[oa]s?', r'confi[áa]ve(l|is)', r'honest[oa]s?', r'simplesmente']
CONTRASTE = [r'n[ãa]o [ée] s[óo]', r'n[ãa]o apenas', r'n[ãa]o somente', r'mais do que', r'mais que um', r'em vez de', r'ao inv[ée]s de']
PROCESSO = [r'nesta p[áa]gina', r'veja abaixo', r'confira abaixo', r'abaixo voc[êe]', r'aqui est[ãa]o', r'esta se[çc][ãa]o', r'a seguir voc[êe]']

JS = r"""()=>{
const pg=[...document.querySelectorAll('section.pg')].find(e=>!e.hidden)||document.body;
const vis=e=>{if(!e||e.closest('[hidden],script,style,template,.sr'))return false;const c=getComputedStyle(e);if(c.display==='none'||c.visibility==='hidden')return false;const b=e.getBoundingClientRect();return b.width>1&&b.height>1};
const T=e=>(e.innerText||e.textContent||'').replace(/\s+/g,' ').trim();
const secs=[...pg.querySelectorAll('section:not(.pg),header.pcab')].filter(vis);
const comH=secs.filter(s=>!s.matches('.capa,.pcab')&&[...s.querySelectorAll('h2')].some(vis));
const rot=comH.filter(s=>{const h=[...s.querySelectorAll('h2')].find(vis);return [...s.querySelectorAll('.olho')].some(o=>vis(o)&&!o.closest('li,article,.cartao,figure,a')&&(o.compareDocumentPosition(h)&4))});   /* só o rótulo que vem ANTES do título; rótulo de uma lista mais abaixo não é o molde */
const hs=[...pg.querySelectorAll('h2')].filter(vis);const ital=hs.filter(h=>h.querySelector('em,i'));
/* numeração 01, 02: blocos (seções) com dois ou mais números de dois dígitos à vista */
const numer=secs.filter(s=>{const ns=[...s.querySelectorAll('*')].filter(e=>e.children.length===0&&vis(e)&&/^0?\d{1,2}$/.test(T(e))&&!e.closest('[data-conta],.lei-n,.fg-passos,.pz,.car-pts'));return new Set(ns.map(T)).size>=2}).map(s=>(s.className||'').toString().split(' ').slice(0,3).join('.'));
/* trios: grade com exatamente três cartões de tamanho igual */
const trios=[];for(const c of pg.querySelectorAll('*')){if(!vis(c)||c.children.length!==3)continue;const st=getComputedStyle(c);if(!(st.display==='grid'||st.display==='flex'))continue;
  const ks=[...c.children].filter(vis);if(ks.length!==3)continue;const w=ks.map(k=>k.getBoundingClientRect());if(w.some(b=>b.width<200||b.height<160))continue;
  if(Math.max(...w.map(b=>b.width))-Math.min(...w.map(b=>b.width))<8&&Math.max(...w.map(b=>b.height))-Math.min(...w.map(b=>b.height))<8&&Math.abs(w[0].top-w[2].top)<8&&!c.closest('footer,.rodape,nav,header.topo,.dq-num'))trios.push((c.className||'').toString().split(' ')[0])}
/* capa */
const capa=pg.querySelector('section.capa');let cp=null;
if(capa){const ps=[...capa.querySelectorAll('p')].filter(p=>vis(p)&&!p.classList.contains('olho')&&T(p).split(' ').length>12&&!p.closest('figure,figcaption,.cp-cartao,.cp3-c,li'));
  cp={paragrafos:ps.length,palavras:Math.max(0,...ps.map(p=>T(p).split(' ').length)),principais:[...capa.querySelectorAll('.bt-p,.bt-wa')].filter(vis).length}}
const bts=[...pg.querySelectorAll('.bt')].filter(vis).map(b=>{const t=(b.getAttribute('aria-label')||T(b));const m=t.match(/^(.+?)\s*\1$/);return (m?m[1]:t).trim()}).filter(t=>t.split(' ').filter((w,i)=>i===0||!/^[A-ZÀ-Ý]/.test(w)).length>5);
/* texto corrido e títulos */
const txt=[...pg.querySelectorAll('h1,h2,h3,p,li,blockquote,figcaption,summary')].filter(e=>vis(e)&&!e.closest('footer,.rodape,nav,.trilha,[data-legal]')).map(T).filter(t=>t.length>2);
const tits=[...pg.querySelectorAll('h2')].filter(vis).map(T);const h1=([...pg.querySelectorAll('h1')].filter(vis).map(T)[0]||'');
const ult=secs[secs.length-1];let fecho=null;if(ult){const h=[...ult.querySelectorAll('h2')].find(vis),b=[...ult.querySelectorAll('.bt')].find(vis);if(h&&b)fecho=[T(h),(b.getAttribute('aria-label')||T(b))]}
const itq=ital.map(h=>((h.closest('section')||{}).className||'').toString().split(' ').slice(0,3).join('.'));const rtq=rot.map(x=>(x.className||'').toString().split(' ').slice(0,3).join('.'));
return {itq,rtq,h1,secs:comH.length,rot:rot.length,h2:hs.length,ital:ital.length,numer,trios,cp,bts:[...new Set(bts)].slice(0,4),txt,tits,fecho,legal:!!pg.querySelector('[data-legal]')||/politica|termos|cookies/.test(pg.dataset.rota||'')}}"""


def analisa(rota, d, reescrito):
    F, A = [], []
    def ach(lista, tipo, msg): lista.append(dict(t=tipo, rota=rota, d=msg))
    if d['legal']: return F, A
    if d['secs'] >= 4 and d['rot'] > d['secs'] * .5 + .01: ach(F, 'rotulo', f'rótulo pequeno em cima do título em {d["rot"]} de {d["secs"]} seções (máximo metade): {", ".join(d["rtq"][:6])}')
    if d['h2'] >= 4 and d['ital'] > d['h2'] * .5 + .01: ach(F, 'italico', f'itálico de destaque em {d["ital"]} de {d["h2"]} títulos (máximo metade): {", ".join(d["itq"][:6])}')
    if len(d['numer']) > 1: ach(F, 'numeracao', f'numeração 01, 02 em {len(d["numer"])} blocos (máximo 1): {", ".join(d["numer"][:4])}')
    if len(d['trios']) > 1: ach(F, 'trio', f'{len(d["trios"])} blocos com três cartões iguais (máximo 1): {", ".join(d["trios"][:4])}')
    cp = d['cp']
    if cp:
        if cp['paragrafos'] > 1: ach(F, 'capa', f'capa com {cp["paragrafos"]} parágrafos (máximo 1)')
        if cp['palavras'] > 34: ach(F, 'capa', f'parágrafo da capa com {cp["palavras"]} palavras (máximo 34)')
        if cp['principais'] > 1: ach(F, 'capa', f'capa com {cp["principais"]} botões principais (máximo 1)')
    for b in d['bts']: ach(F, 'botao', f'botão com mais de 5 palavras: "{b[:50]}"')
    T = F if reescrito else A
    corpo = ' \n '.join(d['txt']); low = corpo.lower()
    for rx in CHAVOES:
        m = re.search(r'(?<![\wÀ-ÿ])(' + rx + r')(?![\wÀ-ÿ])', low)
        if m: ach(T, 'chavao', f'"{m.group(1)}" em: {corpo[max(0, m.start() - 40):m.end() + 30].strip()[:110]}')
    def conta(lst): return sum(len(re.findall(r'(?<![\wÀ-ÿ])(' + rx + r')(?![\wÀ-ÿ])', low)) for rx in lst)
    n = conta(CONTRASTE)
    if n > 2: ach(T, 'contraste', f'{n} frases de contraste ("não é só", "mais do que", "em vez de"); máximo 2')
    n = len(re.findall(r'(?<![\wÀ-ÿ])sem [^.,;!?]{2,40}, sem ', low))
    if n > 1: ach(T, 'sem-sem', f'{n} sequências "sem X, sem Y"; máximo 1')
    dois = [t for t in d['tits'] if re.match(r'^[^.!?]{3,60}\.\s+[^.!?]{3,60}\.?$', t)]
    if len(dois) > 1: ach(T, 'dois-pontos', f'{len(dois)} títulos em dois pedaços "X. Y."; máximo 1: {dois[0][:60]}')
    n = conta(VIRTUDES)
    if n > 2: ach(T, 'virtude', f'o site se elogia {n} vezes (transparente, comprometido, dedicado, humanizado, de verdade...); máximo 2')
    n = corpo.count('—') + corpo.count(' – ')
    if n > 2: ach(T, 'travessao', f'{n} travessões no texto; máximo 2')
    ex = [t for t in d['txt'] if '!' in t and len(t.split()) > 6]
    if ex: ach(T, 'travessao', f'exclamação em texto corrido: {ex[0][:80]}')
    for rx in PROCESSO:
        m = re.search(r'(?<![\wÀ-ÿ])(' + rx + r')(?![\wÀ-ÿ])', low)
        if m: ach(T, 'processo', f'a página fala dela mesma: "{corpo[max(0, m.start() - 20):m.end() + 40].strip()[:90]}"')
    tri = collections.Counter()
    for t in d['tits']:
        w = re.findall(r'[\wÀ-ÿ]+', t.lower())
        for g in {' '.join(w[i:i + 3]) for i in range(len(w) - 2)}: tri[g] += 1
    h1n = ' '.join(re.findall(r'[\wÀ-ÿ]+', (d.get('h1') or '').lower()))
    eco = [g for g, k in tri.items() if k >= 3 and len(g) > 12 and g not in h1n and not re.search(r'\b(em|de|do|da) [\wÀ-ÿ]+$', g)]   # a palavra-chave da página (que está no h1) e nome de cidade repetem de propósito, pelo SEO
    if eco: ach(T, 'eco', f'a expressão "{eco[0]}" aparece em três títulos da página')
    if d['fecho']:
        a, b = [re.sub(r'[^\wÀ-ÿ ]', '', x.lower()).strip() for x in d['fecho']]
        if a and b and (a == b or (len(b) > 10 and b in a)): ach(T, 'fecho', f'o título do fecho repete o botão: "{d["fecho"][0][:60]}"')
    return F, A


async def roda(arq, so=None, reescrito=False):
    url = arq if '://' in arq else 'file://' + arq
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 810})
        await pg.add_init_script("try{sessionStorage.setItem('ab','1');localStorage.setItem('ck','1')}catch(e){}")
        await pg.goto(url); await pg.wait_for_timeout(600)
        rotas = await pg.evaluate("()=>[...document.querySelectorAll('section.pg[data-rota]')].map(e=>e.dataset.rota)")
        if so: rotas = [r for r in rotas if r in so]
        F, A, med = [], [], {}
        for r in rotas:
            await pg.evaluate("r=>{location.hash='#/'+r}", r); await pg.wait_for_timeout(180)
            try: d = await pg.evaluate(JS)
            except Exception as ex: F.append(dict(t='erro', rota=r, d=str(ex)[:120])); continue
            f, a = analisa(r, d, reescrito); F += f; A += a
            med[r] = {k: d[k] for k in ('secs', 'rot', 'h2', 'ital')} | {'numer': len(d['numer']), 'trios': len(d['trios'])}
        await b.close()
    return rotas, F, A, med


def agrupa(L):
    g = collections.OrderedDict()
    for a in L:
        k = (a['t'], re.sub(r'\d+', 'N', a['d'])[:60]); x = g.setdefault(k, dict(a, rotas=[])); x['rotas'].append(a['rota'])
    return [f"{x['t']}: {x['d']} | {len(x['rotas'])} página(s), ex. #/{x['rotas'][0]}" for x in g.values()]


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    so = a[a.index('--so') + 1].split(',') if '--so' in a else None
    rotas, F, A, med = asyncio.run(roda(os.path.abspath(a[0]), so, '--reescrito' in a))
    R = dict(paginas=len(rotas), falhas=agrupa(F), avisos=agrupa(A), total=len(F), por_tipo=dict(collections.Counter(x['t'] for x in F)), medidas=med)
    if '--json' in a: json.dump(R, open(a[a.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"cara de IA: {R['paginas']} páginas; {R['total']} falhas em {len(R['falhas'])} grupos {R['por_tipo']}; {len(R['avisos'])} avisos de texto")
    for l in R['falhas'][:40]: print(' - FALHA', l)
    for l in R['avisos'][:25]: print(' - aviso', l)
    sys.exit(1 if F else 0)
