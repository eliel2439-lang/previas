# aba.py <seg> <rota-sufixo> <k,k,...|todas> [lim] — texto das abas de uma página de assunto do modelo antigo
import re,sys
from bs4 import BeautifulSoup
seg,suf,ks=sys.argv[1:4]; lim=int(sys.argv[4]) if len(sys.argv)>4 else 1200
z=re.sub(r'data:[^"\')]+','D',open(f'/home/claude/kit/modelos/modelo-{seg}.html').read()); so=BeautifulSoup(z,'html.parser')
pg=next(p for p in so.select('section.pg') if p.get('data-rota','').endswith('/'+suf))
print('ROTA',pg['data-rota'],'| desc:',pg.get('data-desc'))
for k,p in enumerate(pg.select('.ab-p')):
    if ks!='todas' and str(k) not in ks.split(','): continue
    d=p.select_one('.docs-g'); docs=[x.get_text(strip=True) for x in d.select('li')] if d else []
    if d: d.decompose()
    t=re.sub(r'\s+',' ',p.get_text(' ',strip=True))
    print(f'--- aba {k}:',t[:lim]); print('   DOCS:',docs)
f=[(a.get_text(strip=True),a['href']) for a in so.select('.af-fontes a')]; print('FONTES do artigo:',f[:12])
