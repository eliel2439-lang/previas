# ouro_s.py — os dois acertos feitos à mão entre a página nova e o fundo novo (espaço nos títulos; sai o letreiro das áreas; quadros de assunto legíveis)
import re
s=open('novo.html').read()
s=re.sub(r'(<span aria-hidden="true" class="tr"></span></span>)(<span class="pw">)',r'\1 \2',s)
n=0
while '<div aria-hidden="true" class="hm-faixa">' in s:
    i=s.index('<div aria-hidden="true" class="hm-faixa">'); j=s.index('</div></div>',i)+12; s=s[:i]+s[j:]; n+=1
i=s.index('</style>'); s=s[:i]+open('/home/claude/seg/ch/ouro.css').read()+s[i:]
open('ouro.html','w').write(s); print('letreiros',n)
