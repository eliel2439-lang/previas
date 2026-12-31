#!/usr/bin/env python3
"""templates.py - os 8 TEMPLATES COMPLETOS da site-completo e a escolha automática (31/dez/2026).

Antes, todo site tinha o mesmo esqueleto e só as peças mudavam ("os sites saem parecidos"). Agora cada site nasce de um template:
capa própria (HTML e CSS dela, com a versão de celular), ordem das partes da página inicial, topo, formato das páginas internas, rodapé,
par de fontes e ritmo (tamanho de título, canto, respiro, forma do botão e do quadro). Dois templates com o mesmo cliente têm que
parecer sites de empresas diferentes.

Cada template DECLARA o que aceita: sem foto? sem logo? quantas áreas? quais fundos, estilos e pacotes de efeito?
escolhe(X, tem_foto, tem_logo, n_areas, memoria) corta nesta ordem: (1) o que não atende ao formulário; (2) o que não funciona com o que o
cliente mandou; (3) entre os que sobraram, o menos usado e o mais diferente dos últimos sites (nunca o template dos 3 últimos, a não ser
que o formulário só permita um). Devolve (id, motivo em uma linha, aviso).

Pacotes de efeito (três, separados): 'discretos' (entrada suave, sem 3D, nada preso à rolagem), 'marcantes' (capa com movimento e pelo
menos dois efeitos fortes ao rolar), '3d' (pelo menos três peças 3D no computador e duas no celular; a capa é uma delas, obrigatória).
Se ficar pesado: primeiro alivia sombra, desfoque e fundo animado; peça 3D só troca por outra peça 3D (TROCA_3D), nunca por plana.

Respeita o que o Eliel reprovou: letreiro passando, luz seguindo o mouse, grade ou pontos no fundo, nome gigante no fundo, sumário lateral,
tudo branco e símbolo inventado para quem não tem logo.
"""
import re, json

PACOTES = ('discretos', 'marcantes', '3d')
def pacote_de(X):
    e = (X or {}).get('efeitos')
    return 'discretos' if e == 'discretos' else '3d' if e in ('3d', 'bastante3d') else 'marcantes' if e in ('marcantes', 'equilibrados') else None

# peça 3D só troca por outra peça 3D (medidas no navegador pela conferência do pedido)
TROCA_3D = {'areas': ['a-curva'], 'etapas': ['e-vira'], 'cham': ['ch-camera'], 'prof': ['p-vira', 'p-cartao']}
PECAS_3D = {'discretos': {'areas': 'a-cartoes', 'etapas': 'e-fotos', 'cham': 'ch-foto'},
            'marcantes': {},
            '3d': {'areas': 'a-curva', 'etapas': 'e-vira', 'cham': 'ch-camera'}}

T = {}
# ------------------------------------------------------------------------------------------------ a) 3D em camadas
T['camadas'] = dict(
 nome='3D em camadas', estilos=['moderno', 'auto'], fundos=['escuro', 'auto'], pacotes=['3d', 'marcantes'], sem_foto=True, sem_logo=True, areas=(1, 9),
 par='instrument-geist',
 forcar=dict(direcao='galeria', topo='t-ilha', rodape='r-painel', pagcab='h-lado', sit='s-abas', areas='a-curva', etapas='e-vira', prof='p-cartao', onde='o-vitrine', cham='ch-camera',
             fmt_area='pf-painel', fmt_art='pa-leitura', fmt_cid='pcid-radar', rg_cab='esq', rg_raio='largo', rg_cham='esq'),
 ordem=['capa', 'areas', 'sit', 'etapas', 'prof', 'onde', 'cham'],
 capa='''<section class="capa c-tpl tq-camadas" data-prog><div class="wrap tq-in"><div class="tq-txt">{{olho}}{{h1}}{{lead}}{{botoes}}</div>
<div class="tq-cena" aria-hidden="true"><div class="tq-eixo"><span class="tq-p tq-p1">{{foto1}}</span><span class="tq-p tq-p2">{{foto2}}</span><span class="tq-p tq-p3">{{foto3}}</span><span class="tq-aro"></span><div class="tq-placa">{{logo}}<b>{{nome}}</b><span>{{oab}}</span></div></div></div></div></section>''',
 css='''
.tpl-camadas{--r:22px}.tpl-camadas h2{letter-spacing:-.015em}
.tpl-camadas .bt{border-radius:14px}.tpl-camadas .cartao{border-radius:22px}
.tq-camadas{padding:clamp(118px,15vh,170px) 0 clamp(3rem,7vh,5rem);overflow:hidden}
.tq-camadas .tq-in{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(2rem,5vw,5rem);align-items:center}
.tq-camadas .cp-h1{font-size:clamp(2.5rem,1.2rem + 3.6vw,4.7rem);max-width:13ch;line-height:1.02;letter-spacing:-.02em}
.tq-cena{perspective:1100px;height:min(66vh,580px);min-height:380px}
.tq-eixo{position:relative;width:100%;height:100%;transform-style:preserve-3d;transform:rotateY(-20deg) rotateX(5deg) translateZ(calc(var(--q,0)*-140px));animation:tqGira 13s ease-in-out infinite alternate}
@keyframes tqGira{from{transform:rotateY(-23deg) rotateX(6deg) translateZ(calc(var(--q,0)*-140px))}to{transform:rotateY(-14deg) rotateX(2deg) translateZ(calc(var(--q,0)*-140px))}}
.tq-p{position:absolute;display:block;overflow:hidden;border-radius:26px;box-shadow:0 60px 90px -50px #000,inset 0 0 0 1px rgba(255,255,255,.14)}
.tq-p img{width:100%;height:100%;object-fit:cover}
.tq-p1{left:16%;top:0;width:70%;height:86%;transform:translateZ(-150px)}
.tq-p2{left:0;top:26%;width:44%;height:52%;transform:translateZ(10px)}
.tq-p3{right:0;top:44%;width:40%;height:44%;transform:translateZ(130px)}
.tq-aro{position:absolute;left:8%;top:-6%;width:84%;aspect-ratio:1;border-radius:50%;border:1px solid color-mix(in srgb,var(--ac) 60%,transparent);transform:translateZ(-260px)}
.tq-camadas .tq-placa{position:absolute;left:10%;bottom:2%;display:grid;gap:.15rem;padding:1rem 1.3rem;border-radius:18px;background:color-mix(in srgb,var(--bg) 78%,transparent);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--ac) 45%,transparent);transform:translateZ(210px)}
.tq-placa b{font-family:var(--ft);font-weight:var(--tw,400);font-size:1.25rem;color:var(--ink)}.tq-placa span{font-size:.85rem;color:var(--ink-2)}.tq-placa .marca,.tq-placa svg,.tq-placa img{display:none}
@media (max-width:860px){.tq-camadas{padding:92px 0 2.4rem}.tq-camadas .tq-in{grid-template-columns:1fr;gap:1.2rem}.tq-cena{order:-1;height:34svh;min-height:230px;perspective:700px}
.tq-camadas .cp-h1{font-size:clamp(2rem,8.4vw,2.6rem);max-width:none}.tq-p{border-radius:16px}.tq-p1{transform:translateZ(-90px)}.tq-p3{transform:translateZ(80px)}.tq-camadas .tq-placa{transform:translateZ(130px);padding:.6rem .9rem}.tq-placa b{font-size:1rem}.tq-aro{transform:translateZ(-150px)}}
@media (prefers-reduced-motion:reduce){.tq-eixo{animation:none}}
''')
# ------------------------------------------------------------------------------------------------ b) Cinema
T['cinema'] = dict(
 nome='Cinema: foto em tela cheia', estilos=['moderno', 'classico', 'auto'], fundos=['escuro', 'auto'], pacotes=['marcantes', 'discretos'], sem_foto=True, sem_logo=True, areas=(1, 9),
 par='bodoni-jost',
 forcar=dict(direcao='luz', topo='t-classico', rodape='r-colunas', pagcab='h-faixa', sit='s-quadros', areas='a-galeria', etapas='e-palco', prof='p-retrato', onde='o-mapa', cham='ch-foto',
             fmt_area='pf-faixas', fmt_art='pa-revista', fmt_cid='pcid-faixas', rg_cab='esq', rg_raio='reto', rg_cham='esq'),
 ordem=['capa', 'sit', 'areas', 'prof', 'etapas', 'onde', 'cham'],
 capa='''<section class="capa c-tpl tq-cinema" data-prog><div class="tq-tela" aria-hidden="true">{{foto1}}</div><span class="tq-barra b1" aria-hidden="true"></span><span class="tq-barra b2" aria-hidden="true"></span>
<div class="wrap tq-in"><div class="tq-txt">{{olho}}{{h1}}</div><div class="tq-pe"><div class="tq-pe1">{{lead}}</div><div class="tq-pe2">{{botoes}}</div></div></div></section>''',
 css='''
.tpl-cinema{--r:2px}.tpl-cinema .bt{border-radius:2px;letter-spacing:.06em;text-transform:uppercase;font-size:.84rem}.tpl-cinema .cartao{border-radius:2px}
.tpl-cinema h2{font-size:calc(var(--h2)*1.12);line-height:1.02}.tpl-cinema .olho{letter-spacing:.34em}
.tq-cinema{position:relative;min-height:100svh;padding:0;display:flex;align-items:flex-end;isolation:isolate;overflow:hidden}
.tq-tela{position:absolute;inset:0;z-index:-2}.tq-tela img{width:100%;height:100%;object-fit:cover;animation:tqCine 16s ease-in-out infinite alternate;transform-origin:60% 40%}
@keyframes tqCine{from{transform:scale(1.04)}to{transform:scale(1.2) translate3d(-2.5%,-2%,0)}}
.tq-tela::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,color-mix(in srgb,var(--bg) 55%,transparent) 0%,color-mix(in srgb,var(--bg) 8%,transparent) 30%,color-mix(in srgb,var(--bg) 62%,transparent) 62%,var(--bg) 100%)}
.tq-barra{position:absolute;left:0;right:0;height:7vh;background:var(--bg);z-index:-1;animation:tqBarra 1.5s var(--ease) .2s both}.tq-barra.b1{top:0;transform-origin:top}.tq-barra.b2{bottom:0;transform-origin:bottom}
@keyframes tqBarra{from{transform:scaleY(3.2)}to{transform:scaleY(0)}}
.tq-cinema .tq-in{width:min(100% - 2*var(--pad),var(--max));padding:0 0 clamp(2.4rem,7vh,5rem)}
.tq-cinema .cp-h1{font-size:clamp(2.9rem,1rem + 6.4vw,7.4rem);max-width:15ch;line-height:.96;letter-spacing:-.025em;margin-bottom:clamp(1.4rem,4vh,2.6rem)}
.tq-pe{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:clamp(1.5rem,4vw,4rem);align-items:start;padding-top:1.5rem;border-top:1px solid color-mix(in srgb,var(--ink) 34%,transparent)}
.tq-pe .cp-lead{margin:0;max-width:44ch}.tq-pe .cp-bts{margin-top:0}
@media (max-width:860px){.tq-cinema .cp-h1{font-size:clamp(2.4rem,11vw,3.3rem)}.tq-pe{grid-template-columns:1fr;gap:1.1rem;padding-top:1.1rem}.tq-cinema .tq-in{padding-bottom:2rem}.tq-barra{height:4vh}}
@media (prefers-reduced-motion:reduce){.tq-tela img,.tq-barra{animation:none}.tq-barra{transform:scaleY(0)}}
''')
# ------------------------------------------------------------------------------------------------ c) Revista
T['revista'] = dict(
 nome='Revista: tipografia grande e colunas', estilos=['classico', 'minimalista', 'auto'], fundos=['claro', 'escuro', 'auto'], pacotes=['discretos', 'marcantes'], sem_foto=True, sem_logo=True, areas=(1, 9),
 par='cormorant-manrope',
 forcar=dict(direcao='editorial', topo='t-faixa', rodape='r-fichas', pagcab='h-lado', sit='s-conversa', areas='a-mosaico', etapas='e-trilho', prof='p-perfil', onde='o-paineis', cham='ch-gigante',
             fmt_area='pf-capitulos', fmt_art='pa-revista', fmt_cid='pcid-faixas', rg_cab='esq', rg_raio='reto', rg_cham='esq'),
 ordem=['capa', 'prof', 'areas', 'sit', 'etapas', 'onde', 'cham'],
 capa='''<section class="capa c-tpl tq-revista"><div class="wrap tq-in"><div class="tq-cab"><span>{{cidade}}</span><span>{{oab}}</span></div>{{h1}}
<div class="tq-cols"><div class="tq-c1">{{lead}}</div><div class="tq-c2">{{botoes}}</div><figure class="tq-c3"><span class="tq-foto">{{foto1}}</span><figcaption>{{nome}}</figcaption></figure></div></div></section>''',
 css='''
.tpl-revista{--r:0px}.tpl-revista .bt{border-radius:0}.tpl-revista .cartao{border-radius:0}
.tpl-revista h2{font-size:calc(var(--h2)*1.22);line-height:.98;letter-spacing:-.02em}.tpl-revista .sec .cab{border-top:1px solid var(--line);padding-top:1.4rem}
.tpl-revista .olho{letter-spacing:.26em;font-size:.8rem}
.tq-revista{padding:clamp(120px,15vh,170px) 0 clamp(2.6rem,6vh,4.5rem)}
.tq-cab{display:flex;justify-content:space-between;gap:1rem;padding-bottom:.9rem;border-bottom:1px solid var(--ink);font-size:.8rem;letter-spacing:.26em;text-transform:uppercase;color:var(--ink-2)}
.tq-revista .cp-h1{font-size:clamp(3rem,.6rem + 8.2vw,9.6rem);max-width:none;line-height:.9;letter-spacing:-.035em;margin:clamp(1.2rem,3.5vh,2.4rem) 0 clamp(1.6rem,4vh,3rem);text-wrap:balance}
.tq-cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,.8fr);gap:clamp(1.4rem,3.4vw,3.4rem);align-items:start;border-top:1px solid var(--line);padding-top:1.6rem}
.tq-c1 .cp-lead{margin:0;font-size:1.12rem;line-height:1.6}.tq-c1 .cp-lead::first-letter{font-family:var(--ft);font-size:3.6em;line-height:.8;float:left;padding:.08em .12em 0 0;color:var(--ac)}
.tq-c2 .cp-bts{margin-top:0;flex-direction:column;align-items:stretch}.tq-c2 .bt{justify-content:center}
.tq-c3{margin:0}.tq-revista .tq-foto{display:block;aspect-ratio:4/5;overflow:hidden}.tq-revista .tq-foto img{width:100%;height:100%;object-fit:cover;animation:tqRev 9s ease-in-out infinite alternate}
@keyframes tqRev{from{transform:scale(1.03) translate3d(0,1.5%,0)}to{transform:scale(1.2) translate3d(0,-2%,0)}}
.tq-c3 figcaption{margin-top:.6rem;font-size:.78rem;letter-spacing:.18em;text-transform:uppercase;color:var(--ink-3)}
@media (max-width:860px){.tq-revista{padding:104px 0 2.4rem}.tq-revista .cp-h1{font-size:clamp(2.6rem,13vw,3.9rem)}.tq-cols{grid-template-columns:1fr;gap:1.2rem;padding-top:1.1rem}.tq-c3{display:none}.tq-c1 .cp-lead{font-size:1rem}.tq-cab span:nth-child(2){display:none}}
@media (prefers-reduced-motion:reduce){.tq-revista .tq-foto img{animation:none}}
''')
# ------------------------------------------------------------------------------------------------ d) Retrato
T['retrato'] = dict(
 nome='Retrato: o advogado em destaque', estilos=['classico', 'moderno', 'auto'], fundos=['escuro', 'claro', 'auto'], pacotes=['marcantes', 'discretos', '3d'], sem_foto=False, sem_logo=True, areas=(1, 9),
 par='bodoni-figtree',
 forcar=dict(direcao='sobrio', topo='t-centro', rodape='r-cartao', pagcab='h-faixa', sit='s-quadros', areas='a-cartoes', etapas='e-zigue', prof='p-retrato', onde='o-mapa', cham='ch-foto',
             fmt_area='pf-guia', fmt_art='pa-leitura', fmt_cid='pcid-radar', rg_cab='centro', rg_raio='medio', rg_cham='centro'),
 ordem=['capa', 'prof', 'sit', 'areas', 'etapas', 'onde', 'cham'],
 capa='''<section class="capa c-tpl tq-retrato" data-prog><div class="wrap tq-in"><div class="tq-txt">{{olho}}{{h1}}{{lead}}{{botoes}}</div>
<figure class="tq-fig"><div class="tq-eixo"><span class="tq-fundo" aria-hidden="true"></span><span class="tq-mold" aria-hidden="true"></span><span class="tq-ret">{{retrato}}</span><figcaption class="tq-nome"><b>{{nome}}</b><span>{{oab}}</span></figcaption></div></figure></div></section>''',
 css='''
.tpl-retrato{--r:10px}.tpl-retrato .bt{border-radius:999px}
.tq-retrato{padding:clamp(120px,15vh,170px) 0 clamp(3rem,7vh,5rem)}
.tq-retrato .tq-in{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:clamp(2rem,5vw,5.5rem);align-items:center}
.tq-retrato .cp-h1{font-size:min(clamp(2.4rem,1.2rem + 3.2vw,4.3rem),8.6vh);max-width:14ch;line-height:1.04}
.tq-fig{margin:0;perspective:1200px}.tq-retrato .tq-eixo{position:relative;width:min(100%,440px,calc((100svh - 290px)*.74));margin-inline:auto;aspect-ratio:4/5.2;transform-style:preserve-3d}
.tq-fundo{position:absolute;inset:8% -7% -5% 12%;border-radius:999px 999px 14px 14px;background:linear-gradient(160deg,color-mix(in srgb,var(--ac) 46%,var(--bg)),color-mix(in srgb,var(--ac) 10%,var(--bg)));animation:tqResp 9s ease-in-out infinite alternate}
@keyframes tqResp{from{transform:translate3d(-10px,8px,-80px) scale(.98)}to{transform:translate3d(18px,-22px,-80px) scale(1.07)}}
.tq-mold{position:absolute;inset:-3% 9% 9% -5%;border-radius:999px 999px 14px 14px;border:1px solid color-mix(in srgb,var(--ac) 70%,transparent);transform:translateZ(-30px)}
.tq-ret{position:absolute;inset:0 4% 6% 0;display:block;overflow:hidden;border-radius:999px 999px 14px 14px;box-shadow:0 50px 80px -50px #000;transform:translateZ(0)}
.tq-ret img{width:100%;height:100%;object-fit:cover;object-position:50% 18%}
.tq-nome{position:absolute;right:-4%;bottom:-3%;display:grid;gap:.15rem;padding:.95rem 1.25rem;border-radius:12px;background:var(--bg);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--ac) 55%,transparent),0 24px 40px -26px #000;transform:translateZ(70px)}
.tq-nome b{font-family:var(--ft);font-weight:var(--tw,400);font-size:1.2rem}.tq-nome span{font-size:.84rem;color:var(--ink-2)}
.pk-marcantes .tq-retrato .tq-eixo{animation:tqRetBoia 5.5s ease-in-out infinite alternate}.pk-marcantes .tq-fundo{animation-duration:5s}.pk-marcantes .tq-mold{animation:tqRetMold 6.5s ease-in-out infinite alternate}
@keyframes tqRetBoia{from{transform:translate3d(0,10px,0)}to{transform:translate3d(0,-14px,0)}}@keyframes tqRetMold{from{transform:translate3d(-8px,10px,-30px)}to{transform:translate3d(10px,-12px,-30px)}}
.pk-3d .tq-retrato .tq-eixo{animation:tqRetGira 12s ease-in-out infinite alternate}
@keyframes tqRetGira{from{transform:rotateY(-21deg) rotateX(4deg)}to{transform:rotateY(-13deg) rotateX(1deg)}}
.pk-3d .tq-fundo{animation:none;transform:translateZ(-150px)}.pk-3d .tq-mold{transform:translateZ(-70px)}.pk-3d .tq-nome{transform:translateZ(120px)}
@media (max-width:860px){.tq-retrato{padding:104px 0 2.4rem}.tq-retrato .tq-in{grid-template-columns:1fr;gap:2rem}.tq-retrato .tq-eixo{width:min(78vw,320px)}.tq-retrato .cp-h1{font-size:clamp(2rem,8.6vw,2.7rem);max-width:none}.tq-nome{right:-2%}}
@media (prefers-reduced-motion:reduce){.tq-fundo,.pk-3d .tq-retrato .tq-eixo{animation:none}}
''')
# ------------------------------------------------------------------------------------------------ e) Escuro de luxo
T['luxo'] = dict(
 nome='Escuro de luxo', estilos=['classico', 'auto'], fundos=['escuro', 'auto'], pacotes=['discretos', 'marcantes', '3d'], sem_foto=True, sem_logo=True, areas=(1, 9),
 par='bodoni-montserrat',
 forcar=dict(direcao='sobrio', topo='t-centro', rodape='r-cartao', pagcab='h-faixa', sit='s-abas', areas='a-cartoes', etapas='e-trilho', prof='p-cartao', onde='o-mapa', cham='ch-portas',
             fmt_area='pf-capitulos', fmt_art='pa-leitura', fmt_cid='pcid-faixas', rg_cab='centro', rg_raio='reto', rg_cham='centro'),
 ordem=['capa', 'sit', 'areas', 'prof', 'etapas', 'onde', 'cham'],
 capa='''<section class="capa c-tpl tq-luxo" data-prog><div class="tq-lat" aria-hidden="true">{{foto1}}</div><div class="tq-lat l2" aria-hidden="true">{{foto2}}</div>
<div class="wrap tq-in"><div class="tq-selo" aria-hidden="true"><div class="tq-moeda"><span class="tq-anel a1"></span><span class="tq-anel a2"></span><span class="tq-face">{{marca}}</span></div></div>{{olho}}{{h1}}<span class="tq-fio" aria-hidden="true"></span>{{lead}}{{botoes}}</div></section>''',
 css='''
.tpl-luxo{--r:0px}.tpl-luxo .bt{border-radius:0;letter-spacing:.14em;text-transform:uppercase;font-size:.8rem}.tpl-luxo .cartao{border-radius:0}
.tpl-luxo h2{font-weight:400;letter-spacing:.01em}.tpl-luxo .olho{letter-spacing:.36em;font-size:.8rem}.tpl-luxo .olho::before{display:none}
.tpl-luxo .sec .cab h2::after{content:"";display:block;width:54px;height:1px;background:var(--ac);margin:1.2rem auto 0}
.tq-luxo{position:relative;padding:clamp(104px,13.5vh,150px) 0 clamp(2.4rem,6vh,4.5rem);text-align:center;overflow:hidden;isolation:isolate}
.tq-luxo .tq-in{display:flex;flex-direction:column;align-items:center}
.tq-luxo .cp-h1{font-size:min(clamp(2.4rem,1rem + 3.2vw,4.6rem),8vh);margin-bottom:1rem;max-width:17ch;line-height:1.05;margin-inline:auto;font-weight:400}
.tq-luxo .cp-lead{max-width:50ch;margin-inline:auto}.tq-luxo .cp-bts,.tq-luxo .cp-infos,.tq-luxo .cp-info{justify-content:center}.tq-luxo .cp-infos{display:flex;flex-direction:column;align-items:center}
.tq-luxo .tq-fio{display:block;width:1px;height:clamp(22px,4vh,46px);background:linear-gradient(var(--ac),transparent);margin:0 auto 1.4rem;animation:tqFio 2.6s ease-in-out infinite alternate}
@keyframes tqFio{from{transform:scaleY(.45);transform-origin:top}to{transform:scaleY(1);transform-origin:top}}
.tq-selo{perspective:900px;margin-bottom:clamp(1.6rem,4.4vh,2.8rem)}
.tq-moeda{position:relative;width:min(clamp(84px,9vw,128px),15vh);aspect-ratio:1;transform-style:preserve-3d;display:grid;place-items:center}
.tq-face{position:relative;display:grid;place-items:center;width:100%;height:100%;border-radius:50%;border:1px solid var(--ac);background:radial-gradient(circle at 30% 25%,color-mix(in srgb,var(--ac) 30%,var(--bg)),var(--bg) 70%);color:var(--ac);font-family:var(--ft);font-size:clamp(1.5rem,2.6vw,2.4rem);overflow:hidden}
.tq-face img,.tq-face svg{max-width:62%;max-height:62%}
.tq-anel{position:absolute;inset:-16%;border-radius:50%;border:1px solid color-mix(in srgb,var(--ac) 50%,transparent);transform:translateZ(-60px)}.tq-anel.a2{inset:-34%;border-style:dashed;opacity:.6;transform:translateZ(-130px);animation:tqAnel 40s linear infinite}
@keyframes tqAnel{to{transform:translateZ(-130px) rotate(360deg)}}
.pk-marcantes .tq-moeda,.pk-3d .tq-moeda{animation:tqMoeda 9s ease-in-out infinite alternate}.pk-marcantes .tq-lat img{animation:tqLatM 7s ease-in-out infinite alternate}.pk-marcantes .tq-lat.l2 img{animation-delay:-3.5s}@keyframes tqLatM{from{transform:scale(1.02) translateY(1.5%)}to{transform:scale(1.14) translateY(-3%)}}
@keyframes tqMoeda{from{transform:rotateY(-38deg) rotateX(10deg)}to{transform:rotateY(34deg) rotateX(-6deg)}}
.pk-3d .tq-face{transform:translateZ(46px)}
.pk-3d .tq-luxo{perspective:1300px}.pk-3d .tq-lat{transform-origin:left center;animation:tqPilar 12s ease-in-out infinite alternate}.pk-3d .tq-lat.l2{transform-origin:right center;animation-name:tqPilar2}.pk-3d .tq-lat img{opacity:.8;animation:none}
@keyframes tqPilar{from{transform:rotateY(34deg) translateZ(-60px)}to{transform:rotateY(22deg) translateZ(10px)}}@keyframes tqPilar2{from{transform:rotateY(-22deg) translateZ(10px)}to{transform:rotateY(-34deg) translateZ(-60px)}}
.tq-lat{position:absolute;top:16%;bottom:10%;left:clamp(1rem,4vw,5rem);width:clamp(120px,13vw,220px);z-index:-1;overflow:hidden;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--ac) 50%,transparent)}
.tq-lat.l2{left:auto;right:clamp(1rem,4vw,5rem);top:24%;bottom:4%}
.tq-lat img{width:100%;height:100%;object-fit:cover;opacity:.55;animation:tqLat 20s ease-in-out infinite alternate}.tq-lat.l2 img{animation-direction:alternate-reverse}
@keyframes tqLat{from{transform:scale(1.05) translateY(-2%)}to{transform:scale(1.2) translateY(3%)}}
@media (max-width:1100px){.tq-lat{opacity:.5;width:22vw}}
@media (max-width:860px){.tq-luxo{padding:100px 0 2.4rem}.tq-lat{top:0;bottom:auto;height:38svh;left:0;right:0;width:auto;box-shadow:none}.tq-lat.l2{display:none}.tq-lat::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,color-mix(in srgb,var(--bg) 40%,transparent),var(--bg))}.tq-lat img{opacity:.5}
.tq-luxo .cp-h1{font-size:clamp(2rem,8.6vw,2.7rem)}.tq-moeda{width:92px}}
@media (max-width:860px){.pk-3d .tq-luxo{perspective:800px}.pk-3d .tq-lat{top:84px;height:27svh;bottom:auto;left:0;right:auto;width:27vw;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--ac) 50%,transparent)}.pk-3d .tq-lat::after{display:none}.pk-3d .tq-lat.l2{display:block;left:auto;right:0;top:84px;bottom:auto}.pk-3d .tq-luxo .tq-in{padding-top:2svh}.pk-3d .tq-selo{margin-bottom:calc(27svh - 128px)}}
@media (prefers-reduced-motion:reduce){.tq-moeda,.tq-anel.a2,.tq-lat img,.tq-luxo .tq-fio{animation:none}}
''')
# ------------------------------------------------------------------------------------------------ f) Claro e limpo
T['claro'] = dict(
 nome='Claro e limpo', estilos=['minimalista', 'moderno', 'auto'], fundos=['claro', 'auto'], pacotes=['discretos', 'marcantes'], sem_foto=True, sem_logo=True, areas=(1, 9),
 par='fraunces-atkinson', titulo_sem_serifa=True,
 forcar=dict(direcao='galeria', topo='t-classico', rodape='r-colunas', pagcab='h-lado', sit='s-quadros', areas='a-cartoes', etapas='e-fotos', prof='p-perfil', onde='o-mapa', cham='ch-gigante',
             fmt_area='pf-guia', fmt_art='pa-leitura', fmt_cid='pcid-radar', rg_cab='esq', rg_raio='largo', rg_cham='esq'),
 ordem=['capa', 'sit', 'areas', 'etapas', 'prof', 'onde', 'cham'],
 capa='''<section class="capa c-tpl tq-claro"><div class="wrap tq-in"><div class="tq-txt">{{olho}}{{h1}}{{lead}}{{botoes}}</div>
<div class="tq-vis"><span class="tq-bloco" aria-hidden="true"></span><span class="tq-foto">{{foto1}}</span><span class="tq-foto f2" aria-hidden="true">{{foto2}}</span><div class="tq-nota">{{cartao}}</div></div></div></section>''',
 css='''
.tpl-claro{--r:28px}.tpl-claro .bt{border-radius:999px}.tpl-claro .cartao{border-radius:28px}
.tpl-claro h1,.tpl-claro h2,.tpl-claro h3{font-family:var(--fx);font-weight:650;letter-spacing:-.03em}.tpl-claro h2 em,.tpl-claro h1 em{font-style:normal;color:var(--ac)}
.tpl-claro .olho{letter-spacing:.08em;text-transform:none;font-size:.95rem;font-weight:600}.tpl-claro .olho::before{width:8px;height:8px;border-radius:50%;background:var(--ac)}
.tq-claro{padding:clamp(120px,15vh,170px) 0 clamp(3rem,7vh,5rem)}
.tq-claro .tq-in{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,.92fr);gap:clamp(2rem,5vw,5rem);align-items:center}
.tq-claro .cp-h1{font-size:clamp(2.5rem,1.1rem + 3.9vw,4.9rem);max-width:13ch;line-height:1;letter-spacing:-.04em}
.tq-claro .tq-vis{position:relative;aspect-ratio:1/1.04;max-width:520px;margin-inline:auto;width:100%}
.tq-bloco{position:absolute;inset:10% 0 0 14%;border-radius:36px;background:var(--marca,var(--ac));animation:tqBloco 8s ease-in-out infinite alternate}
@keyframes tqBloco{from{transform:translate3d(0,0,0) rotate(0)}to{transform:translate3d(-14px,-18px,0) rotate(-2.5deg)}}
.tq-claro .tq-foto{position:absolute;left:0;top:0;width:78%;height:82%;display:block;overflow:hidden;border-radius:32px;box-shadow:0 40px 70px -46px rgba(0,0,0,.55);animation:tqBoia 7s ease-in-out infinite alternate}
.tq-claro .tq-foto.f2{left:auto;right:0;top:auto;bottom:0;width:42%;height:40%;border-radius:24px;border:6px solid var(--bg);animation-direction:alternate-reverse;animation-duration:9s}
@keyframes tqBoia{from{transform:translate3d(0,0,0)}to{transform:translate3d(0,-16px,0)}}
.tq-claro .tq-foto img{width:100%;height:100%;object-fit:cover}
.tq-nota{position:absolute;left:4%;bottom:5%}.tq-nota .cp-cartao{position:static;display:grid;gap:.1rem;padding:.9rem 1.2rem;border-radius:18px;background:var(--bg);box-shadow:0 20px 40px -24px rgba(0,0,0,.4)}
@media (max-width:860px){.tq-claro{padding:104px 0 2.4rem}.tq-claro .tq-in{grid-template-columns:1fr;gap:1.6rem}.tq-claro .cp-h1{font-size:clamp(2.1rem,9.4vw,2.9rem);max-width:none}.tq-claro .tq-vis{max-width:340px;aspect-ratio:1/.86}.tq-nota{display:none}}
@media (prefers-reduced-motion:reduce){.tq-bloco,.tq-claro .tq-foto{animation:none}}
''')
# ------------------------------------------------------------------------------------------------ g) Mosaico de áreas
T['mosaico'] = dict(
 nome='Mosaico de áreas', estilos=['moderno', 'auto'], fundos=['escuro', 'claro', 'auto'], pacotes=['marcantes', '3d', 'discretos'], sem_foto=True, sem_logo=True, areas=(2, 9),
 par='bodoni-jost', titulo_sem_serifa=True,
 forcar=dict(direcao='galeria', topo='t-faixa', rodape='r-painel', pagcab='h-lado', sit='s-abas', areas='a-mosaico', etapas='e-zigue', prof='p-perfil', onde='o-vitrine', cham='ch-foto',
             fmt_area='pf-painel', fmt_art='pa-revista', fmt_cid='pcid-radar', rg_cab='esq', rg_raio='medio', rg_cham='esq'),
 ordem=['capa', 'sit', 'etapas', 'prof', 'onde', 'cham'],   # as áreas já são a capa: não repete a parte de áreas logo abaixo
 capa='''<section class="capa c-tpl tq-mosaico" data-prog><div class="wrap tq-in"><div class="tq-grade"><div class="tq-cel tq-tit">{{olho}}{{h1}}{{lead}}</div>{{tiles}}<div class="tq-cel tq-acao">{{botoes}}</div></div></div></section>''',
 css='''
.tpl-mosaico{--r:16px}.tpl-mosaico .bt{border-radius:12px}
.tpl-mosaico h1,.tpl-mosaico h2{font-family:var(--fx);font-weight:700;letter-spacing:-.035em;text-transform:none}.tpl-mosaico h1 em,.tpl-mosaico h2 em{font-family:var(--ft);font-weight:400;font-style:italic;letter-spacing:-.01em}
.tq-mosaico{padding:clamp(112px,14vh,150px) 0 clamp(2.4rem,5vh,4rem)}.tq-tit .cp-lead{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.tq-grade{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));grid-auto-rows:minmax(150px,calc((100svh - 330px)/3));gap:14px}.tq-grade.n2,.tq-grade.n3{grid-auto-rows:max(200px,calc((100svh - 300px)/2))}.tq-grade.n4,.tq-grade.n5{grid-auto-rows:max(150px,calc((100svh - 330px)/3))}.tq-tit{min-height:0;overflow:hidden}.tq-grade .tq-acao{grid-row:auto;min-height:0;height:auto;align-self:start}
.tq-cel{position:relative;border-radius:20px;overflow:hidden}
.tq-tit{grid-column:span 6;grid-row:span 2;display:flex;flex-direction:column;justify-content:center;padding:clamp(1.4rem,2.6vw,2.6rem);background:color-mix(in srgb,var(--ink) 6%,var(--bg));box-shadow:inset 0 0 0 1px var(--line)}
.tq-mosaico .cp-h1{font-size:min(clamp(2rem,1rem + 2.3vw,3.3rem),6.6vh);max-width:13ch;line-height:1;margin-bottom:1rem}.tq-tit .cp-lead{margin:0;max-width:40ch}
.tq-tile{display:block;color:#fff;isolation:isolate}.tq-tile .foto,.tq-tile .foto img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.tq-tile .foto img{transition:transform 1.2s var(--ease);animation:tqMos 14s ease-in-out infinite alternate}
.tq-tile:nth-child(odd) .foto img{animation-direction:alternate-reverse}
@keyframes tqMos{from{transform:scale(1.03)}to{transform:scale(1.18)}}
.tq-tile::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 30%,rgba(4,6,12,.86));z-index:1}
.tq-tile b{position:absolute;left:1.1rem;right:1.1rem;bottom:1rem;z-index:2;font-family:var(--fx);font-weight:650;font-size:clamp(1.05rem,.9rem + .5vw,1.4rem);line-height:1.15;letter-spacing:-.01em}
.tq-tile i{position:absolute;right:.9rem;top:.9rem;z-index:2;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.14);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);font-style:normal}
.tq-tile.t1{grid-column:span 3;grid-row:span 2}.tq-tile.t2{grid-column:span 3}.tq-tile.t3{grid-column:span 3}.tq-tile.t4{grid-column:span 4}.tq-tile.t5{grid-column:span 4}
.tq-acao{grid-column:span 12;display:flex;align-items:center;overflow:visible;border-radius:0}.tq-grade.n4 .tq-acao,.tq-grade.n5 .tq-acao{grid-column:span 4;padding:1.2rem;background:var(--ac);border-radius:20px;justify-content:center}
.tq-grade.n4 .tq-tile.t4{grid-column:span 8}.tq-grade.n2 .tq-tile.t1,.tq-grade.n2 .tq-tile.t2{grid-column:span 3;grid-row:span 2}.tq-grade.n3 .tq-tile.t3{grid-column:span 3}
.tq-acao .cp-bts{margin:0}.tq-acao .cp-infos{display:none}.tq-grade.n4 .tq-acao .bt:not(.bt-l),.tq-grade.n5 .tq-acao .bt:not(.bt-l){background:var(--bg);color:var(--ink)}.tq-grade.n4 .tq-acao .bt-l,.tq-grade.n5 .tq-acao .bt-l{display:none}
.pk-3d .tq-grade{perspective:1400px}.pk-3d .tq-tile{transform-style:preserve-3d;animation:tqParede 11s ease-in-out infinite alternate}.pk-3d .tq-tile:nth-child(even){animation-name:tqParede2}
@keyframes tqParede{from{transform:rotateY(19deg) translateZ(-30px)}to{transform:rotateY(13deg) translateZ(20px)}}@keyframes tqParede2{from{transform:rotateY(-13deg) translateZ(30px)}to{transform:rotateY(-19deg) translateZ(-20px)}}
@media (hover:hover){.tq-tile:hover .foto img{transform:scale(1.22)}}
@media (max-width:860px){.tq-mosaico{padding:96px 0 2rem}.tq-grade{display:flex;flex-wrap:wrap;gap:12px}.tq-tit{flex:1 1 100%;padding:1.3rem;min-height:0}.tq-mosaico .cp-h1{font-size:clamp(1.9rem,8.4vw,2.6rem);max-width:none}
.tq-tile{flex:1 1 calc(50% - 6px);height:150px}.tq-tile.t5{display:none}.tq-grade.n3 .tq-tile.t3{flex-basis:100%}.tq-acao,.tq-grade.n4 .tq-acao,.tq-grade.n5 .tq-acao{flex:1 1 100%;background:none;padding:0}.tq-grade .tq-acao .bt:not(.bt-l){background:var(--ac)!important;color:var(--ac-ink)!important}.tq-grade .tq-acao .bt-l{display:inline-flex!important}
.pk-3d .tq-grade{perspective:800px}}
@media (prefers-reduced-motion:reduce){.tq-tile .foto img,.pk-3d .tq-tile{animation:none}}
''')
# ------------------------------------------------------------------------------------------------ h) História
T['historia'] = dict(
 nome='História: a página anda com a rolagem', estilos=['moderno', 'classico', 'auto'], fundos=['escuro', 'claro', 'auto'], pacotes=['marcantes'], sem_foto=True, sem_logo=True, areas=(1, 9),
 par='cormorant-manrope',
 forcar=dict(direcao='editorial', topo='t-ilha', rodape='r-fichas', pagcab='h-faixa', capa='c-janela', sit='s-conversa', areas='a-galeria', etapas='e-palco', prof='p-manifesto', onde='o-paineis', cham='ch-camera',
             fmt_area='pf-faixas', fmt_art='pa-revista', fmt_cid='pcid-faixas', rg_cab='esq', rg_raio='medio', rg_cham='centro'),
 ordem=['capa', 'prof', 'areas', 'etapas', 'sit', 'onde', 'cham'],
 capa=None,   # a capa é a janela que cresce com a rolagem (c-janela), presa à tela
 css='''
.tpl-historia{--r:14px}.tpl-historia .bt{border-radius:999px}
.tpl-historia h2{font-size:calc(var(--h2)*1.3);line-height:.98;letter-spacing:-.02em}.tpl-historia .sec .cab{max-width:none}
.tpl-historia .sec .cab h2{max-width:16ch}.tpl-historia .olho{letter-spacing:.3em}
.tpl-historia .capa .cp-h1{font-size:clamp(2.7rem,1rem + 5.4vw,6.4rem);line-height:.98;letter-spacing:-.025em}
''')

COMUM = '''\n[class*="tpl-"] .pcab h1{text-wrap:balance}[class*="tpl-"] .olho{font-size:max(.8rem,12.8px)}@media (max-width:1100px) and (min-width:861px){[class*="tpl-"] .tp-nav li>a{min-height:44px;min-width:44px;display:inline-flex;align-items:center;justify-content:center}}@media (max-width:860px){section.pg[data-rota="contato"] .sec{padding-block:1.9rem}section.pg[data-rota="contato"] .fq-lista.fq-corta>.fq:nth-child(n+4){display:none}}[class*="tpl-"] .c-tpl .cp-h1{text-wrap:balance;hyphens:manual;overflow-wrap:normal}\n'''
COMUM_FIM = '''\n@media (max-width:860px){[class*="tpl-"] .sec h2,[class*="tpl-"] .sec-c h2{font-size:var(--h2)}section.pg[data-rota="o-escritorio"] .sec,section.pg[data-rota^="advog"] .sec,section.pg[data-rota^="advocacia-em"] .sec{padding-block:2rem}section.pg[data-rota="o-escritorio"] .eq .eq-f,section.pg[data-rota="o-escritorio"] .eq .eq-s{display:none}section.pg[data-rota="o-escritorio"] .sec{padding-block:1.6rem}}\n.cp-vida,.cp-vida i,.cp-malha{pointer-events:none}\n.tq-retrato .tq-r{z-index:2;translate:0 0 2px}.tq-retrato .tq-fundo{z-index:0}\n.pcab h1{text-wrap:balance}\n.capa.c-tpl:not(:has(>.tq-fim))>*{visibility:hidden}\nbody:not(:has(#fim-doc)) :is(.cp-vida,.cp-malha){visibility:hidden}\n'''   # no celular o tamanho de título é o do sistema (o ritmo do template vale no computador): as páginas passavam do limite de telas
for _k in T: T[_k]['css'] = COMUM + T[_k]['css'] + COMUM_FIM
ORDEM_IDS = ['camadas', 'cinema', 'revista', 'retrato', 'luxo', 'claro', 'mosaico', 'historia']
ESTILO_DE = {k: v['estilos'] for k, v in T.items()}


def serve(tid, X, tem_foto, tem_logo, n_areas):
    """devolve None se o template atende, ou o motivo do corte"""
    t = T[tid]; X = X or {}; pk = pacote_de(X)
    es, fu = X.get('estilo'), X.get('fundo')
    if es and es != 'auto' and es not in t['estilos']: return f'estilo {es}'
    if fu and fu != 'auto' and fu not in t['fundos']: return f'fundo {fu}'
    if pk and pk not in t['pacotes']: return f'pacote {pk}'
    if X.get('capa') == 'foto' and tem_foto and tid not in ('retrato',): return 'a capa pedida é a foto do cliente'
    if X.get('capa') == 'logo' and tid not in ('luxo',): return 'a capa pedida é a logo'
    if X.get('capa') == 'area' and tid in ('retrato', 'luxo'): return 'a capa pedida é imagem da área'
    if not tem_foto and not t['sem_foto']: return 'precisa da foto do cliente'
    if not tem_logo and not t['sem_logo']: return 'precisa da logo'
    if not (t['areas'][0] <= max(1, n_areas) <= t['areas'][1]): return f'{n_areas} área(s)'
    if X.get('tamanho') == 'enxuto' and tid in ('historia',): return 'site enxuto não sustenta a página contada pela rolagem'
    return None


def escolhe(X, tem_foto, tem_logo, n_areas, usos, semente=0, forcar=None):
    """usos: desenhos dos sites já feitos, do mais antigo ao mais novo (memória). Devolve (id, motivo, aviso)."""
    if forcar and forcar in T: return forcar, f'template {T[forcar]["nome"]}: forçado no comando', ''
    cortes = {k: serve(k, X, tem_foto, tem_logo, n_areas) for k in ORDEM_IDS}
    ok = [k for k in ORDEM_IDS if not cortes[k]]; aviso = ''
    if not ok:   # o pedido do formulário não fecha com nenhum: solta primeiro a capa pedida, depois o estilo; pacote de efeito e fundo nunca são trocados sem aviso
        for solta in (('capa',), ('capa', 'estilo')):
            X2 = {k: v for k, v in (X or {}).items() if k not in solta}; ok = [k for k in ORDEM_IDS if not serve(k, X2, tem_foto, tem_logo, n_areas)]
            if ok: aviso = 'nenhum template atende a tudo o que foi marcado; foi solto: ' + ' e '.join(solta) + ' (PONTO ABERTO: dizer ao Eliel)'; break
    if not ok: ok = ['camadas' if pacote_de(X) == '3d' else 'cinema']; aviso = 'nenhum template atende ao formulário: PONTO ABERTO'
    ult = [u.get('template') for u in (usos or []) if u.get('template')]
    ult3 = ult[-3:]; livres = [k for k in ok if k not in ult3]
    if not livres:
        livres = ok; aviso = (aviso + ' · ' if aviso else '') + f'o formulário só permite {len(ok)} template(s) e ele(s) está(ão) entre os 3 últimos sites: capa, cores, fontes e fotos mudam para não repetir'
    conta = {k: ult.count(k) for k in livres}; menor = min(conta.values()); cands = [k for k in livres if conta[k] == menor]
    # o mais diferente do último site: família de capa e par de fontes diferentes
    if ult and ult[-1] in T: cands = sorted(cands, key=lambda k: (T[k]['par'] == T[ult[-1]]['par'], T[k]['forcar'].get('direcao') == T[ult[-1]]['forcar'].get('direcao')))
    tid = cands[semente % len(cands)] if len({(T[k]['par'] == T[ult[-1]]['par']) if ult and ult[-1] in T else 0 for k in cands}) == 1 else cands[0]
    fora = '; '.join(f'{T[k]["nome"].split(":")[0]} ({v})' for k, v in cortes.items() if v)
    motivo = f'template {T[tid]["nome"]}: atende ao formulário' + (f', é o menos usado ({conta[tid]}x) entre {len(ok)} possíveis' if len(ok) > 1 else ', é o único possível') + (f'. Cortados: {fora}' if fora else '')
    return tid, motivo, aviso


def pecas(tid, pk, tem_foto, n_assuntos=6, home=None):
    """as peças do template já ajustadas ao pacote de efeito. Discretos: nada 3D nem preso à rolagem. Bastante 3D: três peças 3D além da capa."""
    f = dict(T[tid]['forcar'])
    if pk == 'discretos':
        f.update(areas=f['areas'] if f['areas'] in ('a-cartoes', 'a-mosaico') else 'a-cartoes', etapas=f['etapas'] if f['etapas'] in ('e-fotos', 'e-trilho') else 'e-fotos',
                 cham=f['cham'] if f['cham'] in ('ch-foto', 'ch-gigante') else 'ch-foto', onde='o-mapa' if f['onde'] in ('o-vitrine',) else f['onde'],
                 prof=('p-retrato' if tem_foto else 'p-painel') if f['prof'] in ('p-vira', 'p-cartao') else f['prof'], sit='s-quadros' if f['sit'] == 's-conversa' else f['sit'])
        f['marca'] = ''
    elif pk == '3d':
        f.update(areas='a-curva' if n_assuntos >= 4 else f['areas'], etapas='e-vira', cham='ch-camera', prof='p-vira' if tem_foto else 'p-cartao')
        if f.get('direcao') == 'sobrio': f['direcao'] = 'editorial'   # a direção sóbria tira as peças fortes; no pacote bastante 3D elas são o pedido do cliente
    if pk == 'marcantes':   # pelo menos dois efeitos fortes ao rolar (partes presas à rolagem ou em 3D), em qualquer template
        tem = lambda k: not home or k == 'cham' or k in home   # 31/dez: só conta a parte que o cliente marcou para a página inicial (no site enxuto são poucas); a chamada final entra sempre
        # as portas (ch-portas) não são medidas como parte presa nem como 3D pela conferência do pedido: só a câmera conta
        forte = lambda: sum([tem('areas') and f['areas'] in ('a-galeria', 'a-curva'), tem('etapas') and f['etapas'] in ('e-palco', 'e-vira', 'e-presas', 'e-pilha', 'e-tunel'),
                             f['cham'] == 'ch-camera', tem('prof') and f['prof'] == 'p-vira', f.get('capa') == 'c-janela'])
        if forte() < 2 and tem('etapas') and f['etapas'] not in ('e-palco', 'e-vira', 'e-presas', 'e-pilha', 'e-tunel'): f['etapas'] = 'e-palco'
        if forte() < 2: f['cham'] = 'ch-camera'
        if forte() < 2 and tem('areas'): f['areas'] = 'a-galeria'
        if forte() < 2 and tem('prof') and tem_foto: f['prof'] = 'p-vira'
        if f.get('direcao') == 'sobrio': f['direcao'] = 'editorial'
    if not tem_foto and f['prof'] in ('p-retrato', 'p-perfil', 'p-vira'): f['prof'] = 'p-cartao' if pk != 'discretos' else 'p-frase'
    if tem_foto and f['prof'] in ('p-cartao', 'p-painel', 'p-frase', 'p-manifesto') and pk != '3d': f['prof'] = 'p-retrato'
    return f


def tiles(s, n=5):
    """quadros da capa-mosaico: as áreas do cliente (e os assuntos, se faltar área), cada um com a foto da própria página e o link dela"""
    from compor import img, esc
    it = [(a['rota'], a.get('curto') or a['nome']) for a in s.M['areas']]
    if len(it) < 4: it += [(q['rota'], q['t']) for q in s.M['assuntos'] if q.get('rota') and q['rota'] not in [x[0] for x in it]]
    it = it[:n]; out = []; vistas = set()
    for i, (r, nome) in enumerate(it):
        f = s.foto_de_rota(r) or s.foto_banco(i)
        if f in vistas: f = next((x for x in s.banco if x not in vistas), f)
        vistas.add(f)
        out.append(f'<a class="tq-cel tq-tile t{i + 1}" href="#/{esc(r)}"><span class="foto">{img(f, "", "(max-width:860px) 50vw, 33vw", prio=(i == 0))}</span><i aria-hidden="true">↗</i><b>{esc(nome)}</b></a>')
    return ''.join(out), len(out)


if __name__ == '__main__':
    import sys
    for k in ORDEM_IDS:
        t = T[k]; print(f"{k:9} {t['nome']:38} estilos={','.join(t['estilos'])} fundos={','.join(t['fundos'])} pacotes={','.join(t['pacotes'])} sem_foto={t['sem_foto']} sem_logo={t['sem_logo']} areas={t['areas']}")
