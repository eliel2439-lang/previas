# passo0.sh <seg> : modelo antigo do segmento com os dados do exemplo Gustavo (igual ao ponto de partida do modelo geral)
set -e; S=$1; D=/home/claude/seg/$S; mkdir -p $D; cd /home/claude/seg
python3 -c "import json;C=json.load(open('gus.json'));C['modelo']='$S';json.dump(C,open('$D/c.json','w'),ensure_ascii=False)"
python3 /home/claude/kit/monta.py $D/c.json $D/orig.html > $D/monta.log
python3 /home/claude/kit/confere.py $D/c.json $D/orig.html | tail -2
python3 /home/claude/kit/mono.py $D/orig.html GM "Gustavo Molonha" $D/mono >/dev/null
python3 - <<P
import re,base64
s=open('$D/orig.html').read(); it=iter(range(17))
s=re.sub(r' data-rosto="[^"]*"','',s)
s,n=re.subn(r'(class="marca" href="#/">(?:<svg.*?</svg>)?<span><b>)Advocacia Gustavo Molonha(</b><small>)\[bairro\] · Congonhinhas(</small>)',r'\1Gustavo Molonha\2Advocacia · Congonhinhas\3',s,flags=re.S); assert n==2,n
s=re.sub(r'(?<![\w-])(src=")?data:image/(?:webp|jpeg|png);base64,[A-Za-z0-9+/=]+',lambda m:(m.group(1) or '')+'data:image/webp;base64,'+base64.b64encode(open('$D/mono/%02d.webp'%next(it),'rb').read()).decode(),s)
open('$D/orig.html','w').write(s); print(len(s))
P
