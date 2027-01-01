# esq.py <arquivo> [n] — compara o esqueleto (tags e classes) das partes comuns com o modelo geral
import re,sys,difflib
from bs4 import BeautifulSoup
def carrega(f):
    z=re.sub(r'data:[\w/+.-]+;(?:charset=[\w-]+;)?base64,[A-Za-z0-9+/=]+','D',open(f).read()); return BeautifulSoup(z,'html.parser')
def esq(el):
    o=[]
    def v(e,d):
        if not getattr(e,'name',None): return
        if e.name in('svg','script','style'): o.append('  '*d+e.name); return
        c='.'.join(x for x in (e.get('class') or []) if x not in('on','atual','vis','aqui','vai'))
        o.append('  '*d+e.name+('.'+c if c else ''))
        for f in e.children: v(f,d+1)
    v(el,0); return o
G=carrega('/home/claude/rev/r4.html'); S=carrega(sys.argv[1]); N=int(sys.argv[2]) if len(sys.argv)>2 else 8
partes=[('topo','header'),('menu celular','.pm, .painel-menu, #menu'),('rodape','footer.rodape'),('barra','nav.barra')]+[(r,f'section.pg[data-rota="{r}"]') for r in ('','contato','o-escritorio','primeira-consulta','documentos','areas-de-atuacao','conteudos','perguntas-frequentes','politica-de-privacidade','termos-de-uso','404','atendimento-juridico-online','advocacia-em-congonhinhas','advogado-em-nova-fatima')]
for nome,sel in partes:
    a,b=G.select_one(sel),S.select_one(sel)
    if not a or not b: print('##',nome,'FALTA',bool(a),bool(b)); continue
    A,B=esq(a),esq(b)
    ops=[o for o in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes() if o[0]!='equal']
    print('##',nome,len(A),len(B),'diferenças',len(ops))
    for t,i1,i2,j1,j2 in ops[:N]: print('   G:',' | '.join(x.strip() for x in A[i1:i2])[:200],'\n   S:',' | '.join(x.strip() for x in B[j1:j2])[:200])
