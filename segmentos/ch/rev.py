import re,sys
s=open(sys.argv[1]).read(); log=[]
def tr(a,b,mn=1):
    global s
    n=s.count(a); s=s.replace(a,b); log.append((n,a[:70]))
    if n<mn: print('NAO ACHEI',a[:90])
def rx(a,b,mn=1,fl=0):
    global s
    s,n=re.subn(a,b,s,flags=fl); log.append((n,a[:70]))
    if n<mn: print('NAO ACHEI rx',a[:90])
# --- bastidores (formulario / informado)
tr('O formulário do escritório informa serviços de compliance trabalhista, advocacia preventiva e acompanhamento de demandas de empregados e empregadores.','O escritório atende com compliance trabalhista, advocacia preventiva e acompanhamento de ações de empregados e empregadores.')
tr('estão entre os assuntos informados no formulário.','estão entre os assuntos que o escritório atende.')
tr('O formulário confirma atendimento presencial e on-line, orientado pela ética, transparência, responsabilidade e atendimento humanizado.','O atendimento pode ser presencial ou on-line, por vídeo, telefone ou WhatsApp, com hora marcada.')
tr('O formulário do escritório confirma atuação em reclamações trabalhistas para empregado e empregador. As informações','O escritório atua em reclamações trabalhistas para empregado e empregador. As informações')
tr('Entre os assuntos informados estão','Entre os assuntos atendidos estão')
tr('A atuação informada abrange análises sobre','O escritório analisa')
tr('A atuação trabalhista informada compreende tanto a parte reclamante quanto a reclamada, inclusive defesa de empresas e consultoria preventiva.','O escritório atende tanto quem entra com a ação quanto quem precisa se defender, inclusive com consultoria preventiva para empresas.')
tr(', conforme os serviços informados pelo escritório.','.')
tr('Entre os serviços informados estão elaboração','O escritório cuida da elaboração')
tr('elaboração, revisão e gestão de contratos civis e comerciais, de acordo com as necessidades do cliente','elaboração, da revisão e da gestão de contratos civis e comerciais, de acordo com o que cada cliente precisa',0)
tr('estão entre os serviços informados, conforme o contrato e a documentação da situação.','são atendidas pelo escritório, conforme o contrato e os documentos de cada caso.')
tr('O endereço informado é ','O escritório fica na ')
# --- frases cortadas
tr('Converse com o escritório sobre cobrança e.','Marque o que você já guardou e mande a lista pelo WhatsApp.')
tr('Orientação individual sobre o pedido:.','Marque o que você já tem e mande a lista pelo WhatsApp.')
tr('Orientação sobre eventual restituição:.','Separe os papéis de todos os empregos do período antes da conversa.')
tr('Revisão de possíveis pagamentos a maior:.','Separe os papéis da empresa e, se quiser, traga o contador para a conversa.')
tr('Reclamações trabalhistas: atendimento claro.','Faça a conta antes da conversa. O resultado é uma estimativa.')
# --- assunto trocado na pagina de planos de saude
rx(r'Nas relações de consumo digital, anúncios, notas fiscais.*?conforme os fatos e documentos\.','Negativa de exame, cirurgia ou internação, reembolso, reajuste e recusa de seguro: o que conferir no contrato e quais documentos guardar.')
# --- restos por tras das fotos
rx(r'<small>Espaço para imagem · 1600×1000 px</small><em>[^<]*</em>','')
tr('<b>Imagem: ','<b>')
tr('sob a responsabilidade do Gustavo','sob a responsabilidade de Gustavo')
rx(r'(sob a responsabilidade de [^<]{10,160}[^.<\s])</p>',r'\1.</p>')
# --- lei
tr('O recurso ordinário vai ao TRT da 2ª Região','O recurso ordinário vai ao Tribunal Regional do Trabalho (TRT) da região')
tr('Código Civil, arts. 757 e seguintes, e CDC','Lei 15.040/2024 (Lei do Seguro) e CDC')
tr('Em regra, 1 ano para o segurado cobrar a seguradora','Em regra, 1 ano, contado da recusa da seguradora')
tr('O pedido à seguradora suspende o prazo até a resposta (STJ, Súmula 229)','O pedido para a seguradora rever a recusa suspende o prazo uma única vez (Lei 15.040/2024, art. 127)')
# --- carro PCD: a lei do IPI termina em 31/12/2026
tr('Pessoas com deficiência e pessoas com autismo podem comprar carro novo sem IPI, dentro das regras e dos limites da lei.','Pessoas com deficiência e pessoas com autismo têm benefício no imposto federal ao comprar carro novo. A regra muda em 2027: vale a lei da data da compra.')
tr('<small>Base legal</small><span>Lei 8.989/1995</span>','<small>Base legal</small><span>Lei 8.989/1995, até 31/12/2026; Lei Complementar 214/2025 (CBS e IBS), a partir de 2027</span>')
tr('intervalo mínimo entre uma isenção e outra</span>','intervalo mínimo entre uma compra e outra</span>')
tr('<li>A lei do IPI alcança deficiência física, visual, auditiva, mental severa ou profunda e autismo.</li>','<li>A isenção de IPI da Lei 8.989/1995 vale até 31/12/2026; em 2027 entra a alíquota zero de CBS e IBS.</li>')
tr('<li>IPI: Lei 8.989/1995, pedido à Receita Federal pelo sistema Sisen</li>','<li>IPI: Lei 8.989/1995, até 31/12/2026; a partir de 2027, alíquota zero de CBS e IBS (Lei Complementar 214/2025, art. 149)</li>')
tr('três impostos podem ser dispensados: o IPI, que é federal, e o ICMS e o IPVA, que são estaduais.','o benefício alcança o imposto federal (IPI até o fim de 2026, CBS e IBS a partir de 2027) e os estaduais, ICMS e IPVA.')
tr(' A defesa de empresas em reclamações trabalhistas exige compreender a situação narrada, verificar documentos e organizar os fatos. A atuação jurídica deve ser estruturada a partir do caso e dos registros disponíveis.','')
n0=len(s); s=re.sub(r'(<p[^>]*>)([^<]{60,})</p>\s*<p[^>]*>([^<]{60,})</p>',lambda m:m.group(1)+m.group(2)+'</p>' if m.group(3).strip() in m.group(2) else m.group(0),s); print('paragrafo repetido colado, letras tiradas',n0-len(s))

# --- titulos e descricoes do Google
rx(r'Advogado para quem mora em ([^|<"]{4,40}) \| Advocacia Gustavo Molonha, Congonhinhas',r'Advogado perto de \1 | Gustavo Molonha')
tr('Trabalhista. Atendimento presencial com hora marcada em Congonhinhas ou on-line.','Trabalhista. Presencial com hora marcada ou on-line.')
tr('Isenção de IRPF por doença grave: o que analisar | Advocacia Gustavo Molonha','Isenção de IRPF por doença grave: o que analisar')
tr('Isenções de IPI, ICMS e IPVA para PCD: documentos | Advocacia Gustavo Molonha','Isenções de IPI, ICMS e IPVA para PCD: documentos')
tr('Divórcio, pensão e inventário: documentos | Advocacia Gustavo Molonha','Divórcio, pensão e inventário: documentos')
tr('Advogado em Congonhinhas | Tributário, Consumidor, Civil e Trabalhista"','Advogado em Congonhinhas | Tributário, Consumidor e Família"')
tr('Advogado em Congonhinhas | Tributário, Consumidor, Civil e Trabalhista<','Advogado em Congonhinhas | Tributário, Consumidor e Família<')
tr('Defesa trabalhista e compliance para empresas · Advogado em Congonhinhas','Defesa trabalhista para empresas · Advogado em Congonhinhas')
tr('Advogado de família em Congonhinhas | Divórcio, inventário e contratos','Advogado de família em Congonhinhas | Divórcio e inventário')
tr('Calculadoras grátis: prazo, rescisão e horas extras | Advocacia Gustavo Molonha','Calculadoras grátis: prazo, rescisão e horas extras')
tr('Artigos jurídicos: IRPF, consumidor, família e trabalho | Congonhinhas','Artigos jurídicos: IRPF, consumidor, família e trabalho')
tr('Perguntas frequentes | Advogado em Congonhinhas · Advocacia Gustavo Molonha','Perguntas frequentes | Advogado em Congonhinhas')
tr('Contato | Advogado em Congonhinhas pelo WhatsApp · Advocacia Gustavo Molonha','Contato | Advogado em Congonhinhas pelo WhatsApp')
tr('e reclamação trabalhista, do escritório Advocacia Gustavo Molonha, em Congonhinhas.','e reclamação trabalhista, da Advocacia Gustavo Molonha.')
# --- link enfiado no meio da frase
rx(r'O <a data-aba="2" href="#/direito-civil/contratos-civis-e-comerciais">guarda de filhos</a>atendimento pode','O atendimento pode')
# --- mesma pergunta duas vezes na mesma lista
def dedup(m):
    vistos=set(); 
    def um(d):
        q=re.sub(r'<[^>]+>','',re.search(r'<summary>(.*?)</summary>',d.group(0),re.S).group(1)).strip()
        if q in vistos: dedup.n+=1; return ''
        vistos.add(q); return d.group(0)
    return re.sub(r'<details data-r=""[^>]*>.*?</details>',um,m.group(0),flags=re.S)
dedup.n=0
s=re.sub(r'<div class="faq">.*?(?=</section>)',dedup,s,flags=re.S); print('perguntas repetidas tiradas',dedup.n)
# --- letra minima de 12 em todas as telas
tr('const minFonte = () => {\n    if (!CEL.matches) return;','const minFonte = () => {')
# --- primeira tela aparece antes do arquivo inteiro baixar
CEDO="""<style>html.cedo .pg[data-rota=""]{display:block!important}</style><script>/* a capa aparece assim que chega, sem esperar o resto do arquivo */(function(){if(!/^(#\\/?)?$/.test(location.hash))return;var R=document.documentElement,o;R.classList.add('cedo');function v(){var i=document.getElementById('inicio');if(!i||!i.querySelector('.acoes'))return;o.disconnect();requestAnimationFrame(function(){setTimeout(function(){i.classList.add('chegou')},60)});setTimeout(function(){R.classList.remove('nv-ab')},innerWidth<=760?1600:2600)}o=new MutationObserver(v);o.observe(R,{childList:true,subtree:true});document.addEventListener('DOMContentLoaded',function(){o.disconnect()})})()</script>"""
s=s.replace('</head>',CEDO+'</head>',1)
tr("pg.classList.add('atual'); pagina = pg;","document.documentElement.classList.remove('cedo'); pg.classList.add('atual'); pagina = pg;")
# --- carrosseis: medir tudo antes de escrever (travava o toque por uns 3 s em celular lento)
tr("const cx = r.left + r.width / 2; let best = 1e9, bi = 0;\n      itens.forEach((it, i) => {\n        const a = it.getBoundingClientRect(), d","const cx = r.left + r.width / 2; let best = 1e9, bi = 0; const med = itens.map(it => it.getBoundingClientRect());\n      itens.forEach((it, i) => {\n        const a = med[i], d")
tr("    passo(); setTimeout(passo, 500);\n    el._carPasso = passo;","    setTimeout(passo, 500);\n    el._carPasso = passo;")
tr("$$(CAR).forEach(carrossel); $$('.cr-car').forEach(c => c._carPasso && c._carPasso()); };","$$(CAR).forEach(carrossel); $$('.pg.atual .cr-car').forEach(c => c._carPasso && c._carPasso()); };")
# --- layout
CSS="""<style id="revisao-3112">/* revisao 31/dez: celular e erros */
@media (max-width:900px){.dc-g{grid-template-columns:minmax(0,1fr)}.dc-g>*,.dc-l>*{min-width:0}}
@media (min-width:761px) and (max-width:1180px){.ct-paineis .ct-p-foto{width:calc(100% + 80px)!important;max-width:none!important;margin-left:-40px!important;margin-right:-40px!important}}
@media (max-width:1180px){.bt-sobe[hidden]+.bt-busca{margin-left:auto}}
@media (max-width:760px){.crs.cr-car{align-items:stretch}.crs.cr-car>.lc-bloco{height:auto}}
@media (min-width:761px) and (max-width:1180px){.ct-p .chips a,.ct-p-l a,.ct-p a:not(.btn){min-height:44px}}
nav.barra>*{font-size:.75rem!important;letter-spacing:0!important;text-transform:none!important}
nav.barra .btn{font-size:.9rem!important}
.ch-ret-img[alt^="Marca"],.af-av img[alt^="Marca"]{object-fit:contain!important;background:#0F0D0A}
@media (max-width:760px){.pg[data-rota=""] .hm-casos{padding-bottom:56px}.pg[data-rota=""] .cr-etapas{padding-top:50px;padding-bottom:80px}.pg[data-rota=""] .cr-prazos{padding-top:54px;padding-bottom:70px}.nv-final{padding-top:0;padding-bottom:30px}}
@media (max-width:360px){.nv-cn{font-size:.8rem;gap:6px;padding:10px;top:80px}.nv-cn q{padding:7px 10px}}
.pz-cards a,.pz-card a{min-height:44px}
.lc-blocos.crs.cr-car>.lc-bloco{align-self:stretch}
/* mapa no computador: os botoes cabem na tela */
@media (min-width:981px) and (max-height:1080px){.mp-p .mp-locais{display:none}.mp-txt h2{font-size:clamp(1.9rem,2.9vw,2.6rem)}.mp-txt .mp-abas{margin-bottom:16px;font-size:1rem}.mp-p p{font-size:1rem;margin-bottom:10px}.mp-p h3{font-size:1.4rem;margin:6px 0 8px}.mp-p .acoes .btn{min-height:46px;padding:10px 18px;font-size:.95rem}}
@media (min-width:981px) and (max-height:820px){.mp-palco{padding-top:74px!important;padding-bottom:16px!important}.mp-txt>.olho{display:none}.mp-txt h2{font-size:clamp(1.7rem,2.4vw,2.1rem);margin-top:0;margin-bottom:12px}.mp-txt .mp-abas{margin-top:0;margin-bottom:12px}.mp-p p{font-size:.92rem;line-height:1.45}.mp-p h3{font-size:1.2rem}.mp-p .acoes .btn{min-height:44px;font-size:.9rem;padding:8px 16px}}
@media (max-width:1180px){.rt-ps li>a,.rs-bt,.ps-chips button,.docs-g li>button,.dg-wa,.af-fontes summary,.af-fontes li a{min-height:44px;align-items:center}.af-fontes li a{display:inline-flex}}
@media (max-width:360px){.btn{white-space:normal;height:auto}.ct-p .btn,.dc-caixa .btn{font-size:.95rem;padding-left:12px;padding-right:12px}}
</style>
"""
s=s.replace('</head>',CSS+'</head>',1)
# --- frases de enchimento repetidas: ficam so na primeira pergunta de cada uma
F=['Na avaliação inicial, é útil apresentar documentos legíveis, comprovantes e uma descrição cronológica dos fatos; o escritório indicará quais informações adicionais são necessárias para a situação.',
'As providências dependem de datas, contratos, registros de pagamento e comunicações já realizadas. O conteúdo do site é geral e não substitui a análise individual por advogado.',
'O atendimento busca explicar as alternativas possíveis, a documentação relevante e os próximos passos sem prometer resultado. Cada hipótese exige verificação de seus requisitos.',
'Pessoas físicas e empresas podem organizar seus registros antes do contato, inclusive notificações, mensagens e comprovantes. Isso contribui para uma orientação objetiva e transparente.',
'Quando há prazo, notificação ou processo em andamento, informe essa circunstância desde a primeira conversa e mantenha os documentos disponíveis para avaliação.']
for f in F:
    base=None; out=[]; p=0; tirou=0
    for m in re.finditer(re.escape(' '+f),s):
        k=re.sub(r'\W','',s[max(0,m.start()-45):m.start()])[-25:]
        if base is None: base=k
        if k!=base: out.append(s[p:m.start()]); p=m.end(); tirou+=1
    s=''.join(out)+s[p:]; print('repetida, tiradas',tirou,'ficaram',s.count(f))
# --- mesma id em seis artigos: o indice do 2o artigo em diante apontava para o 1o
ps=[m.start() for m in re.finditer(r'<section class="pg',s)]; fim=s.index('</main>')
a=0; P=[]; q=ps+[fim]
P.append(s[:ps[0]]); k=0
for i in range(len(ps)):
    t=s[q[i]:q[i+1]]
    if 'id="s0-0"' in t:
        t=re.sub(r'(id="|href="#|data-ir=")s0-(\d)',lambda m:f'{m.group(1)}s{k}-{m.group(2)}',t); k+=1
    P.append(t)
s=''.join(P)+s[fim:]; print('artigos com indice',k)
open(sys.argv[2],'w').write(s)
for l in log: print(*l)
