#!/usr/bin/env python3
"""conteudo.py <site montado pelo kit .html> <saida.json>
Tira do site montado o conteúdo neutro (sem visual): dados do cliente, páginas, blocos, perguntas, funis, documentos."""
import re,sys,json
from bs4 import BeautifulSoup, NavigableString, Tag
def tx(el):
    return re.sub(r'\s+',' ',el.get_text(' ',strip=True)).strip() if el else ''
def html_in(el):
    return re.sub(r'\s+',' ',el.decode_contents()).strip() if el else ''
def foto(el):
    if not el: return None
    for im in el.find_all('img'):
        s=im.get('src') or im.get('data-src') or im.get('data-ft') or ''
        if 'unsplash' in s: return re.search(r'photo-[\w-]+',s).group(0)
    st=str(el)
    m=re.search(r'images\.unsplash\.com/(photo-[\w-]+)',st)
    return m.group(1) if m else None
def itens(sec):
    out=[]; vistos=set()
    for h in sec.find_all(['h3','h4']):
        card=h
        for _ in range(4):
            if card.parent is None or card.parent is sec: break
            card=card.parent
            if card.name in('a','article','li','details','button') or (card.name=='div' and len(card.find_all(['h3','h4']))==1 and card.find(['p','ul','a'])): 
                if card.name in('a','article','li','details','button'): break
        if id(card) in vistos or card is sec: continue
        if len(card.find_all(['h3','h4']))>1: card=h.parent
        vistos.add(id(card))
        a=card if card.name=='a' else card.find('a',href=True)
        ps=[tx(p) for p in card.find_all('p') if tx(p)]
        lis=[tx(l) for l in card.find_all('li') if tx(l)]
        o={'t':tx(h),'d':ps[0] if ps else '', 'ps':ps[1:],'lis':lis,'href':(a.get('href') if a else None),'wa':(a.get('data-wa') if a else None),'foto':foto(card)}
        ol=card.find(class_=re.compile(r'(^|\s)(olho|tag|selo|num|rot)'))
        if ol and tx(ol)!=o['t']: o['olho']=tx(ol)
        out.append(o)
    return out
OK={'p','ul','ol','li','h2','h3','h4','strong','b','em','a','blockquote','table','thead','tbody','tr','th','td','br'}
def limpo(el):
    """HTML só com parágrafos, listas, títulos e links (sem classes, ícones, botões)"""
    import copy
    e=copy.copy(el)
    for x in e.find_all(['svg','script','style','template','button','input','select','label','img','picture','figure','canvas','nav']): x.decompose()
    for x in e.find_all(True):
        if x.name not in OK: x.unwrap()
        else:
            h=x.get('href') if x.name=='a' else None
            x.attrs={}
            if h: x['href']=h
    out=re.sub(r'\s+',' ',e.decode_contents()).strip()
    return out
def assin(c):
    return (c.name, (c.get('class') or [''])[0])
def grupos(sec):
    """listas repetidas (cartões, passos, abas): filhos irmãos com a mesma marca e classe"""
    out=[]; usados=set()
    for el in sec.find_all(True):
        if any(id(a) in usados for a in el.parents): continue
        if el.name in('svg','select','picture','details','p','h1','h2','h3','h4','summary','button','a') : continue
        fl=[c for c in el.children if isinstance(c,Tag) and c.name not in('svg','script','style','br','template')]
        if len(fl)<2: continue
        cont={}
        for c in fl: cont.setdefault(assin(c),[]).append(c)
        sig,irm=max(cont.items(),key=lambda kv:len(kv[1]))
        irm=[c for c in irm if len(tx(c))>=6]
        if len(irm)<2 or sig[0] in('p','br','span','strong','em','b','i','h2','h3','option','input','label','use','path','circle','source','img','figure','picture','small') : continue
        usados.add(id(el))
        its=[]
        for c in irm:
            tit=c.find(['h3','h4','summary']) or c.find(['strong','b']) or c.find(class_=re.compile(r'(^|[-_])(t|tit|titulo|nome|h)$'))
            t=tx(tit) if tit else ''
            todo=tx(c)
            ps=[tx(x) for x in c.find_all('p') if tx(x)]
            lis=[tx(x) for x in c.find_all('li') if tx(x)] if c.name!='li' or c.find('li') else []
            a=c if c.name=='a' else c.find('a',href=True)
            d=''
            if ps: d=ps[0] if ps[0]!=t else (ps[1] if len(ps)>1 else '')
            if not t:
                t=todo if len(todo)<90 else ''
            if not d and t and todo.startswith(t): d=todo[len(t):].strip() if not lis else ''
            ol=c.find(class_=re.compile(r'(olho|tag|selo|rot|num|n)$'))
            its.append({'t':t,'d':d,'ps':[x for x in ps if x not in(t,d)],'lis':lis,'href':a.get('href') if a else None,'wa':(a.get('data-wa') if a else None) or c.get('data-wa'),'foto':foto(c),'olho':tx(ol) if ol and tx(ol) not in(t,d) else '','id':c.get('id') or c.get('data-id') or c.get('data-sit') or c.get('data-aba'),'todo':todo[:400],'html':limpo(c)})
        out.append({'sig':'.'.join(sig),'n':len(its),'itens':its})
    return out
def faq(sec):
    import copy
    out=[]
    for d in sec.find_all('details'):
        s_=d.find('summary')
        if not s_: continue
        q=tx(s_); e=copy.copy(d)
        for x in e.find_all('summary'): x.decompose()
        for x in e.find_all(['a','button']):
            if re.search(r'Perguntar isso|Copiar link|Perguntas frequentes$',tx(x)): x.decompose()
        a=limpo(e)
        a=re.sub(r'<p>\s*</p>','',a).strip()
        if a and not a.startswith('<'): a='<p>'+a+'</p>'
        if q and a: out.append({'q':q,'a':a})
    return out
def bloco(sec):
    cls=' '.join(sec.get('class',[]))
    h2=sec.find('h2')
    o={'cls':cls,'id':sec.get('id'),'olho':tx(sec.find(class_='olho')),'h2':tx(h2),'h2html':html_in(h2) if h2 else ''}
    its=itens(sec); fq=faq(sec)
    o['itens']=[i for i in its if not any(i['t']==f['q'] for f in fq)]
    o['faq']=fq
    dentro=set()
    for c in sec.find_all(['a','article','li','details']):
        if c.find(['h3','h4']): dentro.update(id(x) for x in c.find_all(['p','li']))
    for d in sec.find_all('details'): dentro.update(id(x) for x in d.find_all(['p','li']))
    o['ps']=[tx(p) for p in sec.find_all('p') if id(p) not in dentro and tx(p) and 'olho' not in (p.get('class') or [])]
    o['lis']=[tx(l) for l in sec.find_all('li') if id(l) not in dentro and not l.find(['h3','h4']) and tx(l)]
    o['btns']=[{'t':tx(a),'href':a.get('href'),'wa':a.get('data-wa')} for a in sec.find_all('a',class_=re.compile(r'\bbtn\b')) if tx(a)]
    o['foto']=foto(sec)
    o['grupos']=grupos(sec)
    o['n']=len(tx(sec))
    o['html']=limpo(sec) if o['n']<9000 else ''
    return o
def main(src,dst):
    t=open(src,encoding='utf-8').read()
    S=BeautifulSoup(t,'lxml')
    dados=json.loads(S.find('script',id='dados').string)
    C={'rotas':[], 'dados':{k:dados[k] for k in dados if k not in('ld','redir','busca','fotoCaso')}, 'ld':dados.get('ld',{}), 'fotoCaso':dados.get('fotoCaso',{}),'busca':dados.get('busca',[])}
    C['ld_site']=[json.loads(s.string) for s in S.find_all('script',type='application/ld+json') if s.string]
    C['meta']={m.get('property') or m.get('name'):m.get('content') for m in S.find_all('meta') if (m.get('property') or m.get('name'))}
    C['canonical']=(S.find('link',rel='canonical') or {}).get('href')
    for pg in S.select('section.pg[data-rota]'):
        r={'rota':pg['data-rota'],'title':pg.get('data-title'),'desc':pg.get('data-desc'),'wa':pg.get('data-wa'),'area':pg.get('data-area'),'cls':' '.join(pg.get('class',[]))}
        h1=pg.find('h1'); r['h1']=tx(h1); r['h1html']=html_in(h1) if h1 else ''
        if h1 is not None:   # título em duas partes (<span>O que é</span> <em>Nome</em>): sem isto as partes viravam uma frase só, sem separação
            _f=[c for c in h1.children if getattr(c,'name',None)]; _t=''.join(c for c in h1.children if isinstance(c,str)).strip()
            if len(_f)==2 and _f[0].name=='span' and _f[1].name=='em' and not _t and tx(_f[0]) and tx(_f[1]): r['h1']=tx(_f[0]).rstrip(' :')+': '+tx(_f[1])
        blocos=[]
        for ch in pg.children:
            if not isinstance(ch,Tag) or ch.name in('script','style','template'): continue
            # desce em invólucros sem conteúdo próprio
            pilha=[ch]
            while pilha:
                x=pilha.pop(0)
                filhos=[c for c in x.children if isinstance(c,Tag)]
                secs=[c for c in filhos if c.name in('section','header') ]
                if x.name=='div' and secs and not x.find(['h2','h1'],recursive=False): pilha=secs+pilha; continue
                if len(tx(x))<12: continue
                blocos.append(bloco(x))
        r['blocos']=blocos
        # topo: 1º bloco com o h1
        C['rotas'].append(r)
    json.dump(C,open(dst,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    return C
if __name__=='__main__':
    C=main(sys.argv[1],sys.argv[2])
    for r in C['rotas']:
        print('\n==',repr(r['rota']),'|',r['h1'][:70])
        for b in r['blocos']:
            print('   ',b['cls'][:30].ljust(30),'| h2:',b['h2'][:40].ljust(40),'| faq',len(b['faq']),'ps',len(b['ps']),'btn',len(b['btns']),'n',b['n'])
            for g in b['grupos']:
                i=g['itens'][0]; print('        G',g['sig'][:22].ljust(22),g['n'],'| t:',i['t'][:38],'| d:',i['d'][:50],'| lis',len(i['lis']),'| href',i['href'],'| foto',bool(i['foto']))
