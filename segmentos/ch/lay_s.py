# layout novo (31/dez/2026) — uso: python3 lay.py entrada.html saida.html
import re,sys,json,os,importlib.util,html as H
sp=importlib.util.spec_from_file_location('d',f"/home/claude/seg/dados/{os.environ['SEG']}.py"); d=importlib.util.module_from_spec(sp); sp.loader.exec_module(d); SG=d.SEG
from bs4 import BeautifulSoup
h=open(sys.argv[1]).read(); L=json.load(open('/home/claude/seg/ch/fo.json'))
def troca(a,b,n=1):
    global h
    c=h.count(a); assert c==n,(c,a[:90]); h=h.replace(a,b)
def U(i,w,x=''): return f'https://images.unsplash.com/{L[i] if isinstance(i,int) else i}?auto=format&amp;fit=crop&amp;w={w}{x}&amp;q=70'
def fim_de(tag,i):
    n=0
    for m in re.finditer(rf'<(/?){tag}\b[^>]*>',h[i:]):
        n+= -1 if m[1] else 1
        if n==0:return i+m.end()
def pega(ini,tag='section',de=0):
    i=h.index(ini,de); return i,fim_de(tag,i)
def pagina(r):
    i=re.search(rf'<section class="pg"[^>]*data-rota="{re.escape(r)}"',h).start(); return i,fim_de('section',i)
SVG=lambda n:f'<svg aria-hidden="true"><use href="#{n}"></use></svg>'

# capa e quem atende: painel da logo em relevo
i=h.index('<div class="nv-cena">'); j=h.index('<figure class="cc-ret">',i); h=h[:j]+'<div aria-hidden="true" class="lx-selo"></div>'+h[j:]
i=h.index('<div class="nv-qf">'); j=h.index('<img alt="" class="cr-ret"',i); h=h[:j]+'<div aria-hidden="true" class="lx-selo"></div>'+h[j:]

# áreas: portas
i,f=pega('<section aria-label="Áreas de atuação" class="cr-terr">'); s=BeautifulSoup(h[i:f],'html.parser')
ps=[]
for k,a in enumerate(s.select('.ct-p')):
    nome=a.h3.get_text(strip=True); ims=a.select_one('img')['src'].split('?')[0]
    chips=''.join(f'<a href="{x["href"]}">{x.get_text(strip=True)}</a>' for x in a.select('.chips a')); bt=a.select_one('a.btn')
    ps.append(f'<article class="lx-p{" on" if k==0 else ""}" style="--k:{k}"><img alt="" decoding="async" loading="lazy" src="{ims}?auto=format&amp;fit=crop&amp;w=1200&amp;q=70"/>'
      f'<button aria-controls="lx-d{k}" aria-expanded="{"true" if k==0 else "false"}" class="lx-abre" type="button"><span>{nome}</span>{SVG("i-mais")}</button>'
      f'<div class="lx-d" id="lx-d{k}"><div><h3>{nome}</h3><p>{a.p.get_text(strip=True)}</p><div class="chips">{chips}</div><a class="btn btn-ouro" href="{bt["href"]}">{SVG("i-seta")}{bt.get_text(strip=True)}</a></div></div></article>')
h2=re.sub(r'\s+',' ',s.h2.get_text(' ',strip=True)).replace(' ,',',')
h=h[:i]+f'<section aria-labelledby="lx-ah" class="lx-areas"><div class="wrap lx-acab"><h2 id="lx-ah">{h2}</h2><p>Escolha a área para ver os assuntos.</p></div><div class="lx-portas" style="--n:{len(ps)}">'+''.join(ps)+'</div></section>'+h[f:]

# chamada final da página inicial
i,f=pega('<section aria-labelledby="nv-fh" class="nv-final">'); t=h[i:f]
t2=re.sub(r'<img alt="" class="f"[^>]*>',f'<img alt="" class="f" decoding="async" loading="lazy" src="{U(81,1800)}"/>',t); assert t!=t2; h=h[:i]+t2+h[f:]

# chamada das páginas internas: foto da área
_ap=h[pagina(SG['slug'])[0]:pagina(SG['slug'])[1]]; ch={SG['key']:SG.get('foto') or re.search(r'images\.unsplash\.com/(photo-[0-9a-f]+-[0-9a-f]+)',_ap)[1]}; esp={'o-escritorio':81,'conteudos':75,'atendimento-juridico-online':119}
for m in reversed(list(re.finditer(r'<section class="secao chamada cr-ch"[^>]*>',h))):
    a=h.rindex('<section class="pg"',0,m.start()); cab=h[a:h.index('>',a)]
    r=re.search(r'data-rota="([^"]*)"',cab)[1]; ar=re.search(r'data-area="(\w+)"',cab)
    k=esp.get(r) or (ch[ar[1]] if ar else 48)
    h=h[:m.end()]+f'<img alt="" aria-hidden="true" class="lx-chf" decoding="async" loading="lazy" src="{U(k,1500)}"/>'+h[m.end():]

# áreas: ordem das partes e prazo do tributário
def mexe(rota,fn):
    global h
    i,f=pagina(rota); t=h[i:f]; n=fn(t); assert n!=t; h=h[:i]+n+h[f:]
def corta(t,idd):
    k=t.index(f'id="{idd}"'); a=t.rindex('<section',0,k); n=0
    for m in re.finditer(r'<(/?)section\b[^>]*>',t[a:]):
        n+= -1 if m[1] else 1
        if n==0: return t[:a]+t[a+m.end():],t[a:a+m.end()]
def depois(t,idd,bloco):
    k=t.index(f'id="{idd}"'); a=t.rindex('<section',0,k); n=0
    for m in re.finditer(r'<(/?)section\b[^>]*>',t[a:]):
        n+= -1 if m[1] else 1
        if n==0: return t[:a+m.end()]+bloco+t[a+m.end():]
def nav(t,ordem):
    m=re.search(r'(<div class="sn-in">)(.*?)(</div>)',t,re.S); bs=dict((re.search(r'data-alvo="([a-z]+)-',b)[1],b) for b in re.findall(r'<button.*?</button>',m[2],re.S))
    assert set(ordem)==set(bs),(ordem,list(bs)); return t[:m.start(2)]+''.join(bs[o] for o in ordem)+t[m.end(2):]
def trib(t):
    wa=re.search(r'<section class="secao chamada cr-ch".*?(<a class="btn btn-ouro" href="[^"]*")',t,re.S)[1].replace('btn-ouro','btn-linha')
    p=f'''<section aria-label="Prazo geral" class="secao lx-prazo" id="prazo-direito-tributario"><div class="wrap"><p class="lx-num" aria-hidden="true">5<small>anos</small></p><div><h2>Prazo de 5 anos para pedir de volta imposto pago a mais</h2><p>O prazo costuma ser contado de cada pagamento. O que passou dele, em regra, não entra mais no pedido.</p><small>Código Tributário Nacional, art. 168, I</small>{wa} rel="noopener" target="_blank">{SVG("i-wa")}Falar sobre o prazo</a></div></div></section>'''
    t=depois(t,'situacoes-direito-tributario',p)
    t=re.sub(r'(<button data-alvo="assuntos-direito-tributario")',r'<button data-alvo="prazo-direito-tributario" type="button">Prazo</button>\1',t,count=1)
    return t
def trab(t):
    t,b=corta(t,'prazo-direito-trabalhista'); t=depois(t,'situacoes-direito-trabalhista',b)
    return nav(t,['situacoes','prazo','assuntos','documentos','duvidas','falar'])
def civ(t):
    t,b=corta(t,'assuntos-direito-civil'); t=depois(t,'documentos-direito-civil',b)
    return nav(t,['situacoes','documentos','assuntos','prazo','duvidas','falar'])
def cons(t):
    m=re.findall(r'<a class="ga-c".*?</a>',t,re.S); assert len(m)==2; c=m[1]
    i,f=pagina('direito-do-consumidor/compras-online-e-golpes-digitais'); q=h[i:f]; de=re.search(r'data-desc="([^"]*)"',q)[1]
    c=c.replace('#/direito-do-consumidor/planos-de-saude-e-seguros','#/direito-do-consumidor/compras-online-e-golpes-digitais')
    c=re.sub(r'(class="ga-h">)[^<]*',r'\1Compras <span class="nq">on-line</span> e golpes ',c); c=re.sub(r'(class="ga-p">)[^<]*',lambda x:x[1]+de,c)
    c=re.sub(r'(<b>)[^<]*(</b><small></small>)',r'\1Compras on-line e golpes\2',c)
    c=re.sub(r'photo-[0-9a-f]+-[0-9a-f]+',L[129],c); c=re.sub(r'alt="[^"]*" class="ft"','alt="Pessoa confere uma encomenda no celular ao lado de caixas" class="ft"',c); c=re.sub(r'data-alt="[^"]*"','data-alt=""',c)
    t=t.replace(m[1],m[1]+c); t=re.sub(r'(<div class="ga-cards) n2',r'\1 n3',t)
    t,b=corta(t,'prazo-direito-do-consumidor'); t=depois(t,'assuntos-direito-do-consumidor',b)
    return nav(t,['situacoes','assuntos','prazo','documentos','duvidas','falar'])
def seg(t):
    sl=SG['slug']
    if f'id="prazo-{sl}"' not in t: return trib(t) if sl=='direito-tributario' else t
    t,b=corta(t,f'prazo-{sl}'); t=depois(t,f'situacoes-{sl}',b)
    m=re.search(r'(<div class="sn-in">)(.*?)(</div>)',t,re.S); bs=dict((re.search(r'data-alvo="([a-z]+)-',x)[1],x) for x in re.findall(r'<button.*?</button>',m[2],re.S))
    ordem=[o for o in ['situacoes','prazo','assuntos','documentos','duvidas','falar'] if o in bs]; assert set(ordem)==set(bs),(ordem,list(bs))
    return t[:m.start(2)]+''.join(bs[o] for o in ordem)+t[m.end(2):]
mexe(SG['slug'],seg)

# o escritório
def esc(t):
    j=t.index('<figure class="es-ret es-foto">'); a=t.index('<div class="es-fundo">') if '<div class="es-fundo">' in t else t.index('class="es-fundo"'); a=t.rindex('<div',0,a+5)
    t=t[:a]+f'<img alt="" aria-hidden="true" class="lx-esf" decoding="async" src="{U(5,1700)}"/>'+t[a:]
    fs=iter([50,69,49,63]); t,n=re.subn(r'<span class="cp-f">',lambda m:f'<span class="cp-f"><img alt="" decoding="async" loading="lazy" src="{U(next(fs),700)}"/>',t); assert n==4,n
    return t
mexe('o-escritorio',esc)

# etapa 3: foto de documentos no lugar das iniciais
i=h.index('<article class="et-c" style="--k:2">'); j=h.index('<img',i); h=h[:j]+f'<img alt="" class="lx-doc" decoding="async" loading="lazy" src="{U(48,1700)}"/>'+h[j:]
def cont(t):
    k=t.index('cr-canais'); m=[x for x in re.finditer(r'<a class="cn".*?</a>',t[k:],re.S)][2]
    n=m[0].replace('<img',f'<img alt="" class="lx-doc" decoding="async" loading="lazy" src="{U(43,900)}"/><img',1).replace('ou on-line</b>','ou <span class="nq">on-line</span></b>'); return t[:k]+t[k:].replace(m[0],n,1)
if 'data:image' in re.findall(r'<a class="cn".*?</a>',h[pagina('contato')[0]:pagina('contato')[1]],re.S)[2]: mexe('contato',cont); print('contato trocado')
# movimento da capa: a foto já nasce do lado direito e vira o painel de quem atende
troca("W = 480, tp = 98, bx = 44;","W = Math.round(vw * .42), i0 = vw * .44;")
troca("dir = Math.max(g, (vw - 1240) / 2)","dir = 0")
troca("const v = { it: q * tp, ir: q * dir, ib: q * bx, il: q * (vw - dir - W), rr: q * 34 };","const v = { it: 0, ir: 0, ib: 0, il: i0 + q * (vw - W - i0), rr: 0 };")
troca("const PULA = '.nv-painel,","const PULA = '.lx-chf,.lx-portas,.cr-ch>.wrap,.nv-painel,")
# mosaico das situações
troca("lista.classList.toggle('nv-3', n === 3); lista.scrollTo","lista.classList.toggle('nv-3', n === 3); window.lxMosaico && lxMosaico(lista); lista.scrollTo")

css=open('/home/claude/seg/ch/lay.css').read(); js=open('/home/claude/seg/ch/lay.js').read()
k=h.index('</head>') if '</head>' in h else h.index('<body'); h=h[:k]+'<style id="layout-3112">'+css+'</style>'+h[k:]
k=h.rindex('</body>'); h=h[:k]+'<script>'+js+'</script>'+h[k:]
open(sys.argv[2],'w').write(h); print(len(h),len(re.findall(r'data:image/(?:webp|jpeg|png);base64',h)))
