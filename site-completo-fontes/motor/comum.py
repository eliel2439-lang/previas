"""peças comuns das bases: texto, fotos, logo, mapa, links"""
import re,io,csv,json,base64,unicodedata,urllib.parse,os,copy
from bs4 import BeautifulSoup,Tag,NavigableString
from PIL import Image
AQUI=os.path.dirname(os.path.abspath(__file__))
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX']
def bs(h): return BeautifulSoup(h,'html.parser')
def sem_acento(s):
    s=unicodedata.normalize('NFD',s); return ''.join(c for c in s if unicodedata.category(c)!='Mn')
def slug(s): return re.sub(r'[^a-z0-9]+','-',sem_acento(s.lower())).strip('-')
def esc(s): return (s or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def wa_link(wa,msg): return f'https://wa.me/{wa}?text='+urllib.parse.quote(msg,safe='')
def un(fid,w=900,q=70): return f'https://images.unsplash.com/{fid}?auto=format&fit=crop&w={w}&q={q}'
def un_set(fid,ws=(400,640,900,1200)): return ', '.join(f'{un(fid,w)} {w}w' for w in ws)
def minus(s): return s[:1].lower()+s[1:] if s else s
def parte(h,cidade=None):
    """separa um título em (começo, destaque) para os títulos de duas cores"""
    h=h.strip()
    if ':' in h:
        a,b=h.split(':',1)
        if 6<len(b.strip())<70: return a.strip()+':',b.strip()
    if cidade:
        m=re.search(r'\s(em|de|no|na|para)\s+'+re.escape(cidade)+r'.*$',h)
        if m and m.start()>8: return h[:m.start()].strip(),h[m.start():].strip()
    m=re.search(r'\s(em|de|do|da|para|com|sobre|e)\s+(?=[^ ]+(?: [^ ]+){0,3}$)',h)
    if m and m.start()>8: return h[:m.start()].strip(),h[m.start():].strip()
    p=h.split(' ')
    if len(p)>3: return ' '.join(p[:-2]),' '.join(p[-2:])
    return h,''
def setx(el,txt):
    el.clear(); el.append(NavigableString(txt)); return el
def tt(el,h,cidade=None,S=None):
    """título .tt com <em class="dest">"""
    a,b=parte(h,cidade); el.clear(); el.append(NavigableString(a+(' ' if b else '')))
    if b:
        em=bs('<em class="dest"></em>').em; em.string=b; el.append(em)
    for k in ('aria-label',): el.attrs.pop(k,None)
    return el
def clona(el): return copy.copy(el)
def repete(itens,n):
    """deixa exatamente n irmãos iguais ao 1º (clona ou remove); devolve a lista"""
    itens=list(itens); assert itens
    base=itens[0]; out=itens[:n]
    for x in itens[n:]: x.decompose()
    ult=out[-1]
    while len(out)<n:
        c=clona(itens[len(out)%len(itens)] if len(itens)>len(out)%len(itens) and itens[len(out)%len(itens)].parent is not None else base)
        ult.insert_after(c); ult=c; out.append(c)
    for i,x in enumerate(out):
        if x.get('style') and '--d:' in x['style']: x['style']=re.sub(r'--d:\d+',f'--d:{i}',x['style'])
    return out
# ---------- fotos ----------
def webp64(arq,larg=860,q=78,corte=None):
    im=Image.open(arq).convert('RGB')
    if corte: im=im.crop(corte)
    if im.width>larg: im=im.resize((larg,round(im.height*larg/im.width)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6); return base64.b64encode(b.getvalue()).decode(),im.size
def logo_mono(arq,alt_px=160):
    """recorta o símbolo da logo (parte de cima) e troca o fundo escuro por transparente; devolve data URI png e (w,h)"""
    im=Image.open(arq).convert('RGB'); w,h=im.size
    px=im.load()
    import numpy as np
    a=np.asarray(im).astype('int32'); lum=a.max(axis=2)
    fundo_escuro=lum[:8,:8].mean()<60
    if not fundo_escuro: lum=255-a.min(axis=2)
    cs=np.concatenate([a[:6,:6].reshape(-1,3),a[:6,-6:].reshape(-1,3),a[-6:,:6].reshape(-1,3),a[-6:,-6:].reshape(-1,3)])
    cor_f=np.median(cs,axis=0)
    if cs.std(axis=0).max()<12 and 60<=cor_f.max() and cor_f.min()<=200:   # fundo liso de cor média (ex.: azul-marinho): o símbolo é o que foge da cor do fundo
        lum=np.clip(np.sqrt(((a-cor_f)**2).sum(axis=2))*.7,0,255).astype('int32'); fundo_escuro=cor_f.mean()<128
    linhas=np.where((lum>60).sum(axis=1)>w*0.004)[0]
    # blocos de linhas: o símbolo é o primeiro bloco grande
    blocos=[]; ini=linhas[0]; ant=linhas[0]
    for y in linhas[1:]:
        if y-ant>h*0.02: blocos.append((ini,ant)); ini=y
        ant=y
    blocos.append((ini,ant))
    y0,y1=max(blocos,key=lambda b:b[1]-b[0]) if len(blocos)>1 else (linhas[0],linhas[-1])
    cols=np.where((lum[y0:y1+1]>60).sum(axis=0)>0)[0]; x0,x1=cols[0],cols[-1]
    m=int(h*0.01); box=(max(0,x0-m),max(0,y0-m),min(w,x1+m),min(h,y1+m))
    rec=im.crop(box); r=np.asarray(rec).astype('float32'); l=lum[box[1]:box[3],box[0]:box[2]].astype('float32')
    alfa=np.clip((l-28)/90,0,1)
    rgba=np.dstack([np.clip(r/np.maximum(alfa[...,None],.35),0,255) if fundo_escuro else r,alfa*255]).astype('uint8')
    out=Image.fromarray(rgba,'RGBA'); out=out.resize((round(out.width*alt_px/out.height),alt_px),Image.LANCZOS)
    b=io.BytesIO(); out.save(b,'WEBP',quality=86,method=6)   # WebP: metade do peso do PNG (o símbolo aparece em 3 lugares)
    return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode(),out.size
def favicon(arq,px=64):
    im=Image.open(arq).convert('RGB'); im.thumbnail((px,px)); b=io.BytesIO(); im.save(b,'PNG',optimize=True)
    return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
# ---------- cidades ----------
_MUN=None
UFC={'11':'RO','12':'AC','13':'AM','14':'RR','15':'PA','16':'AP','17':'TO','21':'MA','22':'PI','23':'CE','24':'RN','25':'PB','26':'PE','27':'AL','28':'SE','29':'BA','31':'MG','32':'ES','33':'RJ','35':'SP','41':'PR','42':'SC','43':'RS','50':'MS','51':'MT','52':'GO','53':'DF'}
def municipios():
    global _MUN
    if _MUN is None:
        _MUN=[(r['nome'],UFC[r['codigo_uf']],float(r['latitude']),float(r['longitude']),r['capital']=='1') for r in csv.DictReader(open(f'{AQUI}/mun/csv/municipios.csv',encoding='utf-8'))]
    return _MUN
def geo(cidade,uf):
    k=sem_acento(cidade.lower())
    for n,u,la,lo,c in municipios():
        if u==uf and sem_acento(n.lower())==k: return la,lo
    return None
def capitais(): return {u:(la,lo) for n,u,la,lo,c in municipios() if c}
def troca_fora_b64(html,pares):
    """troca textos sem tocar nos blocos embutidos em base64 (fontes, fotos)"""
    partes=re.split(r'(base64,[A-Za-z0-9+/=]+)',html)
    for i in range(0,len(partes),2):
        for a,b in pares: partes[i]=partes[i].replace(a,b)
    return ''.join(partes)
