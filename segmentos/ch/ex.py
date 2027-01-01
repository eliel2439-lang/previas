import re
s=open('orig.html').read()
b=[]
def f(m):
    b.append(m.group(0)); return f'@@B{len(b)-1}:{len(m.group(0))}@@'
s2=re.sub(r'data:[\w/+.-]+;(?:charset=[\w-]+;)?base64,[A-Za-z0-9+/=]{200,}',f,s)
open('leve.html','w').write(s2)
import json;json.dump(b,open('b.json','w'))
print(len(s),len(s2),len(b))
