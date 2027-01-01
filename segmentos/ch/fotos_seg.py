# fotos_seg.py <seg> — fotos do modelo antigo com o texto de onde aparecem
import re,sys
from bs4 import BeautifulSoup
z=re.sub(r'data:[^"\')]+','D',open(f'/home/claude/kit/modelos/modelo-{sys.argv[1]}.html').read()); so=BeautifulSoup(z,'html.parser')
vi={}
def ad(u,t):
    m=re.search(r'photo-[0-9a-f]+-[0-9a-f]+',u or '')
    if m and m[0] not in vi: vi[m[0]]=t
home=so.select_one('section.pg[data-rota=""]')
for b in home.select('.hc-item'): ad(b.get('data-foto'),'SIT '+b.select_one('.hc-t').get_text(' ',strip=True)[:50])
for a in home.select('.ct-p'): ad(a.img['src'],'FRENTE '+a.h3.get_text(strip=True))
for pg in so.select('section.pg'):
    r=pg.get('data-rota')
    for im in pg.select('img'):
        ad(im.get('src'),('PG '+r+' | '+(im.get('alt') or im.find_parent(['a','article','figure','section']).get_text(' ',strip=True)[:40]))[:110])
for k,v in vi.items(): print(k,'|',v)
c=so.select_one('section.pg[data-rota="conteudos"] a.art-c2'); print('CARD',{k:v for k,v in c.attrs.items() if k!='href'} if c else None)
print('FILTROS',[b.get_text(' ',strip=True) for b in so.select('section.pg[data-rota="conteudos"] button')][:12])
