# strs.py — textos de um modelo antigo: nós de texto, atributos com texto e valores de texto dos JSON
import re,json,sys
from bs4 import BeautifulSoup,NavigableString,Comment
ATR=('alt','aria-label','title','data-title','data-desc','data-wa','content','placeholder','data-x','data-n','data-de','data-cursor','data-alt','data-msg','data-t','data-q')
def textos(f):
    s=open(f).read(); z=re.sub(r'data:[\w/+.-]+;(?:charset=[\w-]+;)?base64,[A-Za-z0-9+/=]+','D',s); so=BeautifulSoup(z,'html.parser'); o=[]
    for sc in so.find_all('script'):
        if sc.get('id')=='dados' or sc.get('type')=='application/ld+json':
            def v(x):
                if isinstance(x,str): o.append(('J',x))
                elif isinstance(x,list): [v(y) for y in x]
                elif isinstance(x,dict): [v(y) for y in x.values()]
            try: v(json.loads(sc.string))
            except Exception as e: pass
    for sc in so.find_all(['script','style']): sc.decompose()
    for e in so.find_all(True):
        for a in ATR:
            if e.get(a) and re.search(r'[A-Za-zÀ-ÿ]{3}',e[a]): o.append(('A',e[a]))
    for t in so.find_all(string=True):
        if isinstance(t,Comment): continue
        x=str(t)
        if x.strip(): o.append(('T',x))
    return o
if __name__=='__main__':
    A=textos(sys.argv[1]); B=set(x for _,x in textos(sys.argv[2]))
    un=list(dict.fromkeys(A)); esp=[(k,x) for k,x in un if x not in B and re.search(r'[A-Za-zÀ-ÿ]{3}',x)]
    import collections
    print('total',len(A),'unicos',len(un),'especificos',len(esp),'palavras',sum(len(x.split()) for _,x in esp),collections.Counter(k for k,_ in esp))
    json.dump(esp,open(sys.argv[3],'w'),ensure_ascii=False,indent=0)
