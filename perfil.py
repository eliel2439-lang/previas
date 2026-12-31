# perfil.py — página "O advogado", só quando o cliente manda formação. No cliente.json: "perfil": {"texto": ["parágrafo", ...], "formacao": ["item", ...], "atuacao": ["item", ...]}
import re, html, urllib.parse
def perfil(s, C):
    p = C.get('perfil') or {}
    if not (p.get('formacao') or p.get('texto')): return s
    e = html.escape; f = C['genero'] == 'f'; art = 'A advogada' if f else 'O advogado'; nome = f"{C.get('titulo') or ''} {C['pessoa']}".strip()
    wa = 'https://wa.me/55' + C['tel'] + '?text=' + urllib.parse.quote(f"Olá! Vim pelo site da {C['marca']}. Quero marcar uma conversa.", safe='')
    lista = lambda t, it: f'<div><h2>{t}</h2><ul>' + ''.join(f'<li>{e(x)}</li>' for x in it) + '</ul></div>' if it else ''
    foto = '<figure class="pf-foto"><img alt="" class="cr-ret" decoding="async"/></figure>' if C.get('foto') else ''
    pg = (f'<section class="pg" data-desc="{e(nome)}, {"advogada" if f else "advogado"} em {e(C["cidade"])}: formação, atuação e contato." data-rota="o-advogado" data-title="{e(nome)} | {"Advogada" if f else "Advogado"} em {e(C["cidade"])}" data-wa="Olá! Vim pelo site e quero marcar uma conversa.">'
          f'<section class="p-topo pf-topo"><div class="wrap"><div><nav aria-label="Você está em" class="trilha"><a href="#/">Início</a><span aria-hidden="true">/</span><a href="#/o-escritorio">O escritório</a><span aria-hidden="true">/</span><span aria-current="page">{art}</span></nav><h1>{e(nome)}</h1>'
          + ''.join(f'<p class="lead">{e(x)}</p>' for x in p.get('texto', [])) + f'<div class="acoes"><a class="btn btn-ouro" href="{wa}" rel="noopener" target="_blank"><svg aria-hidden="true"><use href="#i-wa"></use></svg>Marcar uma conversa</a></div></div>{foto}</div></section>'
          f'<section class="secao tom-creme cx-leva"><div class="wrap"><div>{lista("Formação", p.get("formacao"))}{lista("Atuação", p.get("atuacao"))}</div></div></section></section>')
    css = '.pf-topo .wrap{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,.8fr);gap:clamp(30px,5vw,80px);align-items:end}.pf-topo{padding-bottom:0}.pf-topo .wrap>div{padding-bottom:70px}.pf-topo h1{font-size:var(--t1);line-height:1}.pf-foto{margin:0}.pf-foto img{display:block;width:100%;max-height:78svh;object-fit:contain;object-position:bottom}@media (max-width:860px){.pf-topo .wrap{grid-template-columns:minmax(0,1fr)}.pf-topo .wrap>div{padding-bottom:20px}}'
    i = re.search(r'<section class="pg"[^>]*data-rota="404"', s).start(); s = s[:i] + pg + s[i:]
    s = s.replace('</head>', f'<style id="perfil">{css}</style></head>', 1)
    return re.sub(r'<a data-ancora="qm-h" href="#/o-escritorio">', '<a href="#/o-advogado">', s)
