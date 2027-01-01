import re,sys,subprocess,base64,shutil,math,random
import importlib.util
sp=importlib.util.spec_from_file_location('cor','cor.py'); 
src=open('cor.py').read().split("if __name__")[0].replace("ENT,SAI=sys.argv[1:3]",""); exec(src)
def muda(r,g,b):   # so esquenta os pretos e grafites
    if (r,g,b) in FICA or r==g==b: return r,g,b
    L,C,H=lch(r,g,b)
    if L<.42 and C<.02: return rgb(L+.006,.010,78)
    return r,g,b
s=open('ouro.html').read()
P=re.split(r'(data:[\w/+.-]+;(?:charset=[\w-]+;)?base64,[A-Za-z0-9+/=]+)',s); s=''.join(p if i%2 else tx(p) for i,p in enumerate(P))
# linhas: os dois pratos e a trave da balanca, em camadas
def prato(cx,cy,n,a0,pa,d0,pd,k0=0):
    o=''
    for k in range(n):
        a=a0+k*pa; d=d0+k*pd; f=lambda x:('%.0f'%x)
        o+=f'<path pathLength="1" style="--k:{k+k0};--o:{.27-.018*k:.3f}" d="M{f(cx-a)} {f(cy)}C{f(cx-a)} {f(cy+d*.8)} {f(cx-a*.56)} {f(cy+d*1.2)} {f(cx)} {f(cy+d*1.2)}S{f(cx+a)} {f(cy+d*.8)} {f(cx+a)} {f(cy)}C{f(cx+a)} {f(cy-d*.36)} {f(cx+a*.56)} {f(cy-d*.52)} {f(cx)} {f(cy-d*.52)}S{f(cx-a)} {f(cy-d*.36)} {f(cx-a)} {f(cy)}Z"/>'
    return o
def trave(cx,cy,n,w):
    return ''.join(f'<path pathLength="1" style="--k:{k};--o:{.2-.02*k:.3f}" d="M{cx-w} {cy+k*26}Q{cx} {cy-150+k*26} {cx+w} {cy+k*26}"/>' for k in range(n))
def svg(c): return f'<svg aria-hidden="true" class="nv-linhas" preserveAspectRatio="xMidYMid slice" viewBox="0 0 1440 900">{c}</svg>'
def poe(anc,novo,dep=True):
    global s
    assert s.count(anc)==1,(anc,s.count(anc)); s=s.replace(anc,anc+novo if dep else novo+anc)
poe('<section aria-labelledby="nv-qh" class="nv-quem">',svg(prato(150,640,9,110,86,60,46)+trave(720,130,3,900)))
poe('<section class="secao hm-casos cr-mesa" id="casos">',svg(prato(-40,150,8,130,74,70,40)+prato(1490,240,8,130,74,70,40,2)).replace('xMidYMid','xMidYMin'))
poe('<div class="ct-palco">',svg(prato(1060,430,10,150,84,120,62)))
poe('<div class="et-palco">',svg(prato(1260,140,9,120,90,60,44)))
poe('class="secao cr-artigos">',svg(prato(1330,90,9,120,92,60,48)).replace('xMidYMid','xMidYMin')) if s.count('class="secao cr-artigos">')==1 else print('artigos?',re.findall(r'<section[^>]*cr-artigos[^>]*>',s))
poe('<div class="nv-painel">',svg(prato(190,470,7,90,70,50,40)+prato(1250,400,7,90,70,50,40,2)+trave(720,150,3,560)))
# frase
poe('<div class="nv-frase">','<img alt="" decoding="async" loading="lazy" src="https://images.unsplash.com/photo-1589994965851-a8f479c573a9?auto=format&amp;fit=crop&amp;w=1600&amp;q=70" srcset="https://images.unsplash.com/photo-1589994965851-a8f479c573a9?auto=format&amp;fit=crop&amp;w=900&amp;h=1300&amp;crop=focalpoint&amp;fp-x=.6&amp;fp-y=.4&amp;q=68 900w, https://images.unsplash.com/photo-1589994965851-a8f479c573a9?auto=format&amp;fit=crop&amp;w=1600&amp;q=70 1600w" sizes="(max-width:760px) 450px, 100vw"/>')
# riscos: seguem a curva dos pratos
def y(x):
    t=x/1440; return 92-24*math.cos(4*math.pi*t)-22*math.exp(-((t-.5)/.07)**2)
r='';r2=''
for i in range(0,181):
    x=i*8; h=10+46*(0.5-.5*math.cos(4*math.pi*x/1440))*(.72+.28*math.cos(i*.42)); q=f'M{x} {y(x)+3:.1f}V{y(x)-h:.1f}'
    if i%2: r2+=q
    else: r+=q
base='M0 151V'+'L'.join([f'{y(0):.0f}']+[f'{x} {y(x):.1f}' for x in range(0,1441,20)])+'V151Z'
n=0
def tc(m):
    global n; n+=1; return f'<svg aria-hidden="true" class="nv-curva" preserveAspectRatio="xMidYMax slice" viewBox="0 0 1440 150"><path class="r" d="{r}"/><path class="r r2" d="{r2}"/><path class="b" d="{base}"/></svg>'
s=re.sub(r'<svg aria-hidden="true" class="nv-curva".*?</svg>',tc,s,flags=re.S); print('trocas',n)
# css
css=open('fundo.css').read()
C=s[s.index('<style'):s.index('</style>')]; C=re.sub(r'/\*.*?\*/','',C,flags=re.S)
gr=[]
for m in re.finditer(r'([^{}@]+)\{([^{}]*)\}',C):
    if 'mt-bilhete' not in m.group(1) and re.search(r'(linear-gradient\((?:[\w.]+,)?\s*rgba\([^)]*\) 1px, ?transparent 1px|radial-gradient\(rgba\([^)]*\) 1px)',m.group(2)): gr.append(m.group(1).strip())
print(gr)
css=css.replace('@@GRADE@@',','.join(gr)+'{background-image:none!important}' if gr else '')
i=s.index('</style>'); s=s[:i]+css+s[i:]
js="$$('.nv-assina,.nv-arco').forEach(e => io.observe(e));"
assert js in s
s=s.replace(js,js+"""
  const io3 = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('vis'); io3.unobserve(e.target); } }), { threshold: .12 });
  const mod = $('.cr-artigos .nv-linhas'); if (mod) $$('.p-topo').forEach(t => t.prepend(mod.cloneNode(true)));
  $$('.nv-linhas,.nv-curva').forEach(e => io3.observe(e));""")
a="const ps = $$('span', f);"; assert a in s
s=s.replace(a,a+" const im = $('img', f); if (im && !RM) tarefas.push(() => { if (innerWidth <= 760) { im.style.removeProperty('--y'); return; } const r = f.getBoundingClientRect(); if (r.top > innerHeight || r.bottom < 0) return; im.style.setProperty('--y', (lim((r.top + r.height / 2 - innerHeight / 2) / innerHeight, -1, 1) * -60).toFixed(1) + 'px'); });")
open('fundo.html','w').write(s)
