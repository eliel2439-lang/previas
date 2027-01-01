import re,math,sys,subprocess,os,base64,shutil
# troca o par preto+amarelo por verde-garrafa + cobre, no site inteiro (codigo, svg, graficos), sem mexer nas fotos
ENT,SAI=sys.argv[1:3]
def lin(c): c/=255; return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def gam(c): c=max(0,min(1,c)); return round(255*(12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055))
def lch(r,g,b):
    r,g,b=lin(r),lin(g),lin(b)
    l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3);m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3);s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    L=.2104542553*l+.793617785*m-.0040720468*s;A=1.9779984951*l-2.428592205*m+.4505937099*s;B=.0259040371*l+.7827717662*m-.808675766*s
    return L,math.hypot(A,B),math.degrees(math.atan2(B,A))%360
def rgb(L,C,H):
    A=C*math.cos(math.radians(H));B=C*math.sin(math.radians(H))
    l=(L+.3963377774*A+.2158037573*B)**3;m=(L-.1055613458*A-.0638541728*B)**3;s=(L-.0894841775*A-1.291485548*B)**3
    return gam(4.0767416621*l-3.3077115913*m+.2309699292*s),gam(-1.2684380046*l+2.6097574011*m-.3413193965*s),gam(-.0041960863*l-.7034186147*m+1.707614701*s)
FICA={(31,44,51),(20,77,55),(95,211,154),(159,232,194),(233,237,239),(134,150,160),(255,255,255),(255,155,122),(255,180,162),(255,120,90),(255,140,110),(255,183,163),(255,213,201)}
def muda(r,g,b):
    if (r,g,b) in FICA: return r,g,b
    if r==g==b and r<3: return r,g,b          # sombra
    L,C,H=lch(r,g,b)
    if L<.42 and C<.032: return rgb(.232+(L-.145)*1.05,.040,172)        # pretos e grafites -> verde-garrafa
    if L<.36 and 40<H<110: return rgb(.25+(L-.18)*.9,.042,172)          # marrons bem escuros
    if 55<H<112 and C>.055:                                             # amarelos -> cobre
        if L>.93: return rgb(.90,.055,55)
        if L>.6: return rgb(min(.86,.795+(L-.875)*.9),.118,50)
        return rgb(L-.02,.10,45)
    if .42<=L<.82 and C<.035: return rgb(min(L+.05,.83),.018,165)       # cinzas de texto
    return r,g,b
def tx(s):
    s=re.sub(r'(#|%23)([0-9A-Fa-f]{6})\b',lambda m:m.group(1)+'%02X%02X%02X'%muda(*[int(m.group(2)[i:i+2],16) for i in (0,2,4)]),s)
    return re.sub(r'(rgba?\(\s*)(\d+)(\s*,\s*)(\d+)(\s*,\s*)(\d+)(?=\s*[,)])',lambda m:'%s%d,%d,%d'%((m.group(1),)+muda(int(m.group(2)),int(m.group(4)),int(m.group(6)))),s)
if __name__=='__main__':
    s=open(ENT).read(); P=re.split(r'(data:[\w/+.-]+;(?:charset=[\w-]+;)?base64,[A-Za-z0-9+/=]+)',s)
    s=''.join(p if i%2 else tx(p) for i,p in enumerate(P))
    extra=open('verde.css').read(); i=s.index('</style>'); s=s[:i]+extra+s[i:]
    open(SAI,'w').write(s)
    if len(sys.argv)<4:   # espacos de foto sem cliente: iniciais na cor nova
        t=tx(open('/home/claude/kit/mono.py').read()).replace('#1b1b1d','#17382F').replace('#0c0c0d','#0B231D'); open('mono_v.py','w').write(t)
        shutil.rmtree('mf',ignore_errors=True); subprocess.run(['python3','mono_v.py',SAI,'GM','Gustavo Molonha','mf'],check=True); it=iter(range(17))
        s=re.sub(r'data:image/(?:webp|jpeg|png);base64,[A-Za-z0-9+/=]+',lambda m:'data:image/webp;base64,'+base64.b64encode(open(f'mf/{next(it):02d}.webp','rb').read()).decode(),s); open(SAI,'w').write(s)
    for h in ('0A0A0B','1B1B1F','FFCB32','FFDA6A','FFF3B3','D9A831','A97A1E','7A560C','A9A49B'): print(h,'%02X%02X%02X'%muda(*[int(h[i:i+2],16) for i in (0,2,4)]),end=' | ')
