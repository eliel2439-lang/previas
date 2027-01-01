import re,sys,json
h=open(sys.argv[1]).read()
def troca(a,b,n=1,s=None):
    global h
    c=h.count(a); assert c>=1 and (n is None or c==n),(a[:80],c); h=h.replace(a,b)
# ---------- 1 · sai "para você / para sua empresa" ----------
i=h.index('<div aria-label="Para quem é o atendimento" class="nv-cam"'); j=h.index('<ol class="hc-lista">',i); h=h[:i]+h[j:]
i=h.index('id="casos"'); j=h.index('</ol>',i); L=h[i:j]
L,n=re.subn(r'<li data-p="e".*?</li>','',L,flags=re.S); assert n==2
k=[-1]
def num(m): k[0]+=1; return f'--i:{k[0]}'
L=re.sub(r' data-p="\w"| class="nv-off"','',L); L=re.sub(r'(?<=<li style=")--i:\d+',num,L); h=h[:i]+L+h[j:]; print('situações',k[0]+1)
# página
i=h.index('<section class="pg" data-desc="Assessoria jurídica para empresas em'); j=h.index('<section class="pg"',i+20); assert 'data-rota="para-empresas"' in h[i:i+500]; h=h[:i]+h[j:]
troca('<li><a class="nav-l" data-grupo="-" data-rota="para-empresas" href="#/para-empresas">Para empresas</a></li>','')
h,n=re.subn(r'<a class="pm-l" data-rota-l="para-empresas".*?</a>','',h,flags=re.S); assert n==1
troca('<li><a href="#/para-empresas">Para empresas</a></li>','')
troca('>Para quem trabalha</a><a href="#/direito-trabalhista/defesa-de-empresas-e-compliance">Para empresas</a>','>Verbas e horas extras</a><a href="#/direito-trabalhista/defesa-de-empresas-e-compliance">Defesa em ações</a>')
i=h.rfind('<script',0,h.index('"redir":{')); a=h.index('>',i)+1; b=h.index('</script>',a); D=json.loads(h[a:b])
D['redir']['para-empresas']=['areas-de-atuacao',None,None]; D['ld'].pop('para-empresas',None)
D['busca']=[x for x in D['busca'] if x.get('u')!='para-empresas']
for ch,v in D.items():
    if isinstance(v,dict) and ch!='redir': v.pop('para-empresas',None)
novo=json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'); h=h[:a]+novo+h[b:]
print('sobras',[h[m.start()-70:m.start()+40] for m in re.finditer(r'#/para-empresas|"u":"para-empresas',h)])
# documentos da área trabalhista: uma lista só
i=h.index('id="documentos-direito-trabalhista"'); j=h.index('</section>',i); S=h[i:j]
S,n=re.subn(r'<div aria-label="Assunto" class="dc-abas" role="group">.*?</div>','',S,flags=re.S); S,m=re.subn(r'<ul class="dc-l" data-g="empresa".*?</ul>','',S,flags=re.S); assert (n,m)==(1,1); h=h[:i]+S+h[j:]
# ---------- 2 · o creme vira couro ----------
C={'#16120C':'#F7F1E4','#171410':'#F7F1E4','#37342F':'#EADFCB','#5F5748':'#D3C4A6','#7A560C':'#EBCB8C','#FFFDF8':'#52402A','#9A6E14':'#EBCB8C','#8A6112':'#EBCB8C','#6A4908':'#E9CD94','#B07F1F':'#FBEFD3','#5E430B':'#D8B36C','rgba(122,86,12,':'rgba(240,212,155,','rgba(154,110,20,':'rgba(240,212,155,','rgba(60,40,0,.55)':'rgba(0,0,0,.6)','color-scheme:light':'color-scheme:dark'}
def regra(m):
    if not re.search(r'nv-claro|\.cr-artigos|cr-pza|tom-creme|lx-prazo',m[1]): return m[0]
    c=m[2]
    for x,y in C.items(): c=c.replace(x,y)
    return m[1]+'{'+c+'}'
def folha(m): return m[1]+re.sub(r'([^{}]+)\{([^{}]*)\}',regra,m[2])+m[3]
h=re.sub(r'(<style[^>]*>)(.*?)(</style>)',folha,h,flags=re.S)
h,n=re.subn(r'--creme:#F3EDE0','--creme:#41321F',h); h,m=re.subn(r'--nv-c:\s*#F3EDE0','--nv-c:#41321F',h); print('creme',n,m,'resto',h.count('#F3EDE0'))
# mapa medido deitado saia pequeno e com a letra torta: no celular mede o tamanho real e fica de frente
troca("const mede = () => { const r = svg.getBoundingClientRect(); if (r.width)","const mede = () => { const r = innerWidth <= 980 ? { width: d3.offsetWidth, height: d3.offsetHeight } : svg.getBoundingClientRect(); if (r.width)")
troca("if (!W || W < 2) mede();\n      const t = tDe();","const arA = ar; if (!W || W < 2 || innerWidth <= 980) mede(); if (Math.abs(arA - ar) > .01) tUlt = -1;\n      const t = tDe();")
troca("const cx = lerp(a.cx, b.cx, k), cy","const cx = lerp(a.cx, b.cx, k) + (innerWidth <= 760 ? w * .07 * (1 - t) : 0), cy")
troca("lerp(15, 19, t) * u","lerp(15, innerWidth <= 760 ? 16 : 19, t) * u")
# nomes das cidades vizinhas: cada um procura um lado livre (vale para qualquer cliente)
troca("const fs = innerWidth <= 760 ? 11 : 12.5;","""const fs = innerWidth <= 760 ? 11 : 12.5;
      if (innerWidth <= 760 && poe._W !== W + ar) { poe._W = W + ar; {
        const e = b.w / W, px = (x, y) => [(x - (b.cx - b.w / 2)) / e, (y - (b.cy - b.h / 2)) / e], H = b.h / e, [mx, my] = px(M.x, M.y), cx0 = [[mx + 8, my - 26, mt.textContent.length * 9 + 6, 24], [mx - 9, my - 9, 18, 18], ...cids.map(o => { const q = px(o.c.x, o.c.y); return [q[0] - 6, q[1] - 6, 12, 12]; })];
        cids.forEach(o => { const [x, y] = px(o.c.x, o.c.y), n = o.t.textContent.length * 5.8; let m = null;
          [[1, 0], [-1, 0], [0, -1], [0, 1], [1, 1], [-1, 1], [1, -1], [-1, -1]].forEach(l => { const r = [l[0] > 0 ? x + 8 : l[0] < 0 ? x - 8 - n : x - n / 2, y + (l[1] ? l[1] * 13 : 4) - 10, n, 13];
            let k = Math.max(0, 4 - r[0]) * 40 + Math.max(0, r[0] + n + 4 - W) * 40 + Math.max(0, 2 - r[1]) * 40; cx0.forEach(c => { k += Math.max(0, Math.min(r[0] + r[2], c[0] + c[2]) - Math.max(r[0], c[0])) * Math.max(0, Math.min(r[1] + r[3], c[1] + c[3]) - Math.max(r[1], c[1])); });
            if (!m || k < m.k) m = { k, l, r }; });
          o.l = m.l; o.t.setAttribute('text-anchor', m.l[0] < 0 ? 'end' : m.l[0] > 0 ? 'start' : 'middle'); cx0.push(m.r); }); } }""")
troca("lerp(cel ? 34 : 46, cel ? 14 : 26, t)","lerp(cel ? 0 : 46, cel ? 0 : 26, t)")
troca("lerp(cel ? -4 : -8, 0, t)","lerp(cel ? 0 : -8, 0, t)")
troca(".cr-mapa.toque .mp-svg .cap-t{display:initial;font-size:21px}",".cr-mapa.toque .mp-svg .cap-t{display:initial}")
troca("(o.e ? -9 : 9) * u","(o.e ? -8 : 8) * u")
# ---------- 3 · fotos: só baixa a da página aberta ----------
b=h.index('<body'); cab,cor=h[:b],h[b:]; q=[0]
def im(m):
    t=m[0]
    if 'unsplash' not in t or 'loading=' in t or 'srcset' in t: return t
    q[0]+=1; u=re.search(r'src="([^"]*)"',t)[1]; p=re.sub(r'w=\d+','w=960',u)
    return t.replace('<img ','<img loading="lazy" ').replace(f'src="{u}"',f'src="{u}" srcset="{p} 960w, {u} 1800w" sizes="(max-width:760px) 300px, 100vw"')
cor=re.sub(r'<img [^>]*>',im,cor); h=cab+cor; print('fotos que só baixam na hora',q[0])
h=h.replace('</head>',"<script>if(/^#\\/./.test(location.hash))document.documentElement.classList.add('mel-esp')</script></head>",1)
# ---------- 4 · atalhos nas páginas de assunto ----------
N=0
def pag(m):
    global N
    p=m[0]; r=re.search(r'data-rota="([^"]*)"',p)[1]
    if 'cx-sit' not in p or 'cx-topo' not in p: return p
    s=r.replace('/','-'); bt=''
    for c,t in (('cx-sit','Situações'),('cx-fatos','O que diz a lei'),('cx-passos','Passo a passo'),('cx-docs','Documentos'),('cx-faq','Dúvidas')):
        x=re.search(r'<section class="secao[^"]*\b'+c+r'\b[^"]*"([^>]*)>',p)
        if not x: continue
        d=re.search(r'id="([^"]*)"',x[1]); idd=d[1] if d else f'{c}-{s}'
        if not d: p=p.replace(x[0],x[0][:-1]+f' id="{idd}">',1)
        bt+=f'<button data-alvo="{idd}" type="button">{t}</button>'
    k=p.index('</section>',p.index('cx-topo'))+10; N+=1
    return p[:k]+f'<nav aria-label="Nesta página" class="cr-secnav"><div class="sn-in">{bt}</div></nav>'+p[k:]
h=re.sub(r'<section class="pg".*?(?=<section class="pg"|<footer class="rodape")',pag,h,flags=re.S); print('atalhos em',N)
h=h.replace('</head>','<style id="mel-3112">'+open('mel.css').read()+'</style></head>',1)
k=h.rindex('</body>'); h=h[:k]+'<script>'+open('mel.js').read()+'</script>'+h[k:]
open(sys.argv[2],'w').write(h); print(len(h)//1024,'KB')
