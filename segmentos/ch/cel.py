import re
s=open('fundo.html').read()
def um(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)
foto=re.search(r'<img alt="" class="nv-foto"[^>]*src="([^"]*)"',s).group(1).replace('w=1800','w=800&amp;h=1200')
um('class="nv-quem">','class="nv-quem">@@')
s=re.sub(r'@@(<svg.*?</svg>)?<div class="wrap">',lambda m:(m.group(1) or '')+f'<div class="wrap"><div class="nv-qf"><img alt="" class="f" decoding="async" loading="lazy" src="{foto}"/><img alt="" class="cr-ret" decoding="async"/><div><b>Gustavo Molonha</b><span>Advogado · OAB/PR [número]</span></div></div>',s,count=1,flags=re.S)
assert '@@' not in s[s.index('class="nv-quem"'):s.index('class="nv-quem"')+9000]
um('<div class="nv-painel">','<div class="nv-painel"><svg aria-hidden="true" class="nv-mold"><rect height="100%" pathLength="1" rx="21" width="100%"/></svg>')
# o script antigo da capa deixa de mexer no celular
a="      } else {\n        const q = lim(y / (vh * .7), 0, 1)"; um(a,"      } else if (vw > 760) {\n        const q = lim(y / (vh * .7), 0, 1)")
um("if (innerWidth <= 760) { im.style.removeProperty('--y'); return; }","if (innerWidth <= 760) return;")
um("'Santa Cecília do Pavão': 'São Paulo · ZL'","'Santa Cecília do Pavão': 'Santa Cecília do P.'")
um("'Santa Cecília do Pavão': [1, 0] }","'Santa Cecília do Pavão': [-1, 0] }")
i=s.index('</style>'); s=s[:i]+open('cel.css').read()+s[i:]
i=s.rindex('</body>'); s=s[:i]+'<script>'+open('cel.js').read()+'</script>\n'+s[i:]
open('celular.html','w').write(s)
