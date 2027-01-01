#!/usr/bin/env python3
"""compor.py - monta o site a partir do conteúdo neutro (modelo.json) juntando PEÇAS da biblioteca (pecas/).
uso: python3 compor.py modelo.json saida.html --tema tema.json [--fotos f1,f2] [--logo logo.png] [--registro usos.json] [--forcar slot=peca,...] [--direcao nome]
Escolhe a direção (a cara do site), uma peça para cada lugar da página inicial, o topo, o rodapé e o cabeçalho das páginas,
sempre uma combinação que ainda não saiu (registro) e diferente do site anterior. Escreve o HTML único, autocontido."""
import sys, os, re, json, base64, hashlib, html as H, urllib.parse, argparse, random, colorsys, io, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(AQUI); PEC = f'{SK}/pecas'; MOT = f'{SK}/motor'
sys.path.insert(0, MOT); sys.path.insert(0, AQUI)
from comum import webp64, logo_mono, favicon, geo, municipios, capitais

def esc(s): return H.escape(re.sub(r'\s+([,.;:!?])', r'\1', s or ''), quote=True)
def reserva_de(html_montado, M, banco):
    """fotos de reserva: as outras fotos do modelo da área que estão nas PÁGINAS DA ÁREA do site montado (fora de script),
    para entrar no lugar de foto repetida. Foto de outra página (contato, ferramentas, escritório) ou de outra área (dentro de script) não entra."""
    t = re.sub(r'<script\b.*?</script>', '', html_montado, flags=re.S)
    pref = {(x.get('rota') or '').split('/')[0] for x in M.get('assuntos', []) if x.get('rota')} - {''}
    partes = re.split(r'(<section[^>]*\bdata-rota="[^"]*")', t); ids = []
    for k in range(1, len(partes) - 1, 2):
        rota = re.search(r'data-rota="([^"]*)"', partes[k]).group(1)
        if rota.split('/')[0] in pref: ids += re.findall(r'photo-[0-9a-f]+-[0-9a-f]+', partes[k + 1])
    ja = set(re.findall(r'photo-[0-9a-f]+-[0-9a-f]+', ' '.join(x or '' for x in banco)))
    return [x for x in dict.fromkeys(ids) if x not in ja]
def un(fid, w=900, q=72): return f'https://images.unsplash.com/{fid}?auto=format&fit=crop&w={w}&q={q}'
def unset(fid, ws=(480, 760, 1100, 1500)): return ', '.join(f'{un(fid, w)} {w}w' for w in ws)
def img(fid, alt='', sizes='(max-width: 860px) 100vw, 50vw', cls='', prio=False, w=1100, h=760):
    if not fid: return ''
    if fid.startswith('data:'):
        return f'<img src="{fid}" alt="{esc(alt)}" width="{w}" height="{h}"{" class="+chr(34)+cls+chr(34) if cls else ""} decoding="async"{" fetchpriority=high" if prio else " loading=lazy"}>'
    return (f'<img src="{un(fid, 1100)}" srcset="{unset(fid)}" sizes="{sizes}" alt="{esc(alt)}" width="{w}" height="{h}"'
            + (f' class="{cls}"' if cls else '') + (' fetchpriority="high" decoding="async"' if prio else ' loading="lazy" decoding="async"') + '>')
ICO = {
 'wa': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3 1 2.5c.1.2 1.6 2.5 4 3.5 1.5.6 2 .7 2.8.6.4-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>',
 'seta': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 'mais': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12 5v14M5 12h14"/></svg>',
 'pino': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 21s-7-6.1-7-11.5A7 7 0 0 1 19 9.5C19 14.9 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
 'relogio': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 'tel': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>',
 'mail': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/></svg>',
 'insta': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
 'video': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3"/></svg>',
 'check': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><path d="m5 12 4.5 4.5L19 7"/></svg>',
 'doc': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/></svg>',
}
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII', 'XXIX', 'XXX']   # até 30: site com 5 áreas chegou a 13 situações e a lista antiga estourava

# ---------------------------------------------------------------- direções (a cara do site)
# t: escala do título, sec: respiro entre seções, r: raio, rb: raio do botão, tw: peso do título, tls: espaçamento,
# tx: textura do fundo, mov: 1 discreto a 3 intenso, ordem: como a página inicial é ordenada
DIRECOES = {
 'monumental': dict(t=1.18, sec=1.15, r=2, rb=2, tw=400, tls='-.03em', tx='grao', mov=3, ft='noite', marcas=['mk-letreiro', 'mk-particulas', 'mk-manchas'], desc='títulos enormes, muito respiro, cantos retos, movimento intenso'),
 'editorial':  dict(t=1.0, sec=1.0, r=4, rb=999, tw=400, tls='-.02em', tx='linhas', mov=2, ft='quente', marcas=['mk-revela', 'mk-portal', 'mk-letreiro'], desc='colunas de revista, fios finos, movimento médio'),
 'galeria':    dict(t=.94, sec=.92, r=18, rb=999, tw=500, tls='-.015em', tx='grao', mov=2, ft='natural', marcas=['mk-liquida', 'mk-portal', 'mk-revela'], desc='fotos em destaque, cartões arredondados, movimento médio'),
 'luz':        dict(t=1.06, sec=1.05, r=26, rb=999, tw=400, tls='-.025em', tx='brilho', mov=3, ft='noite', marcas=['mk-manchas', 'mk-particulas', 'mk-liquida'], desc='brilho da cor de destaque no fundo, formas suaves, movimento intenso'),
 'sobrio':     dict(t=.9, sec=.9, r=8, rb=8, tw=500, tls='-.01em', tx='', mov=1, ft='quente', marcas=['mk-portal', 'mk-revela', 'mk-letreiro'], desc='grade rigorosa, títulos contidos, movimento discreto'),
 'pista':      dict(t=1.08, sec=1.0, r=0, rb=0, tw=800, tls='-.012em', tx='grao', mov=3, ft='noite', marcas=['mk-manchas', 'mk-revela'], par='archivo-figtree', desc='títulos condensados em caixa alta, fotos em preto e branco e a cor da logo saltando (ideia do site do Lando Norris)'),
}
# efeito marcante da capa: um por site; capas em que cada um cabe ('*' = só sem retrato do cliente na capa)
MARCAS = {
 'mk-manchas':   dict(capas=['c-luz', 'c-selo', 'c-arco', 'c-editorial', 'c-nome', 'c-metade', 'c-centro'], desc='manchas de luz na cor da logo que seguem o mouse e se juntam (ideia do site do Lando Norris, Site do Ano 2025)'),
 'mk-revela':    dict(capas=['c-luz', 'c-selo', 'c-centro'], desc='outra foto aparece onde o mouse passa e muda a cada visita (ideia do capacete do site do Lando Norris)'),
 'mk-liquida':   dict(capas=['c-luz', 'c-selo', 'c-editorial*', 'c-centro'], desc='a foto da capa ondula como água onde o mouse passa (ideia dos efeitos de vidro e líquido da OFF+BRAND e da Lusion)'),
 'mk-letreiro':  dict(capas=['c-luz', 'c-selo', 'c-editorial', 'c-metade', 'c-centro'], desc='nome gigante que se monta letra por letra e foge do mouse (tipografia cinética dos Sites do Ano)'),
 'mk-particulas': dict(capas=['c-selo', 'c-arco*'], desc='a logo ou as iniciais desenhadas com partículas que se espalham no mouse e voltam (ideia das partículas da Lusion e da OFF+BRAND)'),
 'mk-portal':    dict(capas=['c-luz', 'c-selo', 'c-editorial*'], desc='a foto da capa vira uma janela em 3D que acompanha o mouse, com brilho por cima (ideia dos retratos-portal da INK Games)'),
}
PARES = {  # título (normal, itálico), texto
 'cormorant-manrope': ('Cormorant', 'cormorant', 'Manrope', 'manrope', 1.16),
 'bodoni-jost': ('Bodoni Moda', 'bodoni', 'Jost', 'jost', 1.0),
 'bodoni-figtree': ('Bodoni Moda', 'bodoni', 'Figtree', 'figtree', 1.0),
 'bodoni-montserrat': ('Bodoni Moda', 'bodoni', 'Montserrat', 'montserrat', 1.0),
 'instrument-geist': ('Instrument Serif', 'instrument', 'Geist', 'geist', 1.12),
 'cormorant-geist': ('Cormorant', 'cormorant', 'Geist', 'geist', 1.16),
 'instrument-manrope': ('Instrument Serif', 'instrument', 'Manrope', 'manrope', 1.12),
 'bodoni-geist': ('Bodoni Moda', 'bodoni', 'Geist', 'geist', 1.0),
 'archivo-figtree': ('Archivo', 'archivo', 'Figtree', 'figtree', .9),
}
PARES_SORTEIO = [k for k in PARES if k != 'archivo-figtree']

# ---------------------------------------------------------------- peças por lugar
# (id, precisa) precisa: 'foto' = retrato do cliente; 'banco' = foto de banco ligada ao assunto; 'cidade' = tem endereço
PECAS = {
 'topo':   ['t-classico', 't-faixa', 't-centro', 't-ilha'],                       # padrão ES: logo, links à vista no computador (Áreas, Escritório, Contato) e WhatsApp
 'rodape': ['r-colunas', 'r-cartao', 'r-painel', 'r-fichas'],            # padrão ES: logo e frase (ou cartão de visita na cor da logo), colunas (Áreas, O site, Onde atende, Contato), linha da OAB
 'pagcab': ['h-lado', 'h-faixa'],                # topo das páginas sempre com foto (h-tipo só em privacidade, termos e 404)
 'capa':   ['c-palco', 'c-moldura', 'c-leque', 'c-biombo', 'c-cartas', 'c-janela', 'c-colagem', 'c-persiana', 'c-triptico', 'c-arco', 'c-selo', 'c-editorial', 'c-luz', 'c-metade'],   # 28/dez: quatro capas novas de composição diferente (3D, janela que cresce, colagem, persiana)   # c-centro existe, mas só com --forcar: texto pequeno no meio de foto escura foi reprovado
 'sit':    ['s-quadros', 's-abas', 's-conversa'],
 'areas':  ['a-cartoes', 'a-mosaico', 'a-galeria', 'a-curva'],   # a-curva voltou ao sorteio no lote 7 (mais leve, e as conferências passaram a entender cena em 3D)   # a-curva existe só com --forcar areas=a-curva: no teste de 28/dez a rolagem caiu para 37 quadros por segundo e as conferências ainda não entendem a parede em 3D   # a-curva (28/dez): parede curva em 3D presa à rolagem, ideia do Ghost Gallery (MotionSites)
 'etapas': ['e-trilho', 'e-zigue', 'e-palco', 'e-vira', 'e-tunel', 'e-fotos', 'e-presas', 'e-pilha'],   # e-cartoes (cartões de ícone) reprovado em 28/dez
 'prof':   ['p-retrato', 'p-perfil', 'p-vira', 'p-manifesto', 'p-painel', 'p-cartao', 'p-frase'],   # as três últimas são as do site SEM retrato do cliente (29/dez: só existia o painel do ano e todo site sem foto saía igual)
 'onde':   ['o-mapa', 'o-vitrine', 'o-paineis', 'o-radar'],
 'art':    ['ar-cartoes'],
 'faq':    ['f-lado', 'f-centro'],
 'cham':   ['ch-foto', 'ch-camera', 'ch-portas', 'ch-gigante'],   # ch-iris (bloco inteiro na cor da logo) reprovado: contraste forte demais
 'fmt_area': ['pf-guia', 'pf-capitulos', 'pf-faixas', 'pf-painel'],
 'fmt_art':  ['pa-leitura', 'pa-revista'],
 'fmt_cid':  ['pcid-radar', 'pcid-faixas'],
}
# peças tiradas do sorteio em dez/2026 (site do Élvio reprovado: "tudo branco", menu escondido, áreas em lista, carta no quem somos,
# telefone gigante no rodapé). Continuam no código só para --forcar; a conferência de gosto (gosto.py) reprova se aparecerem.
PECAS_FORA = ['t-barra', 't-capsula', 'r-nome', 'r-contato', 'a-indice', 'e-linha', 'p-carta', 's-lista', 'h-tipo', 'r-gigante', 'c-nome', 'ch-iris', 'ar-lista', 'e-cartoes']   # 28/dez: nome gigante no fundo e bloco inteiro dourado reprovados
CAPAS_CHAPADAS = ['c-luz', 'c-metade', 'c-editorial', 'c-simbolo']   # uma foto só ao lado ou atrás do texto: só com --forcar; a conferência de gosto reprova capa sem profundidade
# o padrão do Eliel vence o sorteio: quando a peça preferida cabe, é ela (o sorteio varia o resto)
PREFERE = {'sit': ['s-quadros', 's-abas'], 'prof': ['p-retrato', 'p-perfil', 'p-vira'], 'onde': ['o-mapa', 'o-vitrine'], 'etapas': ['e-trilho', 'e-zigue', 'e-palco', 'e-vira', 'e-tunel', 'e-fotos'], 'rodape': ['r-colunas', 'r-cartao', 'r-painel', 'r-fichas']}   # mais de uma: varia entre as do padrão
SOBRE_FMT = {
 'pf-guia': 'páginas de área em faixas largas que alternam a cor, sem nada preso ao lado (o sumário lateral foi reprovado)',
 'pf-capitulos': 'páginas de área em capítulos: número grande vazado e título preso à esquerda, texto à direita',
 'pf-faixas': 'páginas de área com faixas alternadas e uma foto em tela cheia com o nome da área gigante no meio',
 'pf-painel': 'páginas de área em painel: os pontos principais em mosaico com foto e WhatsApp, blocos em cartões',
 'pa-leitura': 'artigos para leitura: coluna larga de letra grande, tempo de leitura e caixa de quem escreve com a OAB',
 'pa-revista': 'artigos em estilo revista: letra capitular, coluna estreita, citação grande no meio',
 'pcid-radar': 'páginas de cidade com radar centrado na cidade e a distância real até o escritório',
 'pcid-faixas': 'páginas de cidade com faixas alternadas e foto em tela cheia com o nome da cidade',
}
SOBRE = {
 't-faixa': 'topo do padrão com uma faixa fina de contato em cima (cidade, horário, telefone) e os links à vista', 't-centro': 'topo com a logo no meio e os links à vista dos dois lados (ideia do topo da Teamtailor, 21st)', 't-ilha': 'topo em cápsula flutuante com os links à vista dentro dela',
 'r-painel': 'rodapé do padrão dentro de um painel de cantos redondos, solto do fundo (ideia dos rodapés da Productboard e da Remote, 21st)', 'r-gigante': 'rodapé do padrão com o cartão de visita e o nome do escritório gigante em contorno no fim',
 'c-simbolo': 'capa com a foto do assunto vista por dentro do símbolo da logo do cliente: a foto fica apagada no quadro e acesa só na forma da logo, e anda por trás dela ao rolar (ideia: MotionSites, forma de chave com a cidade dentro)',
 'c-moldura': 'capa com o retrato do advogado numa moldura de canto largo, um contorno na cor da logo que se desencontra ao rolar, uma foto redonda do assunto flutuando no canto e os dados reais (OAB, áreas, cidade) em fichas',
 'c-palco': 'capa em 3D: duas fotos e o cartão do escritório em camadas com profundidade, flutuando devagar e se abrindo ao rolar, sobre um fundo na cor da logo', 'c-janela': 'capa com o título em cima e uma janela de foto que cresce até a tela inteira conforme a pessoa rola', 'c-colagem': 'capa com colagem de três fotos das áreas em formas diferentes (arco, círculo, quadro), cada uma flutuando no seu ritmo e levando à página da área', 'c-persiana': 'capa em que a foto se revela por cinco lâminas que se abrem na chegada, com o texto num painel de vidro',
 'c-triptico': 'capa com a foto vista por três arcos desencontrados, moldura fina na cor da logo e um aro girando devagar atrás (a foto nunca entra crua)', 'c-metade': 'capa em duas metades: texto de um lado e a foto do advogado (ou do assunto) ocupando a outra metade inteira da tela', 'c-centro': 'capa centralizada sobre foto, com uma faixa de áreas clicáveis na base da tela',
 't-barra': 'barra fina transparente que fica sólida ao rolar, menu em tela cheia', 't-capsula': 'cápsula flutuante no centro, menu que desce', 't-classico': 'topo do padrão: links à vista no computador (Início, Áreas, O escritório, Contato) e WhatsApp',
 'r-nome': 'nome do escritório gigante no rodapé', 'r-colunas': 'rodapé do padrão: logo e frase, botões, colunas de links e linha da OAB', 'r-cartao': 'rodapé do padrão com um cartão de visita na cor da logo (endereço, horário, WhatsApp) ao lado das colunas', 'r-contato': 'rodapé com o telefone e o e-mail em letras grandes',
 'h-lado': 'cabeçalho das páginas com texto e foto ao lado', 'h-faixa': 'cabeçalho das páginas com foto de fundo', 'h-tipo': 'cabeçalho das páginas tipográfico, com os pontos numerados',
 'c-arco': 'capa com retrato ou selo em arco e palavras gigantes atrás (ideia da Anieli)', 'c-selo': 'capa com selo 3D da logo que gira com o ponteiro (ideia da Carolina e da CH)',
 'c-editorial': 'capa dividida: título que entra letra por letra e foto que se abre (ideia do Cyrillo)', 'c-nome': 'capa com o nome gigante atrás da pessoa (ficha F5)', 'c-luz': 'capa em foto cheia com luz que segue o ponteiro (ideia do Joel e da Profitize)',
 'a-curva': 'áreas em quadros numa parede curva em 3D, vista por dentro: a parede gira conforme a pessoa rola e cada quadro tem uma luz em cima (ideia do Ghost Gallery, MotionSites; refeita do zero em CSS)',
 's-quadros': 'situações em quadros com foto e texto por cima (ideia da CBA)', 's-abas': 'situações em quadros com foto, separadas por área em abas (padrão do site do Élvio no ar)', 's-lista': 'situações em lista numerada gigante, foto que segue o ponteiro', 's-conversa': 'situações em conversa que monta a mensagem (ideia da CBA)',
 'a-cartoes': 'áreas em quadros altos com foto, número, resumo, assuntos e botões (padrão do site do Élvio e da CBA)', 'a-galeria': 'áreas em galeria horizontal presa à rolagem', 'a-mosaico': 'áreas em mosaico de fotos', 'a-indice': 'áreas em índice numerado com fio que se desenha',
 'e-tunel': 'etapas num corredor em 3D preso à rolagem: os quadros com foto ficam um atrás do outro e a pessoa atravessa um por um conforme rola (lote 3D 2, 29/dez; no celular vira carrossel)', 'e-trilho': 'etapas num trilho: fio na cor da logo que se desenha ao rolar, número gigante e foto em arco em cada etapa, desencontradas', 'e-zigue': 'etapas em ziguezague: foto larga de um lado e texto do outro, alternando, com a foto entrando em 3D', 'e-palco': 'etapas num palco preso à rolagem: a foto grande troca conforme a etapa da vez acende ao lado',
 'e-cartoes': 'etapas em cartões numerados com ícone numa faixa da cor da logo (padrão da CH e do Élvio)', 'e-fotos': 'etapas em quadros com foto ligada a cada etapa (celular, agenda, documentos, aperto de mão) e o número por cima', 'e-presas': 'etapas presas à rolagem com número grande (ideia do Cyrillo)', 'e-linha': 'etapas em linha do tempo que se desenha', 'e-pilha': 'etapas em cartões que se empilham',
 'p-manifesto': 'quem atende: frase que acende palavra por palavra', 'p-carta': 'quem atende: carta com assinatura', 'p-retrato': 'quem atende: retrato grande e compromissos', 'p-perfil': 'quem atende: retrato à direita, a frase do próprio cliente em destaque e a formação',
 'o-mapa': 'onde atende: endereço, horário e mapa (abre o Google Maps aqui ao tocar), Google Maps e Waze', 'o-radar': 'onde atende: radar da região com as cidades no lugar certo', 'o-paineis': 'onde atende: presencial e on-line em dois painéis',
 'ar-cartoes': 'artigos em cartões com foto', 'ar-lista': 'artigos em lista editorial',
 'f-lado': 'perguntas com título preso ao lado', 'f-centro': 'perguntas centralizadas',
 'e-vira': 'etapas que viram: a seção fica presa e os quadros viram em 3D um depois do outro, foto e número na frente, o texto da etapa no verso (no celular, foto em cima e texto embaixo, em carrossel)',
 'p-vira': 'quem atende num cartão que vira em 3D: chega de costas e vira para o retrato conforme a seção sobe; no verso, a logo, a OAB e a formação (botão para virar)',
 'ch-camera': 'chamada final com a câmera entrando na foto: a foto começa numa janela, os aros passam pela câmera, ela toma a tela e o texto entra (ideia: Gym Flythrough e Alpine Tower Ride, MotionSites; refeita em CSS)',
 'ch-foto': 'chamada final sobre foto', 'ch-gigante': 'chamada final com frase gigante e botão ímã', 'ch-iris': 'chamada final que se abre em círculo',
}

SOBRE.update({
 'c-leque': 'capa centralizada: título no meio e, embaixo, um leque de quadros das áreas em 3D que se abre na chegada e se alinha conforme a pessoa rola',
 'c-biombo': 'capa com um biombo em 3D: quatro painéis altos de foto dobrados em ziguezague, que respiram e se abrem conforme a pessoa rola',
 'c-cartas': 'capa com três cartas das áreas empilhadas em 3D: a da frente vai para trás e a seguinte chega, sem parar, e as três se abrem em leque ao rolar',
 'p-painel': 'quem atende (sem retrato): texto e painel com o ano em que começou a advogar e a formação',
 'p-cartao': 'quem atende (sem retrato): cartão de visita em 3D com a logo, que chega de lado e vira; no verso, desde quando advoga e a formação',
 'p-frase': 'quem atende (sem retrato): a frase do escritório em letra grande, que acende palavra por palavra, ao lado de uma foto de escritório em arco',
 'o-vitrine': 'onde atende: o mapa em faixa larga que chega deitado e se levanta em 3D, com o cartão do endereço flutuando por cima',
 'ch-portas': 'chamada final atrás de duas portas que se abrem em 3D conforme a pessoa chega, revelando a foto e o texto',
 'r-fichas': 'rodapé do padrão com três fichas em cima (endereço, horário e contato) e, embaixo, a logo, a frase e as colunas',
})
SOBRE.update({k: v['desc'] for k, v in MARCAS.items()}); SOBRE.update(SOBRE_FMT)
# ---------------------------------------------------------------- NÍVEL DE EFEITO (29/dez/2026)
# O Eliel: "o efeito 3D tem que seguir o que o cliente solicitou. Pediu muito efeito, mais efeito; menos efeito, mais discreto."
# O formulário marca discretos ou marcantes; sem resposta (prévia pelo número) vale o equilibrado.
def nivel_fx(X): e = (X or {}).get('efeitos'); return 'discreto' if e == 'discretos' else 'tresd' if e in ('3d', 'bastante3d') else ('marcante' if e == 'marcantes' else 'equilibrado')   # 31/dez: bastante 3D é um pacote próprio (era tratado como marcante)
# composição da capa: 'lado' = texto de um lado e o objeto do outro; 'centro' = título no meio; 'cheia' = foto na tela inteira.
# O Eliel: "o hero está muito igual ao outro". A capa do site novo sai de uma família diferente da do site anterior, quando existe uma que caiba.
FAMILIA_CAPA = {'c-palco': 'lado', 'c-moldura': 'lado', 'c-colagem': 'lado', 'c-triptico': 'lado', 'c-arco': 'lado', 'c-selo': 'lado', 'c-biombo': 'lado', 'c-cartas': 'lado', 'c-metade': 'lado', 'c-editorial': 'lado',
                'c-leque': 'centro', 'c-janela': 'centro', 'c-centro': 'centro', 'c-persiana': 'cheia', 'c-luz': 'cheia', 'c-nome': 'cheia'}
CAPAS_3D = ['c-palco', 'c-moldura', 'c-leque', 'c-biombo', 'c-cartas']          # capas com 3D de verdade: no nível marcante a capa é uma destas
# "momento": parte da página inicial em 3D ou presa à rolagem. Cada nível tem um mínimo (fora a capa); abaixo dele o sorteio troca peças até chegar
MOMENTOS = {'etapas': ['e-tunel', 'e-vira', 'e-palco', 'e-zigue', 'e-pilha', 'e-presas'], 'cham': ['ch-camera', 'ch-portas'], 'areas': ['a-curva', 'a-galeria'], 'prof': ['p-vira', 'p-cartao'], 'onde': ['o-vitrine']}
MIN_MOMENTOS = {'discreto': 0, 'equilibrado': 2, 'marcante': 4, 'tresd': 3}
FORTES = ('e-presas', 'e-pilha', 'e-vira', 'e-tunel', 'p-vira', 'p-cartao', 'ch-camera', 'ch-portas', 'a-galeria', 'a-curva', 'o-vitrine', 'c-selo', 'c-luz', 'c-leque', 'c-biombo', 'c-cartas')   # ficam fora com efeitos discretos
def momentos_de(E, X=None):
    h = (X or {}).get('home')
    return [k for k, v in MOMENTOS.items() if E.get(k) in v and (not h or k == 'cham' or k in h)]
def demanda_fotos(E, M):
    """quantas fotos de banco diferentes a página inicial pede com estas peças (a foto do próprio cliente não conta)"""
    d = 0 if E.get('capa') == 'c-nome' else 1
    d += min(len(M['situacoes']), E.get('sit_max') or 99) if E.get('sit') in ('s-quadros', 's-abas') else 0
    d += len(M['assuntos']) if E.get('areas') in ('a-galeria', 'a-mosaico', 'a-cartoes', 'a-curva') else 0
    d += 2 if E.get('onde') == 'o-paineis' else 0
    d += min(6, len(M['artigos'])) if E.get('art') == 'ar-cartoes' else 0
    d += 1 if E.get('cham') in ('ch-foto', 'ch-camera') else 0
    return d
# troca que economiza foto, na ordem: a peça que mais gasta primeiro
ECONOMIA = [('cham', 'ch-foto', ['ch-gigante']), ('cham', 'ch-camera', ['ch-gigante']), ('onde', 'o-paineis', ['o-mapa', 'o-radar']), ('sit', 's-quadros', ['s-conversa']), ('sit', 's-abas', ['s-conversa'])]   # situações com foto são as últimas a sair
# o que o cliente marcou no Formulário de Estruturação decide entre quais direções sortear
ESTILO_DIRECOES = {'classico': ['sobrio', 'editorial'], 'moderno': ['galeria', 'editorial', 'luz'], 'minimalista': ['sobrio', 'galeria']}
# sorteio normal: as direções que ficam no padrão do Eliel (títulos com serifa e itálico, páginas cheias). 'monumental' e 'pista' só com --direcao
DIRECOES_PADRAO = ['galeria', 'editorial', 'sobrio', 'luz']
def direcoes_ok(X):
    ds = list(ESTILO_DIRECOES.get(X.get('estilo'), DIRECOES_PADRAO))
    if X.get('efeitos') == 'discretos': ds = [d for d in ds if DIRECOES[d]['mov'] < 3] or ['sobrio']
    if X.get('fundo') == 'claro': ds = [d for d in ds if d not in ('luz', 'pista', 'monumental')] or ['galeria']
    return ds
# ================================================================ BIBLIOTECA DE EFEITOS (lote 2, dez/2026)
# Um efeito por LUGAR do site, sorteado por cliente (o menos usado, diferente do site anterior). Ideias de componentes do 21st.dev,
# refeitas do zero em CSS e JavaScript puros (pecas/efeitos.css e pecas/efeitos.js). nivel 'discreto' = cabe em "efeitos discretos".
# Origem e o que cada um faz: referencias/efeitos.md. O 21st NÃO é chamado na montagem: para efeito novo, um lote novo na skill.
EFEITOS = {
 'fx-tit-mascara':  dict(lugar='titulos', nivel='discreto', desc='títulos sobem de trás de uma linha, linha por linha (o da base)', ref='https://21st.dev/@soralabs/components/text-reveal-mask'),
 'fx-tit-desfoque': dict(lugar='titulos', nivel='discreto', desc='títulos saem de um desfoque suave subindo, linha por linha', ref='https://21st.dev/@kuratlielia/components/text-reveal'),
 'fx-tit-giro':     dict(lugar='titulos', nivel='normal',   desc='títulos giram para cima como uma página virando, linha por linha', ref='https://21st.dev/@appica-dev/components/text-animate'),
 'fx-tit-brilho':   dict(lugar='titulos', nivel='discreto', desc='a parte em destaque do título (itálico) ganha um brilho que passa de tempos em tempos', ref='https://21st.dev/@ibelick/components/text-shimmer'),
 'fx-q-luz':        dict(lugar='quadros', nivel='discreto', desc='luz na cor da logo que segue o mouse dentro dos quadros, com a borda acendendo perto dele', ref='https://21st.dev/@kevingirelli/components/spotlight'),
 'fx-q-borda':      dict(lugar='quadros', nivel='discreto', desc='um feixe de luz percorre a borda do quadro ao passar o mouse', ref='https://21st.dev/@dillionverma/components/border-beam'),
 'fx-q-incl':       dict(lugar='quadros', nivel='normal',   desc='quadros inclinam em 3D seguindo o mouse, com reflexo de luz', ref='https://21st.dev/@tom_ui/components/tilt-card'),
 'fx-q-ergue':      dict(lugar='quadros', nivel='discreto', desc='quadros sobem com sombra e a foto aproxima ao passar o mouse', ref='https://21st.dev/@kedhareswer/components/tilt-stack-scroll'),
 'fx-ent-sobe':     dict(lugar='entrada', nivel='discreto', desc='blocos aparecem subindo, um depois do outro (o da base)', ref='https://21st.dev/@klyv-ui/components/reveal'),
 'fx-ent-desfoque': dict(lugar='entrada', nivel='discreto', desc='blocos aparecem saindo de um desfoque (no computador)', ref='https://21st.dev/@asanshay/components/reveal'),
 'fx-ent-escala':   dict(lugar='entrada', nivel='discreto', desc='quadros crescem de leve ao aparecer, um depois do outro', ref='https://21st.dev/@cnippet-dev/components/scroll-reveal'),
 'fx-ent-foto':     dict(lugar='entrada', nivel='discreto', desc='a foto de cada quadro se abre do centro para as bordas ao aparecer', ref='https://21st.dev/@unlumen/components/scroll-reveal-image'),
 'fx-ent-3d':       dict(lugar='entrada', nivel='normal',   desc='quadros entram deitados e se levantam em 3D, um depois do outro', ref='ideia: cartões em perspectiva dos Sites do Ano (Awwwards)'),
 'fx-ent-leque':    dict(lugar='entrada', nivel='normal',   desc='quadros entram girando de lado em 3D, como um leque que se abre', ref='ideia: Lando Norris (Site do Ano 2025)'),
 'fx-rl-foco':      dict(lugar='rolagem', nivel='discreto', desc='as fotos grandes chegam um pouco apagadas e aproximadas e ganham cor e foco conforme sobem na tela; feito com a rolagem nativa do navegador, sem script (onde o navegador não tem, a foto fica parada)', ref='ideia: progressive-blur e scroll nativo (Meng To, lido sem instalar)'),
 'fx-rl-zoom':      dict(lugar='rolagem', nivel='discreto', desc='as fotos grandes aproximam e se assentam conforme a seção sobe na tela', ref='ideia: Igloo Inc (Awwwards)'),
 'fx-rl-fio':       dict(lugar='rolagem', nivel='discreto', desc='um fio na cor da logo se desenha no topo de cada seção conforme ela sobe na tela', ref='ideia: Lusion (Awwwards)'),
 'fx-rl-desliza':   dict(lugar='rolagem', nivel='normal',   desc='os títulos das seções deslizam de lado, presos à rolagem, até assentar', ref='ideia: Lando Norris (Site do Ano 2025)'),
 'fx-rl-paralaxe':  dict(lugar='rolagem', nivel='discreto', desc='as fotos dos quadros andam mais devagar que a página (profundidade), do começo ao fim da seção', ref='ideia: guia de movimento da Taste Skill (deriva de foto), Igloo Inc'),
 'fx-rl-degraus':   dict(lugar='rolagem', nivel='normal',   desc='os quadros de cada fileira chegam em degraus, cada coluna na sua velocidade, presos à rolagem', ref='ideia: grades em velocidades diferentes dos Sites do Ano (Awwwards)'),
 'fx-rl-gira':      dict(lugar='rolagem', nivel='normal',   desc='as fotos grandes chegam viradas em 3D e se endireitam conforme a seção sobe na tela', ref='ideia: cartões em perspectiva (Lando Norris, Site do Ano 2025)'),
 'fx-cn-nada':      dict(lugar='cena',    nivel='discreto', desc='as seções chegam paradas (só os blocos de dentro se mexem)', ref=''),
 'fx-cn-folha':     dict(lugar='cena',    nivel='normal',   desc='cada seção sobe por cima da anterior como uma folha de cantos redondos, com sombra', ref='ideia: folha que sobe (Tengile, White Desert) no guia de movimento da Taste Skill'),
 'fx-cn-abre':      dict(lugar='cena',    nivel='normal',   desc='as faixas de cor chegam como um painel de cantos redondos e se abrem até a largura da tela', ref='ideia: quadro que cresce até a tela (guia de movimento da Taste Skill)'),
 'fx-cn-inclina':   dict(lugar='cena',    nivel='normal',   desc='o conteúdo de cada seção chega deitado em 3D e se levanta conforme sobe na tela', ref='ideia: Lusion e Igloo Inc (Awwwards)'),
 'fx-bt-brilho':    dict(lugar='botoes',  nivel='discreto', desc='um brilho passa pelos botões principais de tempos em tempos e ao passar o mouse', ref='https://21st.dev/@preetsuthar17/components/shining-button'),
 'fx-bt-luz':       dict(lugar='botoes',  nivel='discreto', desc='luz que segue o mouse dentro dos botões', ref='https://21st.dev/@scrollxui/components/shiny-button'),
 'fx-bt-feixe':     dict(lugar='botoes',  nivel='normal',   desc='um feixe de luz gira em volta dos botões de chamada (capa, chamada e rodapé)', ref='https://21st.dev/@mirukullacode/components/tweenly-shine-button'),
 'fx-fd-aurora':    dict(lugar='fundo',   nivel='normal',   desc='manchas suaves na cor da logo andando devagar no fundo das faixas de cor', ref='https://21st.dev/@infiniterraetincelle/components/aurora-bubbles'),
 'fx-fd-pontos':    dict(lugar='fundo',   nivel='normal',   desc='grade de pontos no fundo das faixas, que acendem na cor da logo perto do mouse', ref='https://21st.dev/@xevrion/components/xevrion-dot-grid'),
 'fx-fd-grade':     dict(lugar='fundo',   nivel='normal',   desc='grade de linhas finas no fundo das faixas, que acende perto do mouse', ref='https://21st.dev/@balick/components/interactive-grid'),
 'fx-fd-luz':       dict(lugar='fundo',   nivel='discreto', desc='luz grande e suave que segue o mouse no fundo das faixas de cor', ref='https://21st.dev/@ibelick/components/spotlight'),
 'fx-tx-acende':    dict(lugar='texto',   nivel='normal',   desc='a frase de abertura de cada parte acende palavra por palavra ao rolar', ref='https://21st.dev/@goosen-x/components/gooseui-scroll-word-reveal'),
 'fx-tx-nada':      dict(lugar='texto',   nivel='discreto', desc='textos parados (sem efeito na leitura)', ref=''),
 'fx-q-moldura':    dict(lugar='quadros', nivel='discreto', desc='uma moldura fina na cor da logo se desenha por dentro do quadro quando ele aparece', ref='ideia: molduras que se desenham nos cartões (Ario Law Firm, Wordstone; Awwwards)'),
 'fx-q-foco':       dict(lugar='quadros', nivel='normal',   desc='o quadro do meio da tela fica inteiro e os que entram ou saem ficam um pouco menores e apagados, preso à rolagem', ref='ideia: cartões que ganham foco ao rolar (Oaksun Studio, Norea, Luminar; Awwwards)'),
 'fx-bt-seta':      dict(lugar='botoes',  nivel='discreto', desc='o botão se enche de leve da esquerda para a direita e o ícone anda um passo (mouse, teclado ou dedo)', ref='ideia: botão que se preenche (Oaksun Studio; Awwwards)'),
 'fx-bt-pulso':     dict(lugar='botoes',  nivel='discreto', desc='só o botão principal da capa e o da chamada final soltam um anel suave de tempos em tempos', ref='ideia: chamada principal com pulso (Jamie, MindMarket; Awwwards)'),
 'fx-tx-sublinha':  dict(lugar='texto',   nivel='discreto', desc='a parte em destaque dos títulos ganha um traço na cor da logo que se desenha quando o título chega', ref='ideia: sublinhado que se desenha (Oaksun Studio; Awwwards)'),
 'fx-tx-linha':     dict(lugar='texto',   nivel='normal',   desc='o texto de abertura de cada parte sobe e clareia conforme a página rola', ref='ideia: texto revelado pela rolagem (Angle Brewery, Wordstone; Awwwards)'),
 'fx-pg-leitura':   dict(lugar='pagina',  nivel='discreto', desc='páginas internas com um fio no alto da tela mostrando quanto já foi lido; a página nova entra subindo', ref='ideia: progresso de leitura das páginas de serviço (Ciridae, BCR Law; Awwwards)'),
 'fx-pg-capitulo':  dict(lugar='pagina',  nivel='normal',   desc='páginas internas abrem como capítulo: a foto do topo chega aproximada e assenta, o título sobe depois', ref='ideia: abertura das páginas internas (GRLICA Law, Ario Law Firm; Awwwards)'),
 'fx-pg-entra':     dict(lugar='pagina',  nivel='discreto', desc='ao trocar de página, o começo da página nova entra subindo', ref='https://21st.dev/@cnippet-dev/components/scroll-progress'),
 'fx-tr-cortina':   dict(lugar='troca',   nivel='discreto', desc='troca de página com cortina que sobe, com o nome do escritório (a da base)', ref=''),
 'fx-tr-lado':      dict(lugar='troca',   nivel='normal',   desc='troca de página com cortina que varre de lado, com fio na cor da logo', ref='ideia: Inkfish (Site do Mês, Awwwards)'),
 'fx-tr-iris':      dict(lugar='troca',   nivel='normal',   desc='troca de página em círculo que fecha no centro da tela', ref='ideia: The Renaissance Edition (Site do Mês, Awwwards)'),
 'fx-tr-diagonal':  dict(lugar='troca',   nivel='normal',   desc='troca de página com corte em diagonal que atravessa a tela', ref='ideia: Montfort (Site do Mês, Awwwards)'),
 'fx-tr-portas':    dict(lugar='troca',   nivel='normal',   desc='troca de página com duas portas que se abrem para os lados', ref='ideia: Siena Film Foundation (Site do Mês, Awwwards)'),
 'fx-tr-persiana':  dict(lugar='troca',   nivel='normal',   desc='troca de página em cinco faixas que sobem uma depois da outra', ref='ideia: Grids, Obys (Site do Mês, Awwwards)'),
 'fx-ab-nada':      dict(lugar='abertura', nivel='discreto', desc='sem abertura: o site aparece direto', ref=''),
 'fx-ab-nome':      dict(lugar='abertura', nivel='normal',  desc='abertura do site: o nome do escritório sobe, um fio na cor da logo se desenha e a tela sobe', ref='ideia: ERA Residence e Son Daven (Sites do Mês, Awwwards)'),
 'fx-ab-iris':      dict(lugar='abertura', nivel='normal',  desc='abertura do site: o nome aparece e a tela se abre em círculo a partir do centro', ref='ideia: Santioni Spirits (Site do Mês, Awwwards)'),
 'fx-ab-portas':    dict(lugar='abertura', nivel='normal',  desc='abertura do site: um fio na cor da logo corta a tela e ela se abre em duas', ref='ideia: Siena Film Foundation (Site do Mês, Awwwards)'),
 'fx-ab-barra':     dict(lugar='abertura', nivel='normal',  desc='abertura do site: o nome com uma barra de carregamento na cor da logo, depois a tela some', ref='ideia: Lama Lama e Grids (Sites do Mês, Awwwards)'),
 'fx-ab-letras':    dict(lugar='abertura', nivel='normal',  desc='abertura do site: as letras do nome chegam espaçadas e desfocadas e se juntam', ref='ideia: The Renaissance Edition (Site do Mês, Awwwards)'),
}
MARCAS_FORA = ['mk-manchas', 'mk-revela', 'mk-liquida', 'mk-particulas', 'mk-letreiro']   # seguem o mouse por cima da capa: reprovados
NUNCA = json.load(open(f'{SK}/pecas/nunca.json', encoding='utf-8'))   # LISTA ÚNICA do que o Eliel reprovou (peças, efeitos e regras): nada daqui entra no sorteio, só com --forcar
FX_FORA = list(NUNCA['efeitos'])
FX_BASE = {'fx-tit-mascara', 'fx-ent-sobe', 'fx-tx-nada', 'fx-tr-cortina', 'fx-ab-nada', 'fx-cn-nada'}
LUGARES_FX = ['titulos', 'quadros', 'entrada', 'rolagem', 'cena', 'botoes', 'fundo', 'texto', 'pagina', 'troca', 'abertura']
for _k, _v in EFEITOS.items(): SOBRE.setdefault(_k, _v['desc'])

REGULAGENS = {
 'rg_cab':   ['esq', 'centro'],                 # cabeçalho das seções: à esquerda ou centralizado
 'rg_raio':  ['medio', 'reto', 'largo'],        # canto dos quadros e das fotos
 'rg_capa':  ['normal', 'inv'],                 # capa de duas colunas: texto à esquerda ou à direita
 'rg_h1':    ['normal', 'grande'],              # título da capa
 'rg_ordem': ['padrao', 'areas-antes', 'quem-antes', 'areas-quem'],   # ordem das partes da página inicial
 'rg_faixa': ['0', '1'],                        # em que tom de faixa a página começa
 'rg_onde':  ['normal', 'inv'],                 # onde atende: mapa à direita ou à esquerda
 'rg_cham':  ['esq', 'centro'],                 # chamada final: texto à esquerda ou centralizado
}
PESO_FX = {'fx-cn-folha': 3, 'fx-cn-inclina': 3, 'fx-cn-abre': 2, 'fx-rl-gira': 2, 'fx-rl-paralaxe': 2, 'fx-ent-3d': 2, 'fx-ent-leque': 2, 'fx-fd-aurora': 1, 'fx-rl-zoom': 1, 'fx-rl-foco': 1, 'fx-rl-degraus': 1, 'fx-rl-desliza': 1, 'fx-rl-fio': 1, 'fx-tx-acende': 1}
FX_3D = ('fx-ent-3d', 'fx-ent-leque', 'fx-rl-gira', 'fx-cn-inclina')
def perfil_fx(E, M, X, tem_foto):
    """o que o site tem, para o analista de efeitos decidir: partes presas à rolagem, fotos grandes, grades de quadros, quanto texto"""
    presas = sum([E.get('areas') in ('a-galeria', 'a-curva'), E.get('etapas') in ('e-palco', 'e-presas', 'e-pilha', 'e-vira', 'e-tunel'), E.get('capa') == 'c-janela', E.get('cham') == 'ch-camera'])   # só as que prendem a rolagem
    fotos = sum([bool(tem_foto), E.get('etapas') in ('e-zigue', 'e-palco', 'e-fotos', 'e-trilho', 'e-tunel'), E.get('prof') in ('p-retrato', 'p-perfil', 'p-vira'), E.get('onde') == 'o-mapa', E.get('cham') == 'ch-foto'])
    grades = sum([E.get('sit') in ('s-quadros', 's-abas'), E.get('areas') in ('a-cartoes', 'a-mosaico'), E.get('art') == 'ar-cartoes' and len(M.get('artigos') or []) >= 2, E.get('etapas') == 'e-fotos'])
    partes = len(X.get('home') or []) or 8
    return dict(presas=presas, fotos=fotos, grades=grades, partes=partes, pouco=X.get('texto') == 'pouco' or X.get('tamanho') == 'enxuto', claro=X.get('fundo') == 'claro')
# 31/dez/2026 (lote 8): CONJUNTOS. O site recebe um conjunto inteiro de efeitos que andam no mesmo ritmo (títulos, quadros, entrada, rolagem, seção,
# botões, texto, página interna, troca e abertura), em vez de um efeito sorteado por lugar. O conjunto é o menos usado entre os do pacote que o cliente pediu.
# O analista continua valendo: se ele cortou um efeito do conjunto por causa do perfil do site (peso, partes presas, pouco texto), entra o que o analista deixou.
CONJUNTOS = {
 'sereno':    dict(pacote='discretos', nome='Sereno', fx=dict(titulos='fx-tit-desfoque', quadros='fx-q-moldura', entrada='fx-ent-escala', botoes='fx-bt-seta', texto='fx-tx-sublinha', pagina='fx-pg-leitura', troca='fx-tr-cortina', abertura='fx-ab-nada')),
 'classico':  dict(pacote='discretos', nome='Clássico', fx=dict(titulos='fx-tit-mascara', quadros='fx-q-ergue', entrada='fx-ent-foto', botoes='fx-bt-pulso', texto='fx-tx-sublinha', pagina='fx-pg-entra', troca='fx-tr-cortina', abertura='fx-ab-nada')),
 'editorial': dict(pacote='marcantes', nome='Editorial', fx=dict(titulos='fx-tit-mascara', quadros='fx-q-foco', entrada='fx-ent-foto', rolagem='fx-rl-paralaxe', cena='fx-cn-abre', botoes='fx-bt-seta', texto='fx-tx-linha', pagina='fx-pg-capitulo', troca='fx-tr-persiana', abertura='fx-ab-letras')),
 'palco':     dict(pacote='marcantes', nome='Palco', fx=dict(titulos='fx-tit-desfoque', quadros='fx-q-moldura', entrada='fx-ent-leque', rolagem='fx-rl-degraus', cena='fx-cn-folha', botoes='fx-bt-pulso', texto='fx-tx-acende', pagina='fx-pg-leitura', troca='fx-tr-portas', abertura='fx-ab-portas')),
 'profundo':  dict(pacote='3d', nome='Profundo', fx=dict(titulos='fx-tit-mascara', quadros='fx-q-ergue', entrada='fx-ent-3d', rolagem='fx-rl-gira', cena='fx-cn-inclina', botoes='fx-bt-pulso', texto='fx-tx-acende', pagina='fx-pg-capitulo', troca='fx-tr-diagonal', abertura='fx-ab-iris')),
 'vitrine':   dict(pacote='3d', nome='Vitrine', fx=dict(titulos='fx-tit-desfoque', quadros='fx-q-foco', entrada='fx-ent-leque', rolagem='fx-rl-paralaxe', cena='fx-cn-inclina', botoes='fx-bt-seta', texto='fx-tx-linha', pagina='fx-pg-leitura', troca='fx-tr-iris', abertura='fx-ab-letras')),
}
def escolhe_efeitos(E, X, usos, forcar, pega, M=None, tem_foto=False):
    """ANALISTA DE EFEITOS, parte 1 (28/dez/2026, pedido do Eliel: "não é pouco por site, é o necessário para o site ficar bom").
    Cada lugar continua com o efeito menos usado, mas só entre os que COMBINAM com este site: o perfil (partes presas, fotos grandes,
    grades de quadros, texto) corta os candidatos, e o porquê de cada corte vai para o resumo. A parte 2 (scripts/analista.py) mede o site montado."""
    disc = X.get('efeitos') == 'discretos'; marc = nivel_fx(X) == 'marcante'; P = perfil_fx(E, M or {}, X, tem_foto); N = []
    def base(lug):
        cs = [k for k, v in EFEITOS.items() if v['lugar'] == lug and (not disc or v['nivel'] == 'discreto') and k not in FX_FORA] or [k for k, v in EFEITOS.items() if v['lugar'] == lug and k not in FX_FORA]
        fora = {'entrada': 'fx-ent-sobe', 'texto': 'fx-tx-nada', 'abertura': 'fx-ab-nada', 'cena': 'fx-cn-nada'}.get(lug)
        if fora and not disc: cs = [k for k in cs if k != fora] or cs
        if lug == 'cena' and P['claro']: cs = [k for k in cs if k != 'fx-cn-folha'] or cs   # a folha precisa das três faixas do fundo escuro
        return cs
    def corta(lug, cs, fica, porque):
        c2 = [k for k in cs if k in fica]
        if c2 and len(c2) < len(cs) and ('fx_' + lug) not in forcar: N.append(porque); return c2
        return cs
    _pk = 'discretos' if disc else ('3d' if nivel_fx(X) == 'tresd' else 'marcantes'); _cj = [k for k, v in CONJUNTOS.items() if v['pacote'] == _pk]
    E['conjunto'] = pega('conjunto', _cj) if _cj else ''; CJ = (CONJUNTOS.get(E['conjunto']) or {}).get('fx', {}); _fora_cj = []
    for lug in ['cena', 'rolagem', 'entrada'] + [l for l in LUGARES_FX if l not in ('cena', 'rolagem', 'entrada')]:
        cs = base(lug)
        if not disc:
            if lug == 'cena' and marc and P['presas'] < 4: cs = corta(lug, cs, ('fx-cn-inclina', 'fx-cn-folha'), 'o cliente pediu efeitos marcantes: as seções chegam em 3D (inclinadas ou em folhas que se empilham)')
            elif lug == 'cena' and P['presas'] >= 2: cs = corta(lug, cs, ('fx-cn-abre',), f"{P['presas']} partes presas à rolagem na página inicial: as outras seções chegam calmas (painel que abre), sem inclinar nem empilhar")
            if lug == 'rolagem':
                if P['fotos'] >= 3: cs = corta(lug, cs, ('fx-rl-zoom', 'fx-rl-foco', 'fx-rl-gira', 'fx-rl-paralaxe'), f"{P['fotos']} fotos grandes na página inicial: o efeito ao rolar trabalha as fotos (aproxima, vira ou anda mais devagar)")
                elif P['grades'] >= 2: cs = corta(lug, cs, ('fx-rl-degraus', 'fx-rl-paralaxe', 'fx-rl-fio'), f"{P['grades']} grades de quadros e pouca foto grande: o efeito ao rolar trabalha os quadros (degraus, foto que anda dentro do quadro)")
                else: cs = corta(lug, cs, ('fx-rl-fio', 'fx-rl-desliza', 'fx-rl-zoom'), 'pouca foto e pouca grade: o efeito ao rolar fica nos títulos e no fio de cada seção')
                if E.get('fx_cena') in ('fx-cn-folha', 'fx-cn-inclina'): cs = corta(lug, cs, [k for k in cs if PESO_FX.get(k, 1) < 2], 'a seção inteira já se mexe ao chegar: dentro dela o efeito ao rolar é leve, para não somar dois movimentos grandes')
            if lug == 'entrada':
                if E.get('fx_cena') == 'fx-cn-inclina' or E.get('fx_rolagem') == 'fx-rl-gira': cs = corta(lug, cs, ('fx-ent-escala', 'fx-ent-foto', 'fx-ent-desfoque'), 'já existe um 3D ao rolar: os quadros entram sem girar (3D em cima de 3D embaralha)')
                elif P['grades'] >= 1: cs = corta(lug, cs, ('fx-ent-3d', 'fx-ent-leque', 'fx-ent-foto'), 'há grades de quadros: eles entram em perspectiva ou com a foto se abrindo')
            if lug == 'texto' and P['pouco']: cs = corta(lug, [k for k, v in EFEITOS.items() if v['lugar'] == 'texto'], ('fx-tx-nada',), 'site de pouco texto: sem efeito na leitura')
        if CJ.get(lug) and ('fx_' + lug) not in forcar and CJ[lug] in cs: E['fx_' + lug] = CJ[lug]
        else:
            E['fx_' + lug] = pega('fx_' + lug, cs)
            if CJ.get(lug) and ('fx_' + lug) not in forcar: _fora_cj.append(lug)
    if E.get('conjunto'): N.append(f"conjunto de efeitos {CONJUNTOS[E['conjunto']]['nome']} (pacote {_pk})" + (f"; o analista trocou o efeito de: {', '.join(_fora_cj)}" if _fora_cj else ', inteiro'))
    if not disc:
        # sempre um 3D ao rolar; e a conta do peso: o necessário, sem empilhar movimento grande em página comprida
        if not any(E.get('fx_' + l) in FX_3D for l in ('entrada', 'rolagem', 'cena')) and 'fx_entrada' not in forcar:
            E['fx_entrada'] = pega('fx_entrada', ['fx-ent-3d', 'fx-ent-leque']); N.append('nenhum 3D ao rolar tinha saído: os quadros passam a entrar em perspectiva')
        teto = (12 if P['partes'] <= 8 else 11) + (6 if marc else 0)   # efeitos marcantes: cabe mais movimento (quem mede se ficou pesado é o analista, com o site montado)
        peso = lambda: sum(PESO_FX.get(E.get('fx_' + l), 0) for l in LUGARES_FX) + 2 * P['presas']
        for lug, leve in (('cena', 'fx-cn-abre'), ('rolagem', 'fx-rl-fio'), ('fundo', '')):
            if peso() <= teto: break
            if ('fx_' + lug) in forcar or not leve or E.get('fx_' + lug) == leve: continue
            if lug == 'rolagem' and not any(E.get('fx_' + l) in FX_3D for l in ('entrada', 'cena')): continue   # não tira o único 3D
            N.append(f"movimento demais para uma página com {P['presas']} parte(s) presa(s): {SOBRE.get(E['fx_' + lug], E['fx_' + lug]).split(' (')[0]} deu lugar a um efeito mais leve"); E['fx_' + lug] = leve
    E['analise_fx'] = dict(perfil=P, notas=N, peso=sum(PESO_FX.get(E.get('fx_' + l), 0) for l in LUGARES_FX) + 2 * P['presas'])
    return E

def abas_ok(M):
    """abas por área nas situações: só com duas áreas ou mais, cada uma com pelo menos duas situações"""
    if len(M.get('areas') or []) < 2: return False
    from collections import Counter
    c = Counter((x.get('area') or '').lower() for x in M['situacoes'] if (x.get('area') or '').lower() not in ('', 'atendimento'))
    return len([k for k, v in c.items() if v >= 2]) >= 2
def etapas_com_foto(M):
    it = (M.get('etapas') or {}).get('itens') or []
    if not it: return None
    from banco import fotos_etapas
    return fotos_etapas(it, M['cli'].get('tel') or M['cli']['nome'])
def escolher(M, tem_foto, usos, forcar, direcao, semente, oferta=None):
    rnd = random.Random(semente); X = M.get('estrutura') or {}; CANDS = {}; TODAS = {}; niv = nivel_fx(X)
    if not tem_foto: usos = [dict(u, prof='p-painel') if u.get('prof') == 'p-manifesto' else u for u in usos]   # site sem retrato feito antes de 29/dez: o "manifesto" era o painel do ano
    ult = usos[-1] if usos else {}
    try:
        import gosto_dele; VOTO = gosto_dele.pesos()
    except Exception: VOTO = {}
    def pega(slot, cands):
        if slot in forcar: return forcar[slot]
        # o que o Eliel já disse (scripts/gosto_dele.py): cada "ficou feio" conta como 3 usos a mais (a peça quase some), cada "gostei" como 2 a menos (volta mais vezes)
        cont = {c: sum(1 for u in usos if u.get(slot) == c) + VOTO.get(c, 0) for c in cands}
        c2 = [c for c in cands if c != ult.get(slot)] or cands
        m = min(cont[c] for c in c2); c3 = [c for c in c2 if cont[c] == m]
        return c3[rnd.randrange(len(c3))]
    E = {}
    E['direcao'] = direcao or pega('direcao', direcoes_ok(X))
    for slot, cands in PECAS.items():
        cs = list(cands)
        if slot == 'capa' and not tem_foto: cs = [c for c in cs if c != 'c-nome']
        cs = [c for c in cs if c not in NUNCA['pecas'] or forcar.get(slot) == c] or cs
        if slot == 'capa': cs = [c for c in cs if c not in CAPAS_CHAPADAS] or cs   # 28/dez: capa de uma foto só, sem camada nem 3D, saiu do sorteio ("todo site com a mesma cara")
        if slot == 'capa' and tem_foto: cs = [c for c in cs if c not in ('c-triptico', 'c-janela', 'c-colagem', 'c-persiana', 'c-simbolo', 'c-leque', 'c-biombo', 'c-cartas')] or cs   # 28/dez: c-palco aceita o retrato (camada da frente) e c-moldura é só com retrato
        if slot == 'capa' and not tem_foto: cs = [c for c in cs if c not in ('c-luz', 'c-metade', 'c-editorial', 'c-moldura')] or cs   # sem retrato, essas três ficam só foto com escuro por cima (reprovado): entram as capas de composição   # com retrato do cliente, a foto é dele e não entra em arcos
        if slot == 'prof': cs = [c for c in cs if c in ('p-painel', 'p-cartao', 'p-frase')] if not tem_foto else [c for c in cs if c not in ('p-painel', 'p-cartao', 'p-frase')]
        if slot == 'prof' and not tem_foto and not M['cli'].get('desde') and not M['cli'].get('formacao'): cs = [c for c in cs if c != 'p-cartao'] or cs   # o verso do cartão precisa de dado real
        if slot == 'capa' and niv in ('marcante', 'tresd'): cs = [c for c in cs if c in CAPAS_3D] or cs   # capa com 3D de verdade (medido pela conferência do pedido; a c-colagem é plana e nunca contou)
        if slot == 'capa' and slot not in forcar and X.get('capa') in ('logo', 'area', 'foto'):   # 31/dez: o cliente escolheu no formulário o que aparece na capa
            quer = {'logo': ['c-selo', 'c-arco'], 'area': ['c-colagem', 'c-triptico', 'c-leque', 'c-cartas', 'c-biombo', 'c-janela', 'c-persiana'], 'foto': ['c-palco', 'c-moldura', 'c-arco']}[X['capa']]
            if X['capa'] != 'foto' or tem_foto: cs = [c for c in quer if c in cands and (c not in NUNCA['pecas'])] or cs
        if slot == 'areas' and len(M['assuntos']) < 4: cs = [c for c in cs if c != 'a-curva'] or cs   # a parede curva precisa de 4 quadros ou mais
        if slot == 'sit' and not abas_ok(M): cs = [c for c in cs if c != 's-abas']
        if slot == 'sit' and abas_ok(M) and len(M['situacoes']) > 6: cs = ['s-abas']   # mais de 8 situações: sempre em abas por área (13 quadros de uma vez foi reprovado)
        if slot == 'etapas' and not etapas_com_foto(M): cs = [c for c in cs if c not in ('e-fotos', 'e-trilho', 'e-zigue', 'e-palco', 'e-vira', 'e-tunel')]
        if slot == 'etapas' and not (3 <= len((M.get('etapas') or {}).get('itens') or []) <= 4): cs = [c for c in cs if c != 'e-vira'] or cs   # os quadros que viram cabem com 3 ou 4 etapas
        if slot == 'art' and len(M['artigos']) < 2: cs = ['ar-cartoes']
        if slot == 'onde' and not M['cli'].get('cidade'): cs = ['o-paineis']
        if slot == 'onde' and not M['cli'].get('rua'): cs = [c for c in cs if c not in ('o-mapa', 'o-vitrine')] or ['o-paineis']
        if X.get('efeitos') == 'discretos':   # efeitos discretos: sem peça presa à rolagem nem 3D na capa
            cs = [c for c in cs if c not in FORTES] or cs
        if slot == 'capa' and slot not in forcar and ult.get('capa'):
            c2 = [c for c in cs if FAMILIA_CAPA.get(c) != FAMILIA_CAPA.get(ult['capa'])]
            if c2: cs = c2
        TODAS[slot] = list(cs)
        pref = [c for c in PREFERE.get(slot, []) if c in cs]
        if pref and slot not in forcar: cs = pref          # o padrão vence o sorteio
        CANDS[slot] = cs; E[slot] = pega(slot, cs)
    E['marca'] = escolhe_marca(E, tem_foto, usos, forcar, pega)
    if X.get('efeitos') == 'discretos' and 'marca' not in forcar: E['marca'] = ''   # efeitos discretos: sem efeito marcante na capa
    # a combinação inteira nunca repete
    chave = lambda e: '|'.join(e.get(k, '') for k in ['direcao', 'marca'] + list(PECAS))
    vistas = {chave(u) for u in usos if all(k in u for k in PECAS)}
    tent = 0
    livres = [k for k in PECAS if k not in forcar]
    livres = [k for k in livres if len(PECAS[k]) > 1 and k not in PREFERE]
    while livres and chave(E) in vistas and tent < 50:
        s = rnd.choice(livres); E[s] = rnd.choice(CANDS.get(s) or PECAS[s]); tent += 1   # só entre as que cabem neste cliente (antes sorteava da lista inteira)
        if (s == 'capa' or E['marca'] not in marcas_da_capa(E['capa'], tem_foto)) and E['marca']: E['marca'] = escolhe_marca(E, tem_foto, usos, forcar, pega)
    # fotos que dá para usar sem repetir na mesma página: se a página inicial pede mais do que tem, troca a peça mais gulosa por uma que pede menos
    if oferta is not None:
        for slot, gulosa, outras in ECONOMIA:
            if demanda_fotos(E, M) <= oferta: break
            if slot in forcar or E.get(slot) != gulosa: continue
            if slot == 'sit' and E.get('sit') in ('s-quadros', 's-abas'):   # antes de tirar as fotos das situações, mostra menos situações na página inicial (no mínimo 4)
                cabe = len(M['situacoes']) - (demanda_fotos(E, M) - oferta)
                if cabe >= 4: E['sit_max'] = cabe; break
            cs = [c for c in outras if not (c == 'o-radar' and not M['cli'].get('cidade'))]
            if cs: E[slot] = pega(slot, cs)
    # parecido demais com um site já feito (memória entre conversas + os desta conversa): troca a peça de maior peso que coincide, até baixar do limite
    import memoria
    def troca_ok(k): return k not in forcar and len(CANDS.get(k, [])) > 1
    for _ in range(24):
        p, nome, iguais = memoria.mais_parecido(E, usos)
        if p <= memoria.LIMITE: break
        ks = [k for k in iguais if troca_ok(k)]
        if not ks: break
        k = ks[0]; cont = {c: sum(1 for u in usos if u.get(k) == c) for c in CANDS[k] if c != E[k]}
        m = min(cont.values()); c3 = [c for c in cont if cont[c] == m]; E[k] = c3[rnd.randrange(len(c3))]
        if (k == 'capa' or E['marca'] not in marcas_da_capa(E['capa'], tem_foto)) and E['marca'] and 'marca' not in forcar: E['marca'] = escolhe_marca(E, tem_foto, usos, forcar, pega)
    # um grande momento por página inicial (28/dez/2026, regra tirada do guia de movimento da Taste Skill e do pedido do Eliel por efeitos ao rolar):
    # pelo menos uma parte presa à rolagem (galeria de áreas, palco das etapas, etapas presas, pilha ou janela da capa). Sem nenhuma, as etapas viram palco.
    # NÍVEL DE EFEITO: o mínimo de partes em 3D ou presas à rolagem que o cliente pediu. Faltou: troca a peça daquele lugar por uma em 3D (a menos usada), nesta ordem
    falta = MIN_MOMENTOS[niv] - len(momentos_de(E, X)); E['nivel_fx'] = niv; subiu = []
    for k in ['etapas', 'cham', 'areas', 'prof', 'onde']:
        if falta <= 0: break
        if k in forcar or E.get(k) in MOMENTOS[k] or (X.get('home') and k != 'cham' and k not in X['home']): continue
        cs = [c for c in MOMENTOS[k] if c in CANDS.get(k, [])] or [c for c in MOMENTOS[k] if c in TODAS.get(k, []) and c not in ('e-pilha', 'e-presas')] or [c for c in MOMENTOS[k] if c in TODAS.get(k, [])]
        if cs: E[k] = pega(k, cs); falta -= 1; subiu.append(k)
    E['nivel_notas'] = dict(pedido=niv, minimo=MIN_MOMENTOS[niv], momentos=momentos_de(E, X), trocadas=subiu)
    presa = E.get('areas') in ('a-galeria', 'a-curva') or E.get('etapas') in ('e-palco', 'e-presas', 'e-pilha', 'e-vira', 'e-tunel') or E.get('capa') == 'c-janela' or E.get('cham') == 'ch-camera'
    if not presa and X.get('efeitos') != 'discretos' and 'etapas' not in forcar and not X.get('home'):
        E['etapas'] = 'e-palco' if etapas_com_foto(M) else 'e-presas'
    escolhe_efeitos(E, X, usos, forcar, pega, M, tem_foto)
    # REGULAGENS (29/dez/2026): a mesma peça não sai sempre do mesmo jeito. Cada regulagem é sorteada como as peças (a menos usada, diferente do site anterior)
    # e vira uma classe no <body>; o CSS delas é o bloco "regulagens". São 192 jeitos para cada combinação de peças, todos dentro do padrão.
    for rg, ops in REGULAGENS.items(): E[rg] = pega(rg, ops)
    if X.get('home') or X.get('tamanho') == 'enxuto': E['rg_ordem'] = forcar.get('rg_ordem', 'padrao')
    return E
def marcas_da_capa(capa, tem_foto):
    ok = []
    for k, m in MARCAS.items():
        for c in m['capas']:
            if c.rstrip('*') == capa and not (c.endswith('*') and tem_foto): ok.append(k)
    return ok
def escolhe_marca(E, tem_foto, usos, forcar, pega):
    if 'marca' in forcar: return forcar['marca']
    cabe = [m for m in marcas_da_capa(E['capa'], tem_foto) if m not in MARCAS_FORA]
    cands = [m for m in DIRECOES[E['direcao']]['marcas'] if m in cabe] or cabe
    return pega('marca', cands) if cands else ''   # sem efeito discreto que caiba: capa sem efeito de mouse

# ---------------------------------------------------------------- cores
def hx(c): c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def xh(t): return '#%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in t)
def mistura(a, b, f): a, b = hx(a), hx(b); return xh(tuple(a[i] + (b[i] - a[i]) * f for i in range(3)))
def lum(c):
    def ch(v): v /= 255; return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = hx(c); return .2126 * ch(r) + .7152 * ch(g) + .0722 * ch(b)
def contr(a, b): l1, l2 = sorted([lum(a), lum(b)], reverse=True); return (l1 + .05) / (l2 + .05)
def rgba(c, a): r, g, b = hx(c); return f'rgba({r},{g},{b},{a})'
def paleta(T):
    bg = T.get('fundo_hex') or '#0A0A0B'; ac = T.get('destaque_hex') or '#D8BC82'
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in hx(bg)])
    tinta = '#F3EFE7' if not (T.get('fundo') or '').startswith('azul') else '#EEF1F6'
    ac2 = xh(tuple(v * 255 for v in colorsys.hls_to_rgb(*(lambda hh, ll, ss: (hh, max(0, ll - .14), min(1, ss * 1.05)))(*colorsys.rgb_to_hls(*[v / 255 for v in hx(ac)])))))
    acink = '#0B0B0C' if contr(ac, '#0B0B0C') >= contr(ac, '#FFFFFF') else '#FFFFFF'
    b3 = mistura(bg, tinta, .075); f3 = .62   # texto apagado com contraste de leitura (4.6:1 no fundo mais claro)
    while f3 > .2 and contr(mistura(tinta, bg, f3), b3) < 4.6: f3 -= .02
    fl = min(.30, l + (.075 if l > .05 else .085)); fs = min(1, s * (1.0 if l > .05 else .6))
    faixa = xh(tuple(v * 255 for v in colorsys.hls_to_rgb(h, fl, fs))); funda = xh(tuple(v * 255 for v in colorsys.hls_to_rgb(h, l * .42, s)))
    return {'--faixa': faixa, '--faixa-2': funda, '--bg': bg, '--bg-2': mistura(bg, tinta, .035), '--bg-3': b3, '--ink': tinta, '--ink-2': mistura(tinta, bg, .3),
            '--ink-3': mistura(tinta, bg, f3), '--ac': ac, '--ac-2': ac2, '--ac-ink': acink, '--ac-g': rgba(ac, .13), '--line': rgba(tinta, .12), '--line-2': rgba(tinta, .26),
            '--line-0': rgba(tinta, .045)}

def cor_da_logo(logo):
    """a cor principal da logo (a mais presente que não é quase branca nem quase preta)"""
    from PIL import Image
    im = Image.open(logo).convert('RGBA'); im.thumbnail((160, 160)); cont = {}
    for r, g, b, a in im.getdata():
        if a < 200: continue
        l = max(r, g, b); m = min(r, g, b)
        if l > 235 and m > 220: continue
        k = (r // 12 * 12, g // 12 * 12, b // 12 * 12); cont[k] = cont.get(k, 0) + 1
    if not cont: return None
    return xh(max(cont, key=cont.get))
def paleta_clara(marca):
    """fundo claro levemente tingido com a cor da logo, texto escuro da mesma família, destaque = cor da logo;
    devolve (variáveis do site, variáveis da faixa de marca: capa, rodapé e chamada na cor da logo)"""
    h, l, sat = colorsys.rgb_to_hls(*[v / 255 for v in hx(marca)])
    escura = marca if lum(marca) < .08 else xh(tuple(v * 255 for v in colorsys.hls_to_rgb(h, min(l, .22), min(1, sat))))
    bg = mistura('#FFFFFF', escura, .05); tinta = mistura(escura, '#000000', .35)   # nunca branco puro: tom da logo bem leve
    while contr(tinta, bg) < 12 and lum(tinta) > .002: tinta = mistura(tinta, '#000000', .2)
    vivo = lum(marca) > .2 and sat > .35   # logo clara e viva (dourado, laranja, azul-claro): faixa quase preta com a cor da logo acesa, não marrom
    if vivo:
        escura = mistura(marca, '#0D0F14', .84); bg = mistura('#FFFFFF', escura, .05); tinta = mistura(escura, '#000000', .35)
        while contr(tinta, bg) < 12 and lum(tinta) > .002: tinta = mistura(tinta, '#000000', .2)
        ac = marca
        while contr(ac, bg) < 4.6: ac = mistura(ac, '#000000', .1)
    else: ac = escura if contr(escura, bg) >= 4.6 else mistura(escura, '#000000', .3)
    b3 = mistura(bg, tinta, .06); f3 = .5
    while f3 > .15 and contr(mistura(tinta, bg, f3), b3) < 4.6: f3 -= .02
    claro = {'--bg': bg, '--bg-2': mistura(bg, escura, .085), '--bg-3': b3, '--ink': tinta, '--ink-2': mistura(tinta, bg, .25), '--ink-3': mistura(tinta, bg, f3),
             '--ac': ac, '--ac-2': mistura(ac, '#000000', .2), '--ac-ink': '#FFFFFF' if contr(ac, '#FFFFFF') >= contr(ac, '#0B0B0C') else '#0B0B0C',
             '--ac-g': rgba(ac, .10), '--line': rgba(tinta, .12), '--line-2': rgba(tinta, .24), '--line-0': rgba(tinta, .05)}
    t2 = '#F2F5FA'; ac2 = marca if (vivo and contr(marca, escura) >= 4.6) else mistura(escura, '#FFFFFF', .9)
    b3m = mistura(escura, t2, .08); f3m = .6
    while f3m > .2 and contr(mistura(t2, escura, f3m), b3m) < 4.6: f3m -= .02
    marca_v = {'--bg': escura, '--bg-2': mistura(escura, t2, .05), '--bg-3': b3m, '--ink': t2, '--ink-2': mistura(t2, escura, .25), '--ink-3': mistura(t2, escura, f3m),
               '--ac': ac2, '--ac-2': mistura(ac2, escura, .15), '--ac-ink': escura, '--ac-g': rgba(ac2, .12), '--line': rgba(t2, .14), '--line-2': rgba(t2, .28), '--line-0': rgba(t2, .05)}
    return claro, marca_v
FAIXA_MARCA = '.capa,.rodape,header.pcab,section.faixa-m,section.pg>.marq-box,section.ch-gigante,section.ch-foto,section.ch-iris'   # partes na cor da logo no fundo claro

# ---------------------------------------------------------------- o compositor
def tel_bonito(t):
    d = re.sub(r'\D', '', t or '')
    if d.startswith('55') and len(d) in (12, 13): d = d[2:]
    if len(d) == 11: return f'({d[:2]}) {d[2:7]}-{d[7:]}'
    if len(d) == 10: return f'({d[:2]}) {d[2:6]}-{d[6:]}'
    return t

class Site:
    def __init__(s, M, T, E, fotos, logo):
        # sem página de ferramentas com calculadora (28/dez/2026, decisão do Eliel: conta que pode dar errado não entra em site nenhum).
        # A página sai, e saem os links para ela e o trecho dos termos de uso que fala das calculadoras.
        M['paginas'] = [p for p in M['paginas'] if p.get('tipo') != 'ferramentas' and p.get('rota') != 'ferramentas']
        def _sem_ferr(o):
            if isinstance(o, dict): return {k: _sem_ferr(v) for k, v in o.items() if not (isinstance(v, str) and v.strip('#/') == 'ferramentas' and k in ('rota', 'href'))}
            if isinstance(o, list): return [_sem_ferr(x) for x in o if not (isinstance(x, dict) and str(x.get('rota') or x.get('href') or '').strip('#/') == 'ferramentas')]
            return o
        for k in list(M):
            if k != 'paginas': M[k] = _sem_ferr(M[k])
        # os links para a página de ferramentas escritos dentro do texto dos blocos saem na origem (tirar depois deixava quadros sem foto e grade incompleta)
        def _sem_link(o):
            if isinstance(o, str) and '#/ferramentas' in o:
                o = re.sub(r'<li>\s*<a\b[^>]*href="#/ferramentas"[^>]*>.*?</a>\s*</li>', '', o, flags=re.S)
                return re.sub(r'<a\b[^>]*href="#/ferramentas"[^>]*>.*?</a>', '', o, flags=re.S)
            if isinstance(o, dict): return {k: _sem_link(v) for k, v in o.items()}
            if isinstance(o, list): return [_sem_link(x) for x in o]
            return o
        M['paginas'] = _sem_link(M['paginas'])
        if isinstance(M.get('ld'), dict): M['ld'].pop('ferramentas', None)
        s.M = M; s.c = M['cli']; s.T = T; s.E = E; s.D = DIRECOES[E['direcao']]
        s.c['tel_fmt'] = tel_bonito(s.c.get('tel_fmt') or s.c.get('tel'))
        s.retratos = []
        for f in fotos:
            try: b, (w, h) = webp64(f, 1000, 80); s.retratos.append(('data:image/webp;base64,' + b, w, h))
            except Exception as e: print('foto ignorada', f, e)
        s.logo = logo; s.mono = None
        if logo:
            try: s.mono = logo_mono(logo, 220)
            except Exception as e: print('logo: sem símbolo recortado', e)
        s.cid = s.c.get('cidade') or ''
        # lista de cidades para mostrar (chips, rodapé, links): só município de verdade, uma vez cada; página de área com cidade
        # ("Advogado civil e de família em Belo Horizonte") continua no site, mas não entra na lista como se fosse cidade
        _uf = s.c.get('uf'); _vis = set(); _reais = []
        for _x in M.get('cidades') or []:
            _n = (_x.get('nome') or '').strip(); _k = re.sub(r'\W+', '', unicodedata.normalize('NFKD', _n).encode('ascii', 'ignore').decode().lower())
            if not _n or _k in _vis: continue
            _ruim = bool(re.search(r'(?i)\badvogad|\bpara\b|\bdireito\b|\bem\b', _n)) or len(_n) > 32
            try: _ok = bool(geo(_n, _uf)) if _uf else not _ruim
            except Exception: _ok = not _ruim
            if _ok and not _ruim: _vis.add(_k); _reais.append(_x)
        M['cidades_todas'] = M.get('cidades') or []; M['cidades'] = _reais
        s.banco = [x for x in ([a.get('foto') for a in M['assuntos']] + [x.get('foto') for x in M['situacoes']] + [p.get('foto') for p in M['paginas']] + [a.get('foto') for a in M['artigos']]) if x]
        s.banco = list(dict.fromkeys(s.banco))
        s.css_usados = ['base', 'regulagens', 'telas']; s.n_ids = 0
        s.X = M.get('estrutura') or {}; s.claro = s.X.get('fundo') == 'claro'
        s.mono_es = None
        if s.claro and s.mono:   # fundo claro: o símbolo da logo também em versão escura (para o topo e as partes claras)
            try:
                from PIL import Image
                src = s.mono[0]; im = Image.open(io.BytesIO(base64.b64decode(src.split(',', 1)[1]))).convert('RGBA')
                cor = hx(cor_da_logo(logo) or '#14213A'); cor = hx(paleta_clara(xh(cor))[0]['--ac'])
                px = [(cor[0], cor[1], cor[2], a) for (_, _, _, a) in im.getdata()]; im2 = Image.new('RGBA', im.size); im2.putdata(px)
                b = io.BytesIO(); im2.save(b, 'WEBP', quality=86, method=6); s.mono_es = ('data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), s.mono[1])
            except Exception as e: print('logo escura:', e)
    # -------- utilidades
    def wa(s, msg=None): return 'https://wa.me/' + s.c['wa'] + '?text=' + urllib.parse.quote(msg or s.c['waPadrao'], safe='')
    def bt_wa(s, txt='Falar no WhatsApp', msg=None, cls='bt', mag=False):
        return f'<a class="{cls}" href="{esc(s.wa(msg))}" target="_blank" rel="noopener"{" data-mag" if mag else ""}>{ICO["wa"]}{esc(txt)}</a>'
    def foto_banco(s, i): return s.banco[i % len(s.banco)] if s.banco else None
    def foto_de_rota(s, r):
        """a foto que já representa aquela página (a do topo dela ou a do cartão do assunto): o quadro e a página ficam com a mesma imagem;
        página sem foto própria: a foto já vista ligada ao título dela (banco de fotos) ou a do tipo dela (contato, escritório, cidade)"""
        q = next((q.get('foto') for q in s.M['assuntos'] if q.get('rota') == r and q.get('foto')), None)
        p = next((p for p in s.M['paginas'] if p['rota'] == r), None)
        if q or (p and p.get('foto')): return q or p['foto']
        if not p: return None
        from banco import foto_por_texto
        return foto_por_texto((p.get('h1') or '') + ' ' + (p.get('lead') or ''), s.c.get('tel') or s.c['nome']) or s.foto_da_pagina(p['tipo'])
    def foto_da_pagina(s, tipo):
        """página sem foto própria (contato, escritório, cidade): foto já vista e ligada a ela (telefone, documentos), não uma foto qualquer do banco"""
        try: fp = json.load(open(f'{SK}/etapa1/dados/fotos-por-pagina.json', encoding='utf-8')).get(tipo) or []
        except Exception: fp = []
        return fp[0] if fp else None
    def sem_repetir(s, html):
        """a mesma foto de banco não aparece duas vezes na mesma página: a repetida vira outra foto do cliente que a página ainda não usa.
        Foto de conteúdo (cartão, painel, quadro) passa na frente; foto de fundo (capa, faixa, chamada) é a que cede quando falta foto.
        (a foto que segue o mouse nas listas e a do efeito repetem de propósito e ficam como estão)"""
        ids_banco = [m.group(0) for f in s.banco for m in [re.search(r'photo-[0-9a-f]+-[0-9a-f]+', f or '')] if m] + list(getattr(s, 'reserva', []))
        from banco import carrega, do_tema
        BF = carrega(); no_html = set(re.findall(r'photo-[0-9a-f]+-[0-9a-f]+', html))
        usados = set()
        def fundo(m): return bool(re.search(r'(fundo|fx-img)[^"]*"[^>]*>\s*(<span[^>]*>\s*)?$', html[max(0, m.start() - 160):m.start()]))
        def tag(m, vez):
            t = m.group(0)
            if ('aria-hidden' in t and 'segue' in html[max(0, m.start() - 120):m.start()]) or (t.startswith('<li') and 'data-img' in t) or 'class="mk-' in t: return t
            if fundo(m) != (vez == 2): return t
            for i in list(dict.fromkeys(re.findall(r'photo-[0-9a-f]+-[0-9a-f]+', t))):
                if i not in usados: usados.add(i); continue
                tema = ((BF.get(i) or {}).get('temas') or [None])[0]
                livre = next((x for x in do_tema(tema, BF) if x not in usados and x not in no_html), None) if tema else None
                livre = livre or next((x for x in ids_banco if x not in usados), None)
                if not livre:   # última saída: foto já vista ligada ao texto do quadro (o título que vem logo depois da foto)
                    from banco import foto_por_texto
                    perto = re.sub(r'<[^>]+>', ' ', html[m.end():m.end() + 900])
                    livre = foto_por_texto(' '.join(perto.split())[:160], s.c.get('tel') or s.c['nome'], tirar=usados | no_html)
                if not livre: continue
                usados.add(livre); t = t.replace(i, livre)
            return t
        pat = r'<(?:img|li|div|span|a|figure|section)\b[^>]*photo-[0-9a-f]+-[^>]*>'
        html = re.sub(pat, lambda m: tag(m, 1), html)
        return re.sub(pat, lambda m: tag(m, 2), html)
    def titulo(s, t, tag='h2', cls='', attrs=''):
        t = re.sub(r'\s+([,.;:!?])', r'\1', (t or '').strip())
        t = re.sub(r'(Advocacia|Advogad[oa]s(?: Associad[oa]s)?),\s+advocacia\b', r'\1', t)   # "Bragança & Duarte Advocacia, advocacia em Campinas" (29/dez): o nome do escritório já diz advocacia
        a, b = parte(t, s.cid)
        if '<em>' in t: a, b = t.split('<em>', 1)[0].strip(), re.sub(r'</?em>', '', t.split('<em>', 1)[1]).strip()   # itálico marcado à mão
        if b[:1] in ',.;:': a, b = a + b[:1], b[1:].strip()
        inner = esc(a) + (' <em>' + esc(b) + '</em>' if b else '')
        if tag == 'h2' and 'data-split' not in attrs and 'data-hl' not in attrs: attrs += ' data-split="linha"'
        return f'<{tag}{" class="+chr(34)+cls+chr(34) if cls else ""}{attrs}>{inner}</{tag}>'
    def iniciais(s):
        n = re.sub(r'\b(advocacia|advogados?|associados|sociedade|de|da|do|dos|das|e|&|consultoria|jur[ií]dica)\b', ' ', s.c['nome'], flags=re.I)
        p = [w for w in re.split(r'\s+', n) if w and w[0].isalpha()]
        if len(p) == 1 and p[0].isupper() and len(p[0]) <= 4: return p[0]
        return ''.join(w[0].upper() for w in p[:3]) or s.c['nome'][:2].upper()
    def marca(s, grande=False):
        if s.mono and s.mono_es:   # fundo claro: símbolo escuro nas partes claras, claro na capa, no rodapé e na chamada
            (a, (w, h)), (b, _) = s.mono, s.mono_es
            return f'<img class="mono mono-cl" src="{a}" alt="" width="{w}" height="{h}"><img class="mono mono-es" src="{b}" alt="" width="{w}" height="{h}">'
        if s.mono: src, (w, h) = s.mono; return f'<img class="mono" src="{src}" alt="" width="{w}" height="{h}">'
        return f'<span class="mono-t" aria-hidden="true">{esc(s.iniciais())}</span>'
    def retrato(s, i=0, cls='', alt=None):
        if not s.retratos: return ''
        src, w, h = s.retratos[i % len(s.retratos)]
        carga = ' fetchpriority="high"' if cls == 'cp-ret' else ' loading="lazy"'   # só o retrato da capa vem na hora; os outros quando chegam perto
        return f'<img src="{src}" alt="{esc(alt or (s.c.get("pessoa") or s.c["nome"]))}" width="{w}" height="{h}" class="{cls}" decoding="async"{carga}>'
    def olho(s, t): return f'<p class="olho">{esc(t)}</p>' if t else ''
    def dosa(s, html):
        """sem 'cara de IA' (28/dez/2026, regras tiradas do estudo da Taste Skill): rótulo pequeno em cima do título e itálico de destaque
        deixam de aparecer em TODA seção. Em cada página, as seções com título se alternam: uma leva o rótulo, a seguinte leva o itálico,
        e nenhum dos dois passa de metade das seções. A capa e o topo das páginas internas ficam como estão."""
        def ehsec(x):
            m = re.match(r'<section\b[^>]*\bclass="([^"]*)"', x)
            return bool(m) and not re.match(r'(capa|pg)\b', m.group(1)) and '<h2' in x
        partes = re.split(r'(?=<section\b)', html); k = 0; n = sum(1 for x in partes if ehsec(x))
        meio = n // 2; out = []
        for x in partes:
            if not ehsec(x): out.append(x); continue
            fim = x.find('</section>'); corpo, resto = (x[:fim], x[fim:]) if fim > 0 else (x, '')
            com_rot = k % 3 == 1; com_it = k % 3 == 0; k += 1   # ritmo de três: título com itálico, título com rótulo, título puro
            if not com_rot:   # tira o rótulo que fica em cima do título da seção (os de dentro de cartão, lista e figura ficam)
                i2 = corpo.find('<h2')
                if i2 > 0: corpo = re.sub(r'<(p|span|div) class="olho[^"]*"[^>]*>.*?</\1>', '', corpo[:i2], flags=re.S) + corpo[i2:]
            if not com_it: corpo = re.sub(r'(<h2\b[^>]*>)(.*?)(</h2>)', lambda m: m.group(1) + re.sub(r'</?em>', '', m.group(2)) + m.group(3), corpo, flags=re.S)
            out.append(corpo + resto)
        return ''.join(out)
    def acalma(s, html):
        """UM GRANDE MOMENTO POR PÁGINA (29/dez/2026): nos sites estudados pela Taste Skill só um terço das seções tem entrada; aqui a entrada simples ao rolar fica em uma seção sim, uma não.
        Capa, peça presa, cena 3D e destaque (data-dq) nunca perdem o movimento; títulos continuam entrando do mesmo jeito em toda a página."""
        if nivel_fx(s.X) != 'discreto': return html   # 29/dez: só o site de efeitos discretos fica mais calmo; no equilibrado e no marcante toda seção tem entrada (o Eliel achou pouco efeito)
        out = []; k = 0
        for x in re.split(r'(?=<section\b)', html):
            tag = x[:x.find('>') + 1]
            if x.startswith('<section') and 'capa' not in tag and 'data-dq' not in tag and 'data-prog' not in tag and 'data-cena3d' not in x and 'data-presa' not in x:
                k += 1
                if k % 2 == 0: x = re.sub(r' data-rev(?=[\s>])', '', x)
            out.append(x)
        return ''.join(out)
    def faixas(s, html, home=False):
        """fundo em faixas de verdade (28/dez/2026, reprovado: "todo site com a mesma cara, fundo escuro igual"): em cada página as seções seguem um
        ciclo de três fundos e duas vizinhas nunca ficam iguais. Escuro: fundo, faixa mais clara, faixa funda. Claro (páginas internas): claro, claro
        com tom, faixa na cor da logo; a página inicial clara tem a regra dela em home(). Seção com foto de fundo (capa, chamada com foto) não entra."""
        if s.claro and home: return html
        ciclo = ['', 'alt', 'faixa-m'] if s.claro else ['', 'alt', 'alt2']; k = int(s.E.get('rg_faixa') or 0) if not s.claro else 0; out = []
        fora = r'(^| )(capa|ch-foto|ch-gigante|ch-iris)( |$)' if s.claro else r'(^| )(capa|ch-foto|ch-iris)( |$)'
        partes = re.split(r'(?=<section\b)', html); ant = None
        for i_, x in enumerate(partes):
            m = re.match(r'(<section\b[^>]*\bclass=")([^"]*)(")', x)
            if not m or not re.search(r'(^| )(sec|sec-c)( |$)', m.group(2)) or re.search(fora, m.group(2)): out.append(x); continue
            cls = re.sub(r'(^| )(alt2?|alt3|faixa-m)(?= |$)', '', m.group(2)).strip()
            tom = ciclo[k % 3]; k += 1
            if s.claro and tom == 'faixa-m':   # 31/dez: a parte seguinte já é na cor da logo (chamada final): esta não pode ser também, senão ficam duas faixas iguais coladas
                prox = re.match(r'<section\b[^>]*\bclass="([^"]*)"', partes[i_ + 1]) if i_ + 1 < len(partes) else None
                if prox and re.search(r'(^| )(ch-gigante|ch-foto|ch-iris|faixa-m)( |$)', prox.group(1)): tom = 'alt2'   # no fundo claro, alt2 é o tom do próprio site que não é nem o branco nem a cor da logo (o 'alt' some quando há efeito de fundo na seção)
            ant = tom; cls = (cls + ' ' + tom).strip()
            out.append(m.group(1) + re.sub(r'\s+', ' ', cls) + m.group(3) + x[m.end():])
        return ''.join(out)
    def bt_avaliacoes(s, cls='om-av'):
        """link para as avaliações no perfil do Google, quando o Eliel informa (entrada: "avaliacoes" ou "google")"""
        u = s.c.get('avaliacoes') or s.c.get('google')
        if not u: return ''
        s.css('om-av')
        return f'<a class="{cls}" href="{esc(u)}" target="_blank" rel="noopener" data-ev="clique_avaliacoes"><b aria-hidden="true">★★★★★</b><span>Ver as avaliações no Google</span></a>'
    def cm_logo(s):
        """a logo do cliente no canto das fotos dos quadros (a arte de cada quadro sai com a marca dele, como nos sites que o Eliel entrega)"""
        s.css('cartao-marca'); return ''   # a logo em todo quadro poluía (reprovado em 28/dez/2026)
    def capa_info(s):
        """selos da capa: aberto agora (calculado pelo horário do cliente, no fuso de Brasília), presencial, on-line, WhatsApp 24h"""
        c = s.c; it = []; hor = horario_dados(c.get('horario'), c.get('almoco'))
        st = ''
        if hor:   # selo do horário numa linha só dele (a troca do texto pelo "Aberto agora" não empurra nada: a nota do Google não cai)
            dc = ['Dom.', 'Seg.', 'Ter.', 'Qua.', 'Qui.', 'Sex.', 'Sáb.']; hm = lambda m: f'{m // 60}h' + (f'{m % 60:02d}' if m % 60 else '')
            curto_h = (f'{dc[hor["d"][0]]} a {dc[hor["d"][-1]].lower()}' if len(hor['d']) < 7 else 'Todos os dias') + f', {hm(hor["i"])} às {hm(hor["f"])}'
            st = f'<p class="cp-st" data-hor="{esc(json.dumps(hor))}"><i aria-hidden="true"></i><span>{esc(curto_h)}</span></p>'
        if c.get('rua') and s.cid: it.append(f'<li>{ICO["pino"]}<span>Presencial em {esc(s.cid)}</span></li>')
        if c.get('online') or (s.M.get('online') or {}).get('paineis'): it.append(f'<li>{ICO["video"]}<span>Atendimento on-line</span></li>')
        if c.get('whatsapp_24h'): it.append(f'<li>{ICO["wa"]}<span>WhatsApp 24h</span></li>')
        if not it and not st: return ''
        s.css('capa-info'); return f'<div class="cp-infos" data-rev>{st}' + (f'<ul class="cp-info">{"".join(it[:3])}</ul>' if it else '') + '</div>'
    def css(s, *ids):
        for i in ids:
            if i not in s.css_usados: s.css_usados.append(i)
    def nid(s, p='x'): s.n_ids += 1; return f'{p}{s.n_ids}'
    def area_nome(s): return ('Atuação' if len(s.M['areas']) > 1 else s.M['areas'][0]['nome']) if s.M['areas'] else 'Advocacia'
    def local(s): return f"{s.cid} - {s.c['uf']}" if s.cid else 'on-line'

    # ================================================================ TOPO
    def menu_itens(s):
        it = [('', 'Início')]
        for a in s.M['areas'][:3]: it.append((a['rota'], a['nome']))
        nm = s.X.get('nomes_paginas') or {}   # 31/dez: o menu usa o nome que o cliente marcou no formulário (marcou "Blog", o menu diz "Blog")
        for r, n, k in (('o-escritorio', 'O escritório', 'escritorio'), ('conteudos', 'Conteúdos', 'blog'), ('perguntas-frequentes', 'Perguntas', 'faq')):
            if any(p['rota'] == r for p in s.M['paginas']): it.append((r, nm.get(k) or n))
        it += [(p['rota'], p['menu']) for p in s.M['paginas'] if p.get('menu')]   # página pedida no formulário (ex.: Localização)
        if any(p['rota'] == 'contato' for p in s.M['paginas']): it.append(('contato', nm.get('contato') or 'Contato'))
        return it
    def topo(s):
        k = s.E['topo']; s.css('topo', k)
        nome = esc(s.c['nome'])
        logo = f'<a class="tp-logo" href="#/" aria-label="{nome}, página inicial">{s.marca()}<span>{nome}</span></a>'
        itens = s.menu_itens()
        sub = ''.join(f'<li><a href="#/{esc(a["rota"])}" data-rota-link>{esc(a["nome"])}</a><ul>' + ''.join(f'<li><a href="#/{esc(x["rota"])}">{esc(x["t"])}</a></li>' for x in a['assuntos']) + '</ul></li>' for a in s.M['areas'][:3])
        mn = (f'<div class="mn" id="menu" aria-label="Menu"><div class="mn-in wrap"><nav class="mn-nav"><ol>'
              + ''.join(f'<li style="--i:{i}"><a href="#/{esc(r)}" data-rota-link><span class="mn-n">{i + 1:02d}</span>{esc(n)}</a></li>' for i, (r, n) in enumerate(itens))
              + f'</ol></nav><div class="mn-lado"><p class="olho">Atendimento</p><p class="mn-dado">{esc(s.c.get("horario") or "Com hora marcada")}</p>'
              + (f'<p class="mn-dado">{esc(s.local())}</p>' if s.cid else '<p class="mn-dado">On-line em todo o Brasil</p>')
              + f'<p class="mn-dado"><a href="tel:+55{s.c["tel"]}">{esc(s.c["tel_fmt"])}</a></p>{s.bt_wa()}</div></div></div>')
        bt_menu = '<button class="tp-menu" type="button" data-menu aria-expanded="false" aria-controls="menu" aria-label="Menu"><span class="tp-mt">Menu</span><span class="tp-ic"><i></i><i></i></span></button>'
        if k in ('t-classico', 't-faixa', 't-centro', 't-ilha'):
            s.css('t-classico'); A = s.M['areas']
            def sub_de(a): return '<ul>' + ''.join(f'<li><a href="#/{esc(x["rota"])}">{esc(x["t"])}</a></li>' for x in a['assuntos'] if x.get('rota')) + '</ul>' if a.get('assuntos') else ''
            if len(A) > 2:   # várias áreas: um item "Áreas de atuação" com as áreas no menu suspenso (o topo não estoura)
                ar = '<li><a href="#/' + esc(A[0]['rota']) + '" data-rota-link aria-haspopup="true">Áreas de atuação<span class="tp-seta" aria-hidden="true"></span></a><ul>' + ''.join(f'<li><a href="#/{esc(a["rota"])}" data-rota-link>{esc(a["nome"])}</a></li>' for a in A) + '</ul></li>'
            else:
                ar = ''.join(f'<li><a href="#/{esc(a["rota"])}" data-rota-link' + (' aria-haspopup="true"' if a.get('assuntos') else '') + f'>{esc(a["nome"])}' + ('<span class="tp-seta" aria-hidden="true"></span>' if a.get('assuntos') else '') + f'</a>{sub_de(a)}</li>' for a in A)
            resto = ''.join(f'<li><a href="#/{esc(r)}" data-rota-link>{esc(n)}</a></li>' for r, n in itens if r in ('o-escritorio', 'conteudos', 'contato') or any(p['rota'] == r and p.get('menu') for p in s.M['paginas']))
            ini = '<li><a href="#/" data-rota-link>Início</a></li>'
            nav = f'<nav class="tp-nav" aria-label="Principal"><ul>{ini}{ar}{resto}</ul></nav>'
            acoes = f'<div class="tp-acoes">{s.bt_wa("WhatsApp", cls="bt tp-bt")}{bt_menu}</div>'
            cls = 't-classico' + ('' if k == 't-classico' else ' ' + k)
            if k == 't-centro':   # logo no meio, links à vista dos dois lados
                return (f'<header class="topo {cls}" data-esconde><div class="wrap tp-in"><nav class="tp-nav tp-nav-e" aria-label="Principal"><ul>{ini}{ar}</ul></nav>{logo}'
                        f'<div class="tp-dir"><nav class="tp-nav" aria-label="Mais páginas"><ul>{resto}</ul></nav>{acoes}</div></div></header>{mn}')
            fx = ''
            if k == 't-faixa':   # faixa fina de contato em cima do menu (só no computador)
                c = s.c
                its = [f'<span class="tp-fx-e">{ICO["pino"]}{esc("Atendimento em " + s.local() if s.cid else "Atendimento on-line em todo o Brasil")}</span>',
                       f'<span>{ICO["relogio"]}{esc(c.get("horario") or "Atendimento com hora marcada")}</span>', f'<a href="tel:+55{c["tel"]}">{ICO["tel"]}{esc(c["tel_fmt"])}</a>']
                if c.get('instagram'): its.append(f'<a href="https://instagram.com/{esc(c["instagram"].lstrip("@"))}" target="_blank" rel="noopener">{ICO["insta"]}@{esc(c["instagram"].lstrip("@"))}</a>')
                fx = f'<div class="tp-faixa"><div class="wrap">{"".join(its)}</div></div>'
            return f'<header class="topo {cls}" data-esconde>{fx}<div class="wrap tp-in">{logo}{nav}{acoes}</div></header>{mn}'
        if k == 't-capsula':
            return f'<header class="topo t-capsula"><div class="tp-in">{logo}<a class="tp-cta" href="{esc(s.wa())}" target="_blank" rel="noopener" aria-label="Conversar no WhatsApp">{ICO["wa"]}<span>Conversar</span></a>{bt_menu}</div></header>{mn}'
        return f'<header class="topo t-barra" data-esconde><div class="wrap tp-in">{logo}<div class="tp-acoes"><a class="tp-tel" href="tel:+55{s.c["tel"]}">{esc(s.c["tel_fmt"])}</a>{bt_menu}</div></div></header>{mn}'

    # ================================================================ RODAPÉ
    def rodape(s):
        k = s.E['rodape']; s.css('rodape', k); c = s.c
        cols = []
        cols.append('<div><p class="rd-t">Áreas</p><ul>' + ''.join(f'<li><a href="#/{esc(a["rota"])}">{esc(a["nome"])}</a></li>' for a in s.M['areas'][:7]) + '</ul></div>')
        NOMES = {'o-escritorio': 'O escritório', 'online': 'Atendimento on-line', 'conteudos': 'Conteúdos', 'faq': 'Perguntas frequentes', 'contato': 'Contato'}
        pags = [(p['rota'], NOMES[p['tipo']]) for p in s.M['paginas'] if p['tipo'] in NOMES]
        pags[-1:-1] = [(p['rota'], p['menu']) for p in s.M['paginas'] if p.get('menu')]   # página pedida (ex.: Localização) antes de Contato
        _vp = set(); pags = [x for x in pags if not (x[1] in _vp or _vp.add(x[1]))]   # sem nome repetido (duas páginas "Atendimento on-line")
        cols.append('<div><p class="rd-t">O site</p><ul>' + ''.join(f'<li><a href="#/{esc(r)}">{esc(n[:40])}</a></li>' for r, n in pags) + '</ul></div>')
        cids = ('<p class="rd-cids"><span>Também atende em</span>' + ''.join(f'<a href="#/{esc(x["rota"])}">{esc(x["nome"])}</a>' for x in s.M['cidades'][:7]) + '</p>') if s.M['cidades'] else ''
        cont = [f'<li><a href="tel:+55{c["tel"]}">{ICO["tel"]}{esc(c["tel_fmt"])}</a></li>']
        if c.get('email'): cont.append(f'<li><a href="mailto:{esc(c["email"])}">{ICO["mail"]}{esc(c["email"])}</a></li>')
        if c.get('instagram'): cont.append(f'<li><a href="https://instagram.com/{esc(c["instagram"].lstrip("@"))}" target="_blank" rel="noopener">{ICO["insta"]}@{esc(c["instagram"].lstrip("@"))}</a></li>')
        if c.get('rua'): cont.append(f'<li><a href="{esc(c["maps"])}" target="_blank" rel="noopener">{ICO["pino"]}{esc(c["rua"])} · {esc(c.get("bairro") or "")} · {esc(s.local())}</a></li>')
        if c.get('horario'): cont.append(f'<li><span>{ICO["relogio"]}{esc(c["horario"])}</span></li>')
        if c.get('avaliacoes') or c.get('google'): cont.append(f'<li><a href="{esc(c.get("avaliacoes") or c["google"])}" target="_blank" rel="noopener" data-ev="clique_avaliacoes">{ICO["pino"]}Perfil e avaliações no Google</a></li>')
        cols.append('<div class="rd-cont"><p class="rd-t">Contato</p><ul>' + ''.join(cont) + '</ul></div>')
        rz_ = ' · '.join(x for x in ((c.get('razao_social') if c.get('razao_social') and re.sub(r'[^a-z]', '', c['razao_social'].lower()) != re.sub(r'[^a-z]', '', c['nome'].lower()) else ''), (f'CNPJ {c["cnpj"]}' if c.get('cnpj') else '')) if x)   # 31/dez: razão social e CNPJ do formulário
        leg = (f'<div class="rd-leg wrap"><p>© {esc(c["nome"])}' + (f' · {esc(rz_)}' if rz_ else '') + (f' · {esc(c["oab"])}' if c.get('oab') else '') + '</p><p>As informações do site são gerais e não substituem a análise do seu caso.</p>'
               + '<p>' + ' · '.join(f'<a href="#/{r}">{n}</a>' for r, n in (('politica-de-privacidade', 'Política de privacidade'), ('termos-de-uso', 'Termos de uso'), ('politica-de-cookies', 'Cookies')) if any(p['rota'] == r for p in s.M['paginas'])) + '</p></div>')
        grade = f'<div class="rd-grade wrap">{"".join(cols)}</div>'
        leg = (f'<div class="wrap">{cids}</div>' if cids else '') + leg
        if k == 'r-nome':
            return f'<footer class="rodape r-nome"><div class="wrap rd-topo"><div class="rd-marca">{s.marca()}<p class="lead">{esc(s.M["chamada"]["p"] if s.M.get("chamada") else s.M["home"]["lead"])}</p>{s.bt_wa()}</div></div>{grade}<div class="rd-gigante" aria-hidden="true" data-split="letra">{esc(s.c["nome"])}</div>{leg}</footer>'
        if k == 'r-contato':
            mail = f'<a class="rd-ct-mail" href="mailto:{esc(c["email"])}">{esc(c["email"])}</a>' if c.get('email') else ''
            lado = f'<p>{esc(c.get("horario") or "Atendimento com hora marcada")}</p>' + (f'<p>{esc(c.get("rua") or "")} · {esc(s.local())}</p>' if c.get('rua') else '<p>On-line em todo o Brasil</p>')
            return f'<footer class="rodape r-contato"><div class="wrap rd-ct"><div class="rd-ct-n"><p class="olho">Contato direto</p><a href="tel:+55{c["tel"]}">{esc(c["tel_fmt"])}</a>{mail}</div><div class="rd-ct-lado">{s.marca()}{lado}{s.bt_wa()}</div></div>{grade}{leg}</footer>'
        pal = [a['nome'] for a in s.M['areas']] + [x['t'] for x in s.M['assuntos']] + ([s.cid] if s.cid else []) + ['Atendimento on-line']
        ns = [a.get('curto') or a['nome'] for a in s.M['areas']]
        frase = ((f"{esc(', '.join(ns[:-1]) + ' e ' + ns[-1]) if len(ns) > 1 else esc(ns[0])}. " if ns else '') + (f"Atendimento em {esc(s.cid)} e on-line." if s.cid else 'Atendimento on-line em todo o Brasil.')
                 + f'</p><p class="rd-oab">{esc(s.c.get("pessoa") or s.c["nome"])}' + (f' · {esc(c.get("oab"))}' if c.get('oab') else ''))   # a OAB fica sozinha no fim da linha, sem ponto depois
        marca = (f'<div class="rd-marca"><a class="tp-logo rd-logo" href="#/" aria-label="{esc(s.c["nome"])}, página inicial">{s.marca()}<span>{esc(s.c["nome"])}</span></a>'
                 f'<p class="rd-frase">{frase}</p><div class="bts">{s.bt_wa()}<a class="bt bt-l" href="tel:+55{c["tel"]}">{ICO["tel"]}{esc(c["tel_fmt"])}</a></div></div>')
        if k == 'r-fichas':   # 29/dez: três fichas em cima (endereço, horário, contato) e, embaixo, a logo, a frase e as colunas de links
            s.css('r-colunas'); fs = []
            if c.get('rua'): fs.append(f'<a class="rfi" href="{esc(c["maps"])}" target="_blank" rel="noopener">{ICO["pino"]}<span><b>Endereço</b>{esc(c["rua"])}' + (f', {esc(c["bairro"])}' if c.get('bairro') else '') + f'<br>{esc(s.local())}</span></a>')
            else: fs.append(f'<div class="rfi">{ICO["video"]}<span><b>Atendimento</b>On-line em todo o Brasil</span></div>')
            if c.get('horario'): fs.append(f'<div class="rfi">{ICO["relogio"]}<span><b>Horário</b>{esc(c["horario"])}</span></div>')
            fs.append(f'<a class="rfi" href="tel:+55{c["tel"]}">{ICO["tel"]}<span><b>Telefone e WhatsApp</b>{esc(c["tel_fmt"])}' + (f'<br>{esc(c["email"])}' if c.get('email') else '') + '</span></a>')
            if c.get('instagram'): fs.append(f'<a class="rfi" href="https://instagram.com/{esc(c["instagram"].lstrip("@"))}" target="_blank" rel="noopener">{ICO["insta"]}<span><b>Instagram</b>@{esc(c["instagram"].lstrip("@"))}</span></a>')
            return (f'<footer class="rodape r-colunas r-fichas"><div class="wrap rfi-g" style="--n:{len(fs)}">{"".join(fs)}</div><div class="wrap rd-pad">{marca}<div class="rd-grade">{"".join(cols[:2])}</div></div>'
                    + (f'<div class="wrap rfi-av">{s.bt_avaliacoes("rd-av")}</div>' if (c.get('avaliacoes') or c.get('google')) else '') + f'{leg}</footer>')
        if k in ('r-cartao', 'r-gigante'):   # cartão de visita na cor da logo: logo, frase, endereço, horário, telefone, WhatsApp; as colunas de links ao lado
            s.css('r-colunas')
            dl = [f'<li>{ICO["tel"]}<a href="tel:+55{c["tel"]}">{esc(c["tel_fmt"])}</a></li>']
            if c.get('email'): dl.append(f'<li>{ICO["mail"]}<a href="mailto:{esc(c["email"])}">{esc(c["email"])}</a></li>')
            if c.get('rua'): dl.append(f'<li>{ICO["pino"]}<a href="{esc(c["maps"])}" target="_blank" rel="noopener">{esc(c["rua"])}' + (f' · {esc(c["bairro"])}' if c.get('bairro') else '') + f' · {esc(s.local())}</a></li>')
            if c.get('horario'): dl.append(f'<li>{ICO["relogio"]}<span>{esc(c["horario"])}</span></li>')
            if c.get('instagram'): dl.append(f'<li>{ICO["insta"]}<a href="https://instagram.com/{esc(c["instagram"].lstrip("@"))}" target="_blank" rel="noopener">@{esc(c["instagram"].lstrip("@"))}</a></li>')
            cart = (f'<div class="rd-cartao"><a class="tp-logo rd-logo" href="#/" aria-label="{esc(s.c["nome"])}, página inicial">{s.marca()}<span>{esc(s.c["nome"])}</span></a>'
                    f'<p class="rd-frase">{frase}</p><ul class="rd-cdados">{"".join(dl)}</ul><div class="bts">{s.bt_wa()}</div>{s.bt_avaliacoes("rd-av")}</div>')
            gcols = cols[:2]   # o cartão já traz o contato
            gig = ''
            if k == 'r-gigante':
                s.css('r-cartao'); pm = s.palavra_marca()
                gig = f'<div class="rd-gig" aria-hidden="true" style="--n:{max(5, len(pm))}">{esc(pm)}</div>'
            return f'<footer class="rodape r-colunas r-cartao{" r-gigante" if gig else ""}">{s.faixa(pal, peq=True)}<div class="wrap rd-pad">{cart}<div class="rd-grade">{"".join(gcols)}</div></div>{gig}{leg}</footer>'
        return f'<footer class="rodape r-colunas{" r-painel" if k == "r-painel" else ""}">{s.faixa(pal, peq=True)}<div class="wrap rd-pad">{marca}<div class="rd-grade">{"".join(cols)}</div></div>{leg}</footer>'

    def faixa(s, palavras, peq=False):
        return ''   # letreiro passando (capa, páginas de área, rodapé): reprovado em 28/dez/2026, saiu de todo o site
        s.css('faixa')
        p = [w for w in dict.fromkeys(x.strip() for x in palavras if x and x.strip())][:10]
        if not p: return ''
        um = ''.join(f'<span>{esc(w)}</span><i aria-hidden="true">✦</i>' for w in p)
        return (f'<div class="marq-box{" peq" if peq else ""}"><div class="marq" aria-hidden="true"><div class="marq-t">{um}{um}</div></div>'
                f'<p class="sr">{esc(", ".join(p))}</p><button type="button" class="marq-pausa" data-pausa aria-pressed="false">Pausar</button></div>')

    # ================================================================ CAPAS
    def palavra_marca(s):
        c = s.c
        if c.get('curta') and len(c['curta']) <= 16: return c['curta']
        n = re.sub(r'\b(advocacia|advogad[oa]s?|associad[oa]s|sociedade|individual|de|da|do|dos|das|e|consultoria|jur[ií]dica|escrit[oó]rio|contabilidade|assessoria)\b|&', ' ', c['nome'], flags=re.I)
        ws = [w for w in n.split() if len(w) > 1]
        return (ws[-1] if len(ws) > 1 else ws[0]) if ws else c['nome']
    def capa(s):
        html = s.capa_base(); m = s.E.get('marca'); k = s.E['capa']
        # vida própria: toda capa tem algo se mexendo sozinho, no PC e no celular (o site de teste reprovado tinha a capa parada sem o mouse)
        html = re.sub(r'(<section class="capa [^"]*"[^>]*>)', lambda mm: mm.group(1) + '<span class="cp-vida" aria-hidden="true"><i></i><i></i><i></i></span>', html, count=1)
        if s.mono and re.search(r"marca d.?.?gua", s.X.get('cores_obs') or '', re.I):   # o cliente pediu a logo como marca d'água na capa
            s.css('marca-dagua')
            s.logo_var = True   # a marca d'água usa a variável --logo (o símbolo vai uma vez só no arquivo)
            html = re.sub(r'(<section class="capa [^"]*"[^>]*>)', lambda mm: mm.group(1) + '<div class="cp-dagua" aria-hidden="true"><i style="background-image:var(--logo)"></i></div>', html, count=1)
        if not m: return html
        s.css(m)
        dentro_fundo = lambda x, add: re.sub(r'(<div class="cp-fundo"[^>]*>)(.*?)(</div>)', lambda mm: mm.group(1) + mm.group(2) + add + mm.group(3), x, count=1, flags=re.S)
        if m == 'mk-manchas':
            html = html.replace('<div class="wrap cp-in">', '<canvas class="mk-manchas" aria-hidden="true"></canvas><div class="wrap cp-in">', 1)
        elif m == 'mk-revela':
            fs = [{'src': un(f, 1400), 'srcset': unset(f)} for f in s.banco[1:4]] or [{'src': un(s.foto_banco(0), 1400), 'srcset': unset(s.foto_banco(0))}]
            html = dentro_fundo(html, f'<div class="mk-rev" aria-hidden="true" data-fotos="{H.escape(json.dumps(fs), quote=True)}"><img alt="" sizes="100vw" decoding="async"></div>')
        elif m == 'mk-liquida':
            cv = '<canvas class="mk-liq" aria-hidden="true"></canvas>'
            html = dentro_fundo(html, cv) if 'class="cp-fundo"' in html else html.replace('</figure>', cv + '</figure>', 1)
        elif m == 'mk-letreiro':
            i = html.rfind('</section>'); html = html[:i] + f'<div class="mk-letreiro" aria-hidden="true"><span>{esc(s.palavra_marca())}</span></div>' + html[i:]
        elif m == 'mk-particulas':
            html = html.replace('<div class="cp-moeda" data-tilt="16">', '<div class="cp-moeda mk-part-box"><canvas class="mk-part" aria-hidden="true"></canvas>', 1).replace(
                '<div class="cp-selo" data-tilt="10">', '<div class="cp-selo mk-part-box"><canvas class="mk-part" aria-hidden="true"></canvas>', 1)
        return html.replace('<section class="capa ', f'<section class="capa com-{m[3:]} ', 1)
    def capa_base(s):
        k = s.E['capa']; s.css('capa', k); h = s.M['home']; c = s.c
        h1 = s.titulo(h['h1'], 'h1', 'cp-h1' + (' h1-longo' if len(h['h1']) > 46 else '') + (' h1-muito' if len(h['h1']) > 58 else ''), ' data-split="' + ('letra' if k in ('c-editorial', 'c-nome') else 'palavra') + '"')
        lead = f'<p class="lead cp-lead" data-rev>{esc(enxuto(h["lead"], 26))}</p>'
        bts = f'<div class="bts cp-bts" data-rev>{s.bt_wa("Falar no WhatsApp", h.get("wa"), mag=True)}<button type="button" class="bt bt-l" data-ir="situacao">Qual é a sua situação?</button></div>' + s.capa_info()
        dados = [x for x in (c.get('pessoa'), c.get('oab'), s.local()) if x]
        cartao = f'<div class="cp-cartao" data-rev><b>{esc(c.get("pessoa") or c["nome"])}</b><span>{esc(" · ".join(dados[1:]))}</span></div>'
        ex = getattr(s, 'exclusiva', None) or {}
        if ex.get('capa'):   # PEÇA EXCLUSIVA (29/dez/2026): a capa desenhada na hora para este cliente (pasta --exclusiva, arquivos capa.html e capa.css). Ver "Peça exclusiva" no SKILL.md
            V = {'olho': s.olho(s.local() if s.cid else s.area_nome()), 'h1': h1, 'lead': lead, 'botoes': bts, 'cartao': cartao, 'logo': s.marca(),
                 'retrato': s.retrato(0, 'cx-ret') if s.retratos else '', 'nome': esc(c.get('pessoa') or c['nome']), 'cidade': esc(s.cid or ''), 'oab': esc(c.get('oab') or '')}
            for i in range(4): V[f'foto{i + 1}'] = img(s.foto_banco(i), '', '(max-width:860px) 100vw, 50vw', prio=(i == 0))
            s.E['capa'] = 'c-exclusiva'; s.css_extra = getattr(s, 'css_extra', '') + (ex.get('capa_css') or '')
            return '<section class="capa c-exclusiva" data-prog>' + re.sub(r'\{\{(\w+)\}\}', lambda m: V.get(m.group(1), ''), ex['capa']) + '</section>'
        if s.E.get('template'):
            import templates as TP; tp = TP.T[s.E['template']]
            if tp.get('capa') and not ex.get('capa'):   # 31/dez: a capa é do template (HTML e CSS dele, com a versão de celular)
                V = {'olho': s.olho(s.local() if s.cid else s.area_nome()), 'h1': h1, 'lead': lead, 'botoes': bts, 'cartao': cartao, 'logo': s.marca(), 'marca': s.marca(True) if s.mono else esc(s.iniciais()),
                     'retrato': s.retrato(0, 'tq-r') if s.retratos else '', 'nome': esc(c.get('pessoa') or c['nome']), 'cidade': esc(s.local() if s.cid else 'Atendimento on-line'), 'oab': esc(c.get('oab') or '')}
                _fb = list(s.banco or [])
                try:   # 31/dez: foto de banco com rosto de pessoa nunca vai na capa (regra do Eliel: sem foto do cliente, nenhuma foto de pessoa)
                    from banco import carrega as _bc; _Bk = _bc(); _id = lambda u: (re.search(r'photo-[0-9a-f]+-[0-9a-f]+', u or '') or [''])[0]
                    _sr = [u for u in _fb if not (_Bk.get(_id(u)) or {}).get('rosto')]; _fb = _sr if len(_sr) >= 2 else _fb
                except Exception: pass
                for i in range(4): V[f'foto{i + 1}'] = img(_fb[i % len(_fb)] if _fb else s.foto_banco(i), '', '(max-width:860px) 100vw, 50vw', prio=(i == 0))
                tl, nt = TP.tiles(s) if '{{tiles}}' in tp['capa'] else ('', 0); V['tiles'] = tl
                s.E['capa'] = 'c-tpl-' + s.E['template']
                cap_ = re.sub(r'\{\{(\w+)\}\}', lambda m: V.get(m.group(1), ''), tp['capa']).replace('class="tq-grade"', f'class="tq-grade n{nt}"').rstrip()
                # 31/dez: com a internet lenta a capa era pintada pela metade e pulava quando o resto chegava; ela só aparece inteira (marcador no fim)
                return (cap_[:-len('</section>')] + '<i class="tq-fim" hidden></i></section>') if cap_.endswith('</section>') else cap_
        if k == 'c-triptico':   # a mesma foto vista por três arcos desencontrados, com moldura fina na cor da logo e um aro girando devagar atrás
            fundo = s.foto_banco(0)
            arco = lambda x, w, y0, y1: f'<path vector-effect="non-scaling-stroke" d="M{x:.3f},{y1:.3f} L{x:.3f},{y0 + w / 2:.3f} A{w / 2:.3f},{w / 2:.3f} 0 0 1 {x + w:.3f},{y0 + w / 2:.3f} L{x + w:.3f},{y1:.3f} Z"/>'
            TRI = arco(0, .31, .13, .93) + arco(.345, .31, .01, .99) + arco(.69, .31, .07, .86)
            return (f'<section class="capa c-triptico" data-prog><div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local() if s.cid else s.area_nome())}{h1}{lead}{bts}</div>'
                    f'<div class="cp-vis cp-tri-v"><div class="cp-tri" aria-hidden="true"><span class="cp-tri-aro"></span><svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><clipPath id="tri" clipPathUnits="objectBoundingBox">{TRI}</clipPath></defs></svg>'
                    f'<div class="cp-tri-f">{img(fundo, "", "(max-width:860px) 100vw, 46vw", prio=True)}</div><svg class="cp-tri-m" viewBox="0 0 1 1" preserveAspectRatio="none">{TRI}</svg></div>{cartao}</div></div></section>')
        malha = '<span class="cp-malha" aria-hidden="true"></span>'
        if k in ('c-palco', 'c-janela', 'c-colagem', 'c-moldura', 'c-leque', 'c-biombo', 'c-cartas'): s.css('cp-malha')
        def itens(n):   # quadros da capa: os assuntos (ou áreas) com a foto e o link deles; se faltar, foto do banco sem rótulo
            A = []; vi = set()
            for a in s.M['assuntos']:
                if a['t'] not in vi: vi.add(a['t']); A.append(dict(t=a['t'], rota=a.get('rota') or '', foto=a.get('foto')))
            # faltou quadro: os assuntos de dentro de cada área (um de cada por vez), com a foto da página deles
            subs = [[x for x in (ar.get('assuntos') or []) if x.get('rota') and x.get('t')] for ar in s.M['areas']]
            for r_ in range(4):
                for L in subs:
                    if len(A) < n and r_ < len(L) and L[r_]['t'] not in vi:
                        vi.add(L[r_]['t']); A.append(dict(t=L[r_]['t'], rota=L[r_]['rota'], foto=s.foto_de_rota(L[r_]['rota'])))
            j = 0
            while len(A) < n: A.append(dict(t='', rota='', foto=s.foto_banco(len(A) + j))); j += 1
            return A[:n]
        def quadro(a, cls, extra='', prio=False, sizes='(max-width:860px) 40vw, 20vw'):
            dentro = f'<span class="foto">{img(a["foto"] or s.foto_banco(0), "", sizes, prio=prio)}</span>' + (f'<span class="cq-r">{esc(curto(a["t"], 30))}</span>' if a['t'] else '')
            return f'<a class="{cls}" href="#/{esc(a["rota"])}"{extra}>{dentro}</a>' if a['rota'] else f'<span class="{cls}" aria-hidden="true"{extra}>{dentro}</span>'
        olho_c = s.olho(s.local() if s.cid else s.area_nome())
        if k == 'c-leque':   # 29/dez: título no meio e um leque de quadros em 3D embaixo (abre na chegada, alinha ao rolar)
            A = itens(5)
            li = ''.join(f'<li class="clq-i" style="--k:{i - 2};--a:{abs(i - 2)}"><span class="clq-m">{quadro(a, "clq-q", prio=i == 2)}</span></li>' for i, a in enumerate(A))
            return (f'<section class="capa c-leque" data-prog data-fx="3d">{malha}<div class="wrap cp-in"><div class="cp-txt">{olho_c}{h1}{lead}{bts}</div>'
                    f'<div class="cp-vis clq" data-cena3d><ul class="clq-f">{li}</ul></div></div></section>')
        if k == 'c-biombo':   # 29/dez: quatro painéis altos de foto dobrados em ziguezague, em 3D
            A = itens(4)
            ps_ = ''.join(quadro(a, "cbb-p", f' style="--i:{i}"', prio=i == 0, sizes='(max-width:860px) 25vw, 14vw') for i, a in enumerate(A))
            return (f'<section class="capa c-biombo" data-prog data-fx="3d">{malha}<div class="wrap cp-in"><div class="cp-txt">{olho_c}{h1}{lead}{bts}</div>'
                    f'<div class="cp-vis cbb" data-cena3d><div class="cbb-c"><div class="cbb-d">{ps_}</div></div></div></div></section>')
        if k == 'c-cartas':   # 29/dez: três cartas das áreas empilhadas em 3D; a da frente vai para trás e a seguinte chega
            A = itens(3)
            cs_ = ''.join(f'<div class="cct-i" style="--i:{i}"><span class="cct-m">{quadro(a, "cct-q", prio=i == 0, sizes="(max-width:860px) 60vw, 26vw")}</span></div>' for i, a in enumerate(A))
            return (f'<section class="capa c-cartas" data-prog data-fx="3d">{malha}<div class="wrap cp-in"><div class="cp-txt">{olho_c}{h1}{lead}{bts}</div>'
                    f'<div class="cp-vis cct" data-cena3d><span class="cct-aro" aria-hidden="true"></span><div class="cct-c">{cs_}</div></div></div></section>')
        if k == 'c-palco' and s.retratos: s.css('c-palco-ret')
        if k == 'c-palco':   # 3D: fotos e cartão em camadas com profundidade. Com retrato do cliente, ele é a camada da frente (sem brilho por cima, cartão abaixo do rosto)
            ret = bool(s.retratos); f1, f2 = s.foto_banco(0), s.foto_banco(1); c_ = s.c
            frente = s.retrato(0, 'cp-ret') if ret else img(f1, "", "(max-width:860px) 80vw, 34vw", prio=True)
            cart3 = f'<div class="cp3-c">{s.marca()}<span><b>{esc(c_.get("pessoa") or c_["nome"])}</b><small>{esc(" · ".join(dados[1:]))}</small></span></div>'
            return (f'<section class="capa c-palco" data-prog data-fx="3d">{malha}<div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local() if s.cid else s.area_nome())}{h1}{lead}{bts}</div>'
                    f'<div class="cp-vis cp3{" cp3-ret" if ret else ""}"><div class="cp3-cena"><span class="cp3-aro" aria-hidden="true"></span><span class="cp3-b" aria-hidden="true">{img(f1 if ret else f2, "", "(max-width:860px) 50vw, 24vw")}</span>'
                    f'<figure class="cp3-a">{frente}</figure>{cart3}</div></div></div></section>')
        if k == 'c-simbolo' and not s.mono: k = s.E['capa'] = 'c-palco'; s.css('capa', k, 'cp-malha')   # sem símbolo de logo para servir de forma, vira a capa em 3D
        if k == 'c-simbolo':   # a foto do assunto por dentro do símbolo da logo (cada cliente tem a sua forma). Ideia do MotionSites (forma de chave com a cidade dentro), refeita do zero
            s.logo_var = True; s.css('cp-malha'); f1 = s.foto_banco(0)
            return (f'<section class="capa c-simbolo" data-prog data-fx="3d">{malha}<div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local() if s.cid else s.area_nome())}{h1}{lead}{bts}</div>'
                    f'<div class="cp-vis csb"><div class="csb-c"><span class="csb-aro" aria-hidden="true"></span><figure class="csb-b">{img(f1, "", "(max-width:860px) 80vw, 38vw", prio=True)}</figure>'
                    f'<div class="csb-m" aria-hidden="true">{img(f1, "", "(max-width:860px) 80vw, 38vw")}</div>{cartao}</div></div></div></section>')
        if k == 'c-moldura':   # só com retrato: moldura de canto largo, contorno que se desencontra ao rolar, foto redonda do assunto e fichas com dado real
            c_ = s.c; na = len(s.M.get('areas') or [])
            fichas = [(c_.get('oab') or '', c_.get('pessoa') or c_['nome'])] if c_.get('oab') else [(c_.get('pessoa') or c_['nome'], s.local() or '')]
            if na >= 2: fichas.append((str(na), 'áreas de atuação'))
            elif s.cid: fichas.append((s.cid, 'atendimento presencial'))
            fi = ''.join(f'<li class="cmo-d cmo-d{i + 1}"><b>{esc(a)}</b><span>{esc(b)}</span></li>' for i, (a, b) in enumerate(fichas[:2]) if a)
            return (f'<section class="capa c-moldura" data-prog data-fx="3d">{malha}<div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local() if s.cid else s.area_nome())}{h1}{lead}{bts}</div>'
                    f'<div class="cp-vis cmo"><div class="cmo-c"><span class="cmo-q" aria-hidden="true"></span><figure class="cmo-f">{s.retrato(0, "cp-ret")}</figure>'
                    f'<span class="cmo-m" aria-hidden="true">{img(s.foto_banco(0), "", "(max-width:860px) 34vw, 14vw")}</span><ul class="cmo-l">{fi}</ul></div></div></div></section>')
        if k == 'c-janela':   # título em cima; a janela de foto cresce até a tela inteira ao rolar
            A = s.M['assuntos'][:4]
            ch = ''.join(f'<li><a href="#/{esc(a["rota"] or "")}">{esc(curto(a["t"], 34))}</a></li>' for a in A)
            return (f'<section class="capa c-janela" data-prog data-fx="janela">{malha}<div class="wrap cp-in"><div class="cj-txt"><div>{s.olho(s.local() if s.cid else s.area_nome())}{h1}</div><div class="cj-pe">{lead}{bts}</div></div></div>'
                    f'<div class="cj-jan"><div class="cj-f">{img(s.foto_banco(0), "", "100vw", prio=True)}</div><div class="cj-info">{cartao}<ul class="cj-ch">{ch}</ul></div></div></section>')
        if k == 'c-colagem':   # três fotos das áreas em formas diferentes, cada uma no seu ritmo
            A = (s.M['assuntos'] + s.M['assuntos'])[:3]
            fg_ = lambda i, cls, px: (f'<a class="ccl-i {cls}" href="#/{esc(A[i]["rota"] or "")}" data-px="{px}"><span class="ccl-m"><span class="foto">{img(A[i].get("foto") or s.foto_banco(i), "", "(max-width:860px) 46vw, 22vw", prio=i == 0)}</span>'
                                      f'<span class="ccl-r">{esc(curto(A[i]["t"], 30))}</span></span></a>')
            return (f'<section class="capa c-colagem" data-fx="3d">{malha}<div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local() if s.cid else s.area_nome())}{h1}{lead}{bts}</div>'
                    f'<div class="cp-vis ccl"><span class="ccl-aro" aria-hidden="true"></span>{fg_(0, "ccl-a", ".05")}{fg_(1, "ccl-b", "-.07")}{fg_(2, "ccl-c", ".1")}{cartao}</div></div></section>')
        if k == 'c-persiana':   # a foto se revela por cinco lâminas; texto num painel de vidro
            return (f'<section class="capa c-persiana" data-fx="persiana"><div class="cp-fundo" aria-hidden="true" data-px="-.06">{img(s.foto_banco(0), "", "100vw", prio=True)}</div><div class="cps-l" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>'
                    f'<div class="wrap cp-in"><div class="cp-txt cps-p">{s.olho(s.local() if s.cid else s.area_nome())}{h1}{lead}{bts}</div>{cartao}</div></section>')
        if k == 'c-arco':
            fig = (f'<figure class="cp-arco" data-rev="zoom">{s.retrato(0, "cp-ret")}</figure>' if s.retratos else
                   f'<figure class="cp-arco cp-arco-m" data-rev="zoom"><div class="cp-selo" data-tilt="10">{s.marca(True)}</div></figure>')
            atras = esc(s.area_nome().replace('Advogado ', '').replace('Advogada ', ''))
            return (f'<section class="capa c-arco"><div class="cp-atras" aria-hidden="true" data-px=".12">{atras}</div><div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local())}{h1}{lead}{bts}</div>'
                    f'<div class="cp-vis">{fig}{cartao}</div></div><div class="cp-curva" aria-hidden="true"></div></section>')
        if k == 'c-selo':
            fundo = s.foto_banco(0)
            return (f'<section class="capa c-selo" data-spot><div class="cp-fundo" aria-hidden="true">{img(fundo, "", "100vw", prio=True) if fundo else ""}</div><div class="wrap cp-in">'
                    f'<div class="cp-txt">{s.olho(s.area_nome())}{h1}{lead}{bts}</div><div class="cp-vis"><div class="cp-moeda" data-tilt="16"><div class="cp-face">{s.marca(True)}</div><div class="cp-aro" aria-hidden="true"><svg viewBox="0 0 200 200"><defs><path id="aro" d="M100,100 m-82,0 a82,82 0 1,1 164,0 a82,82 0 1,1 -164,0"/></defs><text><textPath href="#aro">{esc((c["nome"] + " · " + (c.get("oab") or s.local()) + " · ").upper() * 2)}</textPath></text></svg></div></div>{cartao}</div></div>'
                    f'{s.faixa([a["t"] for a in s.M["assuntos"]] + [x["titulo"] for x in s.M["situacoes"]])}</section>')
        if k == 'c-editorial':
            f = s.retrato(0, 'cp-f') if s.retratos else img(s.foto_banco(0), '', '(max-width:860px) 100vw, 45vw', prio=True)
            idx = ''.join(f'<li><a href="#/{esc(a["rota"] or "")}"><span class="num">{i + 1:02d}</span>{esc(a["t"])}</a></li>' for i, a in enumerate(s.M['assuntos'][:4]))
            return (f'<section class="capa c-editorial"><div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local())}{h1}<div class="cp-pe">{lead}{bts}</div></div>'
                    f'<figure class="cp-fig{" cp-fig-ret" if s.retratos else ""}" data-rev="{"" if s.retratos else "clip"}">{f}</figure></div><div class="wrap"><ol class="cp-idx" data-stg>{idx}</ol></div></section>')
        if k == 'c-nome':
            nome = esc((c.get('curta') or c.get('pessoa') or c['nome']).split(' ')[0])
            return (f'<section class="capa c-nome"><div class="cp-nome" aria-hidden="true"><span data-px=".18">{nome}</span></div><div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local())}{h1}{lead}{bts}</div>'
                    f'<figure class="cp-pessoa" data-rev>{s.retrato(0, "cp-ret")}</figure>{cartao}</div></section>')
        if k == 'c-metade':   # duas metades: texto de um lado, foto ocupando a outra metade inteira
            f = s.retrato(0, 'cp-ret') if s.retratos else img(s.foto_banco(0), '', '(max-width:860px) 100vw, 48vw', prio=True)
            return (f'<section class="capa c-metade"><div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local())}{h1}{lead}{bts}</div>'
                    f'<figure class="cp-meia{" cp-meia-ret" if s.retratos else ""}" data-rev>{f}{cartao}</figure></div></section>')
        if k == 'c-centro':   # centralizada sobre foto, com faixa de áreas clicáveis na base
            fundo = s.foto_banco(0); A = s.M['areas']
            its = [(a['rota'], a['nome']) for a in A[:4]] if len(A) > 1 else [(a.get('rota') or (A[0]['rota'] if A else ''), a['t']) for a in s.M['assuntos'][:4]]
            ar = ''.join(f'<li><a href="#/{esc(r or "")}"><span class="num">{i + 1:02d}</span><b>{esc(n)}</b></a></li>' for i, (r, n) in enumerate(its))
            return (f'<section class="capa c-centro" data-spot><div class="cp-fundo" aria-hidden="true" data-px="-.06">{img(fundo, "", "100vw", prio=True) if fundo else ""}</div>'
                    f'<div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local())}{h1}{lead}{bts}</div></div>' + (f'<ul class="cp-areas" style="--n:{len(its)}" data-stg>{ar}</ul>' if len(its) > 1 else '') + '</section>')
        # c-luz
        fundo = s.foto_banco(0)
        chips = ''.join(f'<button type="button" class="chip" data-ir="situacao">{esc(x["titulo"])}</button>' for x in s.M['situacoes'][:4])
        return (f'<section class="capa c-luz" data-spot><div class="cp-fundo" aria-hidden="true" data-px="-.06">{img(fundo, "", "100vw", prio=True) if fundo else ""}</div><div class="cp-luz" aria-hidden="true"></div>'
                f'<div class="wrap cp-in"><div class="cp-txt">{s.olho(s.local())}{h1}{lead}{bts}</div><div class="cp-chips" data-stg>{chips}</div></div></section>')

    # ================================================================ SITUAÇÕES (funil)
    def situacoes(s, ancora=True, titulo=None, sub=None, so=None):
        k = s.E['sit']; s.css('funil', 's-quadros' if k == 's-abas' else k); S0 = s.M['situacoes']
        if not S0: return ''
        idx = [i for i in (so or range(len(S0)))]; S = [S0[i] for i in idx]
        cab = f'<div class="cab cab-l"><div>{s.olho("Comece por aqui")}{s.titulo(titulo or "Qual é a sua situação?")}</div><p class="lead">{esc(sub or "Escolha a frase que mais se parece com o seu caso. Em poucas respostas, você vê o que separar e a mensagem para o escritório já sai pronta.")}</p></div>'
        painel = '<div class="fn-painel" aria-live="polite"><p class="fn-vazio">Escolha uma situação para começar.</p></div>'
        idd = ' id="situacao"' if ancora else ''
        if k in ('s-quadros', 's-abas'):
            norm_a = lambda t: re.sub(r'[^a-z]', '', __import__('unicodedata').normalize('NFKD', (t or '').lower()).encode('ascii', 'ignore').decode())
            ops = ''.join(f'<button type="button" class="fn-op cartao" data-s="{idx[j]}" data-area="{norm_a(x.get("area"))}" aria-pressed="false"><span class="foto">{img(x.get("foto") or s.foto_banco(idx[j]), "", "(max-width:860px) 85vw, 25vw")}</span><span class="sobre-foto"><span class="fn-a">{esc(x.get("area") or "")}</span><span class="fn-t">{esc(x["titulo"])}</span><span class="fn-ir" aria-hidden="true">{ICO["seta"]}</span></span></button>' for j, x in enumerate(S))
            abas = ''
            if k == 's-abas' and ancora:   # abas por área: o visitante vê primeiro as situações da área dele (a de "não sei" fica em todas)
                s.css('s-quadros', 'fn-abas')
                vistas = []
                for x in S:
                    a = x.get('area') or ''
                    if a and norm_a(a) != 'atendimento' and a not in vistas: vistas.append(a)
                pri = norm_a(vistas[0]) if (vistas and len(S) > 6) else ''   # muitos quadros: abre só na primeira área (a aba "Todas" continua lá)
                abas = ('<div class="fn-abas" role="group" aria-label="Filtrar por área">'
                        + ''.join(f'<button type="button" class="fn-aba" aria-pressed="{"true" if norm_a(a) == pri else "false"}" data-aba="{norm_a(a)}">{esc(a)}</button>' for a in vistas)
                        + f'<button type="button" class="fn-aba" aria-pressed="{"false" if pri else "true"}" data-aba="">Todas</button></div>')
                if pri: ops = re.sub(r'class="fn-op cartao" (data-s="\d+" data-area="([a-z]*)")', lambda m: f'class="fn-op cartao{"" if m.group(2) in (pri, "atendimento") else " fn-fora"}" {m.group(1)}', ops)
            k2 = 's-quadros' + (' s-abas' if abas else '')
            return f'<section class="sec {k2}"{idd} data-funil="quadros"><div class="wrap">{cab}{abas}<div class="fn-grade fn-q{len(S) if len(S) <= 10 else 10}" data-car data-stg>{ops}</div><div class="car-pts"></div>{painel}</div></section>'
        if k == 's-lista':
            ops = ''.join(f'<li data-img="{esc(un(x.get("foto") or s.foto_banco(idx[i]), 700))}"><button type="button" class="fn-op" data-s="{idx[i]}" aria-pressed="false"><span class="num">{ROM[i]}</span><span class="fn-a">{esc(x.get("area") or "")}</span><span class="fn-t">{esc(x["titulo"])}</span>{ICO["seta"]}</button></li>' for i, x in enumerate(S))
            return f'<section class="sec s-lista"{idd} data-funil="lista"><div class="wrap"><div class="sl-grade"><div>{cab}<ol class="sl-ops" data-segue data-stg>{ops}<figure class="segue" aria-hidden="true"><img alt="" src="{esc(un(S[0].get("foto") or s.foto_banco(0), 700))}" width="700" height="470" loading="lazy" decoding="async"></figure></ol></div>{painel}</div></div></section>'
        ops = ''.join(f'<button type="button" class="fn-op" data-s="{idx[i]}" aria-pressed="false">{esc(x["titulo"])}</button>' for i, x in enumerate(S))
        return (f'<section class="sec s-conversa"{idd} data-funil="conversa"><div class="wrap sc-grade">{cab}<div class="sc-chat"><div class="sc-cab">{s.marca()}<div><b>{esc(s.c["nome"])}</b><span>responde pelo WhatsApp</span></div></div>'
                f'<div class="sc-msg sc-ele">Olá! Para começar, qual destas frases mais parece com o seu caso?</div><div class="sc-ops">{ops}</div>{painel}</div></div></section>')

    def funil_guiado(s, p, idx, so, titulo=None):
        """funil guiado das páginas de área e de assunto, logo abaixo da capa da página: 1 escolha o assunto, 2 responda, 3 mensagem pronta.
        Os assuntos ficam em linhas com foto, as perguntas e a mensagem aparecem no painel ao lado (no celular, logo abaixo)."""
        S0 = s.M['situacoes']; S = [(i, S0[i]) for i in so]
        if len(S) < 2: return ''
        s.css('funil', 'fg'); ar = s.area_de(p); nome = (ar.get('curto') or ar['nome']) if ar else ''
        ops = ''.join(f'<button type="button" class="fn-op fg-op" data-s="{i}" aria-pressed="false"><span class="fg-f">{img(x.get("foto") or s.foto_banco(i), "", "120px", w=240, h=240)}</span>'
                      f'<span class="fg-tx"><small>{esc(x.get("area") or "")}</small><b>{esc(x["titulo"])}</b></span><span class="fg-s" aria-hidden="true">{ICO["seta"]}</span></button>' for i, x in S)
        passos = ''.join(f'<li data-p="{n}"><b>{n}</b><span>{t}</span></li>' for n, t in ((1, 'Escolha o assunto'), (2, 'Responda às perguntas'), (3, 'Mensagem pronta')))
        vazio = (f'<div class="fn-vazio fg-vazio"><span class="fg-vz-n" aria-hidden="true">{len(S)}</span><p><b>{len(S)} situações{" de " + esc(nome) if nome else ""}</b>'
                 f'Escolha a que mais parece com o seu caso. Depois são poucas perguntas e a mensagem para o escritório sai pronta.</p></div>')
        return (f'<section class="sec fg dq-funil" id="sit-{idx}" data-funil="guiado" data-dq data-fx="funil"><div class="wrap"><div class="fg-cab"><div>{s.olho("Comece por aqui")}{s.titulo(titulo or "Qual é a <em>sua situação?</em>")}</div>'
                f'<ol class="fg-passos" aria-label="Como funciona">{passos}</ol></div><div class="fg-g"><div class="fg-ops" role="group" aria-label="Situações" data-stg>{ops}</div>'
                f'<div class="fn-painel fg-painel" aria-live="polite">{vazio}</div></div></div></section>')

    # ================================================================ ÁREAS
    def areas(s):
        k = s.E['areas']; s.css('areas', k); A = s.M['assuntos']
        if not A: return ''
        h2 = s.M.get('assuntos_h2') or ('Como o escritório pode ajudar')
        if len(s.M['areas']) > 1:   # várias áreas: o resumo fala de todas, com os dados do cliente
            ns = [a.get('curto') or a['nome'] for a in s.M['areas']]
            lead_a = f'Atendimento em {", ".join(ns[:-1])} e {ns[-1]}, ' + (f'presencial em {s.cid} e on-line.' if s.cid else 'on-line em todo o Brasil.')
        else: lead_a = s.M['areas'][0]['lead'] if s.M['areas'] else ''
        cab = f'<div class="cab cab-l"><div>{s.olho(s.area_nome())}{s.titulo(h2)}</div><p class="lead">{esc(lead_a)}</p></div>'
        if k == 'a-cartoes':   # padrão: quadro alto com foto, número, resumo, os assuntos da área e botões
            it = ''.join(s.card_area(i, a) for i, a in enumerate(A))
            return f'<section class="sec a-cartoes"><div class="wrap">{cab}<div class="ac-grade ac-n{min(len(A), 6)}" data-car data-stg>{it}</div><div class="car-pts"></div></div></section>'
        if k == 'a-curva': s.css('a-galeria')   # os quadros usam o mesmo acabamento da galeria
        if k == 'a-curva':   # parede curva em 3D vista por dentro, presa à rolagem (no celular e no tablet vira carrossel)
            it = ''.join(f'<a class="acv-it cartao" style="--i:{i}" href="#/{esc(a["rota"] or "")}"><span class="foto">{img(a.get("foto") or s.foto_banco(i), "", "(max-width:1000px) 76vw, 30vw")}</span><span class="sobre-foto"><h3>{esc(a["t"])}</h3><span class="ag-d">{esc(a.get("d") or a.get("lead") or "")}</span><span class="ag-mais">Ver o assunto {ICO["seta"]}</span></span></a>' for i, a in enumerate(A))
            return f'<section class="sec a-curva" data-prog data-presa data-fx="3d" style="--n:{len(A)}"><div class="acv-pres"><div class="wrap">{cab}</div><div class="acv-cena"><div class="acv-anel" data-car data-cena3d>{it}</div></div><div class="car-pts"></div></div></section>'
        if k == 'a-galeria':
            it = ''.join(f'<a class="ag-it cartao" href="#/{esc(a["rota"] or "")}"><span class="foto">{img(a.get("foto") or s.foto_banco(i), "", "(max-width:860px) 80vw, 34vw")}</span><span class="sobre-foto"><span class="num">{i + 1:02d}</span><h3>{esc(a["t"])}</h3><span class="ag-d">{esc(a.get("d") or a.get("lead") or "")}</span><span class="ag-mais">Ver o assunto {ICO["seta"]}</span></span></a>' for i, a in enumerate(A))
            return f'<section class="sec a-galeria" data-hs><div class="ag-pres"><div class="wrap">{cab}</div><div class="ag-janela"><div class="hs-pista ag-pista" data-car>{it}</div></div><div class="car-pts"></div></div></section>'
        if k == 'a-mosaico':
            A = A[:8]   # 31/dez: no máximo 8 quadros com foto de uma vez (regra de 28/dez); os outros assuntos estão na página da área
            it = ''.join(f'<a class="am-it am-{i % 5} cartao" href="#/{esc(a["rota"] or "")}"><span class="foto">{img(a.get("foto") or s.foto_banco(i), "", "(max-width:860px) 82vw, 40vw")}</span><span class="sobre-foto"><h3>{esc(a["t"])}</h3><span class="am-d">{esc(a.get("d") or a.get("lead") or "")}</span></span></a>' for i, a in enumerate(A))
            return f'<section class="sec a-mosaico"><div class="wrap">{cab}<div class="am-grade am-n{min(len(A), 5)}" data-car data-stg>{it}</div><div class="car-pts"></div></div></section>'
        it = ''.join(f'<li data-img="{esc(un(a.get("foto") or s.foto_banco(i), 700))}"><a href="#/{esc(a["rota"] or "")}"><span class="num">{i + 1:02d}</span><span class="ai-t">{esc(a["t"])}</span><span class="ai-d">{esc(a.get("d") or a.get("lead") or "")}</span>{ICO["seta"]}</a></li>' for i, a in enumerate(A))
        return f'<section class="sec a-indice"><div class="wrap">{cab}<ol class="ai-lista" data-segue data-stg>{it}<figure class="segue" aria-hidden="true"><img alt="" src="{esc(un(A[0].get("foto") or s.foto_banco(0), 700))}" width="700" height="470" loading="lazy" decoding="async"></figure></ol></div></section>'

    def card_area(s, i, a):
        ar_ = next((x for x in s.M['areas'] if x['rota'] == a.get('rota')), None)
        ts = [x['t'] for x in (ar_ or {}).get('assuntos', []) if x.get('t') and x['t'].lower() != (a.get('t') or '').lower()][:4]
        ch = ''.join(f'<li>{esc(curto(t, 60))}</li>' for t in ts)
        rota = esc(a['rota'] or ''); t = esc(a['t']); msg = f"Olá! Vim pelo site e gostaria de falar sobre {a['t']}."
        return (f'<article class="ac-it cartao"><span class="foto">{img(a.get("foto") or s.foto_banco(i), "", "(max-width:860px) 85vw, 33vw")}</span>{s.cm_logo()}'
                f'<a class="ac-link" href="#/{rota}" aria-label="{t}"></a><span class="num ac-num" aria-hidden="true">{i + 1:02d}</span><span class="sobre-foto"><h3>{t}</h3>'
                f'<span class="ac-d">{esc(corta_frase(a.get("d") or a.get("lead") or "", 150))}</span>' + (f'<ul class="ac-chips">{ch}</ul>' if ch else '') +
                f'<span class="ac-bts"><a class="bt ac-ver" href="#/{rota}">Ver detalhes {ICO["seta"]}</a><a class="ac-wa" href="{esc(s.wa(msg))}" target="_blank" rel="noopener" aria-label="WhatsApp sobre {t}">{ICO["wa"]}</a></span></span></article>')

    # ================================================================ ETAPAS
    def etapas_novas(s, k, cab, itens, fs, alt=''):
        """os três formatos novos de etapas (28/dez/2026): sempre com foto ligada a cada etapa, número grande e movimento ao rolar"""
        s.css('etapas', 'e-novas', k); n = len(itens)
        if k == 'e-trilho':
            it = ''.join(f'<li class="etr-it cartao" style="--i:{i}"><span class="etr-n" aria-hidden="true">{i + 1:02d}</span><span class="foto etr-f" data-rev="clip">{img(fs[i], "", "(max-width:860px) 80vw, 22vw")}</span><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p></li>' for i, x in enumerate(itens))
            return f'<section class="sec e-trilho{alt}" data-prog data-fx="linha"><div class="wrap"><div class="cab ec-cab">{cab}</div><div class="etr-box"><span class="etr-fio" aria-hidden="true"><i></i></span><ol class="etr-l etr-n{min(n, 5)}" data-car>{it}</ol><div class="car-pts"></div></div></div></section>'
        if k == 'e-zigue':
            it = ''.join(f'<li class="ezg-it" style="--i:{i}"><span class="foto ezg-f cartao" data-rev="vira">{img(fs[i], "", "(max-width:860px) 85vw, 42vw")}<span class="ezg-n" aria-hidden="true">{i + 1:02d}</span></span><div class="ezg-t" data-rev><span class="olho">Etapa {i + 1} de {n}</span><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p>'
                         + (f'<ul class="ezg-ch">{"".join(f"<li>{esc(t)}</li>" for t in x["lis"][:3])}</ul>' if x.get('lis') else '') + '</div></li>' for i, x in enumerate(itens))
            return f'<section class="sec e-zigue{alt}" data-fx="3d"><div class="wrap"><div class="cab ec-cab">{cab}</div><ol class="ezg-l" data-car>{it}</ol><div class="car-pts"></div></div></section>'
        if k == 'e-vira':   # etapas que viram (lote 7): presa à rolagem no computador, cada quadro vira em 3D na sua vez; foto e número na frente, texto no verso
            it = ''.join(f'<li class="evr-it" style="--i:{i}"><div class="evr-c"><div class="evr-f"><span class="foto">{img(fs[i], "", "(max-width:860px) 80vw, 24vw")}</span><span class="evr-n" aria-hidden="true">{i + 1:02d}</span><span class="evr-e" aria-hidden="true">Etapa {i + 1} de {n}</span></div>'
                         f'<div class="evr-v"><span class="evr-k" aria-hidden="true">{i + 1:02d}</span><h3>{esc(x["t"])}</h3><p>{esc(corta_frase(x["d"], 150))}</p></div></div></li>' for i, x in enumerate(itens))
            return f'<section class="sec e-vira{alt}" data-prog data-presa data-fx="3d" style="--n:{n}"><div class="evr-pres"><div class="wrap"><div class="cab ec-cab">{cab}</div><ol class="evr-l evr-n{n}" data-car>{it}</ol><div class="car-pts"></div></div></div></section>'
        fotos = ''.join(f'<span class="foto epc-f" data-k="{i}">{img(fs[i], "", "(max-width:860px) 85vw, 44vw")}</span>' for i in range(n))
        it = ''.join(f'<li class="epc-it" data-e="{i + 1:02d}" data-k="{i}"><span class="epc-n" aria-hidden="true">{i + 1:02d}</span><div><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p></div><span class="foto epc-fm">{img(fs[i], "", "85vw")}</span></li>' for i, x in enumerate(itens))
        return (f'<section class="sec e-palco{alt}" data-etapas data-at="0" data-fx="palco"><div class="wrap"><div class="cab ec-cab">{cab}</div><div class="epc-g"><div class="epc-fixo"><div class="epc-quadro cartao">{fotos}<span class="et-n epc-num" aria-hidden="true">01</span></div></div>'
                f'<ol class="epc-l" data-car>{it}</ol><div class="car-pts"></div></div></div></section>')
    def etapas(s):
        k = s.E['etapas']; s.css('etapas', k); e = s.M.get('etapas')
        if not e or not e.get('itens'): return ''
        cab = f'{s.olho(e.get("olho") or "Como funciona")}{s.titulo(e["h2"])}<p class="lead">{esc(e.get("sub") or "")}</p>'
        if k == 'e-vira' and not (3 <= len(e['itens']) <= 4): k = 'e-palco'; s.css('e-palco')
        if k == 'e-tunel':   # LOTE 3D 2 (29/dez/2026): corredor de quadros em profundidade; a rolagem leva a pessoa por dentro dele, um quadro por vez
            fs = etapas_com_foto(s.M); its = e['itens']
            if fs and 3 <= len(its) <= 6 and len(fs) >= len(its):
                it = ''.join(f'<li class="etn-it cartao" style="--i:{i}"><span class="foto">{img(fs[i], "", "(max-width:1000px) 80vw, 46vw")}</span><span class="etn-n" aria-hidden="true">{i + 1:02d}</span><span class="sobre-foto"><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p></span></li>' for i, x in enumerate(its))
                return f'<section class="sec e-tunel" data-prog data-presa data-fx="3d" style="--n:{len(its)}"><div class="etn-pres"><div class="wrap"><div class="cab ec-cab">{cab}</div></div><div class="etn-cena"><ol class="etn-fila" data-car data-cena3d>{it}</ol></div><div class="car-pts"></div></div></section>'
            k = 'e-palco'; s.css('e-palco')
        if k in ('e-trilho', 'e-zigue', 'e-palco', 'e-vira'):
            fs = etapas_com_foto(s.M)
            if fs: return s.etapas_novas(k, cab, e['itens'], fs)
            k = 'e-presas'; s.css('e-presas')
        if k == 'e-cartoes': k = 'e-presas'; s.css('e-presas')   # cartões de ícone reprovados: sem foto para as etapas, entra o formato preso à rolagem
        if k == 'e-cartoes':   # padrão: cartões numerados com ícone, numa faixa da cor da logo
            ics = ['wa', 'video', 'doc', 'check', 'relogio', 'pino']
            it = ''.join(f'<li class="ec-it" style="--i:{i}"><span class="ec-ic">{ICO[ics[i % len(ics)]]}</span><span class="num">{i + 1:02d}</span><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p></li>' for i, x in enumerate(e['itens']))
            return f'<section class="sec e-cartoes"><div class="wrap"><div class="cab ec-cab">{cab}</div><ol class="ec-lista ec-n{min(len(e["itens"]), 6)}" data-car data-stg>{it}</ol><div class="car-pts"></div></div></section>'
        if k == 'e-fotos':   # cada etapa num quadro com foto ligada a ela (banco de fotos já vistas) e o texto por cima
            fs = etapas_com_foto(s.M)
            if fs:
                s.css('e-fotos')
                it = ''.join(f'<li class="ef-it cartao" style="--i:{i}"><span class="foto">{img(fs[i], "", "(max-width:860px) 80vw, 25vw")}</span>{s.cm_logo()}<span class="ef-n" aria-hidden="true">{i + 1:02d}</span><span class="sobre-foto"><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p></span></li>' for i, x in enumerate(e['itens']))
                return f'<section class="sec e-fotos"><div class="wrap"><div class="cab ec-cab">{cab}</div><ol class="ef-lista ec-n{min(len(e["itens"]), 6)}" data-car data-stg>{it}</ol><div class="car-pts"></div></div></section>'
            k = 'e-presas'; s.css('e-presas')
        if k == 'e-presas':
            it = ''.join(f'<li data-e=""{i + 1:02d}"><span class="num">{i + 1:02d}</span><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p>' + (f'<div class="ep-tags">{"".join(f"<span class=chip>{esc(t)}</span>" for t in x["lis"][:4])}</div>' if x.get('lis') else '') + '</li>' for i, x in enumerate(e['itens']))
            return f'<section class="sec e-presas alt" data-etapas><div class="wrap ep-grade"><div class="ep-fixo"><div class="ep-cola">{cab}<div class="et-n" aria-hidden="true">01</div></div></div><ol class="ep-lista">{it}</ol></div></section>'
        if k == 'e-linha':
            it = ''.join(f'<li data-rev style="--i:{i}"><span class="el-pt" aria-hidden="true"></span><span class="num">{i + 1:02d}</span><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p></li>' for i, x in enumerate(e['itens']))
            return f'<section class="sec e-linha" data-prog><div class="wrap"><div class="cab">{cab}</div><ol class="el-lista el-n{len(e["itens"])}"><span class="el-fio" aria-hidden="true"></span>{it}</ol></div></section>'
        it = ''.join(f'<li class="epi" style="--k:{i}"><div class="epi-in"><span class="num">{i + 1:02d}</span><div><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p></div></div></li>' for i, x in enumerate(e['itens']))
        return f'<section class="sec e-pilha alt"><div class="wrap epi-grade"><div class="epi-cab"><div class="ep-cola">{cab}</div></div><ol class="epi-lista">{it}</ol></div></section>'

    # ================================================================ QUEM ATENDE
    def quem_txt(s):
        q = next((b for p in s.M['paginas'] if p['tipo'] == 'o-escritorio' for b in p['blocos'] if b['k'] == 'quem'), None)
        ps = q['ps'] if q else [f"{s.c.get('pessoa') or s.c['nome']} atende em {s.local()}."]
        h2 = q['h2'] if q else f"{s.c.get('pessoa') or s.c['nome']}"
        return h2, ps
    def prof(s):
        """31/dez: a frase que o cliente escreveu no formulário aparece SEMPRE em Quem atende, seja qual for a peça (a conferência do pedido cobra)"""
        h = s._prof(); fr = s.c.get('frase')
        if fr and esc(fr) not in h and '</h2>' in h:
            s.css('p-perfil'); h = h.replace('</h2>', f'</h2><blockquote class="pp-cit" data-rev><p>{esc(fr)}</p><cite>{esc(s.c.get("pessoa") or s.c["nome"])}</cite></blockquote>', 1)
        so = ' '.join(str(s.c.get('sobre') or '').split())   # 31/dez: a história que o cliente escreveu aparece sempre (no site enxuto não há página do escritório e ela sumia)
        if so and '</h2>' in h:
            _n = lambda x: re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', x.lower()).encode('ascii', 'ignore').decode())
            if _n(so)[:30] not in _n(re.sub(r'<[^>]+>', ' ', H.unescape(h))):
                h = h.replace('</h2>', f'</h2><p class="qm-hist" data-rev>{esc(so)}</p>', 1)
        return h
    def _prof(s):
        k = s.E['prof']; c = s.c; h2, ps = s.quem_txt()
        if c.get('frase') and k not in ('p-perfil', 'p-frase', 'p-vira', 'p-cartao'): k = 'p-perfil' if s.retratos else 'p-frase'   # a peça 3D fica (a frase aparece na página do escritório)   # 31/dez: a frase que o cliente escreveu no formulário aparece sempre, na peça feita para ela
        s.css('prof', k, 'p-retrato-form')
        selos = [x for x in (c.get('oab'), s.local() if s.cid else 'On-line em todo o Brasil', c.get('horario')) if x]
        selo_html = ''.join(f'<li><span>{esc(x)}</span></li>' for x in selos)
        foto = s.retrato(min(1, len(s.retratos) - 1), 'pf-ret') if s.retratos else f'<div class="pf-mono">{s.marca(True)}</div>'
        if not s.retratos:
            s.css('interna', 'p-manifesto')
            ano = f'<p class="qm-ano"><b>{int(c["desde"])}</b><span>ano em que começou a advogar</span></p>' if str(c.get('desde') or '').isdigit() else f'<div class="qm-marca" aria-hidden="true">{s.marca(True)}</div>'
            form = [re.split(r'\s+[–-]\s+', x)[0] for x in (c.get('formacao') or [])][:4]
            fl = ('<p class="olho">Formação</p><ul class="fm-lista">' + ''.join(f'<li>{esc(x)}</li>' for x in form) + '</ul>') if form else ''
            quem = (f'<p class="qm-nome">{esc(c["pessoa"])}' + (f'<small>{esc(c["oab"])}</small>' if c.get('oab') else '') + '</p>') if c.get('pessoa') else ''
            bts = f'<div class="bts" data-rev>{s.bt_wa("Marcar uma conversa")}' + ('<a class="bt bt-l" href="#/o-escritorio">Conhecer o escritório</a>' if any(p['rota'] == 'o-escritorio' for p in s.M['paginas']) else '') + '</div>'
            if k == 'p-cartao' and (form or str(c.get('desde') or '').isdigit()):   # cartão de visita em 3D: frente com a logo, verso com desde quando advoga e a formação
                s.css('p-vira', 'p-cartao'); nome = c.get('pessoa') or c['nome']
                frente = (f'<div class="pvr-f pct-f"><div class="pct-m" aria-hidden="true">{s.marca(True)}</div><b>{esc(nome)}</b>' + (f'<span class="pvr-o">{esc(c["oab"])}</span>' if c.get('oab') else '')
                          + f'<small>{esc(s.local() if s.cid else "Atendimento on-line")}</small></div>')
                des = f'<p class="pct-ano"><b>{int(c["desde"])}</b><span>ano em que começou a advogar</span></p>' if str(c.get('desde') or '').isdigit() else ''
                verso = f'<div class="pvr-v pct-v">{des}' + ('<ul>' + ''.join(f'<li>{ICO["check"]}<span>{esc(curto(x, 62))}</span></li>' for x in form[:3]) + '</ul>' if form else '') + '</div>'
                return (f'<section class="sec qm qm-home p-cartao alt" data-fx="3d"><div class="wrap qm-g"><div>{s.olho("Quem atende")}{s.titulo(h2)}<div class="qm-txt" data-rev>{"".join(f"<p>{esc(p)}</p>" for p in ps[:2])}</div>'
                        f'<ul class="pm-selos" data-stg>{selo_html}</ul>{bts}</div><figure class="pvr pct" data-prog><div class="pvr-g"><div class="pvr-c" data-vira data-cena3d>{frente}{verso}</div></div>'
                        f'<button type="button" class="pvr-bt" data-vira-bt data-t="Virar o cartão" aria-pressed="false">{ICO["seta"]}<span>Virar o cartão</span></button></figure></div></section>')
            if k == 'p-frase':   # a frase do escritório em letra grande, acendendo palavra por palavra, e uma foto de escritório em arco (nunca foto de pessoa)
                s.css('p-manifesto', 'p-frase'); fe = s.foto_da_pagina('o-escritorio') or s.foto_banco(2)
                det = ' · '.join(x for x in ((f'Advoga desde {int(c["desde"])}' if str(c.get('desde') or '').isdigit() else ''), c.get('oab') or '') if x)
                leg = f'<figcaption class="pfr-l"><b>{esc(c.get("pessoa") or c["nome"])}</b>' + (f'<span>{esc(det)}</span>' if det else '') + '</figcaption>'
                return (f'<section class="sec qm qm-home p-frase alt"><div class="wrap pfr-g"><div class="pfr-t">{s.olho("Quem atende")}<p class="pm-frase" data-hl>{esc(c.get("frase") or enxuto(ps[0], 38))}</p>'
                        f'{"".join(f"<p class=mudo data-rev>{esc(p)}</p>" for p in (ps[:1] if c.get("frase") else ps[1:2]))}<ul class="pm-selos" data-stg>{selo_html}</ul>{bts}</div>'
                        f'<figure class="pfr-f" data-rev="vira"><span class="pfr-aro" aria-hidden="true"></span><span class="foto">{img(fe, "", "(max-width:860px) 80vw, 34vw")}</span>{leg}</figure></div></section>')
            return (f'<section class="sec qm qm-home alt"><div class="wrap qm-g"><div>{s.olho("Quem atende")}{s.titulo(h2)}<div class="qm-txt" data-rev>{"".join(f"<p>{esc(p)}</p>" for p in ps[:2])}</div>'
                    f'<ul class="pm-selos" data-stg>{selo_html}</ul>{bts}</div><aside class="qm-painel" data-rev>{ano}{quem}{fl}</aside></div></section>')
        if k == 'p-manifesto':
            return (f'<section class="sec p-manifesto"><div class="wrap pm-grade"><figure class="pm-fig" data-rev="{"" if s.retratos else "clip"}">{foto}</figure><div class="pm-txt">{s.olho("Quem atende")}'
                    f'<p class="pm-frase" data-hl>{esc(ps[0])}</p>{"".join(f"<p class=mudo data-rev>{esc(p)}</p>" for p in ps[1:2])}<ul class="pm-selos" data-stg>{selo_html}</ul><div class="bts" data-rev><a class="bt bt-l" href="#/o-escritorio">Conhecer o escritório</a></div></div></div></section>')
        if k == 'p-carta':
            ass = esc(c.get('pessoa') or c['nome'])
            return (f'<section class="sec p-carta alt"><div class="wrap pc-in"><div class="pc-papel" data-rev>{s.olho("Uma palavra de quem atende")}{s.titulo(h2, "h2", "pc-h")}'
                    f'{"".join(f"<p>{esc(p)}</p>" for p in ps[:3])}<div class="pc-ass"><div class="pc-mini">{foto}</div><div><b class="pc-nome">{ass}</b><span>{esc(" · ".join(selos[:2]))}</span></div></div></div></div></section>')
        if k == 'p-vira':   # cartão do advogado que vira em 3D (lote 7): retrato na frente; no verso, logo, OAB e formação
            s.css('p-retrato', 'p-vira'); nome = c.get('pessoa') or c['nome']
            form = [re.split(r'\s+[–-]\s+', x)[0] for x in (c.get('formacao') or [])][:4] or selos[1:]
            form = [curto(x, 78) for x in form]   # o verso do cartão tem tamanho fixo: linha comprida demais era cortada no celular
            verso = (f'<div class="pvr-v"><div class="pvr-m" aria-hidden="true">{s.marca(True)}</div><b>{esc(nome)}</b>' + (f'<span class="pvr-o">{esc(c["oab"])}</span>' if c.get('oab') else '')
                     + ('<ul>' + ''.join(f'<li>{ICO["check"]}<span>{esc(x)}</span></li>' for x in form) + '</ul>' if form else '') + '</div>')
            bts = f'<div class="bts" data-rev>{s.bt_wa("Marcar uma conversa")}' + ('<a class="bt bt-l" href="#/o-escritorio">Conhecer o escritório</a>' if any(p['rota'] == 'o-escritorio' for p in s.M['paginas']) else '') + '</div>'
            desde = f'<ul class="pm-selos"><li><span>Advoga desde {int(c["desde"])}</span></li></ul>' if c.get('desde') else ''
            return (f'<section class="sec p-retrato p-vira" data-fx="3d"><div class="wrap pr-grade"><figure class="pr-fig pvr"><div class="pvr-g" data-rev><div class="pvr-c" data-vira data-cena3d><div class="pvr-f">{foto}</div>{verso}</div></div>'
                    f'<button type="button" class="pvr-bt" data-vira-bt data-t="Virar o cartão" aria-pressed="false">{ICO["seta"]}<span>Virar o cartão</span></button></figure>'
                    f'<div class="pr-txt">{s.olho("Quem atende")}{s.titulo(h2)}{"".join(f"<p class=mudo data-rev>{esc(p)}</p>" for p in ps[:2])}{desde}{bts}</div></div></section>')
        if k == 'p-perfil':   # retrato à direita, a frase do próprio cliente em destaque (do formulário, primeira pessoa), formação e botões
            s.css('p-retrato', 'p-perfil')
            frase = c.get('frase') or (next((x for x in ps if re.search(r'\b(privilegio|atuo|acredito|meu|minha|busco|trabalho|ofereço|eu)\b', x, re.I)), None) if c.get('sobre') else None)
            resto = [x for x in ps if x != frase][:2 if frase else 2]
            form = [re.split(r'\s+[–-]\s+', x)[0] for x in (c.get('formacao') or [])][:4]
            lista = (f'<div class="pr-form"><p class="olho">Formação</p><ul>' + ''.join(f'<li>{ICO["check"]}<span>{esc(x)}</span></li>' for x in form) + '</ul></div>') if form else ''
            cit = f'<blockquote class="pp-cit" data-rev><p>{esc(frase)}</p><cite>{esc(c.get("pessoa") or c["nome"])}</cite></blockquote>' if frase else ''
            bts = f'<div class="bts" data-rev>{s.bt_wa("Marcar uma conversa")}' + ('<a class="bt bt-l" href="#/o-escritorio">Conhecer o escritório</a>' if any(p['rota'] == 'o-escritorio' for p in s.M['paginas']) else '') + '</div>'
            desde = f'<ul class="pm-selos"><li><span>Advoga desde {int(c["desde"])}</span></li></ul>' if c.get('desde') else ''
            return (f'<section class="sec p-retrato p-perfil"><div class="wrap pr-grade"><div class="pr-txt">{s.olho("Quem atende")}{s.titulo(h2)}{cit}{"".join(f"<p class=mudo data-rev>{esc(p)}</p>" for p in resto)}{lista}{desde}{bts}</div>'
                    f'<figure class="pr-fig" data-rev>{foto}<figcaption class="pr-leg"><b>{esc(c.get("pessoa") or c["nome"])}</b><span>{esc(" · ".join(selos[:2]))}</span></figcaption></figure></div></section>')
        # p-retrato (padrão do "Sobre o advogado"): foto grande do cliente, texto curto, formação que ele informou e botões
        form = [re.split(r'\s+[–-]\s+', x)[0] for x in (c.get('formacao') or [])][:4]
        lista = (f'<div class="pr-form"><p class="olho">Formação</p><ul>' + ''.join(f'<li>{ICO["check"]}<span>{esc(x)}</span></li>' for x in form) + '</ul></div>') if form else \
                ('<ol class="pr-comp" data-stg>' + ''.join(f'<li><span class="num">{i + 1:02d}</span><b>{esc(x["t"])}</b></li>' for i, x in enumerate((s.M.get('etapas') or {}).get('itens', [])[:4])) + '</ol>')
        desde = f'<li><span>Advoga desde {int(c["desde"])}</span></li>' if c.get('desde') else ''
        bts = f'<div class="bts" data-rev>{s.bt_wa("Marcar uma conversa")}' + ('<a class="bt bt-l" href="#/o-escritorio">Conhecer o escritório</a>' if any(p['rota'] == 'o-escritorio' for p in s.M['paginas']) else '') + '</div>'
        dagua = f'<div class="sec-dagua" aria-hidden="true"><i style="background-image:url({(s.mono_es or s.mono)[0]})"></i></div>' if (s.claro and s.mono) else ''
        return (f'<section class="sec p-retrato">{dagua}<div class="wrap pr-grade"><figure class="pr-fig" data-rev>{foto}<figcaption class="pr-leg"><b>{esc(c.get("pessoa") or c["nome"])}</b><span>{esc(" · ".join(selos[:2]))}</span></figcaption></figure>'
                f'<div class="pr-txt">{s.olho("Quem atende")}{s.titulo(h2)}{"".join(f"<p class=mudo data-rev>{esc(p)}</p>" for p in ps[:2])}{lista}' + (f'<ul class="pm-selos">{desde}</ul>' if desde else '') + f'{bts}</div></div></section>')

    # ================================================================ ONDE / ON-LINE
    def onde(s):
        k = s.E['onde']; s.css('onde', k); c = s.c; o = s.M.get('online') or {'olho': 'Onde atende', 'h2': 'Presencial e on-line', 'paineis': []}
        cab = f'{s.olho(o.get("olho") or "Onde atende")}{s.titulo(o["h2"])}'
        pans = o.get('paineis') or []
        on = next((p for p in pans if 'on-line' in p['t'].lower() or 'online' in p['t'].lower()), pans[0] if pans else {'t': 'Atendimento on-line', 'd': ''})
        cidades = s.M['cidades']
        if k == 'o-mapa': return s.mapa_sec(o.get('olho') or 'Onde atende', o['h2'], None, on)
        if k == 'o-vitrine': s.css('o-mapa'); return s.mapa_sec(o.get('olho') or 'Onde atende', o['h2'], None, on, vitrine=True)
        if k == 'o-radar':
            pts = []; base = geo(s.cid, c['uf']) if s.cid else None
            if base:
                lista = []
                for nm in [s.cid] + list(c.get('cidades') or []):
                    g = geo(nm, c['uf'])
                    if g: lista.append((nm, g))
                mx = max([abs(g[0] - base[0]) for _, g in lista] + [abs(g[1] - base[1]) for _, g in lista] + [.15])
                rota = {x['nome']: x['rota'] for x in cidades}
                for i, (nm, (la, lo)) in enumerate(lista):
                    x = min(88, max(12, 50 + (lo - base[1]) / mx * 38)); y = min(90, max(10, 50 - (la - base[0]) / mx * 38))
                    lab = esc(nm); r = rota.get(nm)
                    pts.append(f'<a class="or-pt{" or-sede" if i == 0 else ""}" style="left:{x:.1f}%;top:{y:.1f}%;--i:{i}" href="#/{esc(r)}"><i></i><span>{lab}</span></a>' if r else f'<span class="or-pt{" or-sede" if i == 0 else ""}" style="left:{x:.1f}%;top:{y:.1f}%;--i:{i}"><i></i><span>{lab}</span></span>')
            radar = f'<div class="or-radar" role="group" aria-label="Cidades atendidas"><span class="or-anel" aria-hidden="true"></span><span class="or-anel" aria-hidden="true"></span><span class="or-anel" aria-hidden="true"></span><span class="or-varre" aria-hidden="true"></span>{"".join(pts)}</div>'   # os pontos são links: o radar não pode ficar escondido do leitor de tela
            lis = ''.join(f'<li><a href="#/{esc(x["rota"])}">{esc(x["nome"])}{ICO["seta"]}</a></li>' for x in cidades[:8])
            end = f'<p class="or-end">{ICO["pino"]}<span>{esc(c.get("rua") or "")} · {esc(c.get("bairro") or "")} · {esc(s.local())}</span></p>' if c.get('rua') else ''
            return (f'<section class="sec o-radar alt"><div class="wrap or-grade"><div class="or-txt">{cab}{end}<ul class="or-cid" data-stg>{lis}</ul><div class="or-on"><b>{ICO["video"]}{esc(on["t"])}</b><p class="mudo">{esc(on["d"])}</p></div>'
                    f'<div class="bts">{s.bt_wa("Combinar o atendimento")}<a class="bt bt-t" href="{esc(c["maps"])}" target="_blank" rel="noopener">Ver no mapa {ICO["seta"]}</a></div></div>{radar}</div></section>')
        pres = next((p for p in pans if p is not on), {'t': f'Presencial em {s.cid}' if s.cid else 'Com hora marcada', 'd': c.get('horario') or ''})
        f1 = s.foto_da_pagina('o-escritorio') or s.foto_banco(2); f2 = s.foto_da_pagina('contato') or s.foto_banco(3)   # painel presencial: documentos; on-line: telefone
        return (f'<section class="sec o-paineis"><div class="wrap"><div class="cab">{cab}</div><div class="op-grade" data-stg>'
                f'<article class="op-p"><span class="foto">{img(f1, "", "(max-width:860px) 100vw, 50vw")}</span><div class="op-in">{ICO["pino"]}<h3>{esc(pres["t"])}</h3><p>{esc(pres["d"])}</p>' + (f'<a class="bt bt-t" href="{esc(c["maps"])}" target="_blank" rel="noopener">Ver no mapa {ICO["seta"]}</a>' if c.get('rua') else '') + '</div></article>'
                f'<article class="op-p"><span class="foto">{img(f2, "", "(max-width:860px) 100vw, 50vw")}</span><div class="op-in">{ICO["video"]}<h3>{esc(on["t"])}</h3><p>{esc(on["d"])}</p>{s.bt_wa("Marcar on-line", cls="bt bt-t")}</div></article></div>'
                + (f'<ul class="op-cid">{"".join(f"<li><a class=chip href=#/{esc(x[chr(114)+chr(111)+chr(116)+chr(97)])}>{esc(x[chr(110)+chr(111)+chr(109)+chr(101)])}</a></li>" for x in cidades)}</ul>' if cidades else '') + '</div></section>')

    def mapa_sec(s, olho, h2, p1=None, on=None, vitrine=False):
        """padrão: cartão com endereço, horário e botões; ao lado, o mapa (o Google Maps só carrega quando a pessoa toca)"""
        c = s.c; cidades = s.M['cidades']
        if on is None:
            pans = (s.M.get('online') or {}).get('paineis') or []
            on = next((p for p in pans if 'on-line' in p['t'].lower() or 'online' in p['t'].lower()), {'t': 'Atendimento on-line'})
        repete = p1 and any(x and x.lower() in p1.lower() for x in (c.get('cep'), c.get('bairro'), (c.get('rua') or '')[:18]))
        cab = f'{s.olho(olho)}{s.titulo(h2)}' + (f'<p class="mudo om-p">{esc(p1)}</p>' if p1 and len(p1) < 260 and not repete else '')
        end_txt = ', '.join(x for x in (c.get('rua'), c.get('bairro'), s.local(), c.get('cep')) if x)
        q = urllib.parse.quote(end_txt, safe='')
        emb = f'https://maps.google.com/maps?q={q}&z=16&output=embed'
        waze = f'https://waze.com/ul?q={q}&navigate=yes'
        linhas = [f'<p class="om-l om-end">{ICO["pino"]}<span><b>{esc(c.get("rua") or "")}</b><br>{esc(", ".join(x for x in (c.get("bairro"), s.local()) if x))}' + (f'<br>CEP {esc(c["cep"])}' if c.get('cep') else '') + '</span></p>']
        at_ = c.get('atendimento') or {}   # 31/dez: o que o cliente marcou no formulário (estacionamento, acessibilidade, só com agendamento)
        fac_ = [t for k_, t in (('estacionamento', 'Estacionamento'), ('acessibilidade', 'Entrada com acessibilidade'), ('agendamento', 'Atendimento com horário marcado')) if at_.get(k_)]
        if fac_: linhas.append(f'<p class="om-l om-fac">{ICO["check"]}<span>{esc(" · ".join(fac_))}</span></p>')
        if c.get('horario'): linhas.append(f'<p class="om-l">{ICO["relogio"]}<span>{esc(c["horario"])}</span></p>')
        linhas.append(f'<p class="om-l">{ICO["video"]}<span>{esc(on["t"])}</span></p>')
        card = (f'<div class="om-card">{"".join(linhas)}<div class="om-bts"><a class="bt bt-l" href="{esc(c["maps"])}" target="_blank" rel="noopener">Google Maps</a>'
                f'<a class="bt bt-l" href="{esc(waze)}" target="_blank" rel="noopener">Waze</a>{s.bt_wa("Combinar a visita", cls="bt")}</div>' + s.bt_avaliacoes() + '</div>')
        cids = ('<ul class="op-cid">' + ''.join(f'<li><a class="chip" href="#/{esc(x["rota"])}">{esc(x["nome"])}</a></li>' for x in cidades) + '</ul>') if len(cidades) > 1 else ''
        mapa = (f'<div class="om-mapa" data-mapa="{esc(emb)}" data-mapa-t="Mapa: {esc(end_txt)}">{mapa_svg(c.get("cep") or c["nome"])}'
                f'<span class="om-pino" aria-hidden="true">{ICO["pino"]}</span><span class="om-sel"><b>{esc(c["nome"])}</b><span>{esc(c.get("bairro") or s.local())}</span></span>'
                f'<button type="button" class="bt om-abrir">{ICO["pino"]}Ver o mapa aqui</button></div>')
        if vitrine:   # 29/dez: o mapa em faixa larga, que chega deitado e se levanta em 3D, com o cartão do endereço por cima
            return f'<section class="sec o-mapa o-vitrine" data-fx="3d"><div class="wrap"><div class="cab">{cab}</div><div class="ovt" data-prog data-cena3d>{mapa}<div class="ovt-c" data-rev>{card}</div></div>{cids}</div></section>'
        return f'<section class="sec o-mapa"><div class="wrap om-grade"><div class="om-txt">{cab}{card}{cids}</div>{mapa}</div></section>'

    # ================================================================ ARTIGOS / PERGUNTAS / CHAMADA
    def artigos(s, lista=None, h2='Para ler antes da conversa', olho='Conteúdos'):
        A = lista if lista is not None else s.M['artigos']
        if not A: return ''
        k = 'ar-cartoes'; s.css('art', k)   # sempre quadros com foto (a lista só de texto foi reprovada)
        cab = f'<div class="cab">{s.olho(olho)}{s.titulo(h2)}</div>'
        rot = lambda a: 'Artigo' if (a.get('area') or '').lower() in h2.lower() or not a.get('area') else a['area']
        if k == 'ar-cartoes':
            it = ''.join(f'<a class="arc cartao{" arc-dest" if i == 0 else " arc-mini"}" href="#/{esc(a["rota"])}"><span class="foto">{img(a.get("foto") or s.foto_banco(i), "", "(max-width:860px) 85vw, 33vw")}</span><span class="sobre-foto"><span class="arc-a">{esc(rot(a))}</span><h3>{esc(a["t"])}</h3><span class="arc-r">{esc(a.get("resumo") or "")}</span><span class="arc-ir">Ler o artigo {ICO["seta"]}</span></span></a>' for i, a in enumerate(A[:4 if lista is None else 5]))
            return f'<section class="sec ar-cartoes"><div class="wrap">{cab}<div class="arc-grade arc-n{min(len(A), 4 if lista is None else 5)}" data-car data-stg>{it}</div><div class="car-pts"></div></div></section>'
        it = ''.join(f'<li><a href="#/{esc(a["rota"])}"><span class="arl-a">{esc(rot(a))}</span><span class="arl-t">{esc(a["t"])}</span><span class="arl-r mudo">{esc(a.get("resumo") or "")}</span>{ICO["seta"]}</a></li>' for a in A[:8])
        return f'<section class="sec ar-lista"><div class="wrap arl-grade">{cab}<ol class="arl" data-car data-stg>{it}</ol><div class="car-pts"></div></div></section>'   # no celular, carrossel (a lista empilhada tinha 800 px)
    def faq(s, qs=None, h2='Perguntas que chegam ao escritório', olho='Dúvidas', mais=True):
        Q = qs if qs is not None else s.M['faq']
        _v = set(); Q = [q for q in (Q or []) if not (re.sub(r'\W+', ' ', q['q'].lower()).strip() in _v or _v.add(re.sub(r'\W+', ' ', q['q'].lower()).strip()))]   # pergunta repetida sai
        if not Q: return ''
        k = s.E['faq']; s.css('faq', k)
        it = ''.join(f'<details class="fq"><summary><span>{esc(q["q"])}</span><i aria-hidden="true">{ICO["mais"]}</i></summary><div class="fq-r texto">{q["a"]}</div></details>' for q in Q[:10])
        link = '<a class="bt bt-t" href="#/perguntas-frequentes">Todas as perguntas ' + ICO['seta'] + '</a>' if mais and any(p['rota'] == 'perguntas-frequentes' for p in s.M['paginas']) else ''
        if k == 'f-lado':
            return f'<section class="sec f-lado alt"><div class="wrap fl-grade"><div class="fl-cab"><div class="ep-cola">{s.olho(olho)}{s.titulo(h2)}{link}</div></div><div class="fq-lista">{it}</div><button type="button" class="bt bt-l fq-mais-bt">Ver mais perguntas</button></div></section>'
        return f'<section class="sec f-centro"><div class="wrap estreito fc-in"><div class="cab fc-cab">{s.olho(olho)}{s.titulo(h2)}</div><div class="fq-lista">{it}</div><button type="button" class="bt bt-l fq-mais-bt">Ver mais perguntas</button><div class="fc-mais">{link}</div></div></section>'
    def chamada(s, ch=None, wa=None):
        k = s.E['cham']; s.css('cham', k); ch = ch or s.M.get('chamada') or {'olho': 'Atendimento', 'h2': f'Fale com o escritório', 'p': ''}
        p = ch.get('p') or ((ch.get('ps') or [''])[0])
        txt = f'{s.olho(ch.get("olho") or "Atendimento")}{s.titulo(ch["h2"], "h2", "", " data-split=palavra")}<p class="lead">{esc(p)}</p><div class="bts">{s.bt_wa("Falar no WhatsApp", wa, mag=True)}<a class="bt bt-l" href="tel:+55{s.c["tel"]}">{ICO["tel"]}{esc(s.c["tel_fmt"])}</a></div>'
        if k == 'ch-camera' and not getattr(s, '_na_home', False): k = 'ch-foto'; s.css('ch-foto')   # a câmera que entra na foto é o fecho da página inicial; nas outras páginas a chamada é sobre foto
        if k == 'ch-portas': s.css('ch-foto')
        if k in ('ch-foto', 'ch-camera', 'ch-portas'):
            try: fpc = json.load(open(f'{SK}/etapa1/dados/fotos-por-pagina.json', encoding='utf-8')).get('contato') or []
            except Exception: fpc = []
            usadas = {x.get('foto') for x in s.M['situacoes'] + s.M['assuntos']}
            livres = [x for x in fpc if x not in usadas]   # chamada para falar com o escritório: foto de contato já vista, que os quadros não usam
            sem = int(hashlib.md5(str(s.c.get('tel') or s.c['nome']).encode()).hexdigest(), 16)   # 29/dez: a foto muda de um cliente para o outro (era sempre a primeira da lista, o mesmo celular em todo site)
            fch = (livres[sem % len(livres)] if livres else None) or s.foto_banco(1)
            if k == 'ch-portas':
                return (f'<section class="ch-foto ch-portas" data-prog data-fx="3d"><div class="chf-fundo" aria-hidden="true" data-px="-.08">{img(fch, "", "100vw")}</div>'
                        f'<div class="chp-p" aria-hidden="true" data-cena3d><i></i><i></i></div><div class="wrap chf-in">{txt}</div></section>')
            if k == 'ch-camera':
                return (f'<section class="ch-camera" data-prog data-presa data-fx="3d"><div class="chc-pres"><div class="chc-foto" aria-hidden="true" data-rev>{img(fch, "", "100vw")}</div>'
                        f'<div class="chc-aros" aria-hidden="true"><i style="--j:0"></i><i style="--j:1"></i><i style="--j:2"></i></div><div class="wrap chc-in">{txt}</div><span class="chc-dica" aria-hidden="true">Continue rolando</span></div></section>')
            return f'<section class="ch-foto"><div class="chf-fundo" aria-hidden="true" data-px="-.08">{img(fch, "", "100vw")}</div><div class="wrap chf-in">{txt}</div></section>'
        if k == 'ch-iris':
            return f'<section class="ch-iris" data-prog><div class="chi-disco"><div class="wrap chi-in">{txt}</div></div></section>'
        return f'<section class="sec ch-gigante"><div class="wrap chg-in">{txt}</div></section>'

    # ================================================================ PÁGINA INICIAL
    def home(s):
        h = s.M['home']; c = s.c
        ordem = ['capa', 'sit', 'areas', 'etapas', 'prof', 'onde', 'art', 'cham']   # 28/dez: perguntas frequentes fora da página inicial (vão para Contato e para a página de perguntas)
        if s.D['mov'] >= 3: ordem = ['capa', 'sit', 'areas', 'prof', 'etapas', 'onde', 'art', 'cham']
        if s.E.get('ordem'): ordem = [k for k in s.E['ordem'] if k in ('capa', 'sit', 'areas', 'etapas', 'prof', 'onde', 'art', 'cham')]   # 31/dez: a ordem é do template
        ro = s.E.get('rg_ordem') or 'padrao'   # regulagem: a ordem das partes varia dentro do padrão (capa primeiro, chamada por último, situações sempre entre as duas primeiras)
        troca = lambda L, a, b: [b if x == a else a if x == b else x for x in L]
        if not s.E.get('ordem'):
            if ro in ('areas-antes', 'areas-quem'): ordem = troca(ordem, 'sit', 'areas')
            if ro in ('quem-antes', 'areas-quem'): ordem = troca(ordem, 'etapas', 'prof')
        so = None
        if s.E.get('sit_max') and s.E['sit_max'] < len(s.M['situacoes']):   # menos situações na página inicial (faltou foto): as primeiras e a de "não sei"
            S = s.M['situacoes']; ult = len(S) - 1; nao_sei = (S[ult].get('area') or '').lower() == 'atendimento' or 'não sei' in S[ult]['titulo'].lower()
            so = list(range(s.E['sit_max'] - (1 if nao_sei else 0))) + ([ult] if nao_sei else [])
        if so is None and len(s.M['situacoes']) > 8: so = list(range(7)) + [len(s.M['situacoes']) - 1]   # 31/dez: no máximo 8 quadros com foto de uma vez na página inicial (as outras situações estão nas páginas das áreas)
        F = {'capa': s.capa, 'sit': (lambda: s.situacoes(so=so)), 'areas': s.areas, 'etapas': s.etapas, 'prof': s.prof, 'onde': s.onde, 'art': s.artigos, 'faq': s.faq, 'cham': s.chamada}
        F.update({'equipe': s.equipe, 'numeros': (lambda: s.numeros_reais(None)), 'aval': s.avaliacoes_google})
        if s.X.get('home'):   # 31/dez: partes que o formulário online deixa marcar e que não estão na ordem padrão entram no lugar certo
            def poe(k, depois):
                if k in s.X['home'] and k not in ordem: ordem.insert(max((ordem.index(d) for d in depois if d in ordem), default=len(ordem) - 2) + 1, k)
            poe('numeros', ['sit', 'areas']); poe('equipe', ['prof']); poe('aval', ['onde', 'etapas']); poe('faq', ['aval', 'onde', 'etapas'])
        if s.X.get('home'): ordem = [k for k in ordem if k in ('capa', 'cham') or k in s.X['home']]   # só as partes que o cliente marcou
        if len(s.M['artigos']) < 2: ordem = [k for k in ordem if k != 'art']   # um artigo só deixa a parte vazia: fica na página de conteúdos
        s._na_home = True; partes = [x for x in (F[k]() for k in ordem) if x]; s._na_home = False
        exb = (getattr(s, 'exclusiva', None) or {}).get('bloco')
        if exb:   # bloco exclusivo deste cliente, depois da segunda parte da página inicial
            s.css_extra = getattr(s, 'css_extra', '') + ((s.exclusiva or {}).get('bloco_css') or '')
            partes.insert(min(3, len(partes) - 1), '<section class="sec b-exclusivo" data-dq>' + exb + '</section>')
        if True:   # faixas alternadas: no fundo claro (claro, cor da logo, claro com tom, cor da logo...); no escuro (fundo, fundo 2, fundo...)
            n = 0
            for i, k in enumerate(ordem):
                if k in ('capa', 'cham') or not partes[i]: continue
                m = re.match(r'(\s*<section class=")([^"]*)(")', partes[i])
                if m:
                    cls = re.sub(r'\balt\b', '', m.group(2)).strip()
                    if s.claro: cls += ' faixa-m' if n % 2 == 1 else (' alt' if n % 4 == 2 else '')
                    else: cls += ' alt' if n % 2 == 1 else ''
                    partes[i] = m.group(1) + re.sub(r'\s+', ' ', cls) + m.group(3) + partes[i][m.end():]
                n += 1
        if s.E['capa'] not in ('c-selo',):
            pal = [a['t'] for a in s.M['assuntos']] + ([s.cid] if s.cid else []) + ['Atendimento on-line', 'Com hora marcada']
            partes.insert(1 if s.claro else 2, s.faixa(pal))
        return f'<section class="pg" data-rota="" data-title="{esc(h["title"])}" data-desc="{esc(h["desc"])}" data-wa="{esc(h.get("wa") or c["waPadrao"])}">{"".join(partes)}</section>'

    # ================================================================ PÁGINAS INTERNAS
    def area_de(s, p): return next((a for a in s.M['areas'] if p['rota'] == a['rota'] or p['rota'].startswith(a['rota'] + '/')), None)
    def fatos(s, p):
        """faixa de fatos no pé do cabeçalho das páginas internas (ideia da CBA): só dado real do cliente, no máximo 3"""
        if p['tipo'] in ('legal', '404'): return ''
        c = s.c; it = []; ar = s.area_de(p)
        if p['tipo'] == 'artigo':
            a_ = next((x for x in s.M['artigos'] if x['rota'] == p['rota']), {})
            pal = len(re.sub(r'<[^>]+>', ' ', ' '.join((b.get('html') or '') + ' ' + ' '.join(b.get('ps') or []) for b in p['blocos'])).split())
            it = [x for x in ((('Tema', curto(a_.get('area') or '', 40)) if a_.get('area') else None), ('Leitura', f'{max(2, round(pal / 200))} minutos'), (('Quem escreve', c['pessoa'] + (f' · {c["oab"]}' if c.get('oab') and len(c['oab']) < 18 else '')) if c.get('pessoa') else None)) if x]
            return '<div class="wrap pc-fatos-w"><ul class="pc-fatos" data-stg>' + ''.join(f'<li><span>{esc(a)}</span><b>{esc(b)}</b></li>' for a, b in it[:3]) + '</ul></div>' if len(it) >= 2 else ''
        if ar: it.append(('Área', ar.get('curto') or ar['nome']))
        on = bool(c.get('online') or (s.M.get('online') or {}).get('paineis')); pres = bool(c.get('rua') and s.cid)
        if pres or on: it.append(('Atendimento', (f'Presencial em {s.cid}' + (' e on-line' if on else '')) if pres else 'On-line'))
        hor = horario_dados(c.get('horario'), c.get('almoco'))
        if hor:
            dc = ['Dom.', 'Seg.', 'Ter.', 'Qua.', 'Qui.', 'Sex.', 'Sáb.']; hm = lambda m: f'{m // 60}h' + (f'{m % 60:02d}' if m % 60 else '')
            it.append(('Horário', (f'{dc[hor["d"][0]]} a {dc[hor["d"][-1]].lower()}' if len(hor['d']) < 7 else 'Todos os dias') + f', {hm(hor["i"])} às {hm(hor["f"])}'))
        if len(it) < 3 and c.get('pessoa'): it.append(('Quem atende', c['pessoa'] + (f' · {c["oab"]}' if c.get('oab') and len(c['oab']) < 18 else '')))
        elif len(it) < 3 and c.get('oab'): it.append(('Inscrição', c['oab']))
        if len(it) < 2: return ''
        return '<div class="wrap pc-fatos-w"><ul class="pc-fatos" data-stg>' + ''.join(f'<li><span>{esc(a)}</span><b>{esc(b)}</b></li>' for a, b in it[:3]) + '</ul></div>'
    def fatos_lei(s, p):
        """'Bom saber': fatos da lei da área em números grandes (ideia do 'em números' da CBA). Só o banco conferido etapa1/dados/fatos-da-area.json:
        texto da lei, com o artigo, igual no Brasil inteiro. Área sem fato conferido fica sem o bloco (nada é inventado)."""
        ar = s.area_de(p)
        if not ar: return ''
        try: B = json.load(open(f'{SK}/etapa1/dados/fatos-da-area.json', encoding='utf-8'))
        except Exception: return ''
        import unicodedata
        nm = unicodedata.normalize('NFKD', (ar['nome'] + ' ' + (ar.get('curto') or '')).lower()).encode('ascii', 'ignore').decode()
        fs = next((v['fatos'] for k, v in B.items() if isinstance(v, dict) and v.get('fatos') and any(c in nm for c in v.get('casa') or [])), None)   # chaves de anotação do arquivo (_sobre, _conferido) são texto: sem o isinstance a montagem parava
        if not fs or len(fs) < 3: return ''
        s.css('interna', 'lei'); curto_ = ar.get('curto') or ar['nome']
        def um(f):
            m = re.match(r'^(\d+)(.*)$', f['n'])
            n = (f'<span data-conta="{m.group(1)}">{m.group(1)}</span>{esc(m.group(2))}' if m else esc(f['n']))
            return f'<li class="lei-it"><b class="lei-n{"" if m else " lei-p"}">{n}</b><p>{esc(f["t"])}</p><cite>{esc(f["lei"])}</cite></li>'
        return (f'<section class="sec bk dq dq-lei" data-dq data-fx="conta"><div class="wrap"><div class="lei-cab">{s.olho("Bom saber")}{s.titulo(f"{curto_}: o que <em>a lei diz</em>")}</div>'
                f'<ol class="lei-g lei-n{len(fs[:4])}" data-stg>{"".join(um(f) for f in fs[:4])}</ol>'
                f'<p class="peq mudo lei-pe">Pontos tirados do texto da lei, iguais em todo o Brasil. O seu caso tem detalhes que só a conversa com {"a advogada" if s.c.get("genero") == "f" else "o advogado"} mostra.</p></div></section>')
    def equipe(s):
        """sócios e equipe que o cliente escreveu no formulário (31/dez): nome, cargo, OAB, desde quando advoga, formação e a história, com as palavras dele.
        O formulário não pede foto de cada um: entra o monograma com as iniciais, nunca foto de banco no lugar de pessoa."""
        eq = [x for x in (s.c.get('equipe') or []) if x.get('nome')]
        if not eq: return ''
        s.css('equipe')
        def ini(n): ps_ = [w for w in re.split(r'\s+', n) if w[:1].isupper()]; return (ps_[0][:1] + (ps_[-1][:1] if len(ps_) > 1 else '')).upper() if ps_ else n[:1].upper()
        FEM_ = {'beatriz', 'raquel', 'isabel', 'carmen', 'ines', 'alice', 'aline', 'simone', 'ivone', 'rute', 'ester', 'miriam', 'liz', 'elis', 'iris', 'thais', 'tais', 'lais', 'ingrid', 'karen', 'ellen', 'helen', 'suelen', 'michele', 'michelle', 'daniele', 'danielle', 'gabriele', 'caroline', 'jaqueline', 'jacqueline', 'viviane', 'cristiane', 'luciane', 'eliane', 'rosane', 'josiane', 'tatiane', 'adriane', 'mariane', 'irene', 'marlene', 'darlene', 'solange', 'denise', 'elaine', 'gisele', 'giselle', 'monique', 'nicole', 'rachel', 'ruth', 'yasmin', 'jasmin', 'lilian', 'vivian', 'mirian', 'kelly', 'dayse', 'deise', 'neide', 'cleide', 'ivete', 'odete', 'bernadete', 'margarete', 'elisabete', 'elizabeth', 'lourdes', 'mercedes', 'dolores', 'agnes', 'isis', 'doris', 'gladys', 'nair', 'guiomar', 'leonor', 'abigail', 'raissa'}
        MASC_A = {'luca', 'josua', 'nikita', 'sasha', 'elia', 'jonata', 'jonatha', 'garcia', 'costa', 'silva', 'souza', 'sousa', 'lima', 'rocha', 'moura', 'cunha', 'vieira', 'pereira', 'oliveira', 'ferreira', 'teixeira', 'moreira', 'nogueira'}
        def cargo(x):   # o formulário manda "Sócio(a)" / "Associado(a)": o gênero vem do tratamento (Dra.) ou do primeiro nome; "(a)" não aparece no site
            cg = x.get('cargo') or ''; n1 = re.sub(r'^(dra?\.?|doutora?)\s+', '', x['nome'].strip(), flags=re.I).split(' ')[0]; k1 = unicodedata.normalize('NFKD', n1).encode('ascii', 'ignore').decode().lower()
            fem = bool(re.search(r'^(dra\.?|doutora)\b', x['nome'], re.I)) or k1 in FEM_ or (k1.endswith('a') and k1 not in MASC_A)
            return re.sub(r'o\(a\)', 'a' if fem else 'o', cg).replace('(a)', 'a' if fem else '')
        cs = []
        for x in eq[:8]:
            det = [d for d in ((('OAB/' + x['oab'].replace(' ', ' ', 1)) if x.get('oab') and not x['oab'].upper().startswith('OAB') else x.get('oab')), (f"Advoga desde {x['desde']}" if x.get('desde') else '')) if d]
            fm = x.get('formacao') or []
            cs.append(f'<li class="eq-c" data-rev><span class="eq-m" aria-hidden="true">{esc(ini(x["nome"]))}</span><div class="eq-t"><h3>{esc(x["nome"])}</h3>'
                      + (f'<p class="eq-cg">{esc(cargo(x))}</p>' if x.get('cargo') else '') + (f'<p class="eq-d">{esc(" · ".join(det))}</p>' if det else '')
                      + (('<ul class="eq-f">' + ''.join(f'<li>{esc(f_)}</li>' for f_ in fm[:3]) + '</ul>') if fm else '') + (f'<p class="eq-s">{esc(x["sobre"])}</p>' if x.get('sobre') else '') + '</div></li>')
        return (f'<section class="sec eq" data-dq><div class="wrap"><div class="eq-cab">{s.olho("Equipe")}{s.titulo("Quem trabalha <em>no escritório</em>")}</div>'
                f'<ul class="eq-g eq-n{min(len(cs), 4)}" data-stg>{"".join(cs)}</ul></div></section>')
    def avaliacoes_google(s):
        """parte "Avaliações do Google" da página inicial (31/dez): só o caminho para as avaliações de verdade, no perfil do cliente. Nenhuma avaliação é copiada nem inventada
        (depoimento no site de advogado esbarra no Provimento 205/2021). Sem o link do perfil, a parte não entra e o resumo avisa."""
        u = s.c.get('avaliacoes') or s.c.get('google')
        if not u: return ''
        s.css('equipe')
        return (f'<section class="sec av-g" data-dq><div class="wrap av-in"><div>{s.olho("Avaliações")}{s.titulo("O que os clientes escreveram <em>no Google</em>")}'
                f'<p class="lead" data-rev>As avaliações ficam no perfil do escritório no Google, onde cada pessoa escreve com a própria conta. Leia antes de marcar a conversa.</p></div>'
                f'<div class="bts" data-rev><a class="bt" href="{esc(u)}" target="_blank" rel="noopener">Ver as avaliações no Google</a>{s.bt_wa("Falar no WhatsApp")}</div></div></section>')
    def numeros_reais(s, p):
        """faixa de números do escritório: só o que é dado real do cliente (áreas, cidades, ano em que começou, OAB). Nada inventado."""
        c = s.c; it = []
        if str(c.get('desde') or '').isdigit(): it.append((str(int(c['desde'])), 'ano em que começou a advogar', True))
        if len(s.M['areas']) > 1: it.append((str(len(s.M['areas'])), 'áreas de atuação', True))
        na = sum(len(a.get('assuntos') or []) for a in s.M['areas'])
        if na >= 3: it.append((str(na), 'assuntos atendidos', True))
        nc = len({x['nome'] for x in (s.M.get('cidades') or [])})
        if nc >= 2: it.append((str(nc), 'cidades com atendimento presencial', True))
        if c.get('online') or (s.M.get('online') or {}).get('paineis'): it.append(('On-line', 'atendimento em todo o Brasil', False))
        if len(it) < 3: return ''
        s.css('interna', 'lei')
        lis = ''.join(f'<li class="lei-it"><b class="lei-n{"" if num else " lei-p"}">' + (f'<span data-conta="{v}"{" data-ano" if len(v) == 4 else ""}>{v}</span>' if num else esc(v)) + f'</b><p>{esc(t)}</p></li>' for v, t, num in it[:4])
        return f'<section class="sec bk dq dq-lei dq-num" data-dq data-fx="conta"><div class="wrap"><ol class="lei-g lei-n{len(it[:4])}" data-stg>{lis}</ol></div></section>'
    def horario_destaque(s):
        """destaque da página de contato (28/dez/2026: toda página interna com dois destaques): o horário do cliente em letra grande, com o selo
        de aberto agora calculado pelo horário dele, o endereço e o WhatsApp. Só dado que o cliente informou; sem horário, não entra."""
        c = s.c; h = (c.get('horario') or '').strip()
        if not h: return ''
        hor = horario_dados(h, c.get('almoco')); s.css('interna', 'lei', 'capa-info', 'dq-hora')
        st = f'<p class="cp-st" data-hor="{esc(json.dumps(hor))}"><i aria-hidden="true"></i><span>Horário de atendimento</span></p>' if hor else '<p class="olho">Horário de atendimento</p>'
        lin = []
        if c.get('almoco'): lin.append(('Almoço', c['almoco']))
        if c.get('rua') and s.cid: lin.append(('Presencial', f"{c['rua']} · {s.cid}"))
        if c.get('online') or (s.M.get('online') or {}).get('paineis'): lin.append(('On-line', 'por vídeo ou telefone, com hora marcada'))
        if c.get('whatsapp_24h'): lin.append(('WhatsApp', 'mensagens recebidas a qualquer hora'))
        li = ''.join(f'<li><b>{esc(a)}</b><span>{esc(b)}</span></li>' for a, b in lin[:3])
        return (f'<section class="sec bk dq dq-hora" data-dq><div class="wrap hd-g"><div class="hd-a" data-rev>{st}<p class="hd-t">{esc(h)}</p></div>'
                f'<div class="hd-b" data-rev>' + (f'<ul class="hd-l">{li}</ul>' if li else '') + f'<div class="bts">{s.bt_wa("Combinar um horário", None)}</div></div></div></section>')
    def pontos_de(s, p):
        """pontos curtos e reais da página (do modelo da área); em página de área, os assuntos dela"""
        ruim = re.compile(r'^(situa[cç][aã]o |caminho e mensagem)', re.I)
        pts = [x for x in (p.get('pontos') or []) if 3 < len(x) < 62 and not ruim.match(x)]
        ar = s.area_de(p); rotas = {q['rota'] for q in s.M['paginas']}
        its = [(x, None) for x in pts]
        if p['tipo'] == 'area' and ar:
            ass = [(x['t'], x['rota']) for x in (ar.get('assuntos') or []) if x.get('rota') in rotas and len(x['t']) < 62]
            if len(ass) >= len(its): its = ass
        vistos = set(); out = []
        for t_, r in its:
            if t_.lower() not in vistos: vistos.add(t_.lower()); out.append((t_, r))
        return out[:4]
    def destaque(s, p, idx, fmt):
        """o destaque da página (nenhuma página interna pode ser só um monte de informação): os pontos em números gigantes numa faixa
        da cor da logo ou, sem 3 pontos, a foto em tela cheia com a palavra da página gigante. Nada de texto novo: só o que a página já tem"""
        its = s.pontos_de(p); ar = s.area_de(p)
        nome = (ar.get('curto') or ar['nome']) if ar else (p.get('h1') or '').split(':')[0].strip()
        ja = any(b['k'] in ('abas', 'assuntos', 'cartoes') and (b.get('itens') or b.get('html')) for b in p['blocos'])
        if len(its) >= 3 and fmt != 'pf-painel' and not ja:
            def um(i, t_, r):
                dentro = f'<span class="dq-n" aria-hidden="true">{i + 1:02d}</span><b>{esc(t_)}</b>' + (f'<span class="dq-s">{ICO["seta"]}</span>' if r else '')
                return f'<li>{f"<a href=#/{esc(r)}>" if r else "<div>"}{dentro}{"</a>" if r else "</div>"}</li>'
            tit = 'O que entra <em>nesta área</em>' if p['tipo'] == 'area' else 'Os pontos <em>principais</em>'
            return (f'<section class="sec dq dq-pts" data-dq><div class="wrap"><div class="dq-cab">{s.olho(curto(nome, 40))}<h2 data-split="linha">{tit}</h2></div>'
                    f'<ol class="dq-l dq-n{len(its)}" data-stg>{"".join(um(i, t_, r) for i, (t_, r) in enumerate(its))}</ol><div class="dq-wa">{s.bt_wa("Falar sobre o meu caso", p.get("wa"))}</div></div></section>')
        cid = next((x['nome'] for x in s.M['cidades'] if x['rota'] == p['rota']), None) if p['tipo'] == 'cidade' else None
        if fmt in ('pf-faixas', 'pcid-faixas') or (fmt == 'pcid-radar' and cid and cid != s.cid): return ''   # esses já têm o destaque deles (foto em tela cheia; radar com os quilômetros gigantes). A cidade da sede não tem quilômetro: leva a foto
        palavra = cid or (re.sub(r'^Direito (d[oae]s? )?', '', nome).strip() or nome)
        s.css('pf-faixas')
        if len(palavra) > 22: palavra = 'On-line' if p['tipo'] == 'online' else (s.cid if s.cid and len(s.cid) <= 22 else 'Atendimento')   # nome comprido saía cortado ("Advogado de Direito…") em letra grande sobre a foto
        return s.faixa_foto(p, idx, palavra).replace('class="pf-faixa"', 'class="pf-faixa dq"', 1)
    def pag_cab(s, p, idx):
        k = s.E['pagcab']; s.css('pagcab', k)
        tipo = p['tipo']; leg = tipo in ('legal', '404')
        olho = p.get('olho') or {'area': 'Área de atuação', 'assunto': 'Assunto', 'artigo': 'Artigo', 'cidade': 'Onde atende', 'online': 'On-line', 'faq': 'Dúvidas', 'contato': 'Contato', 'o-escritorio': 'O escritório', 'conteudos': 'Conteúdos', 'ferramentas': 'Ferramentas'}.get(tipo, '')
        trilha = '<nav class="trilha" aria-label="Você está em"><a href="#/">Início</a>' + (''.join(f'<span>/</span><a href="#/{esc(a["rota"])}">{esc(a["nome"])}</a>' for a in s.M['areas'] if p['rota'].startswith(a['rota'] + '/'))) + f'<span>/</span><span aria-current="page">{esc(curto(p["h1"].split(":")[0], 42))}</span></nav>'
        _n = len(re.sub(r'\s+', ' ', p['h1'] or ''))
        h1 = s.titulo(p['h1'], 'h1', 'pc-h1' + (' h1-longo' if _n > 44 else '') + (' h1-muito' if _n > 64 else ''), ' data-split="palavra"')   # título comprido: letra menor (não cabia na primeira tela)
        lead = f'<p class="lead" data-rev>{esc(p.get("lead") or "")}</p>' if p.get('lead') else ''
        bts = '' if leg else f'<div class="bts" data-rev>{s.bt_wa("Falar no WhatsApp", p.get("wa"))}' + ('<button type="button" class="bt bt-l" data-ir="' + f'sit-{idx}' + '">Ver o caminho</button>' if any(b['k'] == 'funil' for b in p['blocos']) else '') + '</div>'
        pontos = [x for x in (p.get('pontos') or []) if len(x) < 90][:4]
        foto = p.get('foto') or s.foto_da_pagina(tipo) or s.foto_banco(idx + 2)
        if tipo in ('o-escritorio', 'contato') and not s.retratos:
            try:
                from banco import foto_por_texto
                foto = foto_por_texto('escritório de advocacia sala de reunião mesa atendimento' if tipo == 'o-escritorio' else 'contato celular mensagem whatsapp atendimento', s.c.get('tel') or s.c['nome']) or foto
            except Exception: pass
        if tipo == 'o-escritorio' and len(s.retratos) >= 2: fig = s.retrato(2 if len(s.retratos) > 2 else 0)   # outra foto do cliente, não a da capa. Com uma foto só, o topo leva a foto do escritório: o retrato já aparece em "quem atende" logo abaixo (bateria, 28/dez: a mesma foto duas vezes e a página com 9,4 telas no celular)
        else: fig = img(foto, '', '(max-width:860px) 100vw, 45vw', prio=True)
        if leg: k = 'h-tipo'
        if tipo == 'conteudos' and len(s.M['artigos']) >= 3:   # capa própria da página de artigos: os três primeiros em quadros com foto
            s.css('interna', 'h-rev', 'art', 'ar-cartoes'); A = s.M['artigos']
            def qd(a, i, cls): return (f'<a class="arc cartao {cls}" href="#/{esc(a["rota"])}"><span class="foto">{img(a.get("foto") or s.foto_banco(i), "", "(max-width:860px) 90vw, 50vw", prio=i == 0)}</span><span class="sobre-foto"><span class="arc-a">{esc(a.get("area") or "Artigo")}</span>'
                                       f'<h3>{esc(a["t"])}</h3>' + (f'<span class="arc-r">{esc(a.get("resumo") or "")}</span>' if i == 0 else '') + f'<span class="arc-ir">Ler o artigo {ICO["seta"]}</span></span></a>')
            return (f'<header class="pcab h-rev" data-fx="capa-artigos"><div class="wrap">{trilha}<div class="hr-top"><div>{s.olho(olho)}{h1}</div><div class="hr-lead">{lead}<p class="hr-n"><b data-conta="{len(A)}">{len(A)}</b><span>artigos para ler antes da conversa</span></p></div></div>'
                    f'<h2 class="sr">Artigos em destaque</h2><div class="hr-g" data-stg>{qd(A[0], 0, "hr-dest")}<div class="hr-lado">{qd(A[1], 1, "hr-mini")}{qd(A[2], 2, "hr-mini")}</div></div></div></header>')
        s.css('interna'); vida = '<span class="cp-vida pc-vida" aria-hidden="true"><i></i><i></i><i></i></span>'; fatos = s.fatos(p)
        if k == 'h-lado':
            ret = tipo == 'o-escritorio' and len(s.retratos) >= 2
            selo = '' if ret else f'<span class="hl-selo" aria-hidden="true">{s.marca()}<span><small>{esc(olho or s.area_nome())}</small><b>{esc(curto(p["h1"].split(":")[0], 34))}</b></span></span>'
            return (f'<header class="pcab h-lado">{vida}<div class="wrap hl-grade"><div class="hl-txt">{trilha}{s.olho(olho)}{h1}{lead}{bts}</div>'
                    f'<div class="hl-cena{" hl-cena-ret" if ret else ""}"><i class="hl-mold" aria-hidden="true"></i><div class="hl-inc"><figure class="hl-fig{" hl-ret" if ret else ""}" data-rev="{"" if ret else "clip"}">{fig}</figure></div>{selo}</div></div>{fatos}</header>')
        if k == 'h-faixa':
            return f'<header class="pcab h-faixa"><div class="hf-fundo" aria-hidden="true">{img(foto, "", "100vw", prio=True)}</div>{vida}<div class="wrap hf-in">{trilha}{s.olho(olho)}{h1}{lead}{bts}</div>{fatos}</header>'
        pts = ''.join(f'<li><span class="num">{i + 1:02d}</span>{esc(x)}</li>' for i, x in enumerate(pontos))
        return f'<header class="pcab h-tipo"><div class="wrap">{trilha}<div class="ht-grade"><div>{s.olho(olho)}{h1}</div><div class="ht-lado">{lead}{bts}' + (f'<ol class="ht-pts" data-stg>{pts}</ol>' if pts and not leg else '') + '</div></div></div></header>'

    def bloco(s, b, p, idx, j):
        k = b['k']; h2 = b.get('h2') or ''; ol = b.get('olho') or ''
        alt = ' alt' if j % 2 else ''
        cab = (f'<div class="cab">{s.olho(ol)}{s.titulo(h2)}</div>' if h2 else '')
        if k == 'funil':   # na página de uma área, só as situações daquela área (e a de "não sei")
            ar_ = next((a for a in s.M['areas'] if p['rota'] == a['rota'] or p['rota'].startswith(a['rota'] + '/')), None)
            so = None
            if ar_ and len(s.M['areas']) > 1:
                nomes = {(ar_.get('curto') or '').lower(), ar_['nome'].lower(), ar_['nome'].lower().replace('direito ', '')}
                so = [i for i, x in enumerate(s.M['situacoes']) if (x.get('area') or '').lower() in nomes]
                so = (so + [i for i, x in enumerate(s.M['situacoes']) if (x.get('area') or '').lower() == 'atendimento']) if len(so) >= 1 else None
            if so is None and len(s.M['situacoes']) > 6:   # uma de cada área, na ordem, até 6
                gr = {}
                for i, x in enumerate(s.M['situacoes']): gr.setdefault((x.get('area') or '').lower(), []).append(i)
                so = []
                while len(so) < 6 and any(gr.values()):
                    for g in list(gr):
                        if gr[g] and len(so) < 6: so.append(gr[g].pop(0))
                so = sorted(so)
            if p['tipo'] in ('area', 'assunto'):   # página de serviço: funil guiado (assunto, perguntas, mensagem), sempre logo abaixo da capa
                g = s.funil_guiado(p, idx, so if so is not None else list(range(len(s.M['situacoes']))))
                if g: return g
            r = s.situacoes(ancora=False, titulo=h2 or None, sub=(b.get('ps') or [None])[0], so=so)
            return r.replace('data-funil=', f'id="sit-{idx}" data-funil=', 1)
        if k == 'cidade-dados':   # SEO local (scripts/cidades.py): distância real, para que lado fica, como chegar e as vizinhas
            d = b.get('dados')
            if not d or s.formato(p) == 'pcid-radar': return ''   # no formato radar, os mesmos dados entram no próprio radar (sem repetir a distância)
            s.css('cidade-dados'); c = s.c
            pre = {'norte': 'ao norte', 'sul': 'ao sul', 'leste': 'a leste', 'oeste': 'a oeste'}.get(d['lado'], 'a ' + d['lado'])
            rota_url = 'https://www.google.com/maps/dir/?api=1&origin=' + urllib.parse.quote(f"{d['cidade']} - {d['uf']}", safe='') + '&destination=' + urllib.parse.quote(d['end'] or f"{d['sede']} - {d['uf']}", safe='')
            viz = ''.join((f'<li><a class="chip" href="#/{esc(v["rota"])}">{esc(v["nome"])}<small>{v["km"]} km</small></a></li>' if v.get('rota') else f'<li><span class="chip">{esc(v["nome"])}<small>{v["km"]} km</small></span></li>') for v in d.get('vizinhas') or [])
            txt = (f'{esc(d["cidade"])} fica a cerca de {d["km"]} km {pre} de {esc(d["sede"])}, onde está o escritório' + (f', no bairro {esc(c["bairro"])}' if c.get('bairro') else '') + '. '
                   + ('A conversa também pode ser on-line, por vídeo ou telefone, com os documentos enviados pelo WhatsApp.' if (c.get('online') or (s.M.get('online') or {}).get('paineis')) else 'O atendimento é com hora marcada.'))
            return (f'<section class="sec cd{alt}"><div class="wrap cd-grade"><div class="cd-num" data-rev><b>{d["km"]}</b><span>km até o escritório, em linha reta</span><i aria-hidden="true">{esc(d["lado"])}</i></div>'
                    f'<div class="cd-txt">{s.olho(ol or "Distância e acesso")}{s.titulo(h2 or ("De " + d["cidade"] + " até o escritório"))}<p class="lead">{txt}</p>'
                    + (f'<p class="om-l cd-end">{ICO["pino"]}<span>{esc(d["end"])}</span></p>' if c.get('rua') else '')
                    + f'<div class="bts"><a class="bt" href="{esc(rota_url)}" target="_blank" rel="noopener">{ICO["pino"]}Rota de {esc(d["cidade"])}</a>{s.bt_wa("Falar no WhatsApp", p.get("wa"), cls="bt bt-l")}</div>'
                    + (f'<div class="cd-viz"><p class="olho">Cidades vizinhas também atendidas</p><ul class="op-cid">{viz}</ul></div>' if viz else '') + '</div></div></section>')
        if k == 'faq' and p['tipo'] == 'legal':   # política e termos: os itens não são perguntas (o título repetia o primeiro item, havia o link "Todas as perguntas" e metade ficava atrás de "Ver mais perguntas")
            _q0 = ((b.get('faq') or [{}])[0].get('q') or '').strip().lower()
            _h2 = 'Ponto por ponto' if not h2 or re.sub(r'<[^>]+>', '', h2).strip().lower() == _q0 else h2
            return re.sub(r'<button type="button" class="bt bt-l fq-mais-bt">.*?</button>', '', s.faq(b.get('faq'), _h2, '', mais=False), flags=re.S)
        if k == 'faq' and p['tipo'] == 'faq':   # página de perguntas: o título vinha do primeiro grupo do modelo com o contador grudado ("Atendimento e primeiro contato 4") em cima das perguntas de todos os grupos
            h2 = 'Dúvidas <em>mais comuns</em>' if sum(1 for x in p['blocos'] if x['k'] == 'faq') == 1 else re.sub(r'\s+\d+\s*(?=(</em>)?$)', '', h2 or '')
        if k == 'faq': return s.faq(b.get('faq'), h2 or 'Dúvidas frequentes', ol or 'Dúvidas', mais=p['tipo'] != 'faq')
        if k == 'chamada': return s.chamada({'olho': ol, 'h2': h2 or 'Fale com o escritório', 'ps': b.get('ps')}, p.get('wa'))
        if k == 'artigos' and p['tipo'] == 'conteudos' and len(s.M['artigos']) >= 3:
            A = s.M['artigos'][3:]
            if not A: return ''
            s.css('art', 'ar-cartoes', 'h-rev')
            it = ''.join(f'<a class="arc cartao arq{" arq-fora" if i >= 6 else ""}" href="#/{esc(a["rota"])}"><span class="foto">{img(a.get("foto") or s.foto_banco(i + 3), "", "(max-width:860px) 85vw, 33vw")}</span><span class="sobre-foto"><span class="arc-a">{esc(a.get("area") or "Artigo")}</span><h3>{esc(a["t"])}</h3><span class="arc-ir">Ler o artigo {ICO["seta"]}</span></span></a>' for i, a in enumerate(A))
            mais = (f'<input type="checkbox" class="arq-tg sr" id="arq{idx}" aria-label="Mostrar todos os artigos"><label class="bt bt-l arq-mais" for="arq{idx}">Ver os {len(A)} artigos {ICO["mais"]}</label>' if len(A) > 6 else '')
            return f'<section class="sec bk arq-sec"><div class="wrap"><div class="cab">{s.olho("Todos os artigos")}{s.titulo(h2 or "Mais <em>para ler</em>")}</div>{mais}<div class="arq-g" data-car data-stg>{it}</div><div class="car-pts"></div></div></section>'
        if k == 'artigos':
            arts = [a for a in s.M['artigos'] if a['rota'] != p['rota']] or []
            ids = re.findall(r'href="#/([^"]+)"', b.get('html') or '')
            arts = [a for a in s.M['artigos'] if a['rota'] in ids and a['rota'] != p['rota']] or arts
            if len(arts) == 1:   # um artigo só: um quadro deitado com foto (a lista de um item deixava meia tela vazia)
                x = arts[0]; s.css('ar-um')
                return (f'<section class="sec-c bk ar-um"><div class="wrap"><a class="aru cartao" href="#/{esc(x["rota"])}"><span class="foto">{img(x.get("foto") or s.foto_de_rota(x["rota"]) or s.foto_banco(0), "", "(max-width:860px) 100vw, 45vw")}</span>'
                        f'<span class="aru-t">{s.olho(ol or "Para ler")}<h3>{esc(x["t"])}</h3>' + (f'<span class="mudo">{esc(x.get("resumo") or "")}</span>' if x.get('resumo') else '') + f'<span class="bk-mais">Ler o artigo {ICO["seta"]}</span></span></a></div></section>')
            return s.artigos(arts, h2 or 'Para ler', ol or 'Para ler') if arts else ''
        if k == 'assuntos':
            links = re.findall(r'<a href="#/([^"]+)"[^>]*>(.*?)</a>', b.get('html') or '', re.S); its = []
            for r, inner in links:
                t = re.search(r'<b>(.*?)</b>', inner, re.S); t = re.sub(r'<[^>]+>', '', t.group(1)).strip() if t else re.sub(r'<[^>]+>', ' ', inner).strip()
                _pd = [re.sub(r'\s+', ' ', x).strip() for x in re.split(r'<[^>]+>', re.sub(r'<b>.*?</b>', '', inner, count=1, flags=re.S))]; _pd = [x for x in _pd if x]
                d = ' '.join(x + ('.' if i < len(_pd) - 1 and not re.search(r'[.!?:;,…]$', x) and _pd[i + 1][:1].isupper() else '') for i, x in enumerate(_pd))   # "Em Curitiba e on-line Bancos e…" saía sem ponto entre os dois pedaços
                d = re.sub(r'^\d+\s*', '', d)   # número do modelo grudado ("01Contrato…")
                if t and d.lower().startswith(t.lower()): d = d[len(t):].strip(' .:-')
                ar_ = next((a for a in s.M['areas'] if a['rota'] == r), None)
                if ar_: t, d = ar_['nome'], ar_.get('lead') or d   # cartão de área: nome e resumo atuais da área (já reescritos)
                elif re.match(r'(ver|saiba|conhe[çc]a|ler|abrir|acessar|entender)\b', t, re.I) and len(t) < 26:
                    # o link do modelo só diz "Ver o assunto": o título do quadro é o nome da página de destino e o texto é o parágrafo que vem antes do link (01/jan/2027: saía um quadro chamado "Ver o assunto")
                    nm_ = next((x.get('t') for a in s.M['areas'] for x in (a.get('assuntos') or []) if x.get('rota') == r), None)
                    pg_ = next((q for q in s.M['paginas'] if q['rota'] == r), None)
                    nm_ = nm_ or ((pg_.get('h1') or '').split(':')[0].strip() if pg_ else '')
                    ant_ = re.search(r'<p>((?:(?!</p>).)*)</p>\s*<a href="#/' + re.escape(r) + '"', b.get('html') or '', re.S)
                    if not nm_: continue
                    t = nm_; d = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', ant_.group(1))).strip() if ant_ else (pg_.get('lead') or '' if pg_ else '')
                its.append((r, t, corta_frase(d, 175)))
            if not its: return ''
            rotas_area = {a['rota'] for a in s.M['areas']}
            if len(its) >= 2 and all(r in rotas_area for r, _, _ in its):   # links para as áreas: os quadros com foto do padrão
                s.css('areas', 'a-cartoes')
                cards = ''.join(s.card_area(i, {'t': t, 'rota': r, 'd': d, 'foto': next((q.get('foto') for q in s.M['assuntos'] if q.get('rota') == r), None)}) for i, (r, t, d) in enumerate(its))
                return f'<section class="sec bk a-cartoes{alt}"><div class="wrap">{cab}<div class="ac-grade ac-n{min(len(its), 6)}" data-car data-stg>{cards}</div><div class="car-pts"></div></div></section>'
            s.css('blocos')
            fotos = [s.foto_de_rota(r) for r, _, _ in its]
            if all(fotos):
                s.css('bk-fotos')
                tb_ = ''
                if len(its) > 8:   # mais de 8 quadros com foto de uma vez é parede de quadros (reprovado): os 8 primeiros em quadro, o resto numa linha de links, sem perder nenhum
                    tb_ = '<p class="bk-tb mudo">Também: ' + ' · '.join(f'<a href="#/{esc(r)}">{esc(t)}</a>' for r, t, _ in its[8:]) + '</p>'; its = its[:8]; fotos = fotos[:8]
                lis = ''.join(f'<a class="bk-as bk-as-f cartao" href="#/{esc(r)}"><span class="foto">{img(fotos[i], "", "(max-width:860px) 85vw, 66vw")}</span>{s.cm_logo()}<span class="sobre-foto"><span class="num">{i + 1:02d}</span><h3>{esc(t)}</h3>' + (f'<span class="bk-as-d">{esc(curto(d, 150))}</span>' if d and d.lower() != t.lower() and not ecoa(t, d) else '') + f'<span class="bk-mais">Ver o assunto {ICO["seta"]}</span></span></a>' for i, (r, t, d) in enumerate(its))
                return f'<section class="sec bk{alt}"><div class="wrap">{cab}<div class="bk-as-grade bk-as-fotos" data-car data-stg>{lis}</div><div class="car-pts"></div>{tb_}</div></section>'
            lis = ''.join(f'<a class="bk-as cartao" href="#/{esc(r)}"><span class="num">{i + 1:02d}</span><h3>{esc(t)}</h3>{f'<p class="mudo">{esc(d)}</p>' if d and d.lower() != t.lower() and not ecoa(t, d) else ''}<span class="bk-mais">{ICO["seta"]}</span></a>' for i, (r, t, d) in enumerate(its))
            return f'<section class="sec bk{alt}"><div class="wrap">{cab}<div class="bk-as-grade" data-stg>{lis}</div></div></section>'
        if k == 'docs':
            itens = list(dict.fromkeys(x for x in (b.get('lis') or []) if len(x) < 120))[:10]
            if not itens: return ''
            s.css('blocos'); tema = p['h1'].split(':')[0]
            bts = ''.join(f'<button type="button" class="doc-i" aria-pressed="false" data-t="{esc(x)}"><span class="doc-c-ic">{ICO["check"]}</span>{esc(x)}</button>' for x in itens)
            return (f'<section class="sec bk{alt}"><div class="wrap bk-docs" data-docs="{esc(tema)}"><div>{cab}<p class="mudo">{esc((b.get("ps") or ["Toque no que você já tem. A mensagem sai pronta com o que já está separado e o que falta."])[0])}</p></div>'
                    f'<div class="bk-docs-l">' + (f'<input type="checkbox" class="doc-tg sr" id="dt{idx}-{j}" aria-label="Mostrar todos os documentos">' if len(itens) > 6 else '') + f'<div class="doc-lista">{bts}</div>' + (f'<label class="doc-mais" for="dt{idx}-{j}">Ver os {len(itens)} documentos {ICO["mais"]}</label>' if len(itens) > 6 else '') + f'<div class="doc-pe"><span class="doc-c">Nenhum documento marcado</span><a class="bt doc-wa" target="_blank" rel="noopener" href="{esc(s.wa())}">{ICO["wa"]}Enviar a lista</a></div></div></div></section>')
        if k == 'prazo':
            return ''   # 28/dez: o prazo único ("2 meses") saiu; no lugar entra o 'Bom saber' com fatos da lei da área (fatos_lei), posto em pagina()
            m = re.search(r'<b>(\d+)\s*([^<]*)</b>', b.get('html') or ''); s.css('blocos')
            num = (f'<div class="bk-prazo-n pz"><svg viewBox="0 0 120 120" aria-hidden="true"><circle class="pz-t" cx="60" cy="60" r="54"/><circle class="pz-a" cx="60" cy="60" r="54" pathLength="100"/></svg>'
                   f'<b>{m.group(1)}</b><span>{esc(m.group(2) or "dias")}</span></div>') if m else ''
            ps = [x for x in (b.get('ps') or []) if 'Informe a data' not in x]
            lei = re.search(r'(Lei [\d.]+/\d{4}[^<]{0,60})', b.get('html') or '')
            return f'<section class="sec bk dq dq-prazo" data-dq><div class="wrap bk-prazo" data-rev>{num}<div>{s.olho(ol or "Prazo")}{s.titulo(h2, "h3")}{"".join(f"<p class=mudo>{esc(x)}</p>" for x in ps[:2])}' + (f'<p class="peq mudo">{esc(lei.group(1))}</p>' if lei else '') + '</div></div></section>'
        if k == 'abas':
            itens = b.get('itens') or []; s.css('blocos')
            intro = ''.join(f'<p>{esc(x)}</p>' for x in (b.get('ps') or [])[:3])
            if not itens: return f'<section class="sec bk{alt}"><div class="wrap">{cab}<div class="texto">{intro}</div></div></section>'
            aid = s.nid('ab')
            tabs = ''.join(f'<button type="button" role="tab" id="{aid}-t{i}" aria-controls="{aid}-p{i}">{esc(x["t"])}</button>' for i, x in enumerate(itens))
            pans = ''.join(f'<div role="tabpanel" id="{aid}-p{i}" aria-labelledby="{aid}-t{i}" class="texto"><h3>{esc(x["t"])}</h3>' + (f'<p>{esc(x["d"])}</p>' if x.get('d') else '') + ''.join(f'<p>{esc(y)}</p>' for y in x.get('ps', [])) + (f'<ul>{"".join(f"<li>{esc(y)}</li>" for y in x["lis"])}</ul>' if x.get('lis') else '') + '</div>' for i, x in enumerate(itens))
            s.css('interna')
            return f'<section class="sec bk dq dq-abas" data-dq><div class="wrap">{cab}<div class="texto bk-intro">{intro}</div><div class="bk-abas" data-abas><div class="bk-tabs" role="tablist">{tabs}</div><div class="bk-pans">{pans}</div></div></div></section>'
        if k == 'cartoes':
            itens = b.get('itens') or []
            if not itens: return ''
            rotas_area = {a['rota'] for a in s.M['areas']}
            if len(itens) >= 2 and all(isinstance(x, dict) and (x.get('rota') in rotas_area or x.get('area') in rotas_area) for x in itens):
                s.css('areas', 'a-cartoes')
                its = []
                for x in itens:
                    r = x.get('rota') or x.get('area'); a = next(a for a in s.M['areas'] if a['rota'] == r)
                    fa = next((q.get('foto') for q in s.M['assuntos'] if q.get('rota') == r), None)
                    its.append({'t': a['nome'], 'rota': r, 'd': a.get('lead') or x.get('d') or '', 'foto': fa})
                cards = ''.join(s.card_area(i, a) for i, a in enumerate(its))
                return f'<section class="sec bk a-cartoes{alt}"><div class="wrap">{cab}<div class="ac-grade ac-n{min(len(its), 6)}" data-car data-stg>{cards}</div><div class="car-pts"></div></div></section>'
            s.css('blocos')
            for x in itens:
                if isinstance(x, dict) and x.get('area') and not x.get('d'): x['d'] = corta_frase(next((a.get('lead') or '' for a in s.M['areas'] if a['rota'] == x['area']), ''))
            fotos = [(x.get('foto') if isinstance(x, dict) and isinstance(x.get('foto'), str) and x['foto'].startswith('photo-') else None) or (s.foto_de_rota(x['rota']) if isinstance(x, dict) and x.get('rota') else None) for x in itens]
            if not all(fotos):   # quadro de serviço sem link e sem foto: foto já vista ligada ao texto dele (banco de fotos)
                from banco import foto_por_texto
                for i, x in enumerate(itens):
                    if not fotos[i] and isinstance(x, dict): fotos[i] = foto_por_texto(x.get('t', '') + ' ' + (x.get('d') or ''), s.c.get('tel') or s.c['nome'], tirar=set(f for f in fotos if f))
            if all(fotos) and len(set(fotos)) == len(fotos):   # cada cartão com a foto dele: quadro com foto e texto por cima
                s.css('bk-fotos')
                tb2_ = ''
                if len(itens) > 8:   # mesma regra dos assuntos: até 8 quadros com foto de uma vez; o resto vira linha de links
                    tb2_ = '<p class="bk-tb mudo">Também: ' + ' · '.join((f'<a href="#/{esc(x["rota"])}">{esc(x["t"])}</a>' if x.get('rota') else esc(x['t'])) for x in itens[8:]) + '</p>'; itens = itens[:8]; fotos = fotos[:8]
                cs = ''.join((f'<a class="bk-cart bk-as-f cartao" href="#/{esc(x["rota"])}">' if x.get('rota') else '<div class="bk-cart bk-as-f cartao">') + f'<span class="foto">{img(fotos[i], "", "(max-width:860px) 85vw, 66vw")}</span>{s.cm_logo()}<span class="sobre-foto"><span class="num">{i + 1:02d}</span><h3>{esc(x["t"])}</h3>'
                             + (f'<span class="bk-as-d">{esc(curto(x["d"], 150))}</span>' if x.get("d") and x["d"].strip().lower() != x["t"].strip().lower() and not ecoa(x["t"], x["d"]) else '') + ('</span></a>' if x.get('rota') else '</span></div>') for i, x in enumerate(itens))
                return f'<section class="sec bk{alt}"><div class="wrap">{cab}<div class="bk-as-grade bk-as-fotos" data-car data-stg>{cs}</div><div class="car-pts"></div>{tb2_}</div></section>'
            cs = ''.join((f'<a class="bk-cart cartao" href="#/{esc(x["rota"])}">' if x.get('rota') else '<div class="bk-cart">') + f'<span class="num">{i + 1:02d}</span><h3>{esc(x["t"])}</h3>' + (f'<p class="mudo">{esc(x["d"])}</p>' if x.get("d") and x["d"].strip().lower() != x["t"].strip().lower() and not ecoa(x["t"], x["d"]) else '') + ('</a>' if x.get('rota') else '</div>') for i, x in enumerate(itens))
            return f'<section class="sec bk{alt}"><div class="wrap">{cab}<div class="bk-cart-grade" data-stg>{cs}</div></div></section>'
        if k == 'montador':
            s.css('blocos')
            ops = ''.join(f'<option>{esc(x["titulo"])}</option>' for x in s.M['situacoes']) + ''.join(f'<option>{esc(a["t"])}</option>' for a in s.M['assuntos'])
            return (f'<section class="sec bk{alt}"><div class="wrap bk-mont">{"<div>" + cab + "".join(f"<p class=mudo>{esc(x)}</p>" for x in (b.get("ps") or [])[1:3]) + "</div>"}'
                    f'<form class="mont" data-mont><label>Assunto<select name="assunto"><option value="">Escolha</option>{ops}</select></label>'
                    f'<label>Onde prefere conversar<select name="onde"><option value="">Tanto faz</option>' + (f'<option>Presencial em {esc(s.cid)}</option>' if s.cid else '') + '<option>On-line</option></select></label>'
                    f'<label>Melhor horário<select name="hora"><option value="">Qualquer horário</option><option>Manhã</option><option>Tarde</option><option>Fim do dia</option></select></label>'
                    f'<label>O que aconteceu<textarea name="caso" rows="4" placeholder="Conte em poucas linhas"></textarea></label>'
                    f'<div class="mont-pe"><p class="peq mudo">Nada fica guardado no site: a mensagem só é montada aqui e aberta no seu WhatsApp.</p><a class="bt mont-wa" href="{esc(s.wa())}" target="_blank" rel="noopener">{ICO["wa"]}Abrir no WhatsApp</a></div></form></div></section>')
        if k in ('como', 'compromissos') and ((s.M.get('etapas') or {}).get('itens')) and etapas_com_foto(s.M):   # etapas nas páginas internas: formato novo com foto, diferente do da página inicial
            e = s.M['etapas']; kk = 'e-zigue' if s.E.get('etapas') != 'e-zigue' else 'e-trilho'
            if p['tipo'] == 'contato': kk = 'e-trilho' if s.E.get('etapas') != 'e-trilho' else 'e-fotos'
            sub = (b.get('ps') or [''])[0]
            cab_e = f'{s.olho(ol or "Como funciona")}{s.titulo(h2 or e["h2"])}' + (f'<p class="lead">{esc(sub)}</p>' if sub else '')
            if kk != 'e-fotos': return s.etapas_novas(kk, cab_e, e['itens'], etapas_com_foto(s.M), ' bk' + alt)
        if False and k == 'compromissos' and ((s.M.get('etapas') or {}).get('itens')):   # (cartões de ícone: reprovados)
            s.css('etapas', 'e-cartoes'); e = s.M['etapas']; ics = ['wa', 'video', 'doc', 'check', 'relogio', 'pino']
            it = ''.join(f'<li class="ec-it" style="--i:{i}"><span class="ec-ic">{ICO[ics[i % len(ics)]]}</span><span class="num">{i + 1:02d}</span><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p></li>' for i, x in enumerate(e['itens']))
            sub = (b.get('ps') or [''])[0]
            return (f'<section class="sec bk e-cartoes{" faixa-m" if s.claro else alt}"><div class="wrap"><div class="cab ec-cab">{s.olho(ol or "Como funciona")}{s.titulo(h2 or e["h2"])}' + (f'<p class="lead">{esc(sub)}</p>' if sub else '') +
                    f'</div><ol class="ec-lista ec-n{min(len(e["itens"]), 6)}" data-car data-stg>{it}</ol><div class="car-pts"></div></div></section>')
        if k == 'onde' and s.c.get('rua'):
            s.css('onde', 'o-mapa')
            sec = s.mapa_sec(ol or 'Onde fica', h2 or 'Onde fica o escritório', (b.get('ps') or [None])[0])
            return sec.replace('<section class="sec o-mapa">', f'<section class="sec o-mapa{alt}">', 1)
        if k == 'portas' and p['tipo'] == 'contato':   # canais de contato em quadros (só o que o cliente informou)
            s.css('interna'); c_ = s.c; cs = []
            cs.append((ICO['wa'], 'WhatsApp', 'Conversar agora', 'Resposta em horário de atendimento', s.wa(p.get('wa')), True))
            cs.append((ICO['tel'], 'Telefone', c_['tel_fmt'], c_.get('horario') or '', f'tel:+55{c_["tel"]}', False))
            if c_.get('email'): cs.append((ICO['mail'], 'E-mail', c_['email'], 'Para enviar documentos', f'mailto:{c_["email"]}', False))
            if c_.get('rua'): cs.append((ICO['pino'], 'Endereço', c_['rua'], ' · '.join(x for x in (c_.get('bairro'), s.local()) if x), c_.get('maps') or '#', True))
            elif c_.get('instagram'): cs.append((ICO['insta'], 'Instagram', '@' + c_['instagram'].lstrip('@'), '', 'https://instagram.com/' + c_['instagram'].lstrip('@'), True))
            its = ''.join(f'<li><a class="cn-it" href="{esc(u)}"{" target=_blank rel=noopener" if ext else ""}><span class="cn-ic">{ic}</span><span class="cn-r">{esc(r)}</span><b>{esc(v)}</b>' + (f'<small>{esc(d_)}</small>' if d_ else '') + f'<span class="cn-s" aria-hidden="true">{ICO["seta"]}</span></a></li>' for ic, r, v, d_, u, ext in cs)
            return f'<section class="sec bk cn" data-dq><div class="wrap">{cab}<ul class="cn-g cn-n{len(cs)}" data-stg>{its}</ul></div></section>'
        if k in ('como', 'compromissos') and ((s.M.get('etapas') or {}).get('itens')) and etapas_com_foto(s.M):   # as etapas em quadros com foto (texto corrido e cartões sem foto: "sem vida")
            s.css('etapas', 'e-fotos'); e = s.M['etapas']; fs = etapas_com_foto(s.M)
            it = ''.join(f'<li class="ef-it cartao" style="--i:{i}"><span class="foto">{img(fs[i], "", "(max-width:860px) 80vw, 25vw")}</span><span class="ef-n" aria-hidden="true">{i + 1:02d}</span><span class="sobre-foto"><h3>{esc(x["t"])}</h3><p>{esc(x["d"])}</p></span></li>' for i, x in enumerate(e['itens']))
            return f'<section class="sec bk e-fotos{alt}"><div class="wrap">{cab}<ol class="ef-lista ec-n{min(len(e["itens"]), 6)}" data-car data-stg>{it}</ol><div class="car-pts"></div></div></section>'
        if k in ('quem', 'onde', 'texto', 'fim', 'portas', 'como', 'trilhas', 'compromissos'):
            html = b.get('html') or ''
            if k in ('quem', 'onde', 'portas', 'como', 'compromissos', 'trilhas'):
                corpo = ''.join(f'<p>{esc(x)}</p>' for x in (b.get('ps') or []))
                if k == 'trilhas': return ''   # 28/dez: lista de links repetidos do modelo ("Por onde começar") reprovada
                if k == 'trilhas':
                    ls = re.findall(r'<a href="#/([^"]+)"[^>]*>(.*?)</a>', html, re.S)
                    corpo = '<ol>' + ''.join(f'<li><a href="#/{esc(r)}">{esc(re.sub("<[^>]+>", " ", t).strip())}</a></li>' for r, t in ls) + '</ol>'
                if k == 'compromissos':
                    corpo = ''.join(f'<p>{esc(x)}</p>' for x in (b.get('ps') or [])[:1]) + '<ol>' + ''.join(f'<li><b>{esc(x["t"])}</b> {esc(x["d"])}</li>' for x in ((s.M.get("etapas") or {}).get("itens") or [])) + '</ol>'
                if k in ('portas', 'onde') and s.c.get('rua'):
                    corpo += f'<p><a href="{esc(s.c["maps"])}" target="_blank" rel="noopener">Ver no mapa</a></p>'
                if k == 'quem' and s.c.get('frase'):   # 31/dez: a frase que o cliente escreveu no formulário, em destaque, com o nome dele
                    s.css('p-perfil')
                    corpo = f'<blockquote class="pp-cit"><p>{esc(s.c["frase"])}</p><cite>{esc(s.c.get("pessoa") or s.c["nome"])}</cite></blockquote>' + corpo
                if k == 'quem' and s.c.get('formacao'):   # formação que o cliente informou, com as palavras dele
                    s.css('formacao')
                    corpo += '<h3 class="fm-t">Formação</h3><ul class="fm-lista">' + ''.join(f'<li>{esc(x)}</li>' for x in s.c['formacao']) + '</ul>'
                    if s.c.get('desde'): corpo += f'<p class="peq mudo">Advoga desde {int(s.c["desde"])}.</p>'
                if k == 'quem' and s.retratos:
                    s.css('blocos')
                    return f'<section class="sec bk{alt}"><div class="wrap bk-quem">{"<figure class=bk-quem-f data-rev data-dq>" + s.retrato(3 if len(s.retratos) > 3 else (1 if len(s.retratos) > 1 else 0)) + "</figure>"}<div>{cab}<div class="texto">{corpo}</div></div></div></section>'
                if k == 'quem':
                    s.css('interna'); c_ = s.c
                    txt = (f'<blockquote class="pp-cit"><p>{esc(c_["frase"])}</p><cite>{esc(c_.get("pessoa") or c_["nome"])}</cite></blockquote>' if c_.get('frase') else '') + ''.join(f'<p>{esc(x)}</p>' for x in (b.get('ps') or []))
                    try:
                        from banco import do_tema
                        cs_ = [y for t_ in ('reuniao', 'trabalho-escritorio', 'justica', 'assinatura') for y in do_tema(t_) if y != p.get('foto')]
                        fq_ = cs_[random.Random(str(c_.get('tel') or c_['nome']) + 'quem').randrange(min(len(cs_), 6))] if cs_ else None
                    except Exception: fq_ = None
                    if fq_:
                        s.css('qmf')   # sem retrato do cliente: foto de escritório em arco, com o cartão de quem atende por cima (nunca foto de pessoa)
                        form = ('<ul class="qmf-form">' + ''.join(f'<li>{ICO["check"]}<span>{esc(x)}</span></li>' for x in c_['formacao'][:5]) + '</ul>') if c_.get('formacao') else ''
                        cart = (f'<figcaption class="qmf-c"><b>{esc(c_.get("pessoa") or c_["nome"])}</b>' + (f'<span>{esc(c_["oab"])}</span>' if c_.get('oab') else '') + (f'<span>Advoga desde {int(c_["desde"])}</span>' if str(c_.get('desde') or '').isdigit() else '') + '</figcaption>')
                        return (f'<section class="sec bk qm qmf{alt}" data-fx="3d"><div class="wrap qmf-g"><figure class="qmf-fig" data-rev="vira" data-dq><span class="foto">{img(fq_, "", "(max-width:860px) 90vw, 40vw")}</span>{cart}</figure>'
                                f'<div>{cab}<div class="texto qm-txt" data-rev>{txt}</div>' + (f'<p class="olho">Formação</p>{form}' if form else '') + f'<div class="bts">{s.bt_wa("Falar com o escritório", p.get("wa"))}</div></div></div></section>')
                    ano = f'<p class="qm-ano" data-dq><b>{int(c_["desde"])}</b><span>ano em que começou a advogar</span></p>' if str(c_.get('desde') or '').isdigit() else f'<div class="qm-marca" data-dq aria-hidden="true">{s.marca(True)}</div>'
                    form = ('<p class="olho">Formação</p><ul class="fm-lista">' + ''.join(f'<li>{esc(x)}</li>' for x in c_['formacao']) + '</ul>') if c_.get('formacao') else ''
                    quem = f'<p class="qm-nome">{esc(c_["pessoa"])}' + (f'<small>{esc(c_["oab"])}</small>' if c_.get('oab') else '') + '</p>' if c_.get('pessoa') else ''
                    return f'<section class="sec bk qm{alt}"><div class="wrap qm-g"><div>{cab}<div class="texto qm-txt" data-rev>{txt}</div>{s.bt_wa("Falar com o escritório", p.get("wa"))}</div><aside class="qm-painel" data-rev>{ano}{quem}{form}</aside></div></section>'
                s.css('interna')
                return f'<section class="sec bk bk-pn{alt}"><div class="wrap"><div class="bk-pn-in" data-rev>{cab}<div class="texto">{corpo}</div><div class="bts">{s.bt_wa("Falar no WhatsApp", p.get("wa"))}</div></div></div></section>'
            corpo = re.sub(r'^\s*(Compartilhar)?', '', html)
            hs = {re.sub(r'<[^>]+>|\s+', ' ', x).strip().lower() for bb in p['blocos'] for x in re.findall(r'<h[234][^>]*>(.*?)</h[234]>', bb.get('html') or '', re.S)} | {(bb.get('h2') or '').strip().lower() for bb in p['blocos']}
            def tira_indice(m):
                lis = [re.sub(r'<[^>]+>|\s+', ' ', x).strip().lower() for x in re.findall(r'<li>(.*?)</li>', m.group(0), re.S)]
                return '' if lis and sum(x in hs for x in lis) >= max(2, len(lis) // 2) else m.group(0)
            corpo = re.sub(r'<ul>.*?</ul>', tira_indice, corpo, flags=re.S)
            corpo = re.sub(r'<ol\b[^>]*>.*?</ol>', lambda m: re.sub(r'<li>\s*\d{1,2}[.)]?\s*(?=[A-ZÀ-Ú])', '<li>', m.group(0)), corpo, flags=re.S)   # "1Confira" numa lista que já numera
            corpo = re.sub(r'<ol>(?:\s*<li>\s*<a href="#[^"]*"[^>]*>.*?</a>\s*</li>)+\s*</ol>', '', corpo, flags=re.S)   # índice do modelo no fim do artigo
            for _ in range(3): corpo = re.sub(r'(</(?:ul|ol|p|h[2-4])>)\s*<a href="https://wa\.me/[^"]*"[^>]*>[^<]*</a>', r'\1', corpo)   # botões do modelo que viravam link solto
            corpo = re.sub(r'<p>\s*(Fale com o escritório|Conversar sobre o meu caso|Falar no WhatsApp)\s*</p>', '', corpo)
            corpo = re.sub(r'(</(?:p|ul|ol|h[2-4])>)\s*(?:<a\b[^>]*>.*?</a>\s*)+', r'\1', corpo, flags=re.S)   # links soltos do modelo no fim do artigo (ferramentas, outros artigos): saem
            corpo = re.sub(r'(</(?:p|ul|ol|h[2-4]|div)>)[^<]{0,40}(?:<a\b[^>]*>(?:(?!</a>).)*</a>\s*)+', r'\1', corpo, flags=re.S)   # "Faça a conta" + links para ferramentas (calculadora não entra)
            corpo = re.sub(r'(?:\s*<a\b[^>]*>(?:(?!</a>).)*</a>)+\s*$', '', corpo, flags=re.S)
            corpo = re.sub(r'(</(?:div|section|blockquote|table|figure)>)\s*(?:<a\b[^>]*>(?:(?!</a>).)*</a>\s*){2,}', r'\1', corpo, flags=re.S)
            if k == 'texto':   # blocos do modelo que a leitura não reconhece (fatos com número grande, seletor de situação) chegam como texto cru: arrumar para não sair título vazio nem número colado e sobreposto no celular (01/jan/2027)
                if re.fullmatch(r'\s*(?:<h2>(?:(?!</h2>).)*</h2>)?\s*<ul>(?:\s*<li>\s*<a href="#/[^"]*"[^>]*>(?:(?!</a>).)*</a>\s*</li>)+\s*</ul>\s*', corpo, re.S): return ''   # "Direto ao problema": lista só de links para assuntos que já estão nos quadros da página (no celular era um bloco a mais numa página de 10 telas)
                if re.search(r'<li>\s*\d+\s*<b>', corpo): return ''   # trilha "Próximo passo" do modelo (1Entenda o problemaVocê está aqui...): os passos já estão no funil e na chamada
                corpo = re.sub(r'<h[3-4]>\s*</h[3-4]>', '', corpo)
                corpo = re.sub(r'</b>(?=[A-Za-zÀ-ÿ])', '</b>: ', corpo)   # "Nome negativadoquando o registro está errado"
                corpo = re.sub(r'<b>(\d[\d.,]*)(?=[A-Za-zÀ-ÿ])', r'<b>\1 ', corpo)
                corpo = re.sub(r'<b>([^<]{1,28})</b>\s*<p>((?:(?!</p>).)*)</p>\s*<em>((?:(?!</em>).)*)</em>', lambda m: f'<p><strong>{m.group(1).strip()}.</strong> {m.group(2).strip()} ({m.group(3).strip()})</p>', corpo, flags=re.S)
            if k == 'texto' and h2 and not corpo.lstrip().startswith('<h2'): corpo = f'<h2>{esc(h2)}</h2>' + corpo
            if k == 'fim':
                ps = ''.join(f'<p>{esc(x)}</p>' for x in (b.get('ps') or []))
                fq = ''.join(f'<details class="fq"><summary><span>{esc(q["q"])}</span><i aria-hidden="true">{ICO["mais"]}</i></summary><div class="fq-r texto">{q["a"]}</div></details>' for q in (b.get('faq') or []))
                s.css('faq')
                return f'<section class="sec-c bk"><div class="wrap estreito"><div class="texto bk-fim">{ps}</div>{fq}</div></section>'
            return f'<section class="sec-c bk"><div class="wrap estreito"><article class="texto">{corpo}</article></div></section>'
        if b.get('faq'): return s.faq(b['faq'], h2 or 'Dúvidas', ol or 'Dúvidas', mais=False)
        corpo = ''.join(f'<p>{esc(x)}</p>' for x in (b.get('ps') or [])) + (f'<ul>{"".join(f"<li>{esc(x)}</li>" for x in b["lis"][:12])}</ul>' if b.get('lis') else '')
        return f'<section class="sec bk{alt}"><div class="wrap">{cab}<div class="texto">{corpo}</div></div></section>' if corpo.strip() else ''

    def servicos_area(s, p, feito):
        """31/dez: os serviços que o cliente escreveu no formulário para a área aparecem DENTRO da página dela, com as palavras dele
        (regra do Eliel: uma página por área, com os serviços dentro, nunca uma página por serviço). Só entra o que a página ainda não mostra."""
        SA = s.X.get('servicos_area') or {}
        if not SA: return ''
        _n = lambda x: re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(x).lower()).encode('ascii', 'ignore').decode()).strip()
        nome = next((a['nome'] for a in s.M['areas'] if a.get('rota') == p['rota']), p.get('h1') or '')
        ls = next((v for k, v in SA.items() if _n(k) == _n(nome)), None) or next((v for k, v in SA.items() if _n(k) in _n(nome) or _n(nome) in _n(k)), None) or []
        txt = _n(re.sub(r'<[^>]+>', ' ', H.unescape(feito)))
        if not ls or all(_n(x) in txt for x in ls): return ''
        ls = ls[:8]; s.css('areas', 'a-mosaico')
        from banco import foto_por_texto
        usados = set(); it = ''
        for i, t in enumerate(ls):
            f = foto_por_texto(t + ' ' + nome, s.c.get('tel') or s.c['nome'], tirar=usados) or next((x for x in (s.foto_banco(i + k) for k in range(len(s.banco or []) or 1)) if x and x not in usados), None) or s.foto_banco(i)
            usados.add(f)
            it += (f'<a class="am-it am-{i % 5} cartao" href="{esc(s.wa(f"Olá! Vim pelo site e gostaria de falar sobre {t}."))}" target="_blank" rel="noopener"><span class="foto">{img(f, "", "(max-width:860px) 82vw, 40vw")}</span>'
                   f'<span class="sobre-foto"><h3>{esc(t)}</h3><span class="am-d">Falar sobre este serviço no WhatsApp</span></span></a>')
        cab = f'<div class="cab cab-l"><div>{s.olho(nome)}{s.titulo("Serviços nesta área")}</div></div>'
        return f'<section class="sec a-mosaico sv-cli"><div class="wrap">{cab}<div class="am-grade am-n{min(len(ls), 5)}" data-car data-stg>{it}</div><div class="car-pts"></div></div></section>'

    def pagina(s, p, idx):
        if p['tipo'] == '404':
            s.css('pagcab')
            return (f'<section class="pg" data-rota="404" data-title="Página não encontrada | {esc(s.c["nome"] if len(s.c["nome"]) <= 34 else (s.c.get("curta") or re.sub(r"(\s+(de|do|da|dos|das|e|em))+$", "", s.c["nome"][:34].rsplit(" ", 1)[0])))}"><header class="pcab h-tipo p404"><div class="wrap"><p class="olho">Erro 404</p><h1>Esta página <em>não existe</em></h1>'
                    f'<p class="lead">O endereço pode ter mudado. Volte ao início ou fale direto com o escritório.</p><div class="bts"><a class="bt" href="#/">Voltar ao início</a>{s.bt_wa(cls="bt bt-l")}</div></div></header></section>')
        partes = [s.pag_cab(p, idx)]
        for j, b in enumerate(p['blocos']):
            try: partes.append(s.bloco(b, p, idx, j))
            except Exception as e: print('bloco ignorado', p['rota'], b['k'], e)
        fim = ''
        if p['tipo'] in ('cidade', 'online', 'area') and not any(b['k'] == 'chamada' for b in p['blocos']): fim = s.chamada(None, p.get('wa'))
        blocos = [x for x in partes[1:] if x]
        if blocos and blocos[-1].lstrip().startswith('<section class="sec cham') : fim, blocos = blocos[-1] + fim, blocos[:-1]
        if p['tipo'] == 'area':
            sv = s.servicos_area(p, ' '.join(partes))
            if sv: blocos.insert(min(1, len(blocos)), sv)
        if p['tipo'] == 'cidade':
            loc = s.locais_cidade(p)
            if loc: blocos.append(loc)
        if p['tipo'] == 'o-escritorio':
            nr = s.numeros_reais(p)
            if nr: blocos.insert(min(1, len(blocos)), nr)
            eq_ = s.equipe()   # 31/dez: sócios e equipe do formulário, logo depois de quem atende
            if eq_:
                iq = next((i for i, x in enumerate(blocos) if 'bk-quem' in x or 'class="sec qm' in x), min(2, len(blocos) - 1))
                blocos.insert(iq + 1, eq_)
        if p['tipo'] == 'cidade':   # segundo destaque das páginas de cidade: os números reais do escritório
            nr = s.numeros_reais(p)
            if nr: blocos.insert(min(2, len(blocos)), nr)
        if p['tipo'] == 'contato':   # segundo destaque do contato: o horário em letra grande
            hd = s.horario_destaque()
            if hd: blocos.insert(min(1, len(blocos)), hd)
        if p['tipo'] == 'contato' and s.M.get('faq') and not any(b['k'] == 'faq' for b in p['blocos']):   # as perguntas gerais moram aqui (saíram da página inicial)
            fq = s.faq(s.M['faq'][:4] if any(x['rota'] == 'perguntas-frequentes' for x in s.M['paginas']) else None, 'Antes do <em>primeiro contato</em>', 'Perguntas frequentes')   # com a página de perguntas no site, o contato mostra só 4 e leva a ela (as mesmas 10 nas duas páginas eram página repetida para o Google)
            if fq: blocos.append(fq)
        fmt = s.formato(p)
        if p['tipo'] == 'artigo':   # o resumo do artigo em destaque, antes do texto (os pontos são do próprio artigo, reescritos com o resto)
            pts = [x for x in (p.get('pontos') or []) if 30 < len(x) < 240][:3]
            if len(pts) >= 2 and blocos:
                s.css('interna')
                blocos.insert(0, '<section class="sec-c dq dq-resumo" data-dq><div class="wrap"><p class="olho">Em resumo</p><ol class="dqr dqr-n' + str(len(pts)) + '" data-stg>' + ''.join(f'<li><span class="dq-n" aria-hidden="true">{i + 1:02d}</span><p>{esc(x)}</p></li>' for i, x in enumerate(pts)) + '</ol></div></section>')
        if p['tipo'] in ('area', 'assunto') and len(s.M['situacoes']) >= 2:
            i_f = next((i for i, h_ in enumerate(blocos) if 'data-funil=' in h_[:400]), None)
            fn = blocos.pop(i_f) if i_f is not None else None
            if fn is None:
                try: fn = s.bloco({'k': 'funil', 'h2': 'Qual destas é a <em>sua situação?</em>' if False else None}, p, idx, 90)
                except Exception: fn = None
            if fn:
                s.css('interna')
                blocos.insert(0, fn if 'data-funil="guiado"' in fn[:300] else re.sub(r'<section class="sec ([^"]*)"', lambda m: f'<section class="sec {m.group(1).replace(" alt", "")} dq-funil" data-dq', fn, count=1))
        if p['tipo'] in ('area', 'assunto', 'cidade', 'online'):
            dq = s.destaque(p, idx, fmt)
            if dq and blocos: blocos.insert(min(len(blocos), 2), dq)
            if p['tipo'] == 'area':
                lei = s.fatos_lei(p)
                if lei: blocos.insert(min(len(blocos), 3), lei)
            pal = [t_ for t_, _ in s.pontos_de(p)] if p['tipo'] != 'cidade' else [a.get('curto') or a['nome'] for a in s.M['areas']]
            if p['tipo'] == 'area': pal += [x['titulo'] for x in s.M['situacoes'] if (x.get('area') or '').lower() in {(s.area_de(p) or {}).get('curto', '').lower(), (s.area_de(p) or {}).get('nome', '').lower()}][:4]
            pal = [w for w in dict.fromkeys(pal) if len(w) < 44]
            if len(pal) >= 3: partes[0] += s.faixa(pal).replace('class="marq-box', 'class="marq-box marq-int', 1)
        cab, corpo = partes[0], ''.join(blocos)
        if fmt: cab, corpo = s.aplica_formato(fmt, p, idx, cab, blocos)
        liga = s.ligacoes(p, cab + corpo) if p['tipo'] in ('area', 'assunto') else ''
        return f'<section class="pg" data-rota="{esc(p["rota"])}" data-title="{esc(p["title"])}" data-desc="{esc(p["desc"])}" data-wa="{esc(p.get("wa") or s.c["waPadrao"])}" hidden>{cab}{corpo}{liga}{fim}</section>'
    def locais_cidade(s, p):
        """fórum, Justiça do Trabalho e INSS da cidade (banco de locais conferidos no site oficial; nada inventado)"""
        try:
            from locais import da_cidade, tipos_do_site, NOMES
        except Exception: return ''
        nome = next((x['nome'] for x in (s.M.get('cidades') or []) if x['rota'] == p['rota']), None)
        if not nome or not s.c.get('uf'): return ''
        d = da_cidade(nome, s.c['uf']) or {}
        tipos = [t for t in tipos_do_site([a['nome'] for a in s.M['areas']] + [x.get('t', '') for a in s.M['areas'] for x in (a.get('assuntos') or [])]) if (d.get(t) or {}).get('nome') and (d.get(t) or {}).get('fonte')]
        if not tipos: return ''
        s.css('locais')
        rot = {'forum': 'Fórum', 'trabalho': 'Justiça do Trabalho', 'inss': 'INSS'}
        ics = {'forum': 'doc', 'trabalho': 'check', 'inss': 'relogio'}
        cards = ''
        for t in tipos:
            x = d[t]
            cards += (f'<li class="loc-c"><span class="loc-ic">{ICO.get(ics[t], ICO["pino"])}</span><p class="olho">{rot[t]}</p><h3>{esc(x["nome"])}</h3>'
                      + (f'<p class="mudo">{esc(x["endereco"])}</p>' if x.get('endereco') else '') + (f'<p class="peq mudo">{esc(x["obs"])}</p>' if x.get('obs') else '')
                      + f'<a class="loc-f" href="{esc(x["fonte"])}" target="_blank" rel="noopener">Ver no site oficial {ICO["seta"]}</a></li>')
        nomes = [rot[t] for t in tipos]; tit = (', '.join(nomes[:-1]) + ' e ' + nomes[-1]) if len(nomes) > 1 else nomes[0]
        return (f'<section class="sec bk locais"><div class="wrap"><div class="cab">{s.olho("Endereços úteis")}<h2>{esc(tit)} em {esc(nome)}</h2></div>'
                f'<ul class="loc-g loc-n{len(tipos)}"{" data-car data-stg" if len(tipos) > 1 else ""}>{cards}</ul>{"<div class=car-pts></div>" if len(tipos) > 1 else ""}<p class="peq mudo loc-pe">Endereços públicos, para referência. Antes de ir, confira o horário de atendimento no site do órgão.</p></div></section>')
    def ligacoes(s, p, ja):
        """links no fim da página de área e de assunto: assuntos da área, outras áreas e cidades atendidas (o texto da página não apontava para nada do site)"""
        rotas = {q['rota'] for q in s.M['paginas']}
        linkados = set(re.findall(r'href="#/([^"]+)"', ja))
        area = next((a for a in s.M['areas'] if p['rota'] == a['rota'] or p['rota'].startswith(a['rota'] + '/')), None)
        grupos = []
        if area:
            ass = [x for x in (area.get('assuntos') or []) if x.get('rota') in rotas and x['rota'] != p['rota'] and x['rota'] not in linkados]
            if p['tipo'] == 'assunto' and area['rota'] in rotas: ass = [{'t': area['nome'], 'rota': area['rota']}] + ass
            if ass: grupos.append(('Nesta área' if p['tipo'] == 'area' else 'Veja também', ass[:8]))
        outras = [a for a in s.M['areas'] if a is not area and a['rota'] in rotas]
        prox = ''
        if outras:   # a próxima área em letra grande (as outras já estão no menu e no rodapé)
            ars = [a for a in s.M['areas'] if a['rota'] in rotas]; i0 = ars.index(area) if area in ars else -1
            nx = ars[(i0 + 1) % len(ars)]
            if nx is area: nx = outras[0]
            prox = (f'<a class="prox" href="#/{esc(nx["rota"])}" data-dq><span class="prox-o">Próxima área</span><span class="prox-t">{esc(nx["nome"])}</span>'
                    + (f'<span class="prox-d">{esc(curto(nx.get("lead") or "", 110))}</span>' if nx.get('lead') else '') + f'<span class="prox-s" aria-hidden="true">{ICO["seta"]}</span></a>')
        cids = [{'t': x['nome'], 'rota': x['rota']} for x in (s.M.get('cidades') or []) if x.get('rota') in rotas]
        if cids: grupos.append(('Atendimento em', cids[:6]))
        if not grupos and not prox: return ''
        s.css('liga')
        gs = ''.join(f'<div class="liga-gr"><p class="olho">{esc(t)}</p><ul class="liga-l">' + ''.join(f'<li><a href="#/{esc(x["rota"])}">{esc(curto(x["t"], 60))}</a></li>' for x in its) + '</ul></div>' for t, its in grupos)
        return f'<nav class="sec-c liga" aria-label="Mais páginas do site"><div class="wrap">{prox}<div class="liga-g">{gs}</div></div></nav>'

    # ---------------- formatos das páginas internas (um por tipo, escolhido por site)
    def formato(s, p):
        t = p['tipo']
        if t in ('area', 'assunto'):
            ls = PECAS['fmt_area']; f = s.E.get('fmt_area') or ls[0]
            if t == 'assunto': f = ls[(ls.index(f) + 1) % len(ls)]          # assunto sai diferente da área
            if f == 'pf-painel' and (s.E['pagcab'] == 'h-tipo' or len([x for x in (p.get('pontos') or []) if len(x) < 110]) < 3): f = 'pf-capitulos' if f != 'pf-capitulos' else 'pf-guia'
            return f
        if t == 'artigo': return s.E.get('fmt_art') or 'pa-leitura'
        if t == 'cidade':
            f = s.E.get('fmt_cid') or 'pcid-radar'
            if f == 'pcid-radar' and not s.cidade_geo(p): f = 'pcid-faixas'
            return f
        return None
    def cidade_geo(s, p):
        nome = next((x['nome'] for x in s.M['cidades'] if x['rota'] == p['rota']), None) or s.cid
        if not nome or not s.c.get('uf') or not s.cid: return None
        g, b = geo(nome, s.c['uf']), geo(s.cid, s.c['uf'])
        return (nome, g, b) if g and b else None
    def ids_secoes(s, blocos, idx):
        out, its = [], []
        for j, h in enumerate(blocos):
            m = re.search(r'<h2\b[^>]*>(.*?)</h2>', h, re.S); ab = re.match(r'\s*<section\b[^>]*>', h)
            if not ab: out.append(h); continue
            idm = re.search(r'\bid="([^"]+)"', ab.group(0)); sid = idm.group(1) if idm else f'sec-{idx}-{j}'
            if not idm: h = h.replace('<section ', f'<section id="{sid}" ', 1)
            if m:
                rot = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', m.group(1)))).strip()
                if rot: its.append((sid, curto(rot, 40)))
            out.append(h)
        return out, its
    def sumario(s, its, p, rot='Nesta página'):
        bts = ''.join(f'<li><button type="button" data-ir="{sid}">{esc(t)}</button></li>' for sid, t in its)
        return f'<aside class="pf-sum" data-sum aria-label="{esc(rot)}"><p class="olho">{esc(rot)}</p><ol>{bts}</ol><div class="pf-sum-wa">{s.bt_wa("Falar no WhatsApp", p.get("wa"), "bt bt-l")}</div></aside>'
    def faixa_foto(s, p, idx, palavra):
        foto = None
        try:   # foto ligada ao texto da página (banco de fotos já vistas), diferente da do cabeçalho; nunca uma foto qualquer
            from banco import foto_por_texto
            foto = foto_por_texto(' '.join(x for x in (palavra, p.get('h1'), p.get('lead')) if x)[:200], s.c.get('tel') or s.c['nome'], tirar={p.get('foto')} - {None})
        except Exception: pass
        foto = foto or p.get('foto') or s.foto_banco(idx + 5)
        return f'<figure class="pf-faixa" data-dq aria-hidden="true"><span class="pf-fx-img" data-px=".1">{img(foto, "", "100vw")}</span><span class="pf-fx-t">{esc(palavra)}</span></figure>'
    def leitura_meta(s, cab, blocos):
        txt = re.sub(r'<[^>]+>', ' ', ''.join(blocos)); n = max(1, round(len(txt.split()) / 200))
        quem = s.c.get('pessoa') or s.c['nome']; oab = s.c.get('oab') or ''
        return cab   # tempo de leitura e quem escreve agora ficam na barra de quadros do topo do artigo (fatos)
    def aplica_formato(s, f, p, idx, cab, blocos):
        s.css(f)
        area = (p.get('h1') or '').split(':')[0].strip()
        if f in ('pf-guia', 'pa-leitura'):
            blocos, its = s.ids_secoes(blocos, idx)
            if f == 'pa-leitura':   # títulos de dentro do artigo também entram no sumário
                novos = []
                for h in blocos:
                    def poe(m):
                        if 'id=' in m.group(1): return m.group(0)
                        sid = s.nid('cap'); its.append((sid, curto(re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', m.group(2)))).strip(), 40))); return f'<h2 id="{sid}"{m.group(1)}>{m.group(2)}</h2>'
                    novos.append(re.sub(r'<h2([^>]*)>(.*?)</h2>', poe, h, flags=re.S) if 'class="texto"' in h else h)
                blocos = novos; cab = s.leitura_meta(cab, blocos)
                autor = (f'<aside class="pa-autor" data-rev><span class="pa-a-f">{s.retrato(0) if s.retratos else s.marca()}</span><div><p class="olho">Quem escreve</p><p class="pa-nome">{esc(s.c.get("pessoa") or s.c["nome"])}</p>'
                         f'<p class="mudo">{esc(" · ".join(x for x in (s.c.get("oab"), s.c["nome"] if s.c.get("pessoa") else "") if x))}</p><p class="peq mudo">Conteúdo informativo. Cada caso depende dos documentos e da situação de quem procura o escritório.</p></div></aside>')
                blocos = blocos + [autor]
            return cab, f'<div class="pf-guia{" pa-leitura" if f == "pa-leitura" else ""}">{"".join(blocos)}</div>'
        if f == 'pf-capitulos': return cab, '<div class="pf-capitulos">' + ''.join(blocos) + '</div>'
        if f in ('pf-faixas', 'pcid-faixas'):
            nome = area if f == 'pf-faixas' else (next((x['nome'] for x in s.M['cidades'] if x['rota'] == p['rota']), None) or s.cid or area)
            if len(blocos) > 1: blocos = blocos[:1] + [s.faixa_foto(p, idx, nome)] + blocos[1:]
            return cab, '<div class="pf-faixas">' + ''.join(blocos) + '</div>'
        if f == 'pf-painel':
            pts = [x for x in (p.get('pontos') or []) if len(x) < 110][:5]
            foto = p.get('foto') or s.foto_banco(idx + 3)
            tiles = ''.join(f'<div class="pb-t"><span class="num">{i + 1:02d}</span><p>{esc(x)}</p></div>' for i, x in enumerate(pts))
            bento = (f'<section class="sec pf-bento"><div class="wrap"><div class="pb-grade" data-stg>{tiles}<div class="pb-t pb-foto">{img(foto, "", "(max-width:860px) 100vw, 40vw")}</div>'
                     f'<div class="pb-t pb-wa"><p class="olho">{esc(area)}</p><p class="pb-wa-t">Conte o que aconteceu e receba a orientação sobre o próximo passo.</p>{s.bt_wa("Falar no WhatsApp", p.get("wa"))}</div></div></div></section>')
            return cab, bento + '<div class="pf-painel">' + ''.join(blocos) + '</div>'
        if f == 'pa-revista':
            cab = s.leitura_meta(cab, blocos)
            if p.get('lead'):
                for i, h in enumerate(blocos):
                    if 'class="texto"' in h:
                        ps = [m.end() for m in re.finditer(r'</p>', h)]
                        if len(ps) >= 2: blocos[i] = h[:ps[1]] + f'<blockquote class="pa-cit" aria-hidden="true">{esc(p["lead"])}</blockquote>' + h[ps[1]:]; break
            return cab, '<div class="pa-revista">' + ''.join(blocos) + '</div>'
        if f == 'pcid-radar':
            nome, (la, lo), (bla, blo) = s.cidade_geo(p)
            import math
            km = round(6371 * 2 * math.asin(math.sqrt(math.sin(math.radians(la - bla) / 2) ** 2 + math.cos(math.radians(la)) * math.cos(math.radians(bla)) * math.sin(math.radians(lo - blo) / 2) ** 2)))
            pts = []
            lista = [(nome, (la, lo))] + ([(s.cid, (bla, blo))] if s.cid != nome else []) + [(n, geo(n, s.c['uf'])) for n in (s.c.get('cidades') or []) if n not in (nome, s.cid)]
            lista = [(n, g) for n, g in lista if g][:9]
            mx = max([abs(g[0] - la) for _, g in lista] + [abs(g[1] - lo) for _, g in lista] + [.15])
            rota = {x['nome']: x['rota'] for x in s.M['cidades']}
            for i, (nm, (a_, o_)) in enumerate(lista):
                x = min(88, max(12, 50 + (o_ - lo) / mx * 38)); y = min(90, max(10, 50 - (a_ - la) / mx * 38)); cls = ' or-sede' if nm == s.cid else ''
                cls += ' or-aqui' if i == 0 else ''
                pts.append(f'<span class="or-pt{cls}" style="left:{x:.1f}%;top:{y:.1f}%;--i:{i}"><i></i><span>{esc(nm)}</span></span>')
            s.css('onde', 'o-radar')
            frase = (f'{esc(nome)} fica a cerca de <b>{km} km</b> de {esc(s.cid)}, em linha reta, onde está o escritório. O atendimento pode ser presencial, com horário combinado, ou on-line.'
                     if nome != s.cid else f'O escritório fica em <b>{esc(s.cid)}</b>. As cidades em volta também são atendidas, presencialmente com horário combinado ou on-line.')
            d = next((b_.get('dados') for b_ in p['blocos'] if b_['k'] == 'cidade-dados' and b_.get('dados')), None)
            extra = ''; bts = s.bt_wa("Combinar o atendimento", p.get("wa"))
            if d:   # SEO local: o lado, o endereço, como chegar saindo da cidade e as vizinhas (scripts/cidades.py)
                pre = {'norte': 'ao norte', 'sul': 'ao sul', 'leste': 'a leste', 'oeste': 'a oeste'}.get(d['lado'], 'a ' + d['lado'])
                frase = frase.replace(f'<b>{km} km</b> de', f'<b>{km} km</b> {pre} de', 1)
                rota_url = 'https://www.google.com/maps/dir/?api=1&origin=' + urllib.parse.quote(f"{d['cidade']} - {d['uf']}", safe='') + '&destination=' + urllib.parse.quote(d['end'] or f"{d['sede']} - {d['uf']}", safe='')
                bts = f'<div class="bts"><a class="bt" href="{esc(rota_url)}" target="_blank" rel="noopener">{ICO["pino"]}Rota de {esc(d["cidade"])}</a>{s.bt_wa("Falar no WhatsApp", p.get("wa"), cls="bt bt-l")}</div>'
                if s.c.get('rua'): extra += f'<p class="om-l cd-end">{ICO["pino"]}<span>{esc(d["end"])}</span></p>'
                viz = ''.join((f'<li><a class="chip" href="#/{esc(v["rota"])}">{esc(v["nome"])}<small>{v["km"]} km</small></a></li>' if v.get('rota') else f'<li><span class="chip">{esc(v["nome"])}<small>{v["km"]} km</small></span></li>') for v in d.get('vizinhas') or [])
                if viz: bts += f'<div class="cd-viz"><p class="olho">Cidades vizinhas também atendidas</p><ul class="op-cid">{viz}</ul></div>'
                s.css('cidade-dados')
            radar = (f'<section class="sec pcid-mapa cd"><div class="wrap pcid-grade"><div class="or-radar" aria-hidden="true"><span class="or-anel"></span><span class="or-anel"></span><span class="or-anel"></span><span class="or-varre"></span>{"".join(pts)}</div>'
                     f'<div class="pcid-txt" data-rev><p class="olho">Distância até o escritório</p>' + (f'<p class="pcid-n" data-dq><b>{km}</b><span>km em linha reta<br>até o escritório</span></p>' if nome != s.cid and km else '') + f'<p class="pcid-km">{frase}</p>{extra}{bts}</div></div></section>')
            return cab, radar + '<div class="pcid">' + ''.join(blocos) + '</div>'
        return cab, ''.join(blocos)

    # ================================================================ MONTAGEM
    def fontes(s):
        par = PARES[s.T['par']]; FON = f'{SK}/etapa1/fontes'
        def b64(n):
            f = f'{FON}/{n}.woff2'; return base64.b64encode(open(f, 'rb').read()).decode() if os.path.exists(f) else None
        out = []
        tn, ti, xn = b64(par[1] + '-n'), b64(par[1] + '-i'), b64(par[3] + '-n')
        lg = ';font-stretch:62% 125%' if par[1] == 'archivo' else ''
        if tn: out.append(f"@font-face{{font-family:'T';src:url(data:font/woff2;base64,{tn}) format('woff2');font-weight:100 900;font-style:normal;font-display:block{lg}}}")
        if ti: out.append(f"@font-face{{font-family:'T';src:url(data:font/woff2;base64,{ti}) format('woff2');font-weight:100 900;font-style:italic;font-display:block{lg}}}")
        if xn: out.append(f"@font-face{{font-family:'X';src:url(data:font/woff2;base64,{xn}) format('woff2');font-weight:300 900;font-style:normal;font-display:block}}")
        return '\n'.join(out), par[4]
    def montar(s):
        M = s.M; c = s.c; D = s.D
        corpo_home = s.faixas(s.acalma(s.dosa(s.sem_repetir(s.home()))), home=True)
        # "quem atende" com a MESMA foto da capa: no celular a foto aparece uma vez só (a página inicial passava de 11 telas)
        _cap = re.search(r'<section class="capa[^"]*"[^>]*>.*?</section>', corpo_home, re.S)
        _pf = re.search(r'<section class="sec p-retrato[^"]*"[^>]*>.*?<figure class="pr-fig"[^>]*><img src="([^"]{200,})"', corpo_home, re.S)
        if _cap and _pf and _pf.group(1) in _cap.group(0):
            corpo_home = corpo_home.replace('<section class="sec p-retrato', '<section class="sec pr-mesma p-retrato', 1)
        if not any(p['rota'] == 'politica-de-cookies' for p in M['paginas']) and any(p['tipo'] == 'legal' for p in M['paginas']):
            mod = next(p for p in M['paginas'] if p['tipo'] == 'legal'); nome_ = c['nome']
            txt = ('<h2>O que são cookies</h2><p>Cookies são pequenos arquivos que um site grava no seu navegador para lembrar de uma visita ou para medir como as páginas são usadas.</p>'
                   '<h2>O que este site usa</h2><p>Este site não usa cookies de publicidade e não vende dados de quem o visita.</p>'
                   '<ul><li>Para medir as visitas (quantas pessoas entram, quais páginas são mais vistas e em quais botões de contato tocam), o site pode usar o Google Analytics, que grava cookies de medição no seu navegador. Essa medição só é ligada se você tocar em Aceitar no aviso de cookies.</li>'
                   '<li>O seu navegador guarda a sua escolha (aceitar ou recusar) e a informação de que você já viu a abertura do site, para não perguntar de novo a cada página.</li>'
                   '<li>As ferramentas do site (lista de documentos e mensagem pronta) funcionam só no seu aparelho: o que você marca ou escreve não é enviado nem guardado pelo site.</li></ul>'
                   '<h2>WhatsApp, mapa e outros serviços</h2><p>Ao tocar nos botões de WhatsApp, telefone, e-mail, mapa ou redes sociais, você sai deste site e passa a usar o serviço escolhido, que tem as próprias regras de privacidade e de cookies.</p>'
                   '<h2>Como recusar, mudar de ideia ou apagar</h2><p>No aviso de cookies você pode tocar em Recusar: a medição não é ligada e o site funciona do mesmo jeito. Para mudar a sua escolha a qualquer momento, <a href="#/politica-de-cookies" data-ck-muda>abra o aviso de novo</a>. Você também pode bloquear ou apagar cookies nas configurações do seu navegador.</p>'
                   f'<h2>Dúvidas</h2><p>Em caso de dúvida sobre os seus dados, fale com a {esc(nome_)} pelos canais da página de contato. Veja também a <a href="#/politica-de-privacidade">Política de privacidade</a>.</p>')
            M['paginas'].append({'rota': 'politica-de-cookies', 'tipo': 'legal', 'title': (f'Política de Cookies | {nome_}' if len(f'Política de Cookies | {nome_}') <= 60 else 'Política de Cookies do site do escritório'), 'desc': f'Quais cookies o site da {nome_} usa, para que servem, o que fica guardado no seu aparelho e como recusar ou apagar no navegador.'[:158],
                                 'h1': 'Política de Cookies', 'wa': mod.get('wa'), 'olho': mod.get('olho') or 'Informações legais', 'lead': mod.get('lead') or '', 'pontos': [], 'foto': None,
                                 'blocos': [{'k': 'texto', 'olho': '', 'h2': '', 'ps': [], 'lis': [], 'faq': [], 'html': txt, 'foto': None}]})
            _lp = M['ld'].get('politica-de-privacidade') or M['ld'].get(mod['rota'])
            if _lp: M['ld']['politica-de-cookies'] = json.loads(json.dumps(_lp, ensure_ascii=False).replace(mod['rota'], 'politica-de-cookies').replace(mod['h1'], 'Política de Cookies').replace(mod.get('desc') or '\0', M['paginas'][-1]['desc']))
        def _enxuga(p, h):
            # página do escritório no celular: as situações (que já estão na página inicial e nas áreas) ficam só no computador; a página passava de 9 telas (bateria de 29/dez)
            if p.get('tipo') == 'o-escritorio' and h.count('<section') >= 7: h = re.sub(r'<section class="sec s-(quadros|abas)', lambda m: f'<section class="sec so-pc s-{m.group(1)}', h, count=1)
            return h
        pags = ''.join(s.faixas(s.acalma(s.dosa(s.sem_repetir(_enxuga(p, s.pagina(p, i)))))) for i, p in enumerate(M['paginas']))
        topo = s.topo(); rod = s.rodape()
        fcss, aj = s.fontes()
        pal = paleta(s.T); faixa_css = ''
        if s.claro:
            marca_hex = (cor_da_logo(s.logo) if s.logo else None) or s.T.get('fundo_hex') or '#14213A'
            pal, pm = paleta_clara(marca_hex)
            FAIXA_MARCA = globals()['FAIXA_MARCA'].replace('.capa,', '.capa:not(.tq-claro):not(.tq-revista),') if s.E.get('template') in ('claro', 'revista') else globals()['FAIXA_MARCA']   # 31/dez: nos templates claros a capa é clara (a cor da logo entra em bloco, não no fundo inteiro)
            faixa_css = (f'.tema-claro :is({FAIXA_MARCA}){{' + ';'.join(f'{k}:{v}' for k, v in pm.items()) + ';background:var(--bg);color:var(--ink)}'
                         '.tema-claro .mono-cl{display:none}.tema-claro :is(' + FAIXA_MARCA + ') .mono-cl{display:inline-block}.tema-claro :is(' + FAIXA_MARCA + ') .mono-es{display:none}')
            s.css('tema-claro')
        var = dict(pal)
        var.update({'--ft': "'T',Georgia,'Times New Roman',serif", '--fx': "'X',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif", '--tw': str(D['tw']), '--tls': D['tls'],
                    '--h1': f'clamp({2.5 * D["t"] * aj:.2f}rem,{1.3 * D["t"] * aj:.2f}rem + {5.0 * D["t"] * aj:.2f}vw,{6.8 * D["t"] * aj:.2f}rem)',
                    '--h2': f'clamp({1.9 * D["t"] * aj:.2f}rem,{1.2 * D["t"] * aj:.2f}rem + {1.9 * D["t"] * aj:.2f}vw,{3.1 * D["t"] * aj:.2f}rem)',
                    '--r': f'{D["r"]}px', '--rb': f'{D["rb"]}px', '--pad': 'clamp(20px,4.4vw,64px)', '--max': '1320px', '--sec': f'clamp({3.8 * D["sec"]:.2f}rem,{2.3 * D["sec"]:.2f}rem + {5 * D["sec"]:.2f}vw,{7.4 * D["sec"]:.2f}rem)',   # no máximo 9rem: duas seções do mesmo fundo somavam mais de 300 px vazios no computador
                    '--ease': 'cubic-bezier(.22,1,.36,1)'})
        mh = (cor_da_logo(s.logo) if s.logo else None) or s.T.get('fundo_hex') or pal.get('--ac') or '#14213A'
        if lum(mh) < .012 or lum(mh) > .75: mh = pal.get('--ac') or mh   # logo preta ou branca: a cor de destaque faz o papel da marca
        var['--marca'] = mh
        me = mh
        while contr(me, '#FFFFFF') < 5.5 and lum(me) > .003: me = mistura(me, '#05070C', .15)   # tom escuro da logo para fundo de texto branco (cartão do rodapé)
        var['--marca-esc'] = me
        if s.mono and ('cartao-marca' in s.css_usados or getattr(s, 'logo_var', False)): var['--logo'] = f'url({s.mono[0]})'
        raiz = ':root{' + ';'.join(f'{k}:{v}' for k, v in var.items()) + '}'
        raiz += '@media (min-width:861px) and (max-height:860px){:root{--h1:max(2.3rem,min(' + var['--h1'] + ',10.6vh))}}'
        raiz += '@media (max-width:860px){:root{--sec:clamp(3.1rem,2.4rem + 3vw,' + f'{4.2 * D["sec"]:.2f}' + 'rem)}}'   # celular: respiro entre seções um pouco menor, sem colar   # notebook de tela baixa: o título cabe na primeira tela
        todo = open(f'{PEC}/sistema.css', encoding='utf-8').read()
        blocos = open(f'{PEC}/pecas.css', encoding='utf-8').read() + open(f'{PEC}/marcas.css', encoding='utf-8').read() + open(f'{PEC}/efeitos.css', encoding='utf-8').read()
        fxs = [s.E.get('fx_' + l) for l in LUGARES_FX if s.E.get('fx_' + l) and s.E.get('fx_' + l) not in FX_BASE]
        if any(EFEITOS[x]['lugar'] == 'fundo' for x in fxs): s.css('fx-fundo')
        if any(EFEITOS[x]['lugar'] == 'abertura' for x in fxs): s.css('fx-ab-base')
        s.css(*fxs)
        s.css('fx-analista')
        s.css('erros-raiz')        # erros que a skill site-erros achou em sites prontos, consertados na origem (30/dez/2026)
        s.css('celular-regras')   # o que cada peça vira no celular (29/dez/2026, skill site-celular)
        if s.X.get('efeitos') != 'discretos': s.css('fx-cel-3d')   # 3D leve no celular em todo site de efeitos normais
        if s.E['direcao'] == 'pista': s.css('dir-pista')
        partes = dict(re.findall(r'/\*@([\w-]+)\*/(.*?)/\*@fim\*/', blocos, re.S))
        s.css_usados = [i for i in s.css_usados if i != 'telas'] + ['telas']   # os ajustes de tamanho vêm por último (vencem as peças)
        if s.E.get('template'):
            import templates as TP; s.css_extra = getattr(s, 'css_extra', '') + TP.T[s.E['template']]['css']
        css = fcss + '\n' + raiz + '\n' + todo + '\n' + '\n'.join(partes.get(i, '') for i in s.css_usados if i in partes) + '\n' + getattr(s, 'css_extra', '')
        css += '\n' + faixa_css + '\n' + f'body{{--mov:{1 if s.X.get("efeitos") == "discretos" else (3 if nivel_fx(s.X) == "marcante" else D["mov"])}}}'
        css = re.sub(r'/\*(?!@).*?\*/', '', css, flags=re.S); css = re.sub(r'\s*\n\s*', '\n', css)
        js = open(f'{PEC}/motor.js', encoding='utf-8').read()
        if s.E.get('marca'):
            mj = dict(re.findall(r'/\*@([\w-]+)\*/(.*?)/\*@fim\*/', open(f'{PEC}/marcas.js', encoding='utf-8').read(), re.S))
            # efeito pesado (WebGL, partículas) só liga no primeiro gesto (mouse, toque, rolagem, tecla) ou depois de 6 s:
            # a página abre leve e a nota do Google não cai; os outros (letreiro, revela, portal) têm entrada própria e ligam na hora
            cod = mj[s.E['marca']]
            if s.E['marca'] in ('mk-manchas', 'mk-liquida', 'mk-particulas'):
                cod = "(()=>{let ok=0;const ev=['pointermove','pointerdown','touchstart','wheel','scroll','keydown'];const liga=()=>{if(ok++)return;ev.forEach(e=>removeEventListener(e,liga));clearTimeout(tm);try{" + cod + "}catch(e){console.error(e)}};const tm=setTimeout(liga,6000);ev.forEach(e=>addEventListener(e,liga,{passive:true}))})();"
            js += '\n' + mj['mk-base'] + '\n' + cod
        if fxs:   # biblioteca de efeitos: só os trechos dos efeitos escolhidos
            fj = dict(re.findall(r'/\*@([\w-]+)\*/(.*?)/\*@fim\*/', open(f'{PEC}/efeitos.js', encoding='utf-8').read(), re.S))
            cods = [fj['fx-base']] + ([fj['fx-fundo']] if 'fx-fundo' in s.css_usados else []) + [fj[x] for x in fxs if x in fj]
            js += '\n(()=>{' + '\n'.join(cods) + '})();'
        # dados para o motor e para a conferência
        dados = {'wa': c['wa'], 'waPadrao': c['waPadrao'], 'site': c.get('site') or '', 'ld': M['ld'], 'redir': {k: [v] for k, v in (M.get('redir') or {}).items()}, 'icoWa': ICO['wa'],
                 'sit': [{'titulo': x['titulo'], 'perguntas': x['perguntas'], 'resultado': x['resultado'], 'whatsapp': x.get('whatsapp')} for x in M['situacoes']]}
        meta = M['meta']; h = M['home']
        def mt(n, v, prop=False): return f'<meta {"property" if prop else "name"}="{n}" content="{esc(v)}">' if v else ''
        head = ['<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">', f'<title>{esc(h["title"])}</title>',
                mt('description', h['desc']), mt('robots', 'index,follow,max-snippet:-1,max-image-preview:large'), mt('theme-color', pal['--bg']), mt('author', meta.get('author')),
                mt('geo.region', meta.get('geo.region')), mt('geo.placename', meta.get('geo.placename')), mt('format-detection', 'telephone=no'),
                f'<link rel="canonical" href="{esc((c.get("site") or "").rstrip("/") + "/")}">', mt('og:type', 'website', True), mt('og:locale', 'pt_BR', True), mt('og:site_name', c['nome'], True),
                mt('og:title', h['title'], True), mt('og:description', h['desc'], True), mt('og:url', (c.get('site') or '').rstrip('/') + '/', True), mt('og:image', meta.get('og:image'), True),
                mt('twitter:card', 'summary_large_image')]
        if s.logo:
            head.append(f'<link rel="icon" href="{favicon(s.logo)}">')
            try: head.append(f'<link rel="apple-touch-icon" href="{icone_iphone(s.logo, pal["--bg"])}">')
            except Exception: pass
        head.append('<link rel="preconnect" href="https://images.unsplash.com">')
        enriquece_ld(M, c)
        lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in M['ld_site'])
        lds += f'<script type="application/ld+json" id="ld-pagina">{json.dumps(M["ld"].get("", {}), ensure_ascii=False)}</script>'
        tx = D['tx']
        extra = (' tema-claro' if s.claro else '') + (' mov-discreto' if s.X.get('efeitos') == 'discretos' else '') + (' mov-marcante' if nivel_fx(s.X) == 'marcante' else '') + ''.join(' ' + x for x in fxs)
        ft = 'natural' if s.claro else D.get('ft', 'natural')   # fotos sempre coloridas (padrão do Eliel); no fundo claro, na cor original
        abre = ''
        if any(EFEITOS[x]['lugar'] == 'abertura' for x in fxs):   # abertura do site: uma vez por visita; some sozinha mesmo sem script
            abre = (f'<div class="abre" aria-hidden="true"><b>{esc(c["nome"])}</b><i></i></div>'
                    "<script>try{if(sessionStorage.getItem('ab'))document.querySelector('.abre').remove();else sessionStorage.setItem('ab','1')}catch(e){}</script>")
        rgs = ''.join(f' rg-{k[3:]}-{s.E[k]}' for k in REGULAGENS if s.E.get(k)); s.css('regulagens')
        _tp = (f' tpl-{s.E["template"]} pk-{s.E["pacote"]}' if s.E.get('template') else '')
        if _tp and s.X.get('home') and not ({'etapas', 'sit'} & set(s.X['home'])): _tp += ' home-curta'   # 31/dez: página inicial com poucas partes marcadas: a chamada final ganha profundidade para o pacote marcantes ter o segundo efeito forte
        corpo = (f'<body class="{("tx-" + tx) if tx else ""} dir-{s.E["direcao"]} ft-{ft}{extra}{rgs}{_tp}"><a class="pular" href="#conteudo">Pular para o conteúdo</a><div class="prog" aria-hidden="true"></div>{abre}{topo}'
                 f'<main id="conteudo">{corpo_home}{pags}</main>{rod}<a class="zap" href="{esc(s.wa())}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">{ICO["wa"]}</a>'
                 + ('<div class="ck" role="region" aria-label="Aviso de cookies" hidden><p>Este site usa cookies para medir as visitas, só se você aceitar. <a href="#/politica-de-cookies">Saiba mais</a></p><div class="ck-bts"><button type="button" class="bt bt-l ck-nao">Recusar</button><button type="button" class="bt ck-ok">Aceitar</button></div></div>'
                    # aceitar e recusar (29/dez/2026): a escolha fica no aparelho (ck = 1 aceitou, 0 recusou). A medição (Google Analytics e os eventos de clique) só liga com o aceite:
                    # quem publica o site carrega o Analytics dentro de window.ckLiga, que é chamada na hora do aceite e em toda visita de quem já aceitou. "Mudar a escolha" (data-ck-muda) reabre o aviso.
                    "<script>(function(){try{var k=document.querySelector('.ck');if(!k)return;var v=null;try{v=localStorage.getItem('ck')}catch(e){}window.ckAceito=v==='1';"
                    "function liga(){window.ckAceito=true;try{if(typeof window.ckLiga==='function')window.ckLiga()}catch(e){}}"
                    "function grava(x){k.hidden=true;try{localStorage.setItem('ck',x)}catch(e){}if(x==='1')liga();else window.ckAceito=false}"
                    "k.querySelector('.ck-ok').addEventListener('click',function(){grava('1')});k.querySelector('.ck-nao').addEventListener('click',function(){grava('0')});"
                    "document.addEventListener('click',function(e){var m=e.target.closest&&e.target.closest('[data-ck-muda]');if(m){e.preventDefault();k.hidden=false}});"
                    "if(v==='1'){document.addEventListener('DOMContentLoaded',liga)}else if(v===null&&!navigator.webdriver){setTimeout(function(){k.hidden=false},2500)}}catch(e){}})()</script>" if any(p['rota'] == 'politica-de-cookies' for p in M['paginas']) else '')
                 +
                 '<i id="fim-doc" hidden></i>' + f'<script id="dados" type="application/json">{json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")}</script><script>{js}</script></body>')
        # chavões que vêm escritos nos modelos do kit (cara de IA): saem em todo site, também nos dados estruturados
        for de_, para_ in ((', orientado pela ética, transparência, responsabilidade e atendimento humanizado', ''), ('Isso contribui para uma orientação objetiva e transparente.', 'Com isso a orientação fica mais objetiva.')):
            corpo = corpo.replace(de_, para_); dados_txt_troca = (de_, para_)
            for k_ in list(s.M.get('ld', {})): s.M['ld'][k_] = json.loads(json.dumps(s.M['ld'][k_], ensure_ascii=False).replace(de_, para_))
        def _tit(m):   # 31/dez: título de página com menos de 30 letras reprovava no SEO; completa com o escritório ou a cidade, sem passar de 60
            import html as _h
            t = _h.unescape(m.group(1))
            if len(t) >= 30 or not t.strip(): return m.group(0)
            for suf in (' | ' + (s.c.get('nome') or ''), ' | Advogado' + (f' em {s.cid}' if s.cid else ''), ' | Atendimento presencial e on-line', ' | Orientação jurídica'):
                if 30 <= len(t + suf) <= 60 and suf.strip(' |') and suf.strip(' |').lower() not in t.lower(): return 'data-title="' + esc(t + suf) + '"'
            return m.group(0)
        corpo = re.sub(r'data-title="([^"]*)"', _tit, corpo)
        corpo = re.sub(r'(data-title="[^"]*?)(?:\s+(?:de|do|da|dos|das|e|em|com|para|no|na|ou))+"', r'\1"', corpo)   # "… Advocacia do"
        corpo = re.sub(r'(data-desc="[^"]*[^."])\.\.(?=")', r'\1.', corpo)
        if s.claro:   # 31/dez (lote 8): no fundo claro duas seções vizinhas não ficam com o mesmo tom (a faixa na cor da logo antes da chamada na cor da logo; a faixa clara ao lado dos quadros de situação, que já têm esse tom)
            def _tom(c):
                k = c.split()
                if 'faixa-m' in k or 'dq-lei' in k or 'ch-gigante' in k: return 'M'
                if 'alt2' in k: return 'B'
                if 'alt' in k or 's-quadros' in k: return 'A'
                return '0'
            _fixo = lambda c: any(x in c.split() for x in ('s-quadros', 'dq-lei', 'ch-gigante', 'capa')) or ' ch-' in ' ' + c
            def _poe(c, t):
                k = [x for x in c.split() if x not in ('alt', 'alt2', 'faixa-m')]
                return ' '.join(k + ({'A': ['alt'], 'B': ['alt2'], '0': []}[t]))
            _pgs = re.split(r'(?=<section class="pg")', corpo)
            for _ip, _pg in enumerate(_pgs):
                _ms = list(re.finditer(r'<section((?:\s+data-s="\d+")?)\s+class="(sec(?:-c)?\s[^"]*)"', _pg)); _cl = [m.group(2) for m in _ms]
                for i in range(1, len(_cl)):
                    if _tom(_cl[i]) != _tom(_cl[i - 1]): continue
                    j = i if not _fixo(_cl[i]) else (i - 1 if not _fixo(_cl[i - 1]) else None)
                    if j is None: continue
                    viz = {_tom(_cl[j - 1]) if j > 0 else '', _tom(_cl[j + 1]) if j + 1 < len(_cl) else ''}
                    novo = next((t for t in ('0', 'A', 'B') if t not in viz), None)
                    if novo: _cl[j] = _poe(_cl[j], novo)
                for m, c in reversed(list(zip(_ms, _cl))):
                    if c != m.group(2): _pg = _pg[:m.start(2)] + c + _pg[m.end(2):]
                _pgs[_ip] = _pg
            corpo = ''.join(_pgs)
        corpo = re.sub(r'<section class="sec(?![\w-])([^>]*)>', lambda m: m.group(0) if 'data-prog' in m.group(0) else f'<section class="sec{m.group(1)} data-prog>', corpo)
        _ns = [0]
        def _num(m): _ns[0] += 1; return f'<section data-s="{_ns[0]}" class="{m.group(1)}"'
        corpo = re.sub(r'<section class="((?:sec|capa)(?![\w-])[^"]*)"', _num, corpo)   # cada seção com o seu número: o analista de efeitos (scripts/analista.py) receita por seção
        return olhos_sem_eco(f'<!doctype html><html lang="pt-BR"><head>{"".join(head)}<style>{css}</style>{ROTA_CEDO}{ESPERA_FONTE}{lds}</head>{corpo}</html>')

def mapa_svg(semente):
    """desenho de mapa (ruas, quadras, praça e rio) só para ilustrar, até a pessoa tocar em "Ver o mapa aqui"; muda com o CEP"""
    rnd = random.Random(str(semente)); W_, H_ = 800, 600; out = []
    out.append(f'<path class="mp-rio" d="M-20 {rnd.randint(380,470)} C 200 {rnd.randint(330,430)}, 420 {rnd.randint(500,600)}, 820 {rnd.randint(420,520)}" />')
    px, py = rnd.randint(80, 520), rnd.randint(60, 300)
    out.append(f'<rect class="mp-praca" x="{px}" y="{py}" width="{rnd.randint(110,170)}" height="{rnd.randint(80,120)}" rx="14"/>')
    for i in range(9):
        x = 30 + i * 92 + rnd.randint(-18, 18); inc = rnd.randint(-60, 60)
        out.append(f'<path class="mp-rua{" mp-av" if i in (2, 6) else ""}" d="M{x} -20 L{x + inc} 620"/>')
    for j in range(7):
        y = 20 + j * 92 + rnd.randint(-16, 16); inc = rnd.randint(-40, 40)
        out.append(f'<path class="mp-rua{" mp-av" if j == 3 else ""}" d="M-20 {y} L820 {y + inc}"/>')
    out.append(f'<path class="mp-rua mp-av" d="M-20 {rnd.randint(500,600)} L820 {rnd.randint(0,120)}"/>')
    return f'<svg class="om-ruas" viewBox="0 0 {W_} {H_}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{"".join(out)}</svg>'

def icone_iphone(logo, bg):
    from PIL import Image
    im = Image.open(logo).convert('RGBA'); bb = im.getbbox()
    if bb: im = im.crop(bb)
    can = Image.new('RGBA', (180, 180), tuple(int(bg.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) + (255,)); im.thumbnail((140, 140))
    can.alpha_composite(im, ((180 - im.width) // 2, (180 - im.height) // 2)); b = io.BytesIO(); can.convert('RGB').save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
def enriquece_ld(M, c):
    """Dados para o Google mais completos: escritório com @id, responsável (com OAB), áreas que conhece, redes e mapa;
    cada página de área ou assunto com o serviço; cada artigo com autor e editor."""
    site = (c.get('site') or '').rstrip('/'); oid = site + '/#escritorio'
    org = next((x for x in M['ld_site'] if isinstance(x, dict) and re.search(r'Service|Business|Attorney|Accounting|Legal|Organization', str(x.get('@type', '')))), None)
    if not org or org.get('@id'): return
    org['@id'] = oid; org.setdefault('url', site + '/')
    oab = re.match(r'\s*(OAB/[A-Z]{2})\s*([\d.]+)', c.get('oab') or '')
    if c.get('pessoa'):
        pes = {'@type': 'Person', 'name': c['pessoa'], 'jobTitle': ('Advogada' if c.get('genero') == 'f' else 'Advogado') if oab else 'Responsável', 'worksFor': {'@id': oid}}
        if oab: pes['identifier'] = {'@type': 'PropertyValue', 'propertyID': oab.group(1), 'value': oab.group(2)}
        org['employee'] = pes
    same = (['https://instagram.com/' + c['instagram'].lstrip('@')] if c.get('instagram') else []) + [x for x in (c.get('google'),) if x]
    if same: org['sameAs'] = same
    if c.get('google'): org['hasMap'] = c['google']   # perfil da empresa no Google: o Google liga o site ao perfil
    if c.get('maps') and c.get('rua') and not org.get('hasMap'): org['hasMap'] = c['maps']
    nomes = [a.get('titulo') or a.get('nome') for a in (M.get('areas') or []) if isinstance(a, dict) and (a.get('titulo') or a.get('nome'))]
    if nomes: org['knowsAbout'] = nomes
    cidades = [x for x in (org.get('areaServed') or []) if isinstance(x, dict)]
    for p in M['paginas']:
        r = p['rota']; ld = M['ld'].get(r)
        if ld is None: continue
        grafo = isinstance(ld, dict) and '@graph' in ld
        lst = list(ld) if isinstance(ld, list) else list(ld['@graph']) if grafo else [ld]
        url = site + '/#/' + r
        if p.get('tipo') in ('area', 'assunto'):
            tipo_s = (p.get('h1') or '').split(':')[0] if p.get('tipo') == 'area' else (p.get('olho') if p.get('olho') not in (None, 'Área de atuação') else p.get('h1'))
            sv = {'@type': 'Service', 'name': p.get('h1') or p.get('title'), 'serviceType': tipo_s, 'description': p.get('desc'), 'provider': {'@id': oid}, 'url': url}
            if cidades: sv['areaServed'] = cidades
            lst.append(sv)
        if p.get('tipo') == 'artigo':
            for x in lst:
                if isinstance(x, dict) and x.get('@type') in ('Article', 'BlogPosting'):
                    if c.get('pessoa') and 'author' not in x:
                        x['author'] = {'@type': 'Person', 'name': c['pessoa']}
                        if org.get('employee', {}).get('identifier'): x['author']['identifier'] = org['employee']['identifier']
                    x.setdefault('publisher', {'@id': oid})
        if isinstance(ld, list): M['ld'][r] = lst
        else: M['ld'][r] = {'@context': 'https://schema.org', '@graph': [{k: v for k, v in x.items() if k != '@context'} for x in lst]}

DIAS = {'dom': 0, 'seg': 1, 'ter': 2, 'qua': 3, 'qui': 4, 'sex': 5, 'sab': 6}
def _hm(h, m): return int(h) * 60 + int(m or 0)
def horario_dados(h, almoco=None):
    """lê o horário que o cliente escreveu ("Segunda a sexta, das 9h às 18h; sábado das 9h às 12h") para o selo "Aberto agora" da capa.
    Devolve {d: dias, i: início, f: fim (minutos), a: [almoço], x: {dia: [i, f]}} ou None quando não dá para ler com certeza."""
    if not h: return None
    t = __import__('unicodedata').normalize('NFKD', h.lower()).encode('ascii', 'ignore').decode()
    rx_h = r'(\d{1,2})\s*(?:h|:)\s*(\d{2})?\s*(?:h(?:oras)?)?\s*(?:as|a|ate|-|–)\s*(\d{1,2})\s*(?:h|:)\s*(\d{2})?'
    m = re.search(r'(seg|ter|qua|qui|sex|sab|dom)\w*\.?\s*(?:a|ate|-|–)\s*(seg|ter|qua|qui|sex|sab|dom)\w*\.?', t)
    if 'todos os dias' in t: dias = list(range(7))
    elif m:
        a, b = DIAS[m.group(1)], DIAS[m.group(2)]; dias = list(range(a, b + 1)) if a <= b else list(range(a, 7)) + list(range(0, b + 1))
    else: return None
    hr = re.search(rx_h, t[m.end() if m else 0:])
    if not hr: return None
    out = {'d': dias, 'i': _hm(hr.group(1), hr.group(2)), 'f': _hm(hr.group(3), hr.group(4))}
    if not (0 < out['i'] < out['f'] <= 24 * 60): return None
    sab = re.search(r'sab\w*[^\d;]{0,25}' + rx_h, t)   # sábado com horário próprio
    if sab and 6 not in dias: out['x'] = {'6': [_hm(sab.group(1), sab.group(2)), _hm(sab.group(3), sab.group(4))]}
    if almoco:
        al = re.search(rx_h, __import__('unicodedata').normalize('NFKD', almoco.lower()).encode('ascii', 'ignore').decode())
        if al: out['a'] = [_hm(al.group(1), al.group(2)), _hm(al.group(3), al.group(4))]
    return out

# A FONTE EMBUTIDA CHEGA ANTES DA PRIMEIRA PINTURA (29/dez/2026, achado pelo pulos.py): a fonte vem dentro do arquivo, mas o navegador a decodifica
# um instante depois de desenhar a página com a letra reserva; o título mudava de linha e a capa inteira pulava (0,17 na medida do Google).
# A página espera a fonte decodificar (dezenas de milissegundos, no máximo 450) antes de aparecer. Sem script, aparece na hora. Na versão no ar
# a fonte é arquivo pré-carregado e este trecho é retirado (no_ar.py).
# 01/jan/2027: no arquivo único, quem abre direto uma página interna (#/rota) só via a página depois de baixar o arquivo INTEIRO (o script que troca de página fica no fim): 6,3 s no 4G lento.
# Este script curto, no <head>, já mostra a seção da rota enquanto o arquivo chega (1,6 s). O motor.js tira esta folha quando assume.
# O cabeçalho só aparece quando chegou inteiro (já existe o bloco seguinte): no cabeçalho em faixa o texto fica preso embaixo e subia aos trancos enquanto o arquivo chegava (pulo de 0,21 no celular, achado na bateria de 01/jan/2027).
ROTA_CEDO = ("<script>/*rota-cedo*/(function(){var h=decodeURIComponent(location.hash).split('?')[0].replace(/\\/$/,'');if(h.indexOf('#/')!==0||h.length<3)return;"
             "var s=document.createElement('style');s.id='rota-cedo';s.textContent='section.pg{display:none!important}section.pg[data-rota=\"'+h.slice(2).replace(/[^a-zA-Z0-9\\/_-]/g,'')+'\"]{display:block!important}section.pg>header:not(:has(+*))>*{visibility:hidden}';"
             "document.head.appendChild(s)})()</script>")
ESPERA_FONTE = ("<style>.sf body{visibility:hidden}</style><script>/*espera-fonte*/(function(d){var h=d.documentElement,f=function(){h.classList.remove('sf')};h.classList.add('sf');"
                "try{Promise.all([d.fonts.load('1em T'),d.fonts.load('italic 1em T'),d.fonts.load('1em X')]).then(f,f)}catch(e){f()}setTimeout(f,450)})(document)</script>")
def corta_frase(t, n=125):
    """texto de cartão sem cortar palavra no meio: até o fim da frase que cabe; se nenhuma cabe, até a última palavra, com reticências"""
    t = re.sub(r'\s+', ' ', t or '').strip()
    if len(t) <= n: return t
    fr = [m.end() for m in re.finditer(r'[.!?](?=\s)', t) if m.end() <= n]
    if fr: return t[:fr[-1]].strip()
    return t[:n].rsplit(' ', 1)[0].rstrip(',;:') + '…'
def enxuto(t, n):
    """ORÇAMENTO DE PALAVRAS (29/dez/2026, Taste Skill + Impeccable): fica só com as frases inteiras que cabem em n palavras; a primeira frase fica sempre, mesmo maior (nunca corta no meio)"""
    t = re.sub(r'\s+', ' ', t or '').strip(); fr = re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-Ú])', t); out = ''   # só corta onde a frase acaba e outra começa com maiúscula ("000.000 Segunda" não é fim de frase; o começo nunca se perde)
    for f in fr:
        if out and len((out + ' ' + f).split()) > n: break
        out = (out + ' ' + f).strip()
    return out.strip() or t
def curto(t, n):
    t = t.strip()
    if len(t) <= n: return t
    return t[:n].rsplit(' ', 1)[0].rstrip(',;:-') + '…'
TROCA_OLHO = {'duvidas': 'Perguntas', 'perguntas': 'Dúvidas', 'escritorio': 'Quem atende', 'contato': 'Fale com o escritório', 'artigos': 'Para ler', 'atendimento': 'Como falar com o escritório',
              'documentos': 'Antes da conversa', 'prazo': 'Atenção ao tempo', 'advogado': 'Atendimento', 'advogada': 'Atendimento', 'advocacia': 'Atendimento'}
def _p1(t):
    import unicodedata
    t = unicodedata.normalize('NFD', H.unescape(re.sub(r'<[^>]+>', ' ', t))).encode('ascii', 'ignore').decode().lower()
    ws = [w for w in re.findall(r'[a-z]+', t) if w not in ('o', 'a', 'os', 'as', 'do', 'da', 'de', 'e', 'um', 'uma')]
    return ws[0] if ws else ''
def _ult(t):
    ws = re.findall(r'[A-Za-zÀ-ÿ]+', H.unescape(re.sub(r'<[^>]+>', ' ', t))); return ws[-1].lower() if ws else ''
def _pri(t):
    ws = re.findall(r'[A-Za-zÀ-ÿ]+', H.unescape(re.sub(r'<[^>]+>', ' ', t))); return ws[0].lower() if ws else ''
def ecoa(antes, depois): u = _ult(antes); return len(u) >= 4 and u == _pri(depois)
def olhos_sem_eco(html):
    def f(m):
        o, tit = m.group(2), m.group(5)
        if (_p1(o) and _p1(o) == _p1(tit)) or ecoa(o, tit):
            novo = TROCA_OLHO.get(_p1(o))
            if novo and _p1(novo) != _p1(tit) and not ecoa(novo, tit): return m.group(1) + esc(novo) + m.group(3) + m.group(4) + m.group(5)
            return m.group(4) + m.group(5)
        return m.group(0)
    html = re.sub(r'(<p class="olho">)([^<]*)(</p>)(\s*<h[123][^>]*>)((?:[^<]|<em>|</em>)*)', f, html)
    def g(m):
        cr = re.search(r'page">([^<]*)<', m.group(1)).group(1)
        return m.group(1) + m.group(2) if (ecoa(cr, m.group(3)) or _p1(m.group(3)) == _p1(_ult(cr))) else m.group(0)
    return re.sub(r'(<span aria-current="page">[^<]*</span></nav>)((?:\s*<div[^>]*>)*)\s*<p class="olho">([^<]*)</p>', g, html)
def parte(h, cidade=None):
    h = h.strip()
    if ':' in h:
        a, b = h.split(':', 1)
        if 6 < len(b.strip()) < 70: return a.strip() + ':', b.strip()
    if cidade:
        m = re.search(r'\s(em|de|no|na|para)\s+' + re.escape(cidade) + r'.*$', h)
        if m and m.start() > 8: return h[:m.start()].strip(), h[m.start():].strip()
    m = re.search(r'\s(em|de|do|da|para|com|sobre|e)\s+(?=[^ ]+(?: [^ ]+){0,3}$)', h)
    if m and m.start() > 8: return h[:m.start()].strip(), h[m.start():].strip()
    p = h.split(' ')
    if len(p) > 3: return ' '.join(p[:-2]), ' '.join(p[-2:])
    return h, ''

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('modelo'); ap.add_argument('saida'); ap.add_argument('--tema', required=True); ap.add_argument('--fotos', default=''); ap.add_argument('--logo')
    ap.add_argument('--exclusiva', help='pasta com a peça exclusiva deste cliente: capa.html + capa.css (e, se quiser, bloco.html + bloco.css)'); ap.add_argument('--registro', default=f'{SK}/registro/usos.json'); ap.add_argument('--forcar', default=''); ap.add_argument('--direcao'); ap.add_argument('--nao-registrar', action='store_true'); ap.add_argument('--novo-layout', action='store_true', help='cliente que já está na memória: sorteia uma cara nova em vez de manter a que ele já tinha')
    ap.add_argument('--template', default='', help='id do template (scripts/templates.py); vazio = escolha automática; nao = site sem template (como antes de 31/dez)')
    ap.add_argument('--reserva', help='HTML montado pela etapa 1: as outras fotos do modelo da área (já vistas) entram no lugar de foto repetida na mesma página')
    a = ap.parse_args()
    M = json.load(open(a.modelo, encoding='utf-8')); T = json.load(open(a.tema, encoding='utf-8'))
    fotos = [f for f in a.fotos.split(',') if f]
    usos = json.load(open(a.registro, encoding='utf-8')) if os.path.exists(a.registro) else []
    # memória entre conversas (scripts/memoria.py): os sites já fechados entram na conta do sorteio; o mesmo cliente, refeito, mantém a cara que já tinha
    import memoria
    mem = memoria.carrega(puxa=True); eu = memoria.chave(M['cli'])
    meu = next((u for u in mem if u.get('id') == eu), None); outros = [u for u in mem if u.get('id') != eu]
    usos_local = usos; proprio = ([meu] if meu else []) + [u for u in usos if u.get('cliente') == M['cli']['nome']]
    # 31/dez (lote 8): a memória é a ordem verdadeira dos últimos sites; o registro desta conversa vai ANTES dela e sem os clientes que a memória já tem
    # (antes ele ia depois e os 'últimos 3 sites' eram montagens velhas do registro: dois clientes seguidos saíam no mesmo template)
    _na_mem = {o.get('cliente') for o in outros}
    usos = [u for u in usos if u.get('cliente') != M['cli']['nome'] and u.get('cliente') not in _na_mem] + outros
    if a.novo_layout and proprio: usos = usos + proprio[-1:]   # 29/dez: layout novo para o mesmo cliente tem que sair diferente do que ele já tinha (o anterior conta como o último site feito)
    forcar = dict(x.split('=') for x in a.forcar.split(',') if '=' in x)
    if meu and not a.novo_layout:
        vale = lambda k, v: (k in PECAS and v in PECAS[k]) or (k == 'direcao' and v in DIRECOES) or (k == 'marca' and (v in MARCAS or v == '')) or (k.startswith('fx_') and v in EFEITOS) or (k in REGULAGENS and v in REGULAGENS[k])
        forcar = {**{k: v for k, v in meu.items() if isinstance(v, str) and vale(k, v)}, **forcar}
    sem = int(hashlib.md5((M['cli'].get('wa') or M['cli']['nome']).encode()).hexdigest(), 16) + len(usos)
    # 31/dez/2026: TEMPLATE COMPLETO. Corta os que não atendem ao formulário, depois os que não funcionam com o que o cliente mandou, e pega o menos usado e mais diferente dos últimos
    import templates as TP
    X0 = M.get('estrutura') or {}; TPL = None; tinfo = {}
    if a.template != 'nao':
        if meu and meu.get('template') in TP.T and not a.novo_layout and not a.template: a.template = meu['template']
        tid, tmot, tavi = TP.escolhe(X0, bool(fotos), bool(a.logo), len(M['areas']), usos, sem, a.template or None)
        pk = TP.pacote_de(X0) or ('marcantes' if 'marcantes' in TP.T[tid]['pacotes'] else TP.T[tid]['pacotes'][0])
        if pk not in TP.T[tid]['pacotes'] and not a.template: tavi = (tavi + ' · ' if tavi else '') + f'o template não tem o pacote {pk}'
        TPL = TP.T[tid]; forcar = {**TP.pecas(tid, pk, bool(fotos), len(M['assuntos']), home=(M.get('estrutura') or {}).get('home')), **forcar}
        if X0.get('fundo') in (None, '', 'auto') and TPL['fundos'][0] == 'claro': M.setdefault('estrutura', {})['fundo'] = 'claro'   # template claro com fundo livre: o site sai claro
        tinfo = dict(template=tid, template_nome=TPL['nome'], pacote=pk, template_motivo=tmot, template_aviso=tavi, template_estilos=TPL['estilos'], ordem=TPL['ordem'])
    banco0 = list(dict.fromkeys(x for x in ([q.get('foto') for q in M['assuntos']] + [q.get('foto') for q in M['situacoes']] + [q.get('foto') for q in M['paginas']] + [q.get('foto') for q in M['artigos']]) if x))
    res0 = reserva_de(open(a.reserva, encoding='utf-8').read(), M, banco0) if a.reserva and os.path.exists(a.reserva) else []
    if (M.get('estrutura') or {}).get('sem_rosto'):
        from rostos import com_rosto
        rr = com_rosto(res0); res0 = [x for x in res0 if rr.get(x) is False] + [x for x in (M.get('fotos_extra') or []) if x not in banco0]
    oferta = len(banco0) + len(res0)
    E = escolher(M, bool(fotos), usos, forcar, a.direcao, sem, oferta)
    if DIRECOES[E['direcao']].get('par'): T['par'] = DIRECOES[E['direcao']]['par']
    if TPL: E.update(tinfo); T['par'] = TPL['par']
    if 'par' not in T and T.get('fontes') in PARES_SORTEIO: T['par'] = T['fontes']
    if 'par' not in T or T['par'] not in PARES:
        rnd = random.Random(sem); usados = {u.get('par') for u in usos[-3:]}
        cand = [p for p in PARES_SORTEIO if p not in usados] or list(PARES_SORTEIO); T['par'] = cand[rnd.randrange(len(cand))]
    S = Site(M, T, E, fotos, a.logo)
    if a.exclusiva and os.path.isdir(a.exclusiva):
        le = lambda n: open(os.path.join(a.exclusiva, n), encoding='utf-8').read() if os.path.exists(os.path.join(a.exclusiva, n)) else ''
        S.exclusiva = {'capa': le('capa.html'), 'capa_css': le('capa.css'), 'bloco': le('bloco.html'), 'bloco_css': le('bloco.css')}
    if a.reserva and os.path.exists(a.reserva): S.reserva = reserva_de(open(a.reserva, encoding='utf-8').read(), M, S.banco)
    if (M.get('estrutura') or {}).get('sem_rosto'):   # cliente sem rosto nas fotos: a reserva também, mais as fotos sem pessoa das áreas
        from rostos import com_rosto
        rr = com_rosto(getattr(S, 'reserva', []) or []); S.reserva = [x for x in (getattr(S, 'reserva', []) or []) if rr.get(x) is False]
        S.reserva = list(dict.fromkeys(S.reserva + [x for x in (M.get('fotos_extra') or []) if x not in S.banco]))
    html = S.montar()
    # sobras da página de ferramentas: links soltos para ela e a frase dos termos de uso sobre as calculadoras
    html = re.sub(r'<li>\s*<a\b[^>]*href="#/ferramentas"[^>]*>.*?</a>\s*</li>', '', html, flags=re.S)
    html = re.sub(r'<a\b[^>]*href="#/ferramentas"[^>]*>.*?</a>', '', html, flags=re.S)
    html = re.sub(r'<h[23][^>]*>\s*Ferramentas e resultados aproximados\s*</h[23]>\s*<p>.*?</p>', '', html, flags=re.S)
    html = re.sub(r'<details\b[^>]*>\s*<summary>\s*<span>Ferramentas e resultados aproximados</span>.*?</details>', '', html, count=1, flags=re.S)   # só o bloco dele: um padrão mais largo apagava a página de termos inteira
    html = html.replace(', ferramentas com resultado aproximado', ', contato pelo WhatsApp')
    html = re.sub(r'(lista de documentos dá um resultado aproximado[^.<]*\. )Eles não são parecer jurídico e precisam ser conferidos', r'\1Ela não é parecer jurídico e precisa ser conferida', html)
    html = html.replace('O contador de prazos, as calculadoras de rescisão e de horas extras e a lista de documentos dão resultados aproximados, a partir do que você informa. Eles não são parecer jurídico e precisam ser conferidos com o advogado.', '')
    try:   # menu de celular e barra de baixo no padrão do Eliel (30/dez/2026): o mesmo arquivo da skill site-celular
        import menu_cel; html = menu_cel.aplica(html)
    except Exception as e: print('menu de celular:', e)
    open(a.saida, 'w', encoding='utf-8').write(html)
    E['par'] = T['par']; E['cliente'] = M['cli']['nome']; E['cor'] = memoria.cor(T); E['memoria_n'] = len(outros); E['destaque_hex'] = T.get('destaque_hex', ''); E['fundo_hex'] = T.get('fundo_hex', '')
    E['fotos'] = list(dict.fromkeys(re.findall(r'images\.unsplash\.com/(photo-[A-Za-z0-9_-]+)', html)))[:40]
    pp, pn, pig = memoria.mais_parecido(E, usos)
    E['parecido'] = dict(pct=round(pp * 100), com=pn, iguais=pig[:8], na_memoria=len(outros), nesta_conversa=len(usos) - len(outros), limite=round(memoria.LIMITE * 100), mantido=bool(meu and not a.novo_layout))
    usos = usos_local
    if not a.nao_registrar:
        usos = [u for u in usos if u.get('cliente') != E['cliente']]; usos.append(E); os.makedirs(os.path.dirname(a.registro), exist_ok=True); json.dump(usos, open(a.registro, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(E, open(os.path.join(os.path.dirname(os.path.abspath(a.saida)), 'escolhas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(E, ensure_ascii=False)); print('peso %.2f MB' % (len(html) / 1e6))

if __name__ == '__main__': main()
