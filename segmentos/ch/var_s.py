# var_s.py entrada saida — a página da área do segmento usa a mesma variação de layout da área trabalhista do modelo geral
# (foto de um lado, texto do outro, prazo em faixa logo depois das situações, quadros de assunto em linha)
import re,sys,os,importlib.util
sp=importlib.util.spec_from_file_location('d',f"/home/claude/seg/dados/{os.environ['SEG']}.py"); d=importlib.util.module_from_spec(sp); sp.loader.exec_module(d); SG=d.SEG
h=open(sys.argv[1]).read(); slug=SG['slug']; MOD='direito-trabalhista'
if slug not in('direito-tributario','direito-trabalhista','direito-civil','direito-do-consumidor'):
    css=''.join(m[1] for m in re.finditer(r'<style[^>]*>(.*?)</style>',h,re.S)); css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
    out=[];pilha=[];i=0;n=0
    tok=re.compile(r'(@(?:media|supports)[^{]*)\{|(@(?:keyframes|font-face|property)[^{]*\{(?:[^{}]|\{[^{}]*\})*\})|([^{}@]+)\{([^{}]*)\}|\}',re.S)
    for m in tok.finditer(css):
        if m[1]: pilha.append(m[1].strip())
        elif m[0]=='}':
            if pilha: pilha.pop()
        elif m[3] and f'[data-rota="{MOD}"]' in m[3]:
            sel=[x.strip() for x in re.split(r',(?![^()]*\))',m[3]) if f'[data-rota="{MOD}"]' in x]
            r=','.join(x.replace(f'[data-rota="{MOD}"]',f'[data-rota="{slug}"]') for x in sel)+'{'+m[4]+'}'
            out.append(''.join(p+'{' for p in pilha)+r+'}'*len(pilha)); n+=1
    assert n>=10,n
    h=h.replace('</head>','<style id="seg-area">'+''.join(out)+'</style></head>',1); print('regras da área copiadas',n)
open(sys.argv[2],'w').write(h)
