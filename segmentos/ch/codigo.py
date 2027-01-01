# codigo.py <arquivo> — compara estilos e scripts do segmento com os do modelo geral (devem ser iguais, fora os dados)
import re,sys,difflib
def blocos(h):
    o=[]
    for m in re.finditer(r'<(style|script)([^>]*)>(.*?)</\1>',h,re.S):
        if 'application/' in m[2] or 'text/plain' in m[2]: continue
        o.append((m[1],m[2].strip(),re.sub(r'data:[\w/+.-]+;(?:charset=[\w-]+;)?base64,[A-Za-z0-9+/=]+','@B@',m[3])))
    return o
G=blocos(open('/home/claude/rev/r4.html').read()); S=blocos(open(sys.argv[1]).read()); print(len(G),len(S)); ok=1
for k,((t,a,x),(t2,a2,y)) in enumerate(zip(G,S)):
    if x==y: continue
    ok=0; X=re.split(r'(?<=[;{}])\s*',x); Y=re.split(r'(?<=[;{}])\s*',y)
    ops=[o for o in difflib.SequenceMatcher(None,X,Y,autojunk=False).get_opcodes() if o[0]!='equal']
    print(k,t,a,len(x),len(y),'diferenças',len(ops))
    for o in ops[:int(sys.argv[2]) if len(sys.argv)>2 else 6]: print('   G:',''.join(X[o[1]:o[2]])[:230].replace('\n',' '),'\n   S:',''.join(Y[o[3]:o[4]])[:230].replace('\n',' '))
print('CODIGO IGUAL' if ok and len(G)==len(S) else 'CODIGO DIFERENTE')
