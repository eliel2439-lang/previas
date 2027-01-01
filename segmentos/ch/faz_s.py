import re,json,os,importlib.util
sp=importlib.util.spec_from_file_location('d',f"/home/claude/seg/dados/{os.environ['SEG']}.py"); d=importlib.util.module_from_spec(sp); sp.loader.exec_module(d); SG=d.SEG
s=open('leve.html').read(); b=json.load(open('b.json'))
U=lambda i,w,h=None:f'https://images.unsplash.com/photo-{i}?auto=format&amp;fit=crop&amp;w={w}'+(f'&amp;h={h}' if h else '')+'&amp;q=70'
def tro(a,c,n=1):
    global s
    assert s.count(a)==n or n==0,(a[:80],s.count(a)); s=s.replace(a,c)
def corta(ini,fim,novo,de=0):
    global s
    i=s.index(ini,de); j=s.index(fim,i+len(ini)); x=s[i:j]; s=s[:i]+novo+s[j:]; return x
H=s.index('data-rota="" data-title')
# fotos com texto em ingles
for a,c in [('1528752477378-485b46bedcde','1453828423292-392a660a502f'),('1554224155-6726b3ff858f','1709880945165-d2208c6ad2ec'),('1772588627373-729b0f47e5bb','1642043175009-5997b3a078d8')]: tro(a,c,0)
logo=re.search(r'<svg aria-label="" class="logo".*?</svg>',s,re.S).group(0).replace('aria-label="" class="logo" role="img"','aria-hidden="true" class="logo"')
seta='<svg aria-hidden="true"><use href="#i-seta"></use></svg>'
# --- capa + quem atende
i=s.index('<section aria-label="Apresentação" class="cr-capa"',H); j=s.index('</section>',i)+10; capa=s[i:j]
fig=re.search(r'<figure class="cc-ret">.*?</figure>',capa,re.S).group(0)
capa=capa.replace(fig,'')
capa=capa.replace('id="inicio">',f'id="inicio">\n<div class="nv-cena"><img alt="" class="nv-foto" decoding="async" fetchpriority="high" src="{U("1481627834876-b7833e8f5570",1800)}" srcset="{U("1481627834876-b7833e8f5570",800,1200)} 800w, {U("1481627834876-b7833e8f5570",1800)} 1800w" sizes="(max-width:760px) 390px, 100vw"/>{fig}</div><div aria-hidden="true" class="nv-nome"><b>Gustavo Molonha</b><span>Advocacia · Congonhinhas</span></div>',1)
wa=re.search(r'<a class="btn btn-linha" href="(https://wa\.me/[^"]*)"',capa).group(1)
q=s.index('id="qm-h"'); ps=re.findall(r'<p>.*?</p>',s[q:q+2500],re.S)[:2]
quem=f'''<section aria-labelledby="nv-qh" class="nv-quem"><div class="wrap"><div class="nv-qt"><span class="olho">O escritório</span><h2 id="nv-qh">Quem atende você <em>em Congonhinhas</em></h2>
{ps[0]}
<dl class="nv-dados"><dt>Inscrição</dt><dd>OAB/PR [número]</dd><dt>Atendimento</dt><dd>Presencial em Congonhinhas e on-line</dd></dl>
<div class="acoes"><a class="btn btn-linha" href="#/o-escritorio">{seta}Conhecer o escritório</a></div>
<div class="nv-assina">{logo}<span><b>Gustavo Molonha</b><small>Advocacia · Congonhinhas</small></span></div></div>
<div class="nv-placa"><b>Gustavo Molonha</b><span>Advogado · OAB/PR [número]</span></div></div></section>'''
s=s[:i]+f'<div class="nv-ato">{capa}{quem}</div>'+s[j:]
# --- situacoes
i=s.index('<ol class="hc-lista">',H); j=s.index('</ol>',i); L=s[i:j]
emp=set()
L=re.sub(r'<li style="--i:(\d+)">(<button[^>]*data-funil="([^"]*)")',lambda m:f'<li data-p="{"e" if m.group(3) in emp else ("a" if m.group(3)=="nao-sei" else "v")}"{" class=nv-off" if m.group(3) in emp else ""} style="--i:{m.group(1)}">{m.group(2)}',L)
L=L.replace('class=nv-off','class="nv-off"')
L=re.sub(r'(images\.unsplash\.com/photo-[^"?]*\?[^"]*?w=)\d+',r'\g<1>640',L)
cam=f'''<div aria-label="Para quem é o atendimento" class="nv-cam" role="group"><button aria-pressed="true" data-v="v" type="button"><img alt="" decoding="async" loading="lazy" src="{U('1573497491208-6b1acb260507',900)}"/><b>Para você</b><small>Isenções, trabalho, família e consumidor</small></button><button aria-pressed="false" data-v="e" type="button"><img alt="" decoding="async" loading="lazy" src="{U('1606857521015-7f9fcf423740',900)}"/><b>Para sua empresa</b><small>Tributos e defesa em processos</small></button></div>'''
s=s[:i]+L+s[j:]
# --- sai calculadoras e letreiro; entra a frase
i=s.index('<section class="secao hm-ferr">',H); j=s.index('</section>',i)+10; s=s[:i]+s[j:]
i=s.index('<div aria-hidden="true" class="hm-faixa">',H); j=s.index('</div></div>',i)+12
W=[('Antes',0),('de',0),('falar',0),('em',0),('processo,',0),('é',0),('preciso',0),('entender',0),('o',1),('que',1),('aconteceu',1),('com',1),('você.',1)]
fr=' '.join(f'<span>{w}</span>' for w,e in W if not e)+' <em>'+' '.join(f'<span>{w}</span>' for w,e in W if e)+'</em>'
s=s[:i]+f'<div class="nv-frase"><div class="wrap"><p>{fr}</p></div></div>'+s[j:]
curva='<svg aria-hidden="true" class="nv-curva" preserveaspectratio="none" viewbox="0 0 1440 90"><path d="M0 91V34C120 34 210 86 380 86 540 86 610 8 720 8S900 86 1060 86C1230 86 1320 34 1440 34V91Z"></path></svg>'
tro('class="cr-terr"><div class="ct-palco">','class="cr-terr">'+curva+'<div class="ct-palco">')
tro('class="secao cr-prazos">','class="secao cr-prazos">'+curva)
tro('class="cr-mapa"><div class="mp-palco">','class="cr-mapa">'+curva+'<div class="mp-palco">')
# --- filme
cenas=['''<div aria-hidden="true" class="nv-cn"><em>Exemplo de conversa</em><q class="eu" style="--n:1">Olá! Preciso de orientação sobre um caso.</q><q style="--n:2">Conte em poucas linhas o que aconteceu.</q><q class="eu" style="--n:3">Vou explicar e separar os documentos.</q></div>''',
'<div aria-hidden="true" class="nv-cn"><b>Dia da conversa</b><div class="nv-cal" style="--n:1">'+''.join('<i class="sim"></i>' if k==17 else '<i></i>' for k in range(28))+'</div><em style="--n:2">Presencial ou on-line, com hora marcada</em></div>',
'<div aria-hidden="true" class="nv-cn">'+''.join(f'<div class="nv-doc" style="--n:{k}"><svg><use href="#i-doc"></use></svg><span>{t}</span></div>' for k,t in enumerate(['Documentos pessoais','Contratos e recibos','Datas e prazos','Perguntas que faltam']))+'</div>',
'<div aria-hidden="true" class="nv-cn"><svg class="nv-cam3" viewbox="0 0 320 220"><circle cx="22" cy="110" r="9"></circle><path d="M30 110C110 110 90 36 176 36" pathlength="1"></path><path d="M30 110H176" pathlength="1"></path><path d="M30 110C110 110 90 184 176 184" pathlength="1"></path><text x="190" y="44">@@C0@@</text><text x="190" y="118">@@C1@@</text><text x="190" y="192">@@C2@@</text></svg></div>','']
i=s.index('class="cr-etapas"',H); j=s.index('</section>',i); E=s[i:j]; it=iter(cenas); E=re.sub(r'(<h2 id="et-h">.*?)on-line',r'\1<span class="nq">on-line</span>',E,count=1)
E=E.replace('</article>','@@ART@@'); 
for c in cenas: E=E.replace('@@ART@@',c+'</article>',1)
assert '@@ART' not in E
for _k in range(3): E=E.replace(f'@@C{_k}@@',SG['caminhos'][_k])
s=s[:i]+E+s[j:]
# --- prazos sem a conta
corta('<div class="pz-calc">','<div class="pz-cards">','')
tro('Alguns direitos têm prazo para serem pedidos. Role para ver a régua do tempo, ou escolha a situação e a data para fazer a conta.','Alguns direitos têm prazo para serem pedidos. A régua mostra os mais comuns, do menor para o maior.')
s=s.replace('podem mudar a contagem. A conta acima é aproximada e não substitui a análise do advogado.</p></div></section><section aria-labelledby="mp-h"','podem mudar a contagem e precisam da análise do advogado.</p></div></section><section aria-labelledby="mp-h"')
tro('inp.max = iso(hoje);','if (inp) inp.max = iso(hoje);')
tro("inp.addEventListener('change', calcula); inp.addEventListener('input', () => { if (sel >= 0","if (inp) inp.addEventListener('change', calcula); if (inp) inp.addEventListener('input', () => { if (sel >= 0")
tro("const PULA = '.art-pilula","const PULA = '.nv-painel,.nv-la,.art-pilula")
# --- final em painel
i=s.index('<section class="hm-chamada cr-zap">',H); j=s.index('</section>',i)+10; ch=s[i:j]
wf=re.findall(r'https://wa\.me/[^"]*',ch)[0]; mp=re.search(r'<a class="btn btn-linha" href="(https://www\.google\.com/maps[^"]*)"',s[H:i]).group(1)
ln=lambda h,t,x='':f'<li><a href="{h}"{x}>{t}{seta}</a></li>'
fin=f'''<section aria-labelledby="nv-fh" class="nv-final"><div class="wrap"><div class="nv-painel"><div><h2 id="nv-fh">Fale com um advogado em Congonhinhas <em>pelo WhatsApp</em></h2><p>Conte em poucas linhas o que aconteceu. O escritório responde e combina a conversa presencial em Congonhinhas ou on-line.</p></div>
<figure class="nv-arco"><img alt="" class="f" decoding="async" loading="lazy" src="{U('1505664194779-8beaceb93744',800,1080).replace('fit=crop','fit=crop&amp;crop=right')}"/><img alt="" class="nv-ret cr-ret" decoding="async"/></figure>
<div class="nv-ac"><a class="btn btn-ouro" href="{wf}" rel="noopener" target="_blank"><svg aria-hidden="true"><use href="#i-wa"></use></svg>Falar no WhatsApp</a><button class="btn btn-linha" data-ir="casos" type="button">Qual é o seu caso?</button><ul>{ln('#/o-escritorio','O escritório')}{ln('#/perguntas-frequentes','Perguntas frequentes')}{ln('#/conteudos','Artigos')}{ln(mp,'Como chegar',' rel="noopener" target="_blank"')}</ul></div></div></div></section>'''
s=s[:i]+fin+s[j:]
# --- rodape
i=s.index('<div class="rd-gr"><h4>Onde atendemos</h4>'); j=s.index('</ul></div>',i)+11; on=s[i:j]; s=s[:i]+s[j:]
ul=re.search(r'<ul>.*</ul>',on,re.S).group(0)
tro('<div class="wrap"><div class="rd-base">',f'<div class="wrap"><details class="nv-onde"><summary>Cidades e páginas de atendimento{seta}</summary>{ul}</details><div class="rd-base">')
# --- areas no escritorio
i=s.index('<div class="cr-tiles">',s.index('id="ea-h"')); j=s.index('</div></section>',i); T=s[i:j]
A=re.findall(r'<a class="tl" href="([^"]*)".*?src="([^"]*)".*?<b>(.*?)</b><em>(.*?)</em>',T,re.S); pass
if len(A)<2:   # segmento: uma área só; a lista do escritório mostra os quatro assuntos da página inicial
    import unicodedata
    nz=lambda x:set(w for w in re.sub(r'[^a-z ]',' ',unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower()).split() if len(w)>3)
    A=[]
    for m in re.finditer(r'<article class="ct-p.*?</article>',s[H:],re.S):
        t=m.group(0); u=re.search(r'class="ct-p-foto"[^>]*src="([^"]*)"',t).group(1); ti=re.search(r'<h3>(.*?)</h3>',t).group(1); e=re.search(r'</h3><p>(.*?)</p>',t,re.S).group(1)
        ch=re.findall(r'<a href="([^"]*)">([^<]*)</a>',re.search(r'<div class="chips">(.*?)</div>',t,re.S).group(1)); bt=re.search(r'<a class="btn btn-ouro" href="([^"]*)"',t).group(1)
        melhor=max(ch,key=lambda c:len(nz(c[1])&nz(ti+' '+e))) if ch else (bt,'')
        A.append((melhor[0] if ch and len(nz(melhor[1])&nz(ti+' '+e)) else bt,u,ti,e))
    assert len(A)==4,len(A)
g=lambda u:re.sub(r'w=\d+','w=900',u)
s=s[:i]+'<div class="nv-la"><ol>'+''.join(f'<li{" class=%son%s"%(chr(34),chr(34)) if k==0 else ""}><button aria-expanded="{"true" if k==0 else "false"}" type="button">{t}{seta}</button><div class="d"><div><img alt="" decoding="async" loading="lazy" src="{g(u)}"/><p>{e}</p><a href="{h}">{"Ver o assunto" if h.count("/")>1 else "Ver a área"}</a></div></div></li>' for k,(h,u,t,e) in enumerate(A))+'</ol><div aria-hidden="true" class="nv-fita"><div>'+''.join(f'<img alt="" decoding="async" loading="lazy" src="{g(u)}"/>' for h,u,t,e in A)+'</div></div></div>'+s[j:]
# --- cabeca, estilo e script
tro("<script>try{if(sessionStorage.getItem('rs-ab'))","<script>try{if(!sessionStorage.getItem('nv-ab')&&/^(#\\/?)?$/.test(location.hash)&&!matchMedia('(prefers-reduced-motion:reduce)').matches){sessionStorage.setItem('nv-ab','1');document.documentElement.classList.add('nv-ab');setTimeout(function(){document.documentElement.classList.remove('nv-ab')},6000)}}catch(e){}</script>\n<script>try{if(sessionStorage.getItem('rs-ab'))")
i=s.index('</style>'); s=s[:i]+'\n'+open('nova.css').read()+s[i:]
i=s.rindex('</body>'); s=s[:i]+'<script>'+open('nova.js').read()+'</script>\n'+s[i:]
s=re.sub(r'@@B(\d+):\d+@@',lambda m:b[int(m.group(1))],s)
open('novo.html','w').write(s); print(len(s))
