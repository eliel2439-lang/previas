# _poe.py <seg> <arquivo com PROB=... ART=...> — troca a linha "PROB=[];ART=[]" do módulo pelo conteúdo
import sys
p=sys.argv[1]+'.py'; s=open(p).read(); n=open(sys.argv[2]).read()
assert 'PROB=[];ART=[]' in s; open(p,'w').write(s.replace('PROB=[];ART=[]\n',n)); compile(open(p).read(),p,'exec'); print(p,'ok')
