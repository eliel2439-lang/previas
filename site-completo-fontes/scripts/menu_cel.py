#!/usr/bin/env python3
"""Menu de celular e barra de baixo no padrão dos sites do Eliel (30/dez/2026).

uso:  python3 menu_cel.py <index.html> [saida.html]
      ou, de outro script:  from menu_cel import aplica;  html = aplica(html)

O menu antigo era uma lista de 8 nomes em letra grande. O Eliel reprovou ("muito simples") e apontou os menus dos
modelos dele: busca, áreas em quadros com foto, atalhos com ícone, "não sei qual é o meu caso" e WhatsApp e Ligar
presos embaixo. Este arquivo refaz isso do zero, com as cores e fontes do próprio site (variáveis CSS).

Tudo sai do próprio HTML do site (links do menu antigo, páginas, fotos das áreas, telefone, WhatsApp, endereço,
horário): nada é inventado. O que o site não tem não aparece (sem endereço, sem "Como chegar").
O MESMO arquivo vive na site-completo (scripts/menu_cel.py) e na site-celular: mudou num, copiar para o outro.
"""
import html as H, json, re, sys, urllib.parse

I = {  # ícones de traço, 24x24
    'lupa': '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
    'casa': '<path d="M4 11.5 12 4l8 7.5"/><path d="M6.5 10v9.5h11V10"/>',
    'grade': '<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/>',
    'predio': '<path d="M3.5 20.5h17"/><path d="M5 20.5V9l7-4.5L19 9v11.5"/><path d="M9 20.5v-6M12 20.5v-6M15 20.5v-6"/>',
    'doc': '<path d="M7 3.5h7l4 4v13H7z"/><path d="M14 3.5v4h4M10 12h5M10 15.5h5"/>',
    'duvida': '<circle cx="12" cy="12" r="8.5"/><path d="M9.6 9.6a2.5 2.5 0 1 1 3.6 2.3c-.8.5-1.2 1-1.2 2M12 16.8v.2"/>',
    'relogio': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    'tel': '<path d="M6.5 4h3l1.5 4-2 1.5a11 11 0 0 0 5.5 5.5l1.5-2 4 1.5v3a1.5 1.5 0 0 1-1.6 1.5A15.5 15.5 0 0 1 5 5.6 1.5 1.5 0 0 1 6.5 4Z"/>',
    'pino': '<path d="M12 21s6.5-6 6.5-11a6.5 6.5 0 0 0-13 0c0 5 6.5 11 6.5 11Z"/><circle cx="12" cy="10" r="2.3"/>',
    'video': '<rect x="3.5" y="6.5" width="12" height="11" rx="2"/><path d="m15.5 10.5 5-3v9l-5-3"/>',
    'balanca': '<path d="M12 4v16M7 20h10M5 7h14"/><path d="M5 7 2.5 13a2.6 2.6 0 0 0 5 0L5 7ZM19 7l-2.5 6a2.6 2.6 0 0 0 5 0L19 7Z"/>',
    'seta': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'x': '<path d="m6 6 12 12M18 6 6 18"/>',
}
WA = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3 1 2.5c.1.2 1.6 2.5 4 3.5 1.5.6 2 .7 2.8.6.4-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>'


def ic(k): return f'<svg class="mc-i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I[k]}</svg>'
def esc(t): return H.escape(str(t), quote=True)
def limpo(t): return ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', t)).split())
def norm(t):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')


CSS = r'''
.mc [hidden]{display:none!important}
.mn.mc{clip-path:none;opacity:0;transform:translateY(-10px);transition:opacity .28s var(--ease,ease),transform .28s var(--ease,ease),visibility 0s .28s}
.menu-aberto .mn.mc{opacity:1;transform:none;transition:opacity .28s var(--ease,ease),transform .28s var(--ease,ease)}
.mc-in{max-width:720px;margin:0 auto;padding:calc(var(--mc-topo,84px) + 14px) 16px 18px;display:grid;gap:14px}
.mc-busca{position:relative;margin:0}
.mc-busca .mc-i{position:absolute;left:16px;top:50%;width:20px;height:20px;transform:translateY(-50%);color:var(--ac);pointer-events:none}
.mc-busca input{width:100%;height:52px;padding:0 16px 0 46px;border-radius:26px;border:1px solid var(--line-2,var(--line));background:var(--bg-2);color:var(--ink);font:500 16px/1 var(--fx,inherit);outline:0;-webkit-appearance:none;appearance:none}
.mc-busca input::placeholder{color:var(--ink-3);opacity:1}
.mc-busca input:focus{border-color:var(--ac);box-shadow:0 0 0 3px color-mix(in srgb,var(--ac) 22%,transparent)}
.mc-res{display:grid;gap:8px}
.mc-res a{display:flex;align-items:center;gap:12px;min-height:56px;padding:10px 14px;border-radius:14px;background:var(--bg-2);border:1px solid var(--line);color:var(--ink);text-decoration:none;font:500 1rem/1.3 var(--fx,inherit)}
.mc-res a small{display:block;font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ac);margin-bottom:2px}
.mc-res a .mc-i{flex:none;width:18px;height:18px;margin-left:auto;color:var(--ink-3)}
.mc-nada{display:none;margin:0;padding:14px;border-radius:14px;border:1px dashed var(--line-2,var(--line));color:var(--ink-2);font-size:1rem;line-height:1.45}
.mc-res.vazio .mc-nada{display:block}.mc-nada a{color:var(--ac);font-weight:600}
.mc-corpo{display:grid;gap:14px}
.mc-ro{margin:4px 0 -4px;font:600 .72rem/1 var(--fx,inherit);letter-spacing:.2em;text-transform:uppercase;color:var(--ac)}
.mc-areas{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.mc-a{position:relative;display:flex;align-items:flex-end;min-height:132px;padding:12px;border-radius:18px;overflow:hidden;isolation:isolate;background:linear-gradient(140deg,var(--bg-3,var(--bg-2)),var(--bg-2));border:1px solid var(--line);color:#fff;text-decoration:none}
.mc-a img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2}
.mc-a::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(0,0,0,.08) 0%,rgba(0,0,0,.46) 46%,rgba(0,0,0,.86) 100%)}
.mc-a b{display:block;font:var(--tw,400) 1.16rem/1.14 var(--ft,inherit);letter-spacing:-.01em;text-wrap:balance}
.mc-a small{display:block;margin-top:4px;font:500 .78rem/1.2 var(--fx,inherit);color:rgba(255,255,255,.78)}
.mc-a>.mc-i{position:absolute;top:10px;right:10px;width:30px;height:30px;padding:7px;border-radius:50%;background:rgba(0,0,0,.42);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);color:#fff}
.mc-a.ativo{border-color:var(--ac);box-shadow:0 0 0 1px var(--ac)}
.mc-areas.impar .mc-a:last-child{grid-column:1/-1;min-height:104px}
.mc-areas.um{grid-template-columns:1fr}
.mc-ass{display:flex;gap:8px;overflow-x:auto;margin:0 -16px;padding:2px 16px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.mc-ass::-webkit-scrollbar{display:none}
.mc-ass a{flex:none;display:inline-flex;align-items:center;min-height:44px;padding:0 15px;border-radius:22px;border:1px solid var(--line-2,var(--line));color:var(--ink);text-decoration:none;font:500 .92rem/1 var(--fx,inherit);white-space:nowrap}
.mc-g{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.mc-b{display:flex;align-items:center;gap:10px;min-height:56px;padding:8px 14px;border-radius:14px;background:var(--bg-2);border:1px solid var(--line);color:var(--ink);text-decoration:none;font:600 .98rem/1.2 var(--fx,inherit)}
.mc-b .mc-i{flex:none;width:21px;height:21px;color:var(--ac)}
.mc-b.ativo{border-color:var(--ac)}
.mc-g.impar .mc-b:last-child{grid-column:1/-1}
.mc-nsei{display:flex;align-items:center;justify-content:center;gap:10px;min-height:56px;padding:8px 14px;border-radius:14px;border:1px dashed color-mix(in srgb,var(--ac) 60%,transparent);color:var(--ac);text-decoration:none;font:600 1rem/1.2 var(--fx,inherit)}
.mc-nsei .mc-i{width:21px;height:21px}
.mc-pe{position:sticky;bottom:0;z-index:2;padding:12px 16px calc(12px + env(safe-area-inset-bottom));background:color-mix(in srgb,var(--bg) 92%,transparent);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border-top:1px solid var(--line)}
.mc-pb{max-width:688px;margin:0 auto;display:grid;grid-template-columns:1.25fr 1fr;gap:10px}
.mc-pb a{display:flex;align-items:center;justify-content:center;gap:9px;min-height:52px;border-radius:26px;text-decoration:none;font:700 1rem/1 var(--fx,inherit)}
.mc-pb svg{width:21px;height:21px;flex:none}
.mc-wa{background:var(--ac);color:var(--ac-ink,#fff)}
.mc-li{border:1px solid var(--line-2,var(--line));color:var(--ink)}
.mc-st{max-width:688px;margin:9px auto 0;padding-left:5px;display:flex;align-items:center;gap:8px;font:500 .8rem/1.3 var(--fx,inherit);color:var(--ink-2);white-space:nowrap;overflow:hidden}
.mc-st.cp-st{border:0;padding:0;background:none;border-radius:0;box-shadow:none}
.mc-st i{flex:none;width:8px;height:8px;border-radius:50%;background:var(--ink-3)}
.mc-st.aberto i{background:#35c46f;box-shadow:0 0 0 4px rgba(53,196,111,.18)}
.mc-st em{font-style:normal;color:var(--ink-3);overflow:hidden;text-overflow:ellipsis}
.mc-corpo>*,.mc-busca{opacity:0;transform:translateY(12px)}
.menu-aberto .mc-corpo>*,.menu-aberto .mc-busca{opacity:1;transform:none;transition:opacity .4s var(--ease,ease),transform .5s var(--ease,ease);transition-delay:calc(.06s + var(--k,0)*.045s)}
@media (prefers-reduced-motion:reduce){.mn.mc,.mc-corpo>*,.mc-busca{transition:none!important;transform:none!important}.menu-aberto .mc-corpo>*,.menu-aberto .mc-busca{opacity:1}}
@media (max-width:359px){.mc-a b{font-size:1.04rem}.mc-b{font-size:.92rem;padding:8px 10px}}
/* ---- barra de baixo: só no celular; no lugar do botão redondo que ficava em cima do texto ---- */
.bz{display:none}
@media (max-width:960px){
.bz{position:fixed;left:0;right:0;bottom:0;z-index:85;display:grid;grid-template-columns:1fr 1fr 1fr 1.7fr;gap:6px;align-items:center;padding:7px max(10px,env(safe-area-inset-right)) calc(7px + env(safe-area-inset-bottom)) max(10px,env(safe-area-inset-left));background:color-mix(in srgb,var(--bg) 90%,transparent);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);border-top:1px solid var(--line);transition:transform .3s var(--ease,ease)}
.bz a,.bz button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:50px;padding:0;border:0;border-radius:14px;background:none;color:var(--ink-2);text-decoration:none;font:600 .7rem/1 var(--fx,inherit);letter-spacing:.02em;cursor:pointer;-webkit-tap-highlight-color:transparent}
.bz .mc-i{width:22px;height:22px}
.bz a.ativo{color:var(--ac)}
.bz a.bz-wa{flex-direction:row;gap:8px;background:var(--ac);color:var(--ac-ink,#fff);font-size:.95rem;font-weight:700;letter-spacing:0}
.bz-wa svg{width:21px;height:21px}
.menu-aberto .bz{transform:translateY(110%)}
a.zap{display:none!important}
body{padding-bottom:calc(64px + env(safe-area-inset-bottom))}
.ck{left:10px!important;right:10px;bottom:calc(74px + env(safe-area-inset-bottom))!important;max-width:none!important}
}
/* celular deitado: pouca altura. A barra fica baixa, com ícone e nome lado a lado */
@media (max-height:480px) and (orientation:landscape) and (max-width:960px){.bz{padding-top:4px;padding-bottom:calc(4px + env(safe-area-inset-bottom))}.bz a,.bz button{min-height:44px;flex-direction:row;gap:7px;font-size:.78rem}.bz .mc-i{width:19px;height:19px}body{padding-bottom:calc(54px + env(safe-area-inset-bottom))}.menu-aberto .bz{transform:translateY(110%)}.mc-in{padding-left:max(16px,env(safe-area-inset-left));padding-right:max(16px,env(safe-area-inset-right))}.mc-areas{grid-template-columns:repeat(3,1fr)}.mc-areas.impar .mc-a:last-child{grid-column:auto;min-height:132px}.mc-g{grid-template-columns:repeat(3,1fr)}.mc-a{min-height:110px}.mc-pe{position:static}}
/* teclado aberto: o que fica preso embaixo sai da frente (a pessoa está digitando) */
.mc-digita .mc-pe{display:none}
.teclado .bz{display:none}
@media print{.bz{display:none!important}}
'''

JS = r'''(()=>{const m=document.getElementById('menu');if(!m||!m.classList.contains('mc'))return;
const tp=document.querySelector('header');const alt=()=>{if(tp)m.style.setProperty('--mc-topo',Math.round(tp.getBoundingClientRect().height)+'px')};alt();addEventListener('resize',alt);
const q=m.querySelector('.mc-busca input'),res=m.querySelector('.mc-res'),corpo=m.querySelector('.mc-corpo');
const nm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
if(q&&res){const its=[...res.querySelectorAll('a[data-b]')];
const busca=()=>{const p=nm(q.value).split(/\s+/).filter(x=>x.length>1);let n=0;its.forEach(a=>{const ok=p.length>0&&n<7&&p.every(x=>a.dataset.b.includes(x));a.hidden=!ok;if(ok)n++});res.hidden=!p.length;corpo.hidden=p.length>0;res.classList.toggle('vazio',p.length>0&&!n)};
q.addEventListener('input',busca);q.form.addEventListener('submit',e=>{e.preventDefault();const a=its.find(a=>!a.hidden);if(a)a.click();else q.blur()});
m._limpa=()=>{if(q.value){q.value='';busca()}};
q.addEventListener('focus',()=>m.classList.add('mc-digita'));q.addEventListener('blur',()=>setTimeout(()=>{if(!q.value)m.classList.remove('mc-digita')},160))}
/* janela de verdade: o resto da página fica inerte, Esc e o botão voltar do aparelho fecham, e o foco vai para o menu */
const B=document.body,fora=[document.querySelector('main'),document.querySelector('footer'),document.querySelector('.bz')],btM=()=>document.querySelector('[data-menu]');let aberto=false,porLink=false;
m.addEventListener('click',e=>{if(e.target.closest('a[href]'))porLink=true},true);
new MutationObserver(()=>{const ab=B.classList.contains('menu-aberto');if(ab===aberto)return;aberto=ab;alt();fora.forEach(x=>{if(x)x.inert=ab});
 if(ab){porLink=false;try{if(!(history.state&&history.state.mc))history.pushState({mc:1},'')}catch(e){}try{m.focus({preventScroll:true})}catch(e){}}
 else{m.classList.remove('mc-digita');if(m._limpa)m._limpa();try{if(history.state&&history.state.mc&&!porLink)history.back()}catch(e){}const b=btM();if(b&&!porLink)try{b.focus({preventScroll:true})}catch(e){}}}).observe(B,{attributes:true,attributeFilter:['class']});
addEventListener('popstate',()=>{if(B.classList.contains('menu-aberto')){porLink=true;const b=btM();if(b)b.click()}});
addEventListener('keydown',e=>{if(e.key==='Escape'&&B.classList.contains('menu-aberto')){const b=btM();if(b)b.click()}});
if(window.visualViewport)visualViewport.addEventListener('resize',()=>document.documentElement.classList.toggle('teclado',visualViewport.height<innerHeight*.72));
const ns=m.querySelector('.mc-nsei[data-sit]');if(ns)ns.addEventListener('click',()=>setTimeout(()=>{const g=document.querySelector('.pg:not([hidden]) .fn-grade, .pg:not([hidden]) .fn-abas');if(g)(g.closest('section')||g).scrollIntoView({behavior:'smooth',block:'start'})},420));
const bz=document.querySelector('.bz');if(bz){const w=bz.querySelector('.bz-wa');
const cp=e=>{const p=document.querySelector('.pg:not([hidden])'),msg=p&&p.dataset.wa,l=e.currentTarget;if(msg)l.href=l.href.split('?')[0]+'?text='+encodeURIComponent(msg)};/* a mensagem pronta é a da página em que a pessoa está */
[w,m.querySelector('.mc-wa')].forEach(l=>{if(l){l.addEventListener('pointerdown',cp);l.addEventListener('click',cp)}});
const ab=bz.querySelector('[data-abre]');if(ab)ab.addEventListener('click',()=>{const b=document.querySelector('[data-menu]');if(b)b.click()});
const ini=bz.querySelector('.bz-ini'),at=()=>{if(ini)ini.classList.toggle('ativo',!location.hash.replace(/^#\/?/,''))};at();addEventListener('hashchange',at)}
})();'''


def dados(t):
    """tira do próprio site o que o menu precisa"""
    d = {}
    mn = re.search(r'<div class="mn[^"]*" id="menu".*?(?=<main id="conteudo">)', t, re.S)
    if not mn: return None
    velho = mn.group(0)
    secs = [(m.group(1), m.start()) for m in re.finditer(r'<section class="pg"[^>]*data-rota="([^"]*)"', t)]
    fim = {r: (secs[i + 1][1] if i + 1 < len(secs) else len(t)) for i, (r, _) in enumerate(secs)}
    ini = dict(secs); rotas = [r for r, _ in secs]
    def corpo(r): return t[ini[r]:fim[r]] if r in ini else ''
    def h1(r):
        m = re.search(r'<h1[^>]*>(.*?)</h1>', corpo(r), re.S)
        return limpo(m.group(1)) if m else ''
    # links do menu antigo (ou do menu novo, se já foi aplicado: aí vem do JSON guardado)
    g = re.search(r'<script type="application/json" id="mc-dados">(.*?)</script>', t, re.S)
    if g:
        try: links = json.loads(g.group(1))
        except Exception: links = []
    else:
        links = [(H.unescape(r), limpo(n)) for r, n in re.findall(r'<a href="#/([^"]*)" data-rota-link>(?:<span class="mn-n">\d+</span>)?(.*?)</a>', velho, re.S)]
    d['links'] = links
    filhos = lambda r: [x for x in rotas if x.startswith(r + '/')]
    fixas = {'', 'o-escritorio', 'conteudos', 'perguntas-frequentes', 'contato', 'atendimento-juridico-online'}
    areas = []
    for r, n in links:
        if r in fixas or r not in ini or not filhos(r): continue
        areas.append({'rota': r, 'nome': n, 'assuntos': [(x, h1(x)) for x in filhos(r)]})
    if not areas:   # uma área só: a página de área que tem páginas de assunto
        for r in rotas:
            if r and '/' not in r and r not in fixas and not r.startswith('conteudos') and filhos(r) and not re.match(r'advog|advocacia-em', r):
                areas.append({'rota': r, 'nome': h1(r)[:48], 'assuntos': [(x, h1(x)) for x in filhos(r)]})
    usadas = set()
    for a in areas:
        ids = re.findall(r'photo-[0-9a-f]+-[0-9a-f]+', corpo(a['rota']))
        a['foto'] = next((i for i in ids if i not in usadas), ids[0] if ids else None)
        if a['foto']: usadas.add(a['foto'])
    d['areas'] = areas[:6]
    outros = [(r, n) for r, n in links if r not in {a['rota'] for a in areas} and r != '']
    d['outros'] = outros
    m = re.search(r'href="tel:(\+?\d+)"[^>]*>([^<]{6,24})<', t); d['tel'] = m.group(1) if m else None; d['tel_fmt'] = m.group(2).strip() if m else ''
    m = re.search(r'<a class="zap" href="(https://wa\.me/(\d+)\?text=[^"]*)"', t) or re.search(r'href="(https://wa\.me/(\d+)\?text=[^"]*)"', t)
    d['wa'] = H.unescape(m.group(1)) if m else None; d['wa_num'] = m.group(2) if m else None
    m = re.search(r'href="https://www\.google\.com/maps/search/\?api=1&amp;query=([^"]+)"', t)
    d['destino'] = m.group(1) if m else None
    m = re.search(r'data-hor="([^"]+)"', t); d['hor'] = m.group(1) if m else None
    dd = [limpo(x) for x in re.findall(r'<p class="mn-dado">(.*?)</p>', velho, re.S)]
    m = re.search(r'<p class="mc-st[^>]*data-txt="([^"]*)"[^>]*data-local="([^"]*)"', velho)
    d['horario'] = H.unescape(m.group(1)) if m else (dd[0] if dd else ''); d['local'] = H.unescape(m.group(2)) if m else (dd[1] if len(dd) > 1 else '')
    d['nome'] = limpo((re.search(r'<title>(.*?)</title>', t, re.S) or [0, ''])[1])
    d['sit'] = 'fn-op' in corpo('')
    # índice da busca: páginas (pelo H1) e perguntas (cada uma leva à página em que está)
    fora = ('404', 'politica-', 'termos-')
    idx = []; vistos = set()
    tipo = lambda r: 'Artigo' if r.startswith('conteudos/') else 'Cidade' if re.match(r'advog|advocacia-em', r) else 'Assunto' if '/' in r else 'Página'
    nomes_area = {a['rota']: a['nome'] for a in areas}
    for r in rotas:
        if not r or r.startswith(fora): continue
        tt = h1(r)
        if tt and tt not in vistos: vistos.add(tt); idx.append((r, 'Área' if r in nomes_area else tipo(r), tt, ''))
    for r in rotas:
        if r.startswith(fora) or r == 'perguntas-frequentes': continue
        for s in re.findall(r'<summary[^>]*>(.*?)</summary>', corpo(r), re.S)[:8]:
            p = re.sub(r'^\d{1,2}\s*', '', limpo(s))
            if p.endswith('?') and p not in vistos and len(p) < 120 and len(idx) < 150: vistos.add(p); idx.append((r, 'Pergunta', p, ''))
    d['busca'] = idx
    return d


def monta(d):
    """devolve (menu, barra) em HTML"""
    tem = {r for r, _ in d['links']}
    wa_base = f"https://wa.me/{d['wa_num']}?text=" if d.get('wa_num') else None
    def wa(msg): return esc(wa_base + urllib.parse.quote(msg, safe='')) if wa_base else '#/contato'
    foto = lambda i: f'https://images.unsplash.com/{i}?auto=format&fit=crop&w=520&q=70'
    k = 0
    def passo():
        nonlocal k; k += 1; return f' style="--k:{k}"'
    P = []
    if d['areas']:
        n = len(d['areas']); cls = ' um' if n == 1 else ' impar' if n % 2 else ''
        P.append(f'<p class="mc-ro"{passo()}>{"Área de atuação" if n == 1 else "Áreas de atuação"}</p>')
        qs = ''
        for a in d['areas']:
            na = len(a['assuntos']); sub = f'<small>{na} assunto{"s" if na != 1 else ""}</small>' if na else ''
            img = f'<img src="{esc(foto(a["foto"]))}" alt="" loading="lazy" decoding="async">' if a.get('foto') else ''
            qs += f'<a class="mc-a" href="#/{esc(a["rota"])}" data-rota-link>{img}<span><b>{esc(a["nome"])}</b>{sub}</span>{ic("seta")}</a>'
        P.append(f'<div class="mc-areas{cls}"{passo()}>{qs}</div>')
        ass = [x for a in d['areas'] for x in a['assuntos'] if x[1]]
        if len(ass) > 1:
            def curto(tx):
                tx = re.split(r'[:|]| em [A-ZÁÉÍÓÚ]', tx)[0].strip()
                return tx if len(tx) <= 34 else tx[:33].rsplit(' ', 1)[0] + '…'
            P.append(f'<div class="mc-ass" aria-label="Assuntos"{passo()}>' + ''.join(f'<a href="#/{esc(r)}">{esc(curto(n))}</a>' for r, n in ass[:10]) + '</div>')
    ICO_DE = {'o-escritorio': 'predio', 'conteudos': 'doc', 'perguntas-frequentes': 'duvida', 'contato': 'relogio', 'atendimento-juridico-online': 'video'}
    NOME_DE = {'conteudos': 'Artigos', 'contato': 'Contato e horário'}
    bs = []
    for r, n in d['outros']:
        bs.append(f'<a class="mc-b" href="#/{esc(r)}" data-rota-link>{ic(ICO_DE.get(r, "doc"))}<span>{esc(NOME_DE.get(r, n))}</span></a>')
    if d.get('tel'): bs.append(f'<a class="mc-b" href="tel:{esc(d["tel"])}">{ic("tel")}<span>Ligar</span></a>')
    if d.get('destino'): bs.append(f'<a class="mc-b" href="https://www.google.com/maps/dir/?api=1&amp;destination={d["destino"]}" target="_blank" rel="noopener" data-ev="clique_mapa">{ic("pino")}<span>Como chegar</span></a>')
    if bs:
        P.append(f'<p class="mc-ro"{passo()}>O escritório</p>')
        P.append(f'<div class="mc-g{" impar" if len(bs) % 2 else ""}"{passo()}>{"".join(bs)}</div>')
    if d.get('sit'): P.append(f'<a class="mc-nsei" href="#/" data-sit{passo()}>{ic("balanca")}Não sei qual é o meu caso</a>')
    elif wa_base: P.append(f'<a class="mc-nsei" href="{wa("Olá! Vim pelo site e não sei em qual área o meu caso se encaixa. Pode me orientar?")}" target="_blank" rel="noopener"{passo()}>{ic("balanca")}Não sei qual é o meu caso</a>')
    res = ''.join(f'<a href="#/{esc(r)}" data-b="{esc(norm(tp + " " + tt))}" hidden><span><small>{esc(tp)}</small>{esc(tt)}</span>{ic("seta")}</a>' for r, tp, tt, _ in d['busca'])
    nada = f'<p class="mc-nada">Não achei nada com essas palavras. <a href="{wa("Olá! Vim pelo site e tenho uma dúvida.")}" target="_blank" rel="noopener">Perguntar no WhatsApp</a></p>'
    st = ''
    if d.get('horario') or d.get('local'):
        hor = f' data-hor="{d["hor"]}"' if d.get('hor') else ''
        st = (f'<p class="mc-st cp-st"{hor} data-txt="{esc(d.get("horario") or "")}" data-local="{esc(d.get("local") or "")}"><i aria-hidden="true"></i>'
              f'<span>{esc(d.get("horario") or "Atendimento com hora marcada")}</span>' + (f'<em>· {esc(d["local"])}</em>' if d.get('local') else '') + '</p>')
    pe = ''
    if d.get('wa') or d.get('tel'):
        pe = ('<div class="mc-pe"><div class="mc-pb">'
              + (f'<a class="mc-wa" href="{esc(d["wa"])}" target="_blank" rel="noopener">{WA}WhatsApp</a>' if d.get('wa') else '')
              + (f'<a class="mc-li" href="tel:{esc(d["tel"])}">{ic("tel")}Ligar</a>' if d.get('tel') else '') + f'</div>{st}</div>')
    guard = '<script type="application/json" id="mc-dados">' + json.dumps(d['links'], ensure_ascii=False).replace('</', '<\\/') + '</script>'
    menu = ('<div class="mn mc" id="menu" role="dialog" aria-modal="true" aria-label="Menu do site" tabindex="-1"><div class="mc-in">'
            f'<form class="mc-busca" role="search" style="--k:0">{ic("lupa")}<input type="search" inputmode="search" enterkeyhint="search" autocomplete="off" placeholder="Digite a sua dúvida" aria-label="Buscar no site"></form>'
            f'<div class="mc-res" hidden aria-live="polite">{res}{nada}</div><div class="mc-corpo">{"".join(P)}</div></div>{pe}{guard}</div>')
    barra = ''
    if d.get('wa'):
        barra = ('<nav class="bz" aria-label="Atalhos">'
                 f'<a class="bz-ini" href="#/">{ic("casa")}Início</a>'
                 f'<button type="button" data-abre aria-controls="menu">{ic("grade")}Áreas</button>'
                 + (f'<a href="tel:{esc(d["tel"])}">{ic("tel")}Ligar</a>' if d.get('tel') else f'<a href="#/contato">{ic("relogio")}Contato</a>')
                 + f'<a class="bz-wa" href="{esc(d["wa"])}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">{WA}WhatsApp</a></nav>')
    return menu, barra


def viewport(t):
    """a barra e o menu usam a área segura do iPhone (env(safe-area-inset-*)), que só vale com viewport-fit=cover; e o zoom nunca fica travado"""
    m = re.search(r'<meta name="viewport" content="([^"]*)"\s*/?>', t)
    if not m: return t.replace('<head>', '<head><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">', 1)
    c = [x.strip() for x in m.group(1).split(',') if x.strip() and not re.match(r'(user-scalable|maximum-scale|minimum-scale)\s*=', x.strip())]
    if not any(x.startswith('viewport-fit') for x in c): c.append('viewport-fit=cover')
    return t[:m.start()] + '<meta name="viewport" content="' + ', '.join(c) + '">' + t[m.end():]


def capa_rapida(t):
    """a foto que vira o fundo da capa no celular é a maior coisa da primeira tela: ela carrega na hora (sem lazy, com prioridade) e o navegador
    já abre a ligação com o banco de fotos enquanto lê o site. Medido em 30/dez/2026: sem isso a primeira tela levava 6,1 s no 4G lento."""
    m = re.search(r'class="cp-vis (?:clq|cct|cbb|ccl)"', t)
    if m:
        i = t.find('<img', m.end()); j = t.find('>', i)
        if 0 < i < m.end() + 1500:
            tag = t[i:j + 1]; nova = tag.replace(' loading="lazy"', '')
            if 'fetchpriority' not in nova: nova = nova.replace('<img', '<img fetchpriority="high"', 1)
            t = t[:i] + nova + t[j + 1:]
    if 'images.unsplash.com' in t and 'rel="preconnect" href="https://images.unsplash.com"' not in t:
        t = re.sub(r'(<meta name="viewport"[^>]*>)', r'\1<link rel="preconnect" href="https://images.unsplash.com" crossorigin>', t, count=1)
    return t


def aplica(t):
    t = capa_rapida(viewport(t))
    d = dados(t)
    if not d or not d['links']: return t
    menu, barra = monta(d)
    t = re.sub(r'<div class="mn[^"]*" id="menu".*?(?=<main id="conteudo">)', lambda m: menu, t, count=1, flags=re.S)
    t = re.sub(r'<nav class="bz".*?</nav>', '', t, flags=re.S)
    if barra:
        t = re.sub(r'(?=<a class="zap")', lambda m: barra, t, count=1) if '<a class="zap"' in t else t.replace('</body>', barra + '</body>', 1)
    t = re.sub(r'<style id="mc-css">.*?</style>', '', t, flags=re.S); t = re.sub(r'<script id="mc-js">.*?</script>', '', t, flags=re.S)
    t = t.replace('</head>', '<style id="mc-css">' + ' '.join(CSS.split('\n')) + '</style></head>', 1)
    t = t.replace('</body>', '<script id="mc-js">' + JS + '</script></body>', 1)
    return t


if __name__ == '__main__':
    src = sys.argv[1]; dst = sys.argv[2] if len(sys.argv) > 2 else src
    t = open(src, encoding='utf-8').read(); n = aplica(t)
    open(dst, 'w', encoding='utf-8').write(n)
    d = dados(n) or {}
    print(f'menu de celular: {len(d.get("areas") or [])} área(s), {len(d.get("outros") or [])} atalho(s), busca com {len(d.get("busca") or [])} itens' if d else 'menu de celular: não achei o menu do site, nada mudou')
