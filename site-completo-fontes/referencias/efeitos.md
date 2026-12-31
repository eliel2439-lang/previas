# Biblioteca de efeitos (lote 2, dez/2026)

Um efeito por LUGAR do site, sorteado por cliente (o menos usado, diferente do site anterior), em `compor.py` (`EFEITOS`, `escolhe_efeitos`).
As ideias vieram de componentes do **21st.dev** (buscados pelo conector do 21st numa conversa); cada um foi refeito do zero em CSS e JavaScript puros, sem código de fora, em `pecas/efeitos.css` e `pecas/efeitos.js` (um trecho por efeito, entre `/*@id*/` e `/*@fim*/`). O 21st não é chamado na montagem do site.

Regras de todo efeito: parado com movimento reduzido; efeito de ponteiro só em aparelho com mouse; nada que pisca ou quica; curva de saída; rolagem medida no celular com o processador 4x mais lento (scripts/efeitos.py) acima de 30 quadros por segundo. Com **efeitos discretos** no formulário, só entram os de nível "discreto".

Teste com a combinação mais pesada (GDP, dez/2026: desfoque nos títulos, inclinação 3D, fotos se abrindo, feixe nos botões, aurora no fundo, frases acendendo): rolagem 48,7 quadros/s no PC e 45,3 no celular.

## Títulos

| id | nível | o que faz | ideia (21st) |
|---|---|---|---|
| `fx-tit-mascara` (base) | discreto | títulos sobem de trás de uma linha, linha por linha (o da base) | https://21st.dev/@soralabs/components/text-reveal-mask |
| `fx-tit-desfoque` | discreto | títulos saem de um desfoque suave subindo, linha por linha | https://21st.dev/@kuratlielia/components/text-reveal |
| `fx-tit-giro` | normal | títulos giram para cima como uma página virando, linha por linha | https://21st.dev/@appica-dev/components/text-animate |
| `fx-tit-brilho` | discreto | a parte em destaque do título (itálico) ganha um brilho que passa de tempos em tempos | https://21st.dev/@ibelick/components/text-shimmer |

## Quadros (cartões)

| id | nível | o que faz | ideia (21st) |
|---|---|---|---|
| `fx-q-luz` | discreto | luz na cor da logo que segue o mouse dentro dos quadros, com a borda acendendo perto dele | https://21st.dev/@kevingirelli/components/spotlight |
| `fx-q-borda` | discreto | um feixe de luz percorre a borda do quadro ao passar o mouse | https://21st.dev/@dillionverma/components/border-beam |
| `fx-q-incl` | normal | quadros inclinam em 3D seguindo o mouse, com reflexo de luz | https://21st.dev/@tom_ui/components/tilt-card |
| `fx-q-ergue` | discreto | quadros sobem com sombra e a foto aproxima ao passar o mouse | https://21st.dev/@kedhareswer/components/tilt-stack-scroll |

## Entrada ao rolar

| id | nível | o que faz | ideia (21st) |
|---|---|---|---|
| `fx-ent-sobe` (base) | discreto | blocos aparecem subindo, um depois do outro (o da base) | https://21st.dev/@klyv-ui/components/reveal |
| `fx-ent-desfoque` | discreto | blocos aparecem saindo de um desfoque (no computador) | https://21st.dev/@asanshay/components/reveal |
| `fx-ent-escala` | discreto | quadros crescem de leve ao aparecer, um depois do outro | https://21st.dev/@cnippet-dev/components/scroll-reveal |
| `fx-ent-foto` | discreto | a foto de cada quadro se abre do centro para as bordas ao aparecer | https://21st.dev/@unlumen/components/scroll-reveal-image |

## Botões

| id | nível | o que faz | ideia (21st) |
|---|---|---|---|
| `fx-bt-brilho` | discreto | um brilho passa pelos botões principais de tempos em tempos e ao passar o mouse | https://21st.dev/@preetsuthar17/components/shining-button |
| `fx-bt-luz` | discreto | luz que segue o mouse dentro dos botões | https://21st.dev/@scrollxui/components/shiny-button |
| `fx-bt-feixe` | normal | um feixe de luz gira em volta dos botões de chamada (capa, chamada e rodapé) | https://21st.dev/@mirukullacode/components/tweenly-shine-button |

## Fundo das faixas de cor

| id | nível | o que faz | ideia (21st) |
|---|---|---|---|
| `fx-fd-aurora` | normal | manchas suaves na cor da logo andando devagar no fundo das faixas de cor | https://21st.dev/@infiniterraetincelle/components/aurora-bubbles |
| `fx-fd-pontos` | normal | grade de pontos no fundo das faixas, que acendem na cor da logo perto do mouse | https://21st.dev/@xevrion/components/xevrion-dot-grid |
| `fx-fd-grade` | normal | grade de linhas finas no fundo das faixas, que acende perto do mouse | https://21st.dev/@balick/components/interactive-grid |
| `fx-fd-luz` | discreto | luz grande e suave que segue o mouse no fundo das faixas de cor | https://21st.dev/@ibelick/components/spotlight |

## Texto

| id | nível | o que faz | ideia (21st) |
|---|---|---|---|
| `fx-tx-acende` | normal | a frase de abertura de cada parte acende palavra por palavra ao rolar | https://21st.dev/@goosen-x/components/gooseui-scroll-word-reveal |
| `fx-tx-nada` (base) | discreto | textos parados (sem efeito na leitura) | - |

## Troca de página

| id | nível | o que faz | ideia (21st) |
|---|---|---|---|
| `fx-pg-entra` | discreto | ao trocar de página, o começo da página nova entra subindo | https://21st.dev/@cnippet-dev/components/scroll-progress |

## Lote novo de efeitos

1. Com o conector do 21st ligado na conversa: `find` por lugar (capa/fundo, títulos, quadros, botões, rolagem, imagens, bordas), olhar as prévias e escolher só o que combina com advocacia e contabilidade (nada de cara de startup ou de jogo).
2. Refazer do zero em `pecas/efeitos.css` / `pecas/efeitos.js` (sem React, sem biblioteca, sem script de fora), usando as variáveis do site (`--ac`, `--ink`, `--bg`, `--r`, `--ease`).
3. Registrar em `EFEITOS` (lugar, nível, o que faz, link do 21st) e acrescentar a linha aqui.
4. Testar com `--forcar fx_<lugar>=<id>`: sem erro de script, prints de passar o mouse e rolar, e a rolagem medida.
5. Quando o Eliel mandar um site ou componente que gostou: mesmo caminho.

## Lote 3 (26/dez/2026): abertura do site e troca de página
Ideias tiradas dos Sites do Mês da Awwwards (2024 a 2026), refeitas do zero em CSS puro. Dois lugares novos no sorteio: `fx_abertura` e `fx_troca`.

| id | nível | o que faz | ideia |
|---|---|---|---|
| `fx-ab-nome` | normal | o nome do escritório sobe, um fio na cor da logo se desenha e a tela sobe | ERA Residence, Son Daven |
| `fx-ab-iris` | normal | o nome aparece e a tela se abre em círculo a partir do centro | Santioni Spirits |
| `fx-ab-portas` | normal | um fio na cor da logo corta a tela e ela se abre em duas | Siena Film Foundation |
| `fx-ab-barra` | normal | o nome com uma barra de carregamento na cor da logo | Lama Lama, Grids |
| `fx-ab-letras` | normal | as letras do nome chegam espaçadas e desfocadas e se juntam | The Renaissance Edition |
| `fx-ab-nada` | discreto | sem abertura | - |
| `fx-tr-lado` | normal | cortina que varre de lado | Inkfish |
| `fx-tr-iris` | normal | círculo que fecha no centro | The Renaissance Edition |
| `fx-tr-diagonal` | normal | corte em diagonal | Montfort |
| `fx-tr-portas` | normal | duas portas que se abrem | Siena Film Foundation |
| `fx-tr-persiana` | normal | cinco faixas, uma depois da outra | Grids |
| `fx-tr-cortina` | discreto | a cortina da base | - |

Regras da abertura: dura até 1,7 s, aparece uma vez por visita (sessionStorage), some sozinha mesmo sem script, não aparece com movimento reduzido nem com "efeitos discretos", e fica por cima do menu. Testar: `--forcar fx_abertura=fx-ab-iris,fx_troca=fx-tr-portas`.
A lista das ~100 referências do lote (lidas e por ler) está em `referencias/lote2-referencias.md`.

## Lote 5 (28/dez/2026): presos à rolagem, em dois lugares
O Eliel pediu "uma gama de efeito muito alta" ao descer a página. Até aqui o site levava UM efeito preso à rolagem; agora leva dois, um de cada lugar:
`fx_rolagem` (o que acontece dentro da seção) e `fx_cena` (como a seção inteira chega). Todos usam o progresso da seção (`--p` na chegada, `--q` na saída),
só no computador (no celular a seção fica parada e valem as entradas), e nenhum segue o mouse.

| id | lugar | o que faz | de onde veio a ideia |
|---|---|---|---|
| fx-rl-paralaxe | rolagem | as fotos dos quadros andam mais devagar que a página, do começo ao fim da seção | deriva de foto (guia de movimento da Taste Skill), Igloo Inc |
| fx-rl-degraus | rolagem | os quadros de cada fileira chegam em degraus, cada coluna na sua velocidade | grades em velocidades diferentes (Sites do Ano) |
| fx-rl-gira | rolagem | as fotos grandes chegam viradas em 3D e se endireitam | cartões em perspectiva (Lando Norris) |
| fx-cn-folha | cena | cada seção sobe por cima da anterior como folha de cantos redondos, com sombra (só no fundo escuro) | "folha que sobe" (Tengile, White Desert) |
| fx-cn-abre | cena | as faixas de cor chegam como painel de cantos redondos e se abrem até a largura da tela | "quadro que cresce até a tela" |
| fx-cn-inclina | cena | o conteúdo da seção chega deitado em 3D e se levanta | Lusion, Igloo Inc |
| fx-cn-nada | cena | seções paradas (só com efeitos discretos) | |

Regra nova, tirada do guia de movimento da Taste Skill ("um grande momento por página"): toda página inicial tem pelo menos UMA parte presa à rolagem
(galeria de áreas, palco das etapas, etapas presas, pilha ou a janela da capa). Se o sorteio não trouxer nenhuma, as etapas viram `e-palco`.
O que NÃO entrou do guia dela, porque briga com o pedido do Eliel: "nada sobe nem ganha sombra ao passar o mouse", "foto só com fade" e "um efeito só por página".

## Analista de efeitos (28/dez/2026)
Parte 1 no compor.py (`perfil_fx`, `escolhe_efeitos`, `PESO_FX`): corta os candidatos de cada lugar pelo perfil do site. Parte 2 em `scripts/analista.py`: mede o site montado e receita por seção (`data-fxa`: `mais`, `calma`, `menos`, `menos-pc`, `menos-cel`, `desigual`). O CSS da receita é o bloco `fx-analista` em `pecas/efeitos.css`; a entrada das seções mortas é ligada no `motor.js`. Efeito novo: dar um peso em `PESO_FX` e, se for 3D, pôr em `FX_3D`.

## Lote 8 (31/dez/2026): conjuntos e os lugares que tinham um efeito só
Contagem antes do lote (efeitos que podem sair no sorteio, já sem os reprovados): títulos 3, quadros 1, entrada 6, rolagem 6, seção 4, botões 1, fundo 1, texto 2, página interna 1, troca 6, abertura 6.
Nos 7 sites da memória com efeitos gravados, quadros, botões, fundo e página interna saíram com o MESMO efeito em todos. O lote reforçou esses lugares.

| id | lugar | nível | o que faz | de onde veio a ideia |
|---|---|---|---|---|
| fx-q-moldura | quadros | discreto | moldura fina na cor da logo que se desenha por dentro do quadro quando ele aparece | Ario Law Firm, Wordstone |
| fx-q-foco | quadros | normal | o quadro do meio da tela fica inteiro; os que entram ou saem ficam menores e apagados (preso à rolagem) | Oaksun Studio, Norea, Luminar |
| fx-bt-seta | botões | discreto | o botão se enche da esquerda para a direita e o ícone anda um passo (mouse, teclado ou dedo) | Oaksun Studio |
| fx-bt-pulso | botões | discreto | só o botão principal da capa e o da chamada final soltam um anel suave de tempos em tempos | Jamie, MindMarket |
| fx-tx-sublinha | texto | discreto | traço na cor da logo que se desenha sob o destaque do título | Oaksun Studio |
| fx-tx-linha | texto | normal | o texto de abertura de cada parte sobe e clareia com a rolagem | Angle Brewery, Wordstone |
| fx-pg-leitura | página interna | discreto | fio de leitura no alto da tela nas páginas internas | Ciridae, BCR Law |
| fx-pg-capitulo | página interna | normal | a página interna abre como capítulo: foto assenta, título sobe | GRLICA Law, Ario Law Firm |

Todos funcionam sem mouse e no celular. Os presos à rolagem usam a linha do tempo de rolagem do navegador; onde ela não existe, o site fica parado no estado final (nada some).

**Conjuntos** (`CONJUNTOS` no compor.py): o site recebe um conjunto inteiro, o menos usado do pacote pedido. Discretos: Sereno, Clássico. Marcantes: Editorial, Palco. Bastante 3D: Profundo, Vitrine. O analista ainda pode trocar um efeito do conjunto quando o site fica pesado ou tem partes presas demais; o resumo diz qual.

**Aposentados neste lote** (em `pecas/nunca.json`): `fx-bt-brilho` (saía em todo site e é brilho passando) e `fx-tit-brilho` (brilho passando no título).

**Ainda pobre:** fundo das faixas (só a aurora) e rodapé (nenhum efeito próprio). Ficam para o lote 9.

**Sites lidos neste lote (página do prêmio na Awwwards; os vídeos dos elementos não abrem daqui, então o movimento foi refeito pelo nome e pelas marcações de cada elemento, sem ver o original):**
Oaksun Studio, MindMarket, Norea, Luminar (BASIC/DEPT), Jamie (Double Play), allO (Significa), Angle Brewery (Silv Studio), Ciridae (newkid), Ario Law Firm, BCR Law LLP, Streathers Daynes Smith (Mud), McCutcheon & Hamner, FIRMA (Proekcia), Wordstone (Fable&Co).
Descartado: letras arrastáveis, simulação de fluido no texto, vídeo arrastável, jogo na página 404, tipografia gigante no rodapé (Oaksun: seguem o mouse ou são nome gigante); menu e cartões 3D do allO (pesados, feitos para mouse); letreiro "silky smooth marquee" (letreiro passando); pilha de cartões que se empilham (a skill já tem e-pilha).
