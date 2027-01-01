# pz.py — põe na página inicial do segmento a parte dos prazos (régua), que só o modelo geral tinha. uso: pz.py entrada saida  (SEG no ambiente)
import re,sys,os,math,importlib.util,urllib.parse
sp=importlib.util.spec_from_file_location('d',f"/home/claude/seg/dados/{os.environ['SEG']}.py"); d=importlib.util.module_from_spec(sp); sp.loader.exec_module(d); S=d.SEG
s=open(sys.argv[1]).read()
if 'class="secao cr-prazos"' in s:   # o modelo já tinha a régua, com menos prazos: sai a antiga
    _i=s.index('class="secao cr-prazos"'); _i=s.rindex('<section',0,_i); _j=s.index('</section>',_i)+10; print('prazos antigos saem',len(re.findall('class="pz-c"',s[_i:_j]))); s=s[:_i]+s[_j:]
for _a,_b in S.get('conserta',[]):
    assert _a in s,_a[:60]; s=s.replace(_a,_b)
for _a,_b in S.get('fotos',{}).items():
    assert _a in s,_a; s=s.replace(_a,_b)
P=S['prazos']; mx=max(p[2] for p in P); X=lambda dd:math.log(1+dd)/math.log(1+mx)
ticks=[(1,'1 dia'),(30,'1 mês'),(182,'6 meses'),(365,'1 ano'),(730,'2 anos'),(1825,'5 anos')]
usados=[p[2] for p in P]
tk=[(dd,t) for dd,t in ticks if dd<mx and all(abs(X(dd)-X(u))>.075 for u in usados)][:4]
rot=lambda p:f'{p[0]} {p[1]}'
reg=''.join(f'<span class="pz-t" style="--x:{X(dd):.4f}">{t}</span>' for dd,t in tk)
ordem=sorted(range(len(P)),key=lambda k:P[k][2])
reg+=''.join(f'<span class="pz-m{" pz-baixo" if n%2 else ""}" data-k="{k}" style="--x:{X(P[k][2]):.4f}"><i></i><b>{rot(P[k])}</b></span>' for n,k in enumerate(ordem))
wa=re.search(r'https://wa\.me/(\d+)\?',s)[1]; marca=re.search(r'Vim pelo site da ([^.]+?)(?: e |\.)',urllib.parse.unquote(re.search(r'https://wa\.me/\d+\?text=([^"]*)',s)[1]))[1]
seta='<svg aria-hidden="true"><use href="#i-seta"></use></svg>'
cards=''.join(f'<article class="pz-c" data-k="{k}"><b class="pz-n"><span data-to="{p[0]}">{p[0]}</span><small>{p[1]}</small></b><p>{p[3]}</p><small class="pz-lei">{p[4]}</small><a class="pz-link" href="#/{p[5]}">Entenda o prazo {seta}</a></article>' for k,p in enumerate(P))
lista=', '.join(rot(P[k]) for k in ordem[:-1])+' e '+rot(P[ordem[-1]])
h2a,h2b=S['pz_h2']
sec=f'''<section aria-labelledby="pz-h" class="secao cr-prazos"><div class="wrap">
<div class="pz-cab"><div><span class="olho">Prazos que não podem passar</span><h2 id="pz-h">{h2a} <em>{h2b}</em></h2></div>
<p>Alguns direitos têm prazo para serem pedidos. Role para ver a régua do tempo, ou escolha a situação e a data para fazer a conta.</p></div>
<div aria-label="Régua do tempo com os prazos de {lista}" class="pz-regua" role="img"><div class="pz-linha"><i class="pz-fill"></i></div>{reg}
<span class="pz-zero">Dia do fato</span><span aria-hidden="true" class="pz-agora"><i></i><em>hoje</em></span></div>
<div class="pz-calc"></div>
<div class="pz-cards">{cards}</div>
<p class="pz-nota">Prazos gerais. A data de início e os detalhes de cada caso podem mudar a contagem. A conta acima é aproximada e não substitui a análise do advogado.</p></div></section>'''
a='<section aria-labelledby="mp-h"'; assert s.count(a)==1; s=s.replace(a,sec+a)
open(sys.argv[2],'w').write(s); print('prazos',[rot(p) for p in P],'marcas',[t for _,t in tk])
