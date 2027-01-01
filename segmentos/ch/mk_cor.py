# mk_cor.py — gera cor_s.py (etapa "cores e páginas novas" para segmento) a partir do cor.py do modelo geral
L=open('cor.py').read().split('\n'); L=[None]+L   # 1-indexado
def st(n,ini): assert L[n].startswith(ini),(n,L[n][:60])
def rep(n,a,b): assert a in L[n],(n,a); L[n]=L[n].replace(a,b)
st(5,'sys.path.insert'); L[5]='''import os,importlib.util,unicodedata
_sp=importlib.util.spec_from_file_location('d',f"/home/claude/seg/dados/{os.environ['SEG']}.py"); _d=importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_d)
SG=_d.SEG; PROB=_d.PROB; ART=_d.ART; TERR=_d.TERR; C='Congonhinhas'; EMP=None
_sit=None\ndef _ft(v):\n    global _sit\n    if isinstance(v,str) and v.startswith('sit:'):\n        if _sit is None: _sit=re.findall(r'data-foto=\"https://images\\.unsplash\\.com/(photo-[0-9a-f]+-[0-9a-f]+)',h[h.index('data-rota=\"\" data-title'):])\n        return _sit[int(v[4:])]\n    return v\nfor _p in PROB: _p.setdefault('ar',SG['key'])
for _x in ART: _x.setdefault('ar',SG['key']); _x.setdefault('tag',SG['curto'])'''
st(31,'AREA='); L[31]="AREA={SG['key']:(SG['nome'],SG['slug'],SG['curto'])}"+"\nfor _p in PROB: _p['foto']=_ft(_p['foto'])\nfor _x in ART: _x['foto']=_ft(_x['foto'])"
st(76,'for ar,rs in'); L[76]="""for ar,rs in ((SG['key'],[r for r in re.findall(r'<section class="pg"[^>]*data-rota="([^"]*)"',h) if r.startswith(SG['slug']+'/')]),):"""
st(79,"        for p in s.select('.ab-p'):"); L[79]="        for _k,p in enumerate(s.select('.ab-p')):"
rep(81,"DOC.append(dict(ar=ar,r=r,","DOC.append(dict(ar=ar,r=r,k=_k,")
st(84,'for d in _ir:'); st(87,'DOC[DOC.index(_ir[0])]')
L[87]="if _ir: "+L[87].replace("ar='trib'","ar=SG['key'],k=0")
st(99,"    A=AREA[p['ar']]"); L[99]="    A=AREA[p['ar']]"
st(100,"    it=PIX"); L[100]="    it=p['docs'] if p.get('docs') else (PIX if p.get('aba')=='Golpes' else NEG if p.get('aba')=='Negativação' else acha(p['aba'])['it'])"
st(101,"    if p['nome'] in"); L[101]="    _pr=bool(p.get('docs')) or p['nome'] in ('Golpe do Pix','Nome negativado')\n    if _pr: DOC.insert(0,dict(ar=p['ar'],r=p['r'],t=p['nome'],it=it,un=p.get('porta',0)))"
st(102,"    p['doc']='doc-'"); i=L[102].index("; n=p['assunto']")
L[102]="    p['doc']='doc-'+slug(p['nome'] if _pr else acha(p['aba'])['t']); n=p['assunto']; art=p.get('art') or {'divórcio':'o','inventário':'o','nome negativado':'o','golpe do Pix':'o','pensão alimentícia':'a','rescisão':'a','horas extras':'as'}[n]"
st(108,'# ---------- para empresas'); st(116,'# ---------- primeira consulta')
for n in range(109,116): L[n]=''
st(133,'ORD='); L[133]='''ORD=list(AREA)
# segmento: as quatro frentes da página inicial (portas) com as abas de cada uma
_hm=h[pagina('')[0]:pagina('')[1]]; UN=[]
_tabs={}
for _r in re.findall(r'<section class="pg"[^>]*data-rota="([^"]*)"',h):
    if _r.startswith(SG['slug']+'/'):
        _i,_e=pagina(_r); _tabs[_r]=[x.get_text(strip=True) for x in BeautifulSoup(h[_i:_e],'html.parser').select('.ab-p h3')]
for _k,_m in enumerate(re.finditer(r'<article class="lx-p.*?</article>',_hm,re.S)):
    _t=_m[0]; _lk=[]
    for _x in TERR[_k]:
        _r=SG['slug']+'/'+_x[0]
        if _r not in _tabs: _lk.append((_r,_x[2] if len(_x)>2 else _x[0],None)); continue
        _lk.append((_r,(_x[2] if len(_x)>2 else _tabs[_r][_x[1]]) if _x[1] is not None else _x[2],_x[1]))
    UN.append(dict(nome=re.search(r'<h3>(.*?)</h3>',_t)[1],txt=re.search(r'</h3><p>(.*?)</p>',_t,re.S)[1],foto=re.search(r'images\\.unsplash\\.com/(photo-[0-9a-f]+-[0-9a-f]+)',_t)[1],lk=_lk,r=_lk[0][0] if _lk else SG['slug'],pr=[(p['r'],p['nome']) for p in PROB if p.get('porta',0)==_k]))
assert len(UN)==4,len(UN)
def un_de(d):
    if 'un' in d: return d['un']
    for _k,_x in enumerate(TERR):
        if any(SG['slug']+'/'+y[0]==d['r'] and y[1]==d.get('k') for y in _x): return _k
    for _k,_x in enumerate(TERR):
        if any(SG['slug']+'/'+y[0]==d['r'] for y in _x): return _k
    return 0
def lks(u,li=True,seta=True):
    o=''
    for r,n in u['pr']: o+=(f'<li><a href="#/{r}">{n}{ic("seta") if seta else ""}</a></li>' if li else f'<a href="#/{r}">{n}</a>')
    for r,n,k in u['lk']:
        a=f' data-aba="{k}"' if k else ''
        o+=(f'<li><a{a} href="#/{r}">{n}{ic("seta") if seta else ""}</a></li>' if li else f'<a{a} href="#/{r}">{n}</a>')
    return o
_nomes=', '.join(u['nome'].lower() for u in UN[:-1])+' e '+UN[-1]['nome'].lower()'''
rep(134,"'Quatro áreas, com os assuntos de cada uma. Se o nome da lei não diz nada para você, comece pela sua situação.'","f'{SG[\"nome\"]} em quatro frentes, com os assuntos de cada uma. Se o nome da lei não diz nada para você, comece pela sua situação.'")
st(135,"c+='<section class=\"cx-ar\">'")
L[135]='''c+='<section class="cx-ar">'+''.join(f'<article class="{["tom-azul","","tom-azul",""][k]}"><figure>{img(u["foto"],1300)}</figure><div class="cx-at" data-r=""><h2><a href="#/{u["r"]}">{u["nome"]}</a></h2><p>{u["txt"]}</p><ul>{lks(u)}</ul><a class="btn btn-linha" href="#/{SG["slug"]}">Ver {SG["nome"]}</a></div></article>' for k,u in enumerate(UN))+'</section>\''''
st(137,'D2=f'); L[137]="D2=f'Áreas de atuação do escritório em {C}: {SG[\"nome\"]}, com {_nomes}. Atendimento presencial e on-line.'"
rep(138,"s='Tributário, Consumidor, Civil e Trabalhista.'","s=(SG['nome']+': '+_nomes+'.')[:118]")
rep(138,"x='areas atuacao tributario consumidor civil trabalhista'","x='areas atuacao '+unicodedata.normalize('NFKD',(SG['nome']+' '+_nomes).lower()).encode('ascii','ignore').decode()")
st(141,'cards=lambda a:'); rep(141,'data-a="{a}"','data-a="u{a}"'); rep(141,"for d in DOC if d['ar']==a)","for d in DOC if un_de(d)==a)")
st(143,"c+=f'<section class=\"secao cx-dls\"")
rep(143,"''.join(f'<button aria-pressed=\"false\" data-f=\"{a}\" type=\"button\">{AREA[a][2]}</button>' for a in ORD)","''.join(f'<button aria-pressed=\"false\" data-f=\"u{k}\" type=\"button\">{SG[\"frentes\"][k]}</button>' for k,u in enumerate(UN) if cards(k))")
rep(143,"''.join(f'<div class=\"cx-dgr\" data-a=\"{a}\"><h2>{AREA[a][0]}</h2><div class=\"cx-dcs\">{cards(a)}</div></div>' for a in ORD)","''.join(f'<div class=\"cx-dgr\" data-a=\"u{k}\"><h2>{u[\"nome\"]}</h2><div class=\"cx-dcs\">{cards(k)}</div></div>' for k,u in enumerate(UN) if cards(k))")
st(145,'D3=f'); L[145]="_tm=[d['t'][0].lower()+d['t'][1:] if not d['t'][:3].isupper() else d['t'] for d in DOC][:6]; D3=f'Lista de documentos para {\", \".join(_tm[:-1])} e {_tm[-1]}. Marque o que já tem. Advogado em {C} e on-line.'"
st(148,"mi,me=pagina('conteudos/divorcio-pensao-e-inventario')"); L[148]="""mi,me=pagina(next(r for r in re.findall(r'<section class="pg"[^>]*data-rota="([^"]*)"',h) if r.startswith('conteudos/'))); mod=h[mi:me]"""
st(150,"cardsA='';ci,ce=pagina('conteudos')"); L[150]+="\n_ass=re.search(r'data-ass=\"([^\"]*)\"',CM)[1]\nfor _x in ART: _x.setdefault('ass',_ass)"
st(174,"for a1,b1 in (('Todos <span>6'")
L[174]='''def _conta(m):
    f=re.search(r'data-f="([^"]*)"',m[0]) or re.search(r'data-ass="([^"]*)"',m[0]); v=f[1] if f else ''
    n=len(re.findall(r'<a class="art-c2"',t)) if v in('','todos','*') else len(re.findall(r'<a class="art-c2"[^>]*data-ass="%s"'%re.escape(v),t))
    return re.sub(r'(<span>)\\d+(</span>)',lambda x:x[1]+str(n)+x[2],m[0])
_b0=t; t=re.sub(r'<button[^>]*>[^<]*<span>\\d+</span></button>',_conta,t); print('contagem dos artigos',re.findall(r'>([^<>]*)<span>(\\d+)</span></button>',t))'''
st(182,"    u='direito-trabalhista/rescisao'"); L[182]="    _rp=[x['r'] for x in PROB]; u='direito-trabalhista/rescisao' if 'rescisao' in p and 'direito-trabalhista/rescisao' in _rp else 'direito-trabalhista/horas-extras' if 'horas' in p and 'direito-trabalhista/horas-extras' in _rp else 'documentos'"
st(231,"col=''.join"); L[231]='''col=''.join(f'<div class="mg-c"><a class="mg-f" href="#/{u["r"]}"><img alt="" decoding="async" loading="lazy" src="{foto(u["foto"],500)}"/><b>{u["nome"]}</b></a><ul>{lks(u,seta=False)}</ul></div>' for u in UN)'''
st(232,"gr="); L[230]+="\nh=re.sub(r'(<p[^>]*>)[^<]*dão resultados aproximados[^<]*(</p>)',lambda m:m[1]+'A lista de documentos é um ponto de partida, por assunto. Cada caso pode pedir outros papéis, que o advogado indica depois da conversa.'+m[2],h)"; L[232]="gr=SG['slug']+' '+SG['slug']+'-em-congonhinhas'+(' tributario-pessoa-fisica tributario-pessoa-juridica' if SG['slug']=='direito-tributario' else '')"
rep(233,'<li><a class="nav-l" data-grupo="-" data-rota="para-empresas" href="#/para-empresas">Para empresas</a></li>','')
rep(236,'<a class="pm-l" data-rota-l="para-empresas" href="#/para-empresas">{ic("empresa")}Para empresas</a>','')
st(239,'for a in AREA:'); L[239]=L[240]=''
L[241]='''# menu do celular: as quatro frentes, cada uma com os seus assuntos
_i=h.index('<div class="pm-areas">'); _j=h.index('</div>',_i); _bt=h[_i:_j]; _sv=re.findall(r'<svg.*?</svg>',_bt,re.S); assert len(_sv)==2
_pi={p['nome']:p.get('ico','doc') for p in PROB}
h=h[:_i]+'<div class="pm-areas">'+''.join(f'<button aria-controls="pm-n2-u{k}" aria-expanded="false" class="pm-a" data-n2="u{k}" type="button">\\n<img alt="" class="pm-foto" decoding="async" loading="lazy" src="{foto(u["foto"],500)}"/><span aria-hidden="true" class="pm-veu"></span>{_sv[0]}<span>{u["nome"]}<small>{len(u["pr"])+len(u["lk"])} assunto{"s" if len(u["pr"])+len(u["lk"])!=1 else ""}</small></span>{_sv[1]}</button>' for k,u in enumerate(UN))+h[_j:]
_i=h.index('<div class="pm-n2"'); _j=fim_de('div',_i); _p=h[_i:_j]; _vo=re.search(r'<button class="pm-volta".*?</button>',_p,re.S)[0]; _t=re.search(r'<a class="pm-n2-t".*?</a>',_p,re.S)[0]; _ic=re.search(r'<ul class="pm-n2-l"><li><a [^>]*>(<svg.*?</svg>)',_p,re.S)[1]
def _li(u):
    o=''.join(f'<li><a href="#/{r}">{ic(_pi.get(n,"doc"))}<span>{n}</span></a></li>' for r,n in u['pr'])
    for r,n,k in u['lk']: o+=f'<li><a{(chr(32)+"data-aba="+chr(34)+str(k)+chr(34)) if k else ""} href="#/{r}">{_ic}<span>{n}</span></a></li>'
    return o
h=h[:_i]+''.join(f'<div class="pm-n2" data-h="u{k}" hidden="" id="pm-n2-u{k}">{_vo}\\n{re.sub(r"<b>.*?</b>","<b>"+u["nome"]+"</b>",_t)}\\n<ul class="pm-n2-l">{_li(u)}</ul></div>' for k,u in enumerate(UN))+h[_j:]'''
rep(243,'<li><a href="#/para-empresas">Para empresas</a></li>','')
st(244,'def portas(m):'); st(249,'    return s')
for n in range(245,249): L[n]=''
L[245]='''    s=m[0]; k=[-1]
    def um_(x): k[0]+=1; return x[1]+lks(UN[k[0]],li=False)+x[3]
    s,n=re.subn(r'(<div class="chips">)(.*?)(</div>)',um_,s,flags=re.S); assert n==4,n
    k[0]=-1
    def bt_(x): k[0]+=1; return x[1]+UN[k[0]]['r']+x[2]+'Ver este assunto'+x[4]
    s,n=re.subn(r'(<a class="btn btn-ouro" href="#/)[^"]*(">(?:<svg.*?</svg>)?)([^<]*)(</a>)',bt_,s,flags=re.S); assert n==4,n'''
_o='\n'.join(L[1:]); _n=_o.count("L[x['foto']]"); assert _n>=1; _o=_o.replace("L[x['foto']]","(L[x['foto']] if isinstance(x['foto'],int) else x['foto'])")
open('cor_s.py','w').write(_o)
