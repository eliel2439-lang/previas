# cores, páginas novas e direcionamento (31/dez/2026) — uso: python3 cor.py entrada.html saida.html
import re,sys,json,html as H,urllib.parse
from bs4 import BeautifulSoup
P=__file__.rsplit('/',1)[0] if '/' in __file__ else '.'
import os,importlib.util,unicodedata
_sp=importlib.util.spec_from_file_location('d',f"/home/claude/seg/dados/{os.environ['SEG']}.py"); _d=importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_d)
SG=_d.SEG; PROB=_d.PROB; ART=_d.ART; TERR=_d.TERR; C='Congonhinhas'; EMP=None
_sit=None
def _ft(v):
    global _sit
    if isinstance(v,str) and v.startswith('sit:'):
        if _sit is None: _sit=re.findall(r'data-foto="https://images\.unsplash\.com/(photo-[0-9a-f]+-[0-9a-f]+)',h[h.index('data-rota="" data-title'):])
        return _sit[int(v[4:])]
    return v
for _p in PROB: _p.setdefault('ar',SG['key'])
for _x in ART: _x.setdefault('ar',SG['key']); _x.setdefault('tag',SG['curto'])
h=open(sys.argv[1]).read(); L=json.load(open(P+'/fo.json')); MARCA='Advocacia Gustavo Molonha'; TEL='5543998495705'
ic=lambda n:f'<svg aria-hidden="true"><use href="#i-{n}"></use></svg>'
def foto(i,w=1200): return f'https://images.unsplash.com/{L[i] if isinstance(i,int) else i}?auto=format&amp;fit=crop&amp;w={w}&amp;q=70'
def img(i,w=1200,alt='',cls='',pri=False): return f'<img alt="{alt}" class="{cls}" decoding="async" {"fetchpriority=\"high\"" if pri else "loading=\"lazy\""} src="{foto(i,w)}"/>'
def wa(m): return f'https://wa.me/{TEL}?text='+urllib.parse.quote(f'Olá! Vim pelo site da {MARCA}.\n\n{m}',safe='')
def bwa(m,t='Falar no WhatsApp',c='btn-ouro'): return f'<a class="btn {c}" href="{wa(m)}" rel="noopener" target="_blank">{ic("wa")}{t}</a>'
def fim_de(tag,i,t=None):
    t=h if t is None else t; n=0
    for m in re.finditer(rf'<(/?){tag}\b[^>]*>',t[i:]):
        n+=-1 if m[1] else 1
        if n==0:return i+m.end()
def pagina(r):
    i=re.search(rf'<section class="pg"[^>]*data-rota="{re.escape(r)}"',h).start(); return i,fim_de('section',i)
def split(a,b=''):
    k=0;o=''
    for w in a.split(): o+=f'<span class="pw"><span class="pi" style="--i:{k}">{w} </span></span> ';k+=1
    if b:
        o+='<span class="dest">'
        for w in b.split(): o+=f'<span class="pw"><span class="pi" style="--i:{k}">{w} </span></span> ';k+=1
        o+='</span>'
    return o
def trilha(*x):
    o='<nav aria-label="Você está em" class="trilha"><a href="#/">Início</a>'
    for t,u in x: o+='<span aria-hidden="true">/</span>'+(f'<a href="#/{u}">{t}</a>' if u else f'<span aria-current="page">{t}</span>')
    return o+'</nav>'
AREA={SG['key']:(SG['nome'],SG['slug'],SG['curto'])}
for _p in PROB: _p['foto']=_ft(_p['foto'])
for _x in ART: _x['foto']=_ft(_x['foto'])
bus=[];ld={};novas=''
PROV={"@type":"LegalService","name":MARCA,"address":{"@type":"PostalAddress","streetAddress":"Avenida São Paulo, 275","addressLocality":"Congonhinhas","addressRegion":"PR","addressCountry":"BR","postalCode":"86320-000"},"telephone":"+55 43 99849-5705"}
SITE='https://gustavomolonha.adv.br/#/'
def dados(r,nome,desc,tipo='LegalService',faq=None,cam=()):
    x={"@context":"https://schema.org","@type":tipo,"name":nome,"description":desc,"provider":PROV}
    if tipo=='Article': x['headline']=nome
    a=[x]
    if faq: a.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":t}} for q,t in faq]})
    c=[('Início','')]+list(cam)+[(nome,r)]
    a.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":k+1,"name":n,"item":SITE+u} for k,(n,u) in enumerate(c)]}); ld[r]=a
def pg(r,tt,desc,corpo,msg,ar=''):
    return f'<section class="pg"{f" data-area=\"{ar}\"" if ar else ""} data-desc="{H.escape(desc)}" data-rota="{r}" data-title="{H.escape(tt)}" data-wa="{H.escape(f"Olá! Vim pelo site da {MARCA}. {msg}")}">{corpo}</section>'
def topo(tr,h1,lead,f,alt,acoes,cls=''):
    return f'<section class="p-topo cx-topo {cls}">{img(f,1800,alt,"cx-f",True)}<div class="wrap">{trilha(*tr)}<h1 class="split">{split(*h1)}</h1><p class="lead" data-r="">{lead}</p><div class="acoes" data-r="">{acoes}</div></div></section>'
def situ(s,idd,tit=('Em que ponto','você está?')):
    li=''.join(f'<article class="cx-i{" on" if k==0 else ""}"><h3><button aria-controls="{idd}-{k}" aria-expanded="{"true" if k==0 else "false"}" type="button"><span>{a}</span>{ic("mais")}</button></h3><div class="cx-r" id="{idd}-{k}"><p>{b}</p>{bwa(c,"Mandar esta situação")}</div></article>' for k,(a,b,c) in enumerate(s))
    return f'<section class="secao tom-azul cx-sit"><div class="wrap"><h2 class="split">{split(*tit)}</h2><div class="cx-g" data-cx="">{li}</div></div></section>'
def fatos(fs,tit):
    return f'<section class="secao cx-fatos"><div class="wrap"><h2 class="split">{split(*tit)}</h2><div class="cx-fs">'+''.join(f'<div class="cx-fa{" txt" if len(n)>3 else ""}" data-r="" style="--d:{k}"><b>{n}<small>{u}</small></b><p>{t}</p><em>{l}</em></div>' for k,(n,u,t,l) in enumerate(fs))+'</div></div></section>'
def passos(ps,tit,extra=''):
    return f'<section class="secao tom-creme cx-passos"><div class="wrap"><h2 class="split">{split(*tit)}</h2><ol>'+''.join(f'<li data-r=""><i>{k+1}</i><div><b>{a}</b><p>{b}</p></div></li>' for k,(a,b) in enumerate(ps))+f'</ol>{extra}</div></section>'
def lista(itens,ass,abre=False):
    li=''.join(f'<li><button aria-pressed="false" type="button">{ic("check")}<span>{x}</span></button></li>' for x in itens); m=f'Quero orientação sobre {ass}.'
    return f'<div class="docs-g" data-wa="Olá! Vim pelo site da {MARCA} e quero orientação sobre {ass}."><div class="dg-cab"><h3 class="dg-h">Documentos para separar</h3><small class="dg-cont">Toque no que você já tem</small></div><ul>{li}</ul><a class="btn-txt dg-wa" href="{wa(m)}" rel="noopener" target="_blank">Enviar a lista do que falta{ic("seta")}</a></div>'
def docs(itens,ass,f,tit,idd='documentos'):
    return f'<section class="secao cx-docs"><div class="wrap"><div class="cx-dt"><h2 class="split">{split(*tit)}</h2><p>Leve o que tiver. O que faltar pode ser reunido depois da conversa.</p>{lista(itens,ass)}</div><figure>{img(f,1100)}</figure></div></section>'
def faq(fq,tit,tom='tom-creme'):
    return f'<section class="secao linha-topo {tom} cx-faq"><div class="wrap"><div class="cab-secao"><h2 class="split">{split(*tit)}</h2></div><div class="faq">'+''.join(f'<details data-r="" style="--d:{k}"><summary>{q}<span class="faq-i">{ic("mais")}</span></summary><div class="faq-r"><p>{a}</p></div></details>' for k,(q,a) in enumerate(fq))+'</div></div></section>'
def prox(at,area,doc,msg,vai=None):
    vai=at if vai is None else vai
    a1=('areas-de-atuacao','Todas as áreas') if not area else (AREA[area][1],AREA[area][0])
    it=[('1','Entenda o problema',f'<a href="#/{a1[0]}">{a1[1]}{ic("seta")}</a>' if at!=1 else '<span class="px-aqui">Você está aqui</span>'),
        ('2','Separe os documentos',f'<a data-ancora="{doc}" href="#/documentos">Ver a lista{ic("seta")}</a>' if at!=2 else '<span class="px-aqui">Você está aqui</span>'),
        ('3','Fale com o escritório',f'<a href="{wa(msg)}" rel="noopener" target="_blank">Abrir o WhatsApp{ic("seta")}</a>')]
    return '<nav aria-label="Próximo passo" class="px"><div class="wrap"><b class="px-t">Próximo passo</b><ol>'+''.join(f'<li class="{"aqui" if at==k+1 else ("vai" if k==vai else "")}"><i>{n}</i><div><b>{t}</b>{l}</div></li>' for k,(n,t,l) in enumerate(it))+'</ol></div></nav>'
def chamada(modelo,f,tit,lead,msg):
    i,e=pagina(modelo); t=h[i:e]; a=t.rindex('<section class="secao chamada cr-ch"'); c=t[a:fim_de('section',a,t)]
    c=re.sub(r' id="[^"]*"','',c,count=1) if re.match(r'<section[^>]* id=',c) else c
    c=re.sub(r'(class="lx-chf"[^>]*src=")[^"]*',lambda m:m[1]+foto(f,1500),c)
    c=re.sub(r'<h2 class="split[^"]*">.*?</h2>',lambda m:f'<h2 class="split h2-longo">{split(*tit)}</h2>',c,count=1,flags=re.S)
    c=re.sub(r'(<p class="lead"[^>]*>).*?</p>',lambda m:m[1]+lead+'</p>',c,count=1,flags=re.S)
    return re.sub(r'https://wa\.me/[^"]*',wa(msg),c)
# ---------- documentos já existentes nas páginas de assunto ----------
DOC=[]
for ar,rs in ((SG['key'],[r for r in re.findall(r'<section class="pg"[^>]*data-rota="([^"]*)"',h) if r.startswith(SG['slug']+'/')]),):
    for r in rs:
        i,e=pagina(r); s=BeautifulSoup(h[i:e],'html.parser')
        for _k,p in enumerate(s.select('.ab-p')):
            d=p.select_one('.docs-g')
            if d: DOC.append(dict(ar=ar,r=r,k=_k,t=p.h3.get_text(strip=True),it=[x.get_text(strip=True) for x in d.select('li')]))
slug=lambda t:re.sub(r'[^a-z0-9]+','-',__import__('unicodedata').normalize('NFKD',t).encode('ascii','ignore').decode().lower()).strip('-')
_ir=[d for d in DOC if d['r'].endswith('doencas-graves')]; _u=[]
for d in _ir:
    for x in d['it']:
        if x not in _u: _u.append(x)
if _ir: DOC[DOC.index(_ir[0])]=dict(ar=SG['key'],k=0,r=_ir[0]['r'],t='Isenção de IRPF por doença grave',it=_u[:9]); DOC=[d for d in DOC if d not in _ir[1:]]
for d in DOC:
    if d['r'].endswith('isencoes-pcd'): d['t']+=' para PCD'
    if d['t'].startswith('Contribuições'): d['t']='INSS pago acima do teto'
print('documentos',[(d['ar'],d['t'],len(d['it'])) for d in DOC])
def acha(aba):
    for d in DOC:
        if aba.lower() in d['t'].lower(): return d
PIX=['Comprovante do Pix, com data, hora e chave','Protocolo do pedido de devolução no banco (MED)','Boletim de ocorrência','Conversas, número e perfil de quem aplicou o golpe','Resposta do banco, de preferência por escrito','Extrato da conta no período']
NEG=['Consulta do nome no cadastro de crédito, com data','Comprovante de pagamento, se a dívida foi paga','Contrato ou fatura da empresa que negativou','Protocolos e mensagens de atendimento','Carta ou aviso recebido, se houver','RG, CPF e comprovante de residência']
# ---------- páginas por problema ----------
for p in PROB:
    A=AREA[p['ar']]
    it=p['docs'] if p.get('docs') else (PIX if p.get('aba')=='Golpes' else NEG if p.get('aba')=='Negativação' else acha(p['aba'])['it'])
    _pr=bool(p.get('docs')) or p['nome'] in ('Golpe do Pix','Nome negativado')
    if _pr: DOC.insert(0,dict(ar=p['ar'],r=p['r'],t=p['nome'],it=it,un=p.get('porta',0)))
    p['doc']='doc-'+slug(p['nome'] if _pr else acha(p['aba'])['t']); n=p['assunto']; art=p.get('art') or {'divórcio':'o','inventário':'o','nome negativado':'o','golpe do Pix':'o','pensão alimentícia':'a','rescisão':'a','horas extras':'as'}[n]
    c=topo([(A[0],A[1]),(p['nome'],None)],p['h1'],p['lead'],p['foto'],p['alt'],bwa(f'Quero orientação sobre {n}.')+f'<a class="btn btn-linha" data-ancora="{p["doc"]}" href="#/documentos">{ic("lista")}Ver os documentos</a>')
    c+=situ(p['sit'],'cx-'+slug(p['nome']))+fatos(p['fatos'],('O que a lei diz',f'sobre {art} {n}'))+passos(p['passos'],('O caminho','do começo ao fim'))+docs(it,n,p['fdoc'],('O que separar',f'para falar sobre {art} {n}'))+faq(p['faq'],('Dúvidas sobre',f'{art} {n}'))
    c+=prox(1,p['ar'],p['doc'],f'Quero orientação sobre {n}.')+chamada(A[1],p['foto'],('Fale com um advogado sobre',f'{art} {n}'),f'Conte em poucas linhas o que aconteceu. O escritório responde e combina a conversa presencial em {C} ou on-line.',f'Quero orientação sobre {n}.')
    novas+=pg(p['r'],p['tt'],p['desc'],c,f'Quero orientação sobre {n}.',p['ar'])
    dados(p['r'],p['tt'],p['desc'],faq=p['faq'],cam=[(A[0],A[1])]); bus.append(dict(k='g',t=p['nome'],s=p['desc'][:110].rsplit(' ',1)[0],u=p['r'],g=A[2],x=' '.join(a for a,_,_ in p['sit']).lower()))
# ---------- para empresas ----------







# ---------- primeira consulta ----------
FC=[('Preciso contar tudo por mensagem?','Não. Algumas linhas bastam para começar. Os detalhes ficam para a conversa.'),('O que eu contar fica em sigilo?','Sim. O sigilo profissional é um dever do advogado (Estatuto da Advocacia, art. 34, VII).'),('Posso levar outra pessoa?','Pode. Avise antes, porque em alguns assuntos parte da conversa precisa ser reservada.'),('E se o meu caso não for de nenhuma dessas áreas?','Mande a mensagem mesmo assim. O escritório informa se atende o assunto.'),('Como são combinados os honorários?','Diretamente com o advogado, em contrato escrito, depois que ele conhece o caso.')]
ET=[('Você manda a mensagem',116-58,'Conte em poucas linhas o que aconteceu, quando foi e o que você quer resolver.','O escritório lê, confere se é um assunto que atende e responde dentro do horário de atendimento.'),
 ('A conversa é marcada',87,f'Escolha entre vir ao escritório, em {C}, ou falar por vídeo ou telefone.','O escritório combina o dia e diz quais documentos ajudam nesse caso.'),
 ('Você conversa com o advogado',50,'Traga o que já tem e diga o que mais preocupa você.','O advogado ouve, olha os documentos, confere os prazos e explica os caminhos possíveis.'),
 ('Você decide o que fazer',55,'Tire as dúvidas e pense com calma. A conversa não obriga a contratar.','Se você decidir seguir, tudo vai para um contrato escrito, com o que será feito.')]
c=topo([('Primeira consulta',None)],('Primeira consulta:','o que acontece em cada passo'),'Quem nunca falou com um advogado costuma ter a mesma dúvida: como começa? São quatro passos.',116,'Pessoa em uma chamada de vídeo no notebook',bwa('Quero marcar a primeira conversa.','Marcar a conversa')+f'<a class="btn btn-linha" href="#/documentos">{ic("lista")}Ver os documentos</a>')
c+='<section class="cx-et">'+''.join(f'<article class="{"tom-azul" if k%2==0 else ""}"><div class="wrap"><figure data-r="">{img(f,1000)}</figure><div><i>{k+1}</i><h2 class="split">{split(t)}</h2><dl><div data-r=""><dt>Você</dt><dd>{a}</dd></div><div data-r=""><dt>O escritório</dt><dd>{b}</dd></div></dl></div></div></article>' for k,(t,f,a,b) in enumerate(ET))+'</section>'
c+='<section class="secao tom-creme cx-leva"><div class="wrap"><h2 class="split">'+split('Antes da conversa:','o que ajuda e o que não precisa')+'</h2><div><div data-r=""><h3>Ajuda ter à mão</h3><ul><li>RG, CPF e comprovante de residência</li><li>Uma lista com as datas do que aconteceu</li><li>Contratos, cartas, notificações e mensagens</li><li>O número do processo, se já existir</li></ul></div><div data-r=""><h3>Não precisa</h3><ul><li>Saber o nome da lei ou da ação</li><li>Ter todos os documentos no primeiro dia</li><li>Mandar senha ou foto do cartão do banco</li><li>Decidir na hora</li></ul></div></div></div></section>'
c+=faq(FC,('Dúvidas antes','de marcar'),'tom-azul')+prox(0,'','doc-geral','Quero marcar a primeira conversa.',2)+chamada('o-escritorio',51,('Marque a sua','primeira conversa'),f'Presencial em {C} ou on-line, com hora marcada.','Quero marcar a primeira conversa.')
D1=f'Como é a primeira consulta com advogado em {C}: a mensagem, o agendamento, a conversa e a decisão. O que levar e o que não precisa. Presencial e on-line.'
novas+=pg('primeira-consulta',f'Primeira consulta com advogado em {C}: como funciona',D1,c,'Quero marcar a primeira conversa.'); dados('primeira-consulta','Primeira consulta com advogado: como funciona',D1,faq=FC); bus.append(dict(k='g',t='Primeira consulta',s='O que acontece em cada passo, do primeiro contato à decisão.',u='primeira-consulta',g='Atendimento',x='como funciona consulta agendar marcar honorarios sigilo primeira conversa'))
# ---------- áreas de atuação ----------
def assuntos(slugarea):
    m=re.search(rf'<a class="cp-foto" href="#/{slugarea}">.*?</ul>',h,re.S)[0]; s=BeautifulSoup(m,'html.parser'); return s.em.get_text(strip=True),s.img['src'].split('?')[0].rsplit('/',1)[1],[(a['href'][2:],a.b.get_text(strip=True)) for a in s.select('.cp-lis a')]
AS={k:assuntos(v[1]) for k,v in AREA.items()}
PR={k:[(p['r'],p['nome']) for p in PROB if p['ar']==k] for k in AREA}
ORD=list(AREA)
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
    UN.append(dict(nome=re.search(r'<h3>(.*?)</h3>',_t)[1],txt=re.search(r'</h3><p>(.*?)</p>',_t,re.S)[1],foto=re.search(r'images\.unsplash\.com/(photo-[0-9a-f]+-[0-9a-f]+)',_t)[1],lk=_lk,r=_lk[0][0] if _lk else SG['slug'],pr=[(p['r'],p['nome']) for p in PROB if p.get('porta',0)==_k]))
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
_nomes=', '.join(u['nome'].lower() for u in UN[:-1])+' e '+UN[-1]['nome'].lower()
c=topo([('Áreas de atuação',None)],('Áreas de atuação','do escritório'),f'{SG["nome"]} em quatro frentes, com os assuntos de cada uma. Se o nome da lei não diz nada para você, comece pela sua situação.',152,'Livros de Direito sobre a mesa',f'<button class="btn btn-ouro" data-triagem="nao-sei" type="button">{ic("balanca")}Qual é o seu caso?</button><a class="btn btn-linha" href="#/primeira-consulta">{ic("seta")}Como é a primeira consulta</a>')
c+='<section class="cx-ar">'+''.join(f'<article class="{["tom-azul","","tom-azul",""][k]}"><figure>{img(u["foto"],1300)}</figure><div class="cx-at" data-r=""><h2><a href="#/{u["r"]}">{u["nome"]}</a></h2><p>{u["txt"]}</p><ul>{lks(u)}</ul><a class="btn btn-linha" href="#/{SG["slug"]}">Ver {SG["nome"]}</a></div></article>' for k,u in enumerate(UN))+'</section>'
c+=prox(1,'','doc-geral','Quero falar sobre o meu caso.')+chamada('o-escritorio',149,('Não sabe em qual área','o seu caso entra?'),'Conte o que aconteceu com as suas palavras. O escritório identifica a área.','Não sei em qual área o meu caso entra.')
D2=f'Áreas de atuação do escritório em {C}: {SG["nome"]}, com {_nomes}. Atendimento presencial e on-line.'
novas+=pg('areas-de-atuacao',f'Áreas de atuação | Advogado em {C}',D2,c,'Quero falar sobre o meu caso.'); dados('areas-de-atuacao','Áreas de atuação',D2); bus.append(dict(k='g',t='Áreas de atuação',s=(SG['nome']+': '+_nomes+'.')[:118],u='areas-de-atuacao',g='Escritório',x='areas atuacao '+unicodedata.normalize('NFKD',(SG['nome']+' '+_nomes).lower()).encode('ascii','ignore').decode()))
# ---------- documentos por situação ----------
GER=['RG, CPF e comprovante de residência','Uma lista com as datas do que aconteceu','Contratos, cartas e notificações recebidas','Mensagens e e-mails sobre o assunto','Número do processo, se já existir']
cards=lambda a:''.join(f'<details class="cx-doc" data-a="u{a}" id="doc-{slug(d["t"])}"><summary><b>{d["t"]}</b><small>{len(d["it"])} itens</small><span class="faq-i">{ic("mais")}</span></summary>{lista(d["it"],d["t"][0].lower()+d["t"][1:] if not d["t"][:4].isupper() else d["t"])}<a class="cx-dl" href="#/{d["r"]}">Entender este assunto{ic("seta")}</a></details>' for d in DOC if un_de(d)==a)
c=topo([('Documentos por situação',None)],('Documentos','por situação'),'Escolha o assunto e toque no que você já tem. A lista do que falta vai pronta para o WhatsApp.',68,'Pastas e papéis empilhados',f'<a class="btn btn-ouro" data-ir="doc-listas" href="#doc-listas">{ic("lista")}Escolher o assunto</a>')
c+=f'<section class="secao cx-dls" id="doc-listas"><div class="wrap"><div class="cx-dg" id="doc-geral"><div><h2 class="split">{split("Em qualquer caso,","leve isto")}</h2></div>{lista(GER,"o meu caso")}</div><div class="cx-df" role="group" aria-label="Filtrar por área"><button aria-pressed="true" data-f="" type="button">Todos</button>'+''.join(f'<button aria-pressed="false" data-f="u{k}" type="button">{SG["frentes"][k]}</button>' for k,u in enumerate(UN) if cards(k))+'</div>'+''.join(f'<div class="cx-dgr" data-a="u{k}"><h2>{u["nome"]}</h2><div class="cx-dcs">{cards(k)}</div></div>' for k,u in enumerate(UN) if cards(k))+'</div></section>'
c+=prox(2,'','','Quero mandar os meus documentos.')+chamada('o-escritorio',49,('Já separou?','Mande a mensagem'),'Diga o assunto e o que você já tem em mãos. O escritório confere o que falta.','Já separei documentos e quero falar sobre o meu caso.')
_tm=[d['t'][0].lower()+d['t'][1:] if not d['t'][:3].isupper() else d['t'] for d in DOC][:6]; D3=f'Lista de documentos para {", ".join(_tm[:-1])} e {_tm[-1]}. Marque o que já tem. Advogado em {C} e on-line.'
novas+=pg('documentos','Documentos para falar com advogado, por situação',D3,c,'Quero mandar os meus documentos.'); dados('documentos','Documentos por situação',D3); bus.append(dict(k='g',t='Documentos por situação',s='O que separar antes da conversa, por assunto.',u='documentos',g='Atendimento',x='documentos lista papeis o que levar separar '+' '.join(d['t'].lower() for d in DOC)))
# ---------- artigos ----------
mi,me=pagina(next(r for r in re.findall(r'<section class="pg"[^>]*data-rota="([^"]*)"',h) if r.startswith('conteudos/'))); mod=h[mi:me]
a=mod.index('<section class="secao compacta art-fim">'); FIM=mod[a:fim_de('section',a,mod)]
cardsA='';ci,ce=pagina('conteudos'); CM=re.search(r'<a class="art-c2".*?</a>',h[ci:ce][h[ci:ce].index('bb-grade'):],re.S)[0]
_ass=re.search(r'data-ass="([^"]*)"',CM)[1]
for _x in ART: _x.setdefault('ass',_ass)
for k,x in enumerate(ART):
    r='conteudos/'+x['s']; tx=''
    for j,(t,ps) in enumerate(x['c']):
        tx+=f'<h2 data-r="" id="sn{k}-{j}">{t}</h2>'
        for q in ps:
            if q[:2]=='L:': tx+='<ul data-r="">'+''.join(f'<li>{y}</li>' for y in q[2:].split('|'))+'</ul>'
            elif q[:2]=='P:': tx+='<ol class="art-passos" data-r="">'+''.join(f'<li><span class="ap-n">{n+1}</span><div>{y}</div></li>' for n,y in enumerate(q[2:].split('|')))+'</ol>'
            else: tx+=f'<p data-r="">{q}</p>'
        if j==1: tx+=re.search(r'<p class="destaque-p cr-cit".*?<span>',mod,re.S)[0]+x['cit']+'</span></p>'
    f=FIM; tq=urllib.parse.quote(x['t'],safe='')
    f=re.sub(r'https://wa\.me/\?text=[^"]*',f'https://wa.me/?text={tq}%20%C2%B7%20Advocacia%20Gustavo%20Molonha%0Ahttps%3A%2F%2Fgustavomolonha.adv.br%2F%23%2F{urllib.parse.quote(r,safe="")}',f)
    f=re.sub(r'data-copiar="[^"]*"',f'data-copiar="{SITE}{r}"',f); f=re.sub(r'https://wa\.me/\d+\?text=[^"]*',wa(f'Li o artigo e quero orientação sobre {x["assunto"]}.'),f)
    f=re.sub(r'(<details class="af-fontes">.*?<ul>).*?(</ul>)',lambda m:m[1]+''.join(f'<li><a href="{u}" rel="noopener" target="_blank">{n}</a></li>' for n,u in x['fontes'])+m[2],f,flags=re.S)
    cur=x['t'].split(':')[0]; A=AREA[x['ar']]
    ps=next(p for p in PROB if p['r']==x['pg']) if any(p['r']==x['pg'] for p in PROB) else None
    rel=f'<div class="art-atua" data-r=""><h2 id="sn{k}-9">Advogado em {C} ou on-line</h2><p>O escritório atende {x["assunto"]} com conversa presencial em {C} ou on-line.</p><div class="acoes">{bwa("Li o artigo e quero orientação sobre "+x["assunto"]+".")}<a class="btn btn-linha" href="#/{x["pg"]}">Ver a página do assunto</a></div></div>'
    c=f'<section class="p-topo art-topo2 cr-art"><div aria-hidden="true" class="at-fundo"><img alt="" decoding="async" fetchpriority="high" src="{foto(x["foto"],1600)}"/></div><div class="wrap">{trilha(("Conteúdos","conteudos"),(cur,None))}<div class="at-g"><div class="at-txt"><span class="olho">{A[0]}</span><h1 class="split">{split("",x["t"])}</h1><p class="at-meta" data-r="">{x["d"]}</p></div><aside class="at-resumo" data-r=""><small>Em resumo</small><ul>'+''.join(f'<li>{y}</li>' for y in x['res'])+f'</ul></aside></div></div></section><section class="secao compacta"><div class="wrap corpo"><div class="texto art-texto" data-artigo="" data-min="{x["min"]}">{tx}{rel}</div></div></section>{f}'
    c+=prox(1,x['ar'],ps['doc'] if ps else 'doc-geral',f'Li o artigo e quero orientação sobre {x["assunto"]}.')
    novas+=pg(r,x['t'],x['d'],c,f'Li o artigo e quero orientação sobre {x["assunto"]}.',x['ar']); dados(r,x['t'],x['d'],'Article',cam=[('Conteúdos','conteudos')]); bus.insert(0,dict(k='a',t=x['t'],s=x['d'],u=r,g=A[2],x=' '.join(t for t,_ in x['c']).lower()))
    m=CM; m=re.sub(r'data-ass="[^"]*"',f'data-ass="{x["ass"]}"',m); m=re.sub(r'href="#/[^"]*"',f'href="#/{r}"',m); m=re.sub(r'photo-[0-9a-f]+-[0-9a-f]+',(L[x['foto']] if isinstance(x['foto'],int) else x['foto']),m); m=re.sub(r'alt="[^"]*" class="ft"',f'alt="{x["alt"]}" class="ft"',m); m=re.sub(r'data-alt="[^"]*"','data-alt=""',m); m=re.sub(r'(<b(?: class="ac-h")?>)[^<]*',lambda y:y[1]+x['t'],m); m=re.sub(r'(<em>)Tributário',r'\g<1>'+x['tag'],m); m=re.sub(r'--f([dm]):[^;"]*',r'--f\1:50% 40%',m); m=m.replace('5 min de leitura',f'{x["min"]} min de leitura'); m=re.sub(r'style="--d:\d+"',f'style="--d:{k%3}"',m); cardsA+=m
# página de conteúdos
t=h[ci:ce]; i=t.index('bb-grade'); i=t.rindex('<div',0,i+3); e2=fim_de('div',i,t); t=t[:e2-6]+cardsA+t[e2-6:]
i=t.index('<section class="secao bb-trilhas-s'); t=t[:i]+t[fim_de('section',i,t):]
def _conta(m):
    f=re.search(r'data-f="([^"]*)"',m[0]) or re.search(r'data-ass="([^"]*)"',m[0]); v=f[1] if f else ''
    n=len(re.findall(r'<a class="art-c2"',t)) if v in('','todos','*') else len(re.findall(r'<a class="art-c2"[^>]*data-ass="%s"'%re.escape(v),t))
    return re.sub(r'(<span>)\d+(</span>)',lambda x:x[1]+str(n)+x[2],m[0])
_b0=t; t=re.sub(r'<button[^>]*>[^<]*<span>\d+</span></button>',_conta,t); print('contagem dos artigos',re.findall(r'>([^<>]*)<span>(\d+)</span></button>',t))
h=h[:ci]+t+h[ce:]
# ---------- página de ferramentas sai ----------
i,e1=pagina('ferramentas'); h=h[:i]+h[e1:]
while '<section class="secao compacta fq-faixa-s">' in h:
    i=h.index('<section class="secao compacta fq-faixa-s">'); h=h[:i]+h[fim_de('section',i):]
def liga(m):
    a=m[0]; p=(re.search(r'data-palco="([^"]*)"',a) or [0,''])[1]
    _rp=[x['r'] for x in PROB]; u='direito-trabalhista/rescisao' if 'rescisao' in p and 'direito-trabalhista/rescisao' in _rp else 'direito-trabalhista/horas-extras' if 'horas' in p and 'direito-trabalhista/horas-extras' in _rp else 'documentos'
    a=re.sub(r' data-(?:palco|aba)="[^"]*"','',a); return a.replace('#/ferramentas','#/'+u)
k0=h.index('</main>'); 
h=re.sub(r'<a [^>]*href="#/ferramentas"[^>]*>',liga,h)
for a1,b1 in (('Quanto vou receber na rescisão?','O que conferir na rescisão?'),('Quanto valem as minhas horas extras?','Como funcionam as horas extras?'),('Analisar documentação</a>','Ver os documentos</a>'),
  ('Ferramentas grátis<small>Contas e listas antes da conversa</small>','Documentos por situação<small>O que separar antes da conversa</small>'),
  ('Até 8 horas por dia e 44 por semana, salvo regra diferente','Até 8 horas por dia e, desde 16/12/2026, 42 por semana (EC 141/2026), salvo regra diferente'),
  ('Ferramentas e resultados aproximados','Lista de documentos'),('O contador de prazos, as calculadoras de rescisão e de horas extras e a lista de documentos dão resultados aproximados, a partir do que você informa. Eles não são parecer jurídico e precisam ser conferidos com o advogado.','A lista de documentos é um ponto de partida, por assunto. Cada caso pode pedir outros papéis, que o advogado indica depois da conversa.')):
    n=h.count(a1); print(n,a1[:50]); h=h.replace(a1,b1)
h=re.sub(r'(<a [^>]*href="#/documentos"[^>]*>(?:<svg.*?</svg>)?)\s*Ferramentas',r'\1Documentos',h,flags=re.S)
h=h.replace('ferramentas com resultado aproximado','lista de documentos por assunto')
# ---------- contato: o que acontece depois da mensagem ----------
i,e1=pagina('contato'); t=h[i:e1]; a=t.index('<section class="secao hm-como ct-como cr-como">'); b=fim_de('section',a,t); s=t[a:b]
s=re.sub(r'<span class="olho"[^>]*>.*?</span>','',s,count=1); s=re.sub(r'<h2.*?</h2>',f'<h2 class="split">{split("Depois que você","manda a mensagem")}</h2>',s,count=1,flags=re.S); s=re.sub(r'(<p class="lead"[^>]*>)[^<]*',r'\1O que acontece do outro lado, até a conversa com o advogado.',s,count=1)
nv=[('A mensagem chega ao escritório','Só o escritório lê. Você não entra em lista de propaganda.'),('Você recebe a resposta','Dentro do horário de atendimento. O escritório pode fazer uma ou duas perguntas para entender o assunto.'),('A conversa é marcada',f'Presencial em {C} ou on-line, no dia combinado com você.'),('Você sabe o que separar','A lista de documentos vai junto. Não mande senha nem foto de cartão.')]
it=iter(nv); s=re.sub(r'(<span class="ps-n">\d</span>)<b>[^<]*</b><p>[^<]*</p>',lambda m:(lambda q:f'{m[1]}<b>{q[0]}</b><p>{q[1]}</p>')(next(it)),s)
s=s.replace('</ol></div></section>',f'</ol><a class="btn btn-linha cx-mais" href="#/primeira-consulta">Como é a primeira consulta{ic("seta")}</a></div></section>')
rest=t[:a]+t[b:]; j=rest.index('</section>',0); 
j=fim_de('section',rest.index('<section class="p-topo ct-topo"'),rest); t=rest[:j]+s+rest[j:]; h=h[:i]+t+h[e1:]
# ---------- próximo passo nas páginas que já existiam ----------
DM={'direito-civil/familia-e-sucessoes':'doc-divorcio','direito-trabalhista/reclamacoes-trabalhistas':'doc-verbas-da-rescisao'}
ids={slug(d['t']) for d in DOC}
for r in re.findall(r'<section class="pg"[^>]*data-rota="([^"]*)"',h):
    if r in('','contato','404','politica-de-privacidade','termos-de-uso'): continue
    i,e1=pagina(r); t=h[i:e1]; ar=(re.search(r'data-area="(\w+)"',t[:900]) or [0,''])[1]; w=H.unescape(re.search(r'data-wa="([^"]*)"',t)[1]).replace(f'Olá! Vim pelo site da {MARCA}','').lstrip('. ').removeprefix('e ').strip(); w=w[0].upper()+w[1:]
    dc=next(('doc-'+slug(d['t']) for d in DOC if d['r']==r or (ar and d['ar']==ar)),'doc-geral')
    k=t.rfind('<section class="secao chamada cr-ch"'); k=k if k>0 else len(t)-10; at=1 if ar else 0
    h=h[:i]+t[:k]+prox(at,ar,DM.get(r,dc),w)+t[k:]+h[e1:]
# creme nas dúvidas das páginas que já existiam
h,n=re.subn(r'<section class="secao linha-topo"(?=[^>]*>\s*<div class="wrap">\s*<div class="cab-secao">.{0,1800}?<div class="faq">)','<section class="secao linha-topo tom-creme"',h,flags=re.S); print('dúvidas em creme',n)
# links das páginas por problema dentro das áreas e dos assuntos
for a in AREA:
    if not PR[a]: continue
    i,e1=pagina(AREA[a][1]); t=h[i:e1]; k=t.index('id="assuntos-'); k=t.rindex('<section',0,k)
    bl='<nav aria-label="Direto ao problema" class="tom-azul cx-pr"><div class="wrap"><h2>Direto ao problema</h2><ul>'+''.join(f'<li><a href="#/{p["r"]}">{img(p["foto"],700)}<b>{p["nome"]}</b><span>{p["h1"][1]}</span>{ic("seta")}</a></li>' for p in PROB if p['ar']==a)+'</ul></div></nav>'
    h=h[:i]+t[:k]+bl+t[k:]+h[e1:]
for p in PROB:
    i,e1=pagina(p['pai']); t=h[i:e1]
    m=re.search(rf'<h3>({p["aba"]}|{p["nome"]})</h3>.*?<div class="acoes">.*?</a>',t,re.S)
    if m: t=t[:m.end()]+f'<a class="btn btn-linha" href="#/{p["r"]}">Ler a página completa</a>'+t[m.end():]; h=h[:i]+t+h[e1:]
    else: print('sem aba',p['nome'])
# contas de data saem (sem calculadora no site)
h=re.sub(r'(<div class="pza-calc">).*?(<a class="btn btn-linha pza-wa")',r'<div class="cx-pza"><p>A contagem começa numa data que muda de caso para caso. Diga ao escritório quando aconteceu e confira antes que o prazo acabe.</p>\2',h,flags=re.S)
h=re.sub(r'<small class="pza-nota">[^<]*</small>','',h)
h=re.sub(r'<a class="bb-p" href="#/documentos">(<svg[^>]*><use href="#i-)relogio("></use></svg>)Prazos</a>',r'<a class="bb-p" href="#/primeira-consulta">\1relogio\2Primeira consulta</a>',h)
# ---------- páginas entram ----------
novas=re.sub(r'(§+|art\.|arts\.) (?=\d)',lambda m:m[1]+'\u00a0',novas); i,_=pagina('404'); h=h[:i]+novas+h[i:]
# ---------- menu ----------
i=h.index('<ul class="nav" role="list">'); j=h.index('</ul>\n<button class="btn btn-ouro cr-caso-topo"',i)+5
h=re.sub(r'(<p[^>]*>)[^<]*dão resultados aproximados[^<]*(</p>)',lambda m:m[1]+'A lista de documentos é um ponto de partida, por assunto. Cada caso pode pedir outros papéis, que o advogado indica depois da conversa.'+m[2],h)
col=''.join(f'<div class="mg-c"><a class="mg-f" href="#/{u["r"]}"><img alt="" decoding="async" loading="lazy" src="{foto(u["foto"],500)}"/><b>{u["nome"]}</b></a><ul>{lks(u,seta=False)}</ul></div>' for u in UN)
gr=SG['slug']+' '+SG['slug']+'-em-congonhinhas'+(' tributario-pessoa-fisica tributario-pessoa-juridica' if SG['slug']=='direito-tributario' else '')
h=h[:i]+f'''<ul class="nav" role="list"><li class="nav-area nav-mg"><button aria-expanded="false" class="nav-l" data-drop="" data-grupo="{gr}" data-rota="areas-de-atuacao" type="button">Áreas {ic("baixo")}</button><div class="drop mg">{col}<div class="mg-p"><button class="cp-caso" data-triagem="nao-sei" type="button">{ic("balanca")}Não sei qual é o meu caso<span>4 perguntas rápidas</span></button><a href="#/areas-de-atuacao">Ver todas as áreas{ic("seta")}</a></div></div></li><li><a class="nav-l" data-grupo="-" data-rota="primeira-consulta" href="#/primeira-consulta">Primeira consulta</a></li><li><a class="nav-l" data-grupo="advocacia-em-congonhinhas" data-rota="o-escritorio" href="#/o-escritorio">Escritório</a></li><li><button aria-expanded="false" class="nav-l" data-drop="" data-grupo="perguntas-frequentes documentos" data-rota="conteudos" type="button">Conteúdos {ic("baixo")}</button><div class="drop"><a href="#/conteudos">Artigos<small>Para ler com calma</small></a><a href="#/documentos">Documentos por situação<small>O que separar antes da conversa</small></a><a href="#/perguntas-frequentes">Perguntas frequentes<small>Respostas rápidas</small></a></div></li><li><a class="nav-l" data-grupo="atendimento-juridico-online" data-rota="contato" href="#/contato">Contato</a></li><li aria-hidden="true" class="nav-ind-li"><i class="nav-ind"></i></li></ul>'''+h[j:]
# menu do celular
i=h.index('<div class="pm-links">'); j=i+len('<div class="pm-links">')
h=h[:j]+f'<a class="pm-l" data-rota-l="primeira-consulta" href="#/primeira-consulta">{ic("calendario")}Primeira consulta</a>'+h[j:]
h=re.sub(r'(<a class="pm-l" data-rota-l=")ferramentas("[^>]*>)<svg.*?</svg>',lambda m:m[1]+'documentos'+m[2]+ic('lista'),h,flags=re.S)
ICO={'Divórcio':'familia','Pensão alimentícia':'pessoa','Inventário':'doc','Rescisão':'carteira','Horas extras':'relogio','Nome negativado':'cheque','Golpe do Pix':'escudo'}


# menu do celular: as quatro frentes, cada uma com os seus assuntos
_i=h.index('<div class="pm-areas">'); _j=h.index('</div>',_i); _bt=h[_i:_j]; _sv=re.findall(r'<svg.*?</svg>',_bt,re.S); assert len(_sv)==2
_pi={p['nome']:p.get('ico','doc') for p in PROB}
h=h[:_i]+'<div class="pm-areas">'+''.join(f'<button aria-controls="pm-n2-u{k}" aria-expanded="false" class="pm-a" data-n2="u{k}" type="button">\n<img alt="" class="pm-foto" decoding="async" loading="lazy" src="{foto(u["foto"],500)}"/><span aria-hidden="true" class="pm-veu"></span>{_sv[0]}<span>{u["nome"]}<small>{len(u["pr"])+len(u["lk"])} assunto{"s" if len(u["pr"])+len(u["lk"])!=1 else ""}</small></span>{_sv[1]}</button>' for k,u in enumerate(UN))+h[_j:]
_i=h.index('<div class="pm-n2"'); _j=fim_de('div',_i); _p=h[_i:_j]; _vo=re.search(r'<button class="pm-volta".*?</button>',_p,re.S)[0]; _t=re.search(r'<a class="pm-n2-t".*?</a>',_p,re.S)[0]; _ic=re.search(r'<ul class="pm-n2-l"><li><a [^>]*>(<svg.*?</svg>)',_p,re.S)[1]
def _li(u):
    o=''.join(f'<li><a href="#/{r}">{ic(_pi.get(n,"doc"))}<span>{n}</span></a></li>' for r,n in u['pr'])
    for r,n,k in u['lk']: o+=f'<li><a{(chr(32)+"data-aba="+chr(34)+str(k)+chr(34)) if k else ""} href="#/{r}">{_ic}<span>{n}</span></a></li>'
    return o
h=h[:_i]+''.join(f'<div class="pm-n2" data-h="u{k}" hidden="" id="pm-n2-u{k}">{_vo}\n{re.sub(r"<b>.*?</b>","<b>"+u["nome"]+"</b>",_t)}\n<ul class="pm-n2-l">{_li(u)}</ul></div>' for k,u in enumerate(UN))+h[_j:]
# rodapé, chamada final e portas da página inicial
h=h.replace('<li><a href="#/documentos">Documentos</a></li>','<li><a href="#/primeira-consulta">Primeira consulta</a></li><li><a href="#/documentos">Documentos por situação</a></li>',1)
def portas(m):
    s=m[0]; k=[-1]
    def um_(x): k[0]+=1; return x[1]+lks(UN[k[0]],li=False)+x[3]
    s,n=re.subn(r'(<div class="chips">)(.*?)(</div>)',um_,s,flags=re.S); assert n==4,n
    k[0]=-1
    def bt_(x): k[0]+=1; return x[1]+UN[k[0]]['r']+x[2]+'Ver este assunto'+x[4]
    s,n=re.subn(r'(<a class="btn btn-ouro" href="#/)[^"]*(">(?:<svg.*?</svg>)?)([^<]*)(</a>)',bt_,s,flags=re.S); assert n==4,n



    return s
h=re.sub(r'<section aria-labelledby="lx-ah".*?</section>',portas,h,count=1,flags=re.S)
h=re.sub(r'(<section aria-labelledby="nv-fh".*?)(<a [^>]*href="#/o-escritorio"[^>]*>.*?</a>)',lambda m:m[1]+m[2].replace('#/o-escritorio','#/primeira-consulta').replace('O escritório','Primeira consulta'),h,count=1,flags=re.S)
for a1,b1 in (('#/direito-civil/familia-e-sucessoes">Entenda o prazo','#/direito-civil/inventario">Entenda o prazo'),('#/direito-trabalhista/reclamacoes-trabalhistas">Entenda o prazo','#/direito-trabalhista/rescisao">Entenda o prazo')): print('prazo',h.count(a1)); h=h.replace(a1,b1)
# ---------- dados do site ----------
m=re.search(r'(<script[^>]*id="dados"[^>]*>)(.*?)(</script>)',h,re.S); D=json.loads(m[2])
rot=set(re.findall(r'<section class="pg"[^>]*data-rota="([^"]*)"',h))
for k in list(D['redir']):
    v=D['redir'][k]
    if v[0]=='ferramentas': D['redir'][k]=['documentos',None,None]
    if k in rot: del D['redir'][k]
D['redir'].update({'ferramentas':['documentos',None,None],'como-funciona-o-atendimento':['primeira-consulta',None,None],'familia-e-sucessoes/divorcio':['direito-civil/divorcio',None,None],'familia-e-sucessoes/pensao-alimenticia':['direito-civil/pensao-alimenticia',None,None],'direito-trabalhista/verbas-rescisorias':['direito-trabalhista/rescisao',None,None]})
D['busca']=bus[:len(ART)]+[b for b in D['busca'] if b['k']!='f']+bus[len(ART):]; D['ld'].pop('ferramentas',None); D['ld'].update(ld)
for b in D['busca']:
    if b['t']=='Perguntas frequentes' and False: pass
h=h[:m.start(2)]+json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+h[m.end(2):]
def um(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:60]); h=h.replace(a,b)
um("const hoje = new Date(); hoje.setHours(0, 0, 0, 0);\n    inp.max","if (!inp) return; const hoje = new Date(); hoje.setHours(0, 0, 0, 0);\n    inp.max")
um("const abre = () => { clearTimeout(tmr); fecharDrops(bt);","let t0 = 0; const abre = () => { clearTimeout(tmr); if (bt.getAttribute('aria-expanded') !== 'true') t0 = Date.now(); fecharDrops(bt);")
um("bt.getAttribute('aria-expanded') === 'true' ? fecha() : abre(); });","bt.getAttribute('aria-expanded') === 'true' ? (Date.now() - t0 > 600 && fecha()) : abre(); });")
h=re.sub(r'(<(?:div|article) class="pza-c"[^>]*?) hidden=""',r'\1',h)
# ---------- cores ----------
OURO={'FFCB32':'D8B36C','FFDA6A':'E9CD94','D9A831':'B98F4A','FFF3B3':'F7E8C6','A97A1E':'86632C','FFF8D6':'FFF6E0'}
for a,b in OURO.items(): h=re.sub(r'(#|%23)'+a,r'\g<1>'+b,h,flags=re.I)
for a,b in (('255,203,50','216,179,108'),('255,218,106','233,205,148'),('217,168,49','185,143,74'),('255,243,179','247,232,198')): h=re.sub(a.replace(',',r',\s*'),b,h)
tons=set()
def preto(m):
    r,g,b=(int(m[1][k:k+2],16) for k in(0,2,4))
    if r<=0x30 and r>=g>=b and r-b>=2 and r>6: tons.add(m[1]); return '#0C0A07' if r<=0x12 else '#16120C' if r<=0x1C else '#221C13'
    return m[0]
def css(m): return m[1]+re.sub(r'#([0-9A-Fa-f]{6})\b',preto,re.sub(r'((?:^|[;{\s])color:\s*)#(0E0B07|1E1B17|171410|08191C|141210)',r'\1#1C160E',m[2]))+m[3]
h=re.sub(r'(<style[^>]*>)(.*?)(</style>)',css,h,flags=re.S); print('tons de preto trocados',len(tons))
c=open(P+'/cor.css').read(); j=open(P+'/cor.js').read()
k=h.index('</head>'); h=h[:k]+'<style id="cores-3112">'+c+'</style>'+h[k:]; k=h.rindex('</body>'); h=h[:k]+'<script>'+j+'</script>'+h[k:]
open(sys.argv[2],'w').write(h); print(len(h),'imagens',len(re.findall(r'data:image/(?:webp|jpeg|png);base64,[A-Za-z0-9+/=]+',h)),'páginas',len(rot),'ferramentas',len(re.findall('#/ferramentas"',h)))
al=set(re.findall(r'href="#/([^"$]*)"',h)); print('links sem página',[x for x in al if x not in rot and x not in D['redir']])
