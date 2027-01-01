---
name: site-completo
description: Faz o site de um cliente da ES do começo ao fim, no PADRÃO DOS SITES DO ELIEL (menu à vista, faixas na cor da logo, quadros com foto, quem atende com foto grande, mapa, rodapé completo) - monta os dados e o SEO, reescreve os textos para o cliente, tira a cor e a fonte da logo, varia peças, formatos das páginas internas e uma biblioteca de efeitos do 21st sem sair do padrão, páginas de cidade com distância e fórum reais, fotos e textos variados por banco já visto, roda as 11 conferências, 10 tamanhos de tela, revisão de texto obrigatória, nota de design e conferência de gosto, e entrega o zip com prints e a prévia no ar; com o domínio, a versão no ar com endereços de verdade, fotos baixadas, cliques medidos e nota do Google acima de 90. Use sempre que o Eliel mandar formulário, print, cartão ou dados de um cliente pedindo o site, "faz o site completo", "monta o site", ou para um site não sair igual aos outros.
---

# Site completo (ES Soluções Digitais)

O Eliel manda os dados; eu entrego o site pronto, conferido, sem prévia no meio e sem opções para escolher.
Este texto tem só o que vale hoje. O porquê de cada regra e os erros antigos estão em `referencias/historico.md` (consulta, não regra).

## 0. Reforma de 31/dez/2026: o formulário vira regra e o site sai de um TEMPLATE COMPLETO
Na hora de montar, a skill não pergunta nada, não mostra opções e não pede aprovação. Regra mais nova vence a mais antiga: onde esta seção brigar com as de baixo, vale esta.
(As brigas que existiam: a ordem fixa da página inicial e o sorteio livre de capa, que agora são do template; "bastante 3D" tratado como "marcantes", que agora é pacote próprio; e a c-colagem contada como 3D, que nunca foi.)

**O caminho automático (tarefa do Gestão 360 ou formulário na conversa)**
1. `python3 scripts/ficha.py ficha.json entrada.json [--logo L --foto F --fotos f2,f3]` lê a ficha em JSON (`formulario`, `respostas`, `logo`, `logos`, `fotos`) e monta a entrada. Resposta que o leitor não conhece nunca some: vale a regra mais próxima (pedido livre) e isso sai escrito em `entrada.json.ficha.md` e no resumo.
2. `python3 scripts/fazer.py entrada.json --saida S ...` (as duas passadas de sempre). A escolha do template, a troca de template quando o pedido não é atendido, o bloqueio do que o cliente não quer e a conferência do pedido rodam sozinhos.

**Tabela única de regras: `scripts/regras.json`.** Uma linha por resposta do formulário: o que o cliente marcou, o que a skill faz e como o programa prova. Campo novo no formulário entra ali e no `ficha.py`. Regra do Eliel que não muda: uma página por área, com os serviços dentro, nunca uma página por serviço.

**Os 8 templates (`scripts/templates.py`).** Cada um tem capa própria (HTML e CSS dela, com a versão de celular), ordem das partes, topo, peças, formato das páginas internas, rodapé, par de fontes e ritmo, e DECLARA o que aceita (`python3 scripts/templates.py` lista):
| template | capa | estilos | fundos | pacotes | sem foto | áreas |
|---|---|---|---|---|---|---|
| camadas | três fotos em planos de profundidade girando devagar | moderno | escuro | 3d, marcantes | sim | 1+ |
| cinema | foto em tela cheia, título enorme embaixo, barras que abrem | moderno, clássico | escuro | marcantes, discretos | sim | 1+ |
| revista | título de ponta a ponta, três colunas, capitular | clássico, minimalista | claro, escuro | discretos, marcantes | sim | 1+ |
| retrato | o advogado em arco, com moldura e placa do nome | clássico, moderno | escuro, claro | marcantes, discretos, 3d | NÃO | 1+ |
| luxo | centrado, selo com a logo ou as iniciais, duas fotos em pilar | clássico | escuro | discretos, marcantes, 3d | sim | 1+ |
| claro | título sem serifa, bloco na cor da logo atrás da foto | minimalista, moderno | claro | discretos, marcantes | sim | 1+ |
| mosaico | as áreas do cliente SÃO a capa (quadros com foto e link) | moderno | escuro, claro | marcantes, 3d, discretos | sim | 2+ |
| historia | janela de foto que cresce e partes presas à rolagem | moderno, clássico | escuro, claro | marcantes | sim | 1+ |
Todos funcionam sem logo (entra o nome do escritório ou as iniciais, nunca símbolo inventado). Respeitam o que foi reprovado: letreiro passando, luz seguindo o mouse, grade ou pontos no fundo, nome gigante no fundo, sumário lateral, tudo branco.

**Escolha automática** (`templates.escolhe`), nesta ordem: corta os que não atendem ao formulário (estilo, fundo, pacote de efeito, o que vai na capa, site enxuto); corta os que não funcionam com o que o cliente mandou (foto, logo, número de áreas); entre os que sobraram, o menos usado e mais diferente dos últimos. Nunca o template dos 3 últimos sites, a não ser que o formulário só permita um (aí o resumo avisa). O resumo traz, em uma linha, qual saiu e por quê, com a lista dos cortados. Forçar um: `--template <id>`; site como antes da reforma: `--template nao`.

**Três pacotes de efeito, separados** (`templates.pecas`): `discretos` = entrada suave, sem 3D e sem nada preso à rolagem; `marcantes` = capa com movimento e pelo menos dois efeitos fortes ao rolar; `3d` (bastante 3D) = pelo menos três peças 3D no computador e duas no celular, a capa é uma delas e é obrigatória. As peças 3D: capa do template, parede curva das áreas (`a-curva`, que no celular vira arco 3D acompanhando o dedo), etapas que viram (`e-vira`, arco 3D no celular), câmera que entra na foto em profundidade (`ch-camera`) e cartão que vira (`p-vira`, `p-cartao`).
O que conta como 3D é MEDIDO no navegador (`pedido.py`), nunca declarado pela peça: plano grande inclinado 12 graus ou mais com a parte assentada, ou três camadas em profundidades diferentes. Leve inclinação na entrada, foto plana balançando e efeito de mouse não contam.
**Se ficar pesado**: o `fazer.py` primeiro alivia sombra, desfoque e fundo animado (classe `alivia`) e mede de novo; só depois troca alguma coisa, e peça 3D só troca por outra peça 3D (`TROCA_3D`), nunca por plana. O resumo diz o que foi aliviado ou trocado.

**Memória (`scripts/memoria.py`, no kit em `sites-feitos/sites.json`).** Todo site fechado grava o desenho: template, capa, ordem, cores, fontes, efeitos e fotos. Site de teste (telefone DDD + 90000 + 4 números) grava só o desenho; texto e dado dele nunca entram no banco de textos. A memória foi preenchida com as prévias que já existiam (`python3 scripts/memoria.py preenche /home/claude/previas`). Memória vazia ou que não abre é PONTO ABERTO: a skill não segue como se tivesse comparado.

**Conferência do pedido (`scripts/pedido.py`), a última, que bloqueia a entrega.** Lê `regras.json` e responde item por item: pedido, onde está no site, atendido ou não (`pedido.md`). O movimento é medido com os efeitos ligados, no computador e no celular, e a página rolando é gravada em vídeo (`video-pc.mp4`, `video-cel.mp4`); eu abro as folhas de quadros (`prints/video-pc.jpg` e `video-cel.jpg`) antes de fechar. Uma pré-conferência roda logo depois da montagem: se template, fundo, capa ou pacote não saíram como o cliente marcou, a skill troca de template sozinha (até duas vezes). Se ainda assim não der, entrega como ponto aberto dizendo qual. Linhas "à mão" eu cumpro e escrevo no resumo o que fiz. Nunca afrouxar esta conferência para passar.
**O que o cliente não quer** (`scripts/bloqueios.py`): vira bloqueio no site inteiro. Foto de banco de tema bloqueado (martelo e balança = tema justiça; algema; dinheiro; hospital...) é trocada sozinha por foto neutra já vista; palavra bloqueada no texto reprova; foto sem tema conhecido é listada para eu olhar.

**Acertos que saíram dos 6 clientes de teste (31/dez, fim do dia).**
- **Serviços dentro da página da área**: os serviços que o cliente escreveu para cada área (`servArea` → `areas[].inclui`) aparecem na página daquela área, com as palavras dele, em quadros com foto que levam ao WhatsApp (`servicos_area` no compor.py). Só entra o que a página ainda não mostra. Nunca vira página por serviço.
- **História do cliente** (`hist` → `sobre`) aparece sempre em Quem atende, em qualquer peça e também no site enxuto (que não tem a página do escritório).
- **Capa do template só aparece inteira**: com a internet lenta a capa era pintada pela metade e pulava quando o resto chegava. A capa leva um marcador no fim (`tq-fim`) e o documento outro (`fim-doc`); até eles chegarem, a capa e os enfeites de fundo ficam invisíveis. Capa ou enfeite novo: manter os marcadores.
- **Título de página com menos de 30 letras** é completado com o nome do escritório ou a cidade (até 60), na montagem.
- **Fundo claro**: o tom `alt2` puxa um pouco para a cor da logo; antes era a mesma cor do `alt` e duas faixas vizinhas ficavam iguais.
- **Pacote marcantes na página inicial curta** (cliente marcou poucas partes): só contam as partes que ele marcou. As portas (`ch-portas`) não contam como efeito forte, porque a medida não as vê como parte presa nem como 3D; entram a câmera na chamada final e a galeria presa nas áreas.
- **Efeito forte conta uma vez**: no pacote marcantes a conferência do pedido conta as partes da página inicial, fora a capa, que são presas à rolagem ou 3D; parte que é as duas coisas conta uma só. Página inicial sem etapas e sem situações (classe `home-curta`): a chamada final ganha profundidade e a galeria presa das áreas é o segundo efeito.
- **Bloco de serviços no celular** é baixo (uma linha de quadros que desliza), para a página da área não passar do limite de telas.
- **Foto reprovada no banco** (status fora ou preto e branco) que veio do modelo da área é trocada sozinha por outra já vista do mesmo tema antes das conferências (`fazer.py`); antes ela ficava e o site parava em "falta ver a folha".
- **Atendimento 24 horas todos os dias**: o horário de abrir e fechar deixa de ser cobrado; o site tem que dizer 24 h.
- **Regras antigas que perderam para as novas** (a mais nova vale): marcantes pedia 4 peças fortes e capa 3D, agora pede capa com movimento e 2 peças fortes, e a capa 3D só é obrigatória no bastante 3D; "capa chapada" não reprova a capa dos templates (o Cinema é foto em tela cheia a pedido); parte presa à rolagem conta como tela com vida.

**Lote 8 de efeitos (31/dez, noite): CONJUNTOS.** O site não recebe mais um efeito sorteado por lugar: recebe um conjunto inteiro, no mesmo ritmo (títulos, quadros, entrada, rolagem, seção, botões, texto, página interna, troca e abertura), o menos usado do pacote pedido. Discretos: Sereno, Clássico. Marcantes: Editorial, Palco. Bastante 3D: Profundo, Vitrine. Oito efeitos novos nos lugares que tinham um só (quadros, botões, texto, página interna), todos sem mouse e com celular; dois aposentados (brilho passando no botão e no título). Tabela, sites lidos e o que foi descartado em `referencias/efeitos.md`. Efeito novo entra sempre dentro de um conjunto e num dos 3 pacotes. Cliente refeito mantém o desenho da memória; para ver o conjunto novo num cliente antigo: `--novo-layout`.

## 1. O padrão do Eliel (não se sorteia)
- Topo com logo, links à vista no computador e botão do WhatsApp. Menu de tela cheia só no celular.
- Fundo preto ou azul pela logo; fundo claro é a tonalidade da logo, nunca branco. A página alterna faixas de cor: duas vizinhas nunca iguais.
- Todo quadro com foto ligada ao texto e texto por cima. Fotos coloridas. Sem foto do cliente, nenhuma foto de pessoa.
- Situações em quadros com foto, áreas em quadros com foto, etapas com foto, quem atende com a foto grande do cliente, mapa, rodapé com logo e colunas.
- Funil guiado logo abaixo do topo em toda página de área e de assunto. Perguntas frequentes fora da página inicial.
- Toda página interna tem um destaque (número, foto grande, funil), nunca só informação empilhada.
- Capa com movimento próprio (sem depender do mouse) no computador e no celular; o que se mexe fica na primeira tela do celular.
- Política de privacidade, termos de uso, política de cookies e aviso de cookies com Aceitar e Recusar em todo site.
- Só dado real do cliente; o que falta fica marcado. Advocacia segue o Provimento 205/2021 da OAB. Texto de lei não se mexe.
- Um HTML só, tudo dentro; fotos de banco por link do Unsplash. Efeitos parados com movimento reduzido.

**O que nunca entra** está num lugar só: `pecas/nunca.json` (peças, efeitos e regras, com a frase dele). A montagem lê esse arquivo. Reprovou algo novo: acrescentar lá, e em nenhum outro lugar.

## 2. O comando
A pasta da skill na conta é só leitura. Copiar e rodar da cópia:
```
[ -d /home/claude/site-completo ] || cp -r <pasta desta skill> /home/claude/site-completo
cd /home/claude/site-completo; S=/home/claude/sites/<cliente>
python3 scripts/fazer.py entrada.json --saida $S --so-extrair                      # 1ª passada, ~1 min
#   eu reescrevo $S/textos/para-reescrever.json em $S/textos/reescrito.json e olho $S/prints/fotos-de-banco.jpg
python3 scripts/fazer.py entrada.json --saida $S --textos $S/textos/reescrito.json --fotos-vistas [--dominio https://dominio.com.br --hospedagem github|hostinger|hostgator] [--previa]
#   eu leio o texto inteiro, olho as folhas do diretor de arte e fecho:
python3 scripts/diretor.py folhas $S        # e gravo $S/diretor.json
python3 scripts/revisao.py aplicar $S       # fecha o resumo, grava a memória, refaz os zips, publica a prévia
```
- **Formulário online (ficha do Gestão 360)**, o caminho da tarefa automática (31/dez/2026): `python3 scripts/ficha.py ficha.json entrada.json [--logo L --foto F --fotos f2,f3]` lê a ficha (`respostas`, campo por campo, mais `formulario`, `logo` e `fotos`) e monta a entrada inteira. TODA resposta tem destino, e os três grupos saem em `entrada.json.ficha.md`, que eu leio antes de montar: (1) usada sozinha pela skill; (2) aplicada à mão por mim e confirmada no resumo (o que ele NÃO quer no site, site de que gosta, perguntas dos clientes dele, página a mais, cores escritas, pedido livre); (3) parte do Google, que não é do site. Campo que o formulário ganhar e o arquivo não conhecer sai como DESCONHECIDO, o comando termina com erro e isso é PONTO ABERTO: ensinar em `ficha.py` antes de dizer que o formulário foi atendido. A logo e as fotos da ficha eu baixo antes e passo pelos parâmetros. O que a ficha liga na montagem: gênero dos textos; OAB com estado; razão social e CNPJ (rodapé); sócios e equipe (bloco próprio na página do escritório e, se marcado, na inicial, com monograma, nunca foto de banco no lugar de pessoa); WhatsApp, fixo, e-mail; endereço ou "não mostrar"; Instagram, Facebook, LinkedIn; on-line, redondeza ou cidades escolhidas; horário de segunda a quinta, sexta, sábado e domingo, almoço e 24 h (selo da capa); agendamento, estacionamento e acessibilidade (cartão de endereço); desde quando advoga, formação, história e a FRASE dele (sempre em destaque em Quem atende); áreas, serviços por área e as áreas em destaque primeiro; Essencial (site enxuto, pouco texto, só as páginas marcadas) ou Completo (tudo, menos as páginas desmarcadas; Contato nunca sai); domínio; partes da página inicial marcadas (situações, áreas, sobre, equipe, números, como funciona, perguntas, mapa, avaliações do Google; a de avaliações é só o botão para o perfil e só entra com o link do perfil); o que vai na capa (foto dele, logo ou imagem da área); efeitos (discreto, equilibrado, bastante 3D); fundo; estilo; cores.
- `entrada.json`: só `nome` e `telefone` são obrigatórios (`foto`, `fotos_extra`, `logo` com o caminho). Formulários do cliente em .docx: `python3 scripts/formularios.py entrada.json f1.docx f2.docx f3.docx --logo L --foto F` monta a entrada; conferir o que ele imprime.
- O kit dos modelos fica em `/home/claude/kit` (repositório eliel2439-lang/previas, ramo kit); se não baixar sozinho, `add_repo` com push.
- `--forcar capa=c-palco,rg_cab=centro`: troca uma peça, um efeito ou uma regulagem. Serve para consertar o que não ficou bom, não para escolher por gosto.
- `--novo-layout`: o mesmo cliente refeito sorteia outra cara (sem isso, mantém a que já tinha).
- `--sem-reescrita`: prévia rápida com os textos do modelo (o resumo avisa). Site fechado sempre com reescrita.

### Reescrita (eu faço, sem perguntar)
`reescrito.json` = `{"id": "texto novo"}`. Mesmo sentido e tamanho, palavras e ordem diferentes; mantém tudo o que vem em `manter`. No lugar do adjetivo, o fato. Nada de chavão ("atendimento humanizado", "não é apenas X, é Y"), aspas, promessa de resultado ou frase que termina em palavra solta. O `textos.py` confere um por um; abaixo de 85% aplicado é ponto aberto.

### Fotos
Olho a folha `prints/fotos-de-banco.jpg` foto por foto (as NOVAS). Fora do assunto, texto em inglês ou cara de outro país: `etapa1/dados/trocas-de-fotos.json` e rodar a 1ª passada de novo. Foto que vai aparecer GRANDE tem que ser vista grande.

### Locais das cidades
A 1ª passada lista em `textos/locais-para-pesquisar.json` os fóruns, Justiça do Trabalho e INSS que faltam. Pesquiso no site oficial e gravo com o link da fonte; depois `python3 scripts/locais.py enviar`. Sem fonte oficial, não entra.

## 2b. Artigos escritos para o cliente (skill site-artigos, 01/jan/2027)
Se existir `<pasta do site>/artigos-do-blog/artigos-para-o-site.json` (ou `artigos_proprios` na entrada), o `fazer.py` roda `scripts/artigos_proprios.py` antes da montagem: os artigos do modelo da área saem e entram os escritos para este cliente pela skill site-artigos (conferidos na lei e diferentes dos de qualquer outro site), cada um com página `#/conteudos/<id>`, quadro "Em resumo", exemplos em destaque (`art-ex` no pecas.css), "Perguntas rápidas", fontes oficiais, foto já vista ligada ao assunto e dados estruturados. Sem esse arquivo, nada muda: ficam os artigos do modelo. Se a estrutura do cliente ficou sem artigos (site enxuto, pouco texto, sem blog), os artigos próprios também não entram: a escolha dele manda. Os artigos próprios não passam pela reescrita.

**Site fechado sem os artigos ainda (vale também quando esta skill é chamada direto, sem a faz-o-site, como na tarefa automática do Gestão 360):** antes da primeira passada, se a skill `site-artigos` existir (anthropic-skills:site-artigos) e ainda não houver `<pasta do site>/artigos-do-blog/artigos-para-o-site.json`, carregar a site-artigos e seguir o SKILL.md dela nessa pasta, com a MESMA `entrada.json`: pauta, escrever, conferir até SEM PONTO ABERTO. Ela tem mapa de 15 áreas; área sem mapa fica com os artigos do modelo e o resumo diz qual. Não fazer isso em prévia, nem para cliente que pediu site enxuto, pouco texto ou sem blog. Com o site fechado, rodar `conferir.py <pasta>/artigos-do-blog --fechar` da site-artigos e fazer push do kit (é o que impede o mesmo artigo de se repetir em outro site). Se a site-artigos não existir, seguir sem ela e dizer no resumo que os artigos são os do modelo.

Erros que a primeira rodada das quatro skills em sequência achou (01/jan/2027, cliente de teste de Consumidor) e que viraram regra:
- Link para artigo do modelo dentro de pergunta, resposta ou texto de OUTRA página continuava apontando para o artigo que saiu (página inexistente). O `artigos_proprios.py` agora percorre o conteúdo inteiro e manda esses links para a página de conteúdos.
- No modelo de Consumidor, páginas de apoio listadas como "áreas" (primeira orientação, áreas, documentos) saíam e o nome delas virava filtro de texto: 257 menções falsas de "área que o cliente não atende". Nome que é palavra comum não vira filtro (`estrutura.py`).
- Título de artigo com mais de 60 letras reprovava a conferência de títulos: a site-artigos passou a aceitar de 30 a 60.
- Quadro de assunto chamado "Ver o assunto" (o link do modelo só tinha esse rótulo): o título passa a ser o nome da página de destino (`compor.py`).
- Blocos do modelo de Consumidor que a leitura não reconhece chegavam como texto cru: título vazio, "5dias úteis" colado e sobreposto no celular, trilha "1Entenda o problemaVocê está aqui", lista "Direto ao problema" repetindo os quadros. O bloco de texto agora é limpo e os dois últimos saem.
- Página interna aberta direto (`#/rota`) levava 6,3 s para aparecer no 4G lento, porque o arquivo único só trocava de página depois de baixar inteiro. Um script curto no `<head>` (`ROTA_CEDO`) mostra a seção da rota enquanto o arquivo chega: 1,6 s. O `motor.js` tira essa folha quando assume. Na versão no ar (uma página por arquivo) isso ainda não foi testado.
- Página de área no celular: os fatos da lei mostram três (o quarto some no celular), para a página não passar de 10 telas.

## 3. Como o site deixa de ser igual aos outros
Quatro camadas, da mais barata para a mais forte. O padrão da seção 1 não muda em nenhuma.
1. **Peças** (`PECAS` no compor.py, tabela em `referencias/pecas.md`): cada lugar da página tem algumas versões; entra a menos usada, diferente do site anterior.
2. **Regulagens** (`REGULAGENS` no compor.py, CSS no bloco `regulagens`): a mesma peça sai de jeitos diferentes. Cabeçalho das seções à esquerda ou centralizado, canto reto, médio ou largo, capa com o texto à esquerda ou à direita, título normal ou grande, quatro ordens das partes da página inicial, tom da primeira faixa. São 192 jeitos para cada combinação de peças. Regulagem nova: uma linha em `REGULAGENS` e a regra no CSS.
3. **Analistas** (`escolhe_efeitos` no compor.py e `scripts/analista.py`): escolhem os efeitos pelo que o site tem e corrigem depois de montado (seção morta ganha entrada, seção lenta numa tela chega parada, duas vizinhas com o mesmo fundo ganham outro tom, site lento é montado de novo sem o efeito mais pesado).
4. **Peça exclusiva** (até duas por site: a capa e um bloco), quando o diretor de arte dá nota baixa à capa ou quando a memória diz que o site ficou parecido com outro (acima de 55%):
   - eu desenho a capa só para este cliente e gravo em `$S/exclusiva/capa.html` e `capa.css` (e, se couber, `bloco.html` e `bloco.css`); a montagem usa sozinha.
   - no HTML entram marcadores que a montagem preenche: `{{olho}} {{h1}} {{lead}} {{botoes}} {{cartao}} {{logo}} {{retrato}} {{foto1}}` a `{{foto4}}`, `{{nome}} {{cidade}} {{oab}}`. O CSS começa sempre por `.c-exclusiva` (ou `.b-exclusivo`) e usa as variáveis do site (`--ac`, `--bg`, `--ink`, `--r`, `--ft`, `--h1`).
   - regras da peça exclusiva: referência do 21st e dos sites dele para o nível, nunca o código; título e botão na primeira tela do celular; algo se mexendo sozinho; nada da lista `nunca.json`; depois de desenhar, a varredura e o `vida.py` têm que passar como em qualquer peça.

## 4. O que o comando confere (tudo sozinho)
Etapa 1 (dados, SEO, dados estruturados, OAB) · reescrita conferida · montagem · analista de efeitos e de layout · tamanhos em 10 telas, com conserto (`telas.py`) · 11 conferências com navegador · rolagem medida no computador e no celular (`efeitos.py`, com página de calibre: a máquina de teste varia de um dia para o outro, então quem decide é a razão com o calibre) · impacto e movimento sem mouse (`vida.py`) · varredura de layout em todas as páginas e sete telas (`varredura.py`, só fecha em zero) · cara de IA (`cara_de_ia.py`) · nota de design (`design.py`) · gosto contra o padrão (`gosto.py`) · com `--dominio`, a versão no ar (uma página por arquivo, mapa do site, fotos baixadas, auditoria de SEO, nota do Google).
Seção com `data-presa` (presa à rolagem) é medida no estado final; dentro de `data-cena3d` o quadro é medido contra ele mesmo.
Achou erro: corrigir a causa na peça ou no CSS (vale para todo site). Falso alarme: ajustar a regra na conferência, explicando no código.

## 5. Antes de entregar (eu faço, sem perguntar)
1. **Revisão de texto**: ler `$S/escrita/textos-do-site.txt` inteiro e a lista do dicionário; gravar `$S/textos/revisao.json` = `{"trocas": [["errado com contexto", "certo"]], "aceitar": ["palavra certa"]}`.
2. **Diretor de arte**: `python3 scripts/diretor.py folhas $S`; abrir as 5 folhas (`prints/diretor-capa|meio|interna|celular|conjunto.jpg`), cada uma com o site novo em cima e os sites dele embaixo; gravar `$S/diretor.json` com `"_site"` (o código que o comando imprime) e, para cada parte, `nota` de 0 a 10 contra as referências e `porque` (o que eu vi). Menos de 7 em qualquer parte: refazer aquela parte (outra peça, outra regulagem ou a peça exclusiva) e montar de novo. As perguntas de cada folha estão no começo do `diretor.py`.
3. `python3 scripts/revisao.py aplicar $S`. O `resumo.md` tem que terminar em **SEM PONTO ABERTO**. Nunca entregar com ponto aberto dizendo que está pronto.
4. Prévia: abrir o link no Chrome antes de mandar. Entregar o zip (nome em português, descrição diferente no começo), o link e um resumo curto.
5. Para colocar no ar (skill publicar-site-no-ar): publicar a pasta `site-no-ar/` inteira. O Google Analytics tem que ser carregado dentro de `window.ckLiga` (o site chama essa função quando a pessoa aceita os cookies e em toda visita de quem já aceitou).

## 6. Quando o Eliel fala do site
- "gostei" ou "ficou feio" (de um site ou de uma parte): `python3 scripts/gosto_dele.py anota $S gostei|feio "<a frase dele>" [--parte capa,areas,...]`. Fica gravado no kit e pesa no sorteio dos próximos sites (feio conta como 3 usos a mais da peça, gostei como 2 a menos). Três "feio" na mesma peça: ela vai para `pecas/nunca.json`.
- Reprovou um tipo de coisa (não uma peça): acrescentar em `regras` do `nunca.json` e, se der para medir, na conferência que deveria ter pegado.
- Mandou um site que gostou: print em `referencias/gabarito/` (entra nas folhas do diretor de arte) e ficha em `referencias/biblioteca.md`.

## 7. Mexer na skill
- Peça nova: um trecho na função do lugar dela no `compor.py` + o CSS entre `/*@id*/` e `/*@fim*/` em `pecas/pecas.css` + a linha em `PECAS`. Efeito novo: `pecas/efeitos.css` e `.js`, `EFEITOS`, peso em `PESO_FX`. Detalhes em `referencias/pecas.md` e `referencias/efeitos.md`.
- Depois de qualquer mudança: `python3 scripts/bateria.py` (6 clientes fixos, ~14 min; `--so 1,6`). Nunca duas baterias ao mesmo tempo. Bateria parada no meio: apagar a pasta `site` daquele cliente antes de rodar de novo.
- Texto novo aqui só se for regra que vale hoje, no lugar da regra antiga. História vai para `referencias/historico.md`.

## 8. O que ainda falta (29/dez/2026)
- Banco de artigos por área: cada modelo tem 1 artigo; a meta de 10 a 15 por site depende de escrever e conferir com a lei.
- Fatos de lei (`etapa1/dados/fatos-da-area.json`): 4 normas conferidas na internet, as outras relidas de memória. Ver `_conferido` no arquivo.
- Segundo lote de 3D e analista de capa. Peças e efeitos reprovados continuam no código (só entram com `--forcar`); falta apagar.
- O piso da razão com o calibre foi tirado de um dia só.

- **Pulo ao carregar no celular em internet lenta** (31/dez): "Continuar lendo", "Ver mais perguntas" e "Ver toda a formação" são aplicados pelo script, que no arquivo único chega por último; quando ele chega, o que está abaixo sobe. Na bateria deu 0,13 (limite 0,10) numa página do escritório. O conserto é marcar essas partes na montagem, não no script. Na versão no ar (uma página por arquivo) o script chega rápido e o pulo quase não aparece.

## 9. O que veio do estudo das outras skills (29/dez/2026)
Estudadas sem instalar (só leitura): Impeccable, as do Emil Kowalski, Taste Skill nova, web-quality-skills, claude-seo, marketingskills, Meng To. Ficha em `referencias/outras-skills.md`. Viraram regra:
- **Limite de palavras e de escolhas.** Chamada da capa: frases inteiras até 26 palavras (`enxuto`). Texto de quadro: cerca de 18 palavras. Mais de 6 situações: abas. No máximo 4 opções por decisão e um botão principal.
- **Um grande momento por página.** A peça presa ou em 3D é o momento forte. A entrada simples ao rolar fica em uma seção sim, uma não (`acalma`); títulos entram igual em toda a página. Nada levanta no hover: muda cor, borda ou a foto.
- **Coreografia.** Atraso entre itens nunca é igual: decresce e para em 320 ms. Entrada curta (28 px, 0,7 s). Nunca animar o pai e os filhos ao mesmo tempo.
- **História da página (teste da ligação).** `diretor.py folhas` lista os títulos da página inicial. Entre cada par eu escrevo a palavra que liga (então, mas, por isso, depois). Se só cabe "e também", troco a ordem (`--forcar rg_ordem=`) ou reescrevo o título. Vai em `"ligacao"` no `diretor.json`.
- **Régua do diretor.** Além das 5 notas, `"regua"` com 8 critérios de 0 a 4 (foco, grupos, hierarquia, escolhas, primeira_tela_celular, consistencia, linguagem, respiro). Abaixo de 3 em qualquer um: refaz.
- **Teste da troca no texto.** Frase que qualquer escritório assinaria é recusada na reescrita (lista em `textos.py`). No lugar: o fato do cliente (cidade, OAB, horário, o que ele atende).
- **Resposta direta.** Em página de área, de assunto e em artigo, as primeiras 40 a 60 palavras já respondem à pergunta do título. Explicação vem depois.
- **Coisas que pulam** (`scripts/pulos.py`, roda no fluxo): abre com internet lenta e sem nada guardado, celular e PC. Pulo ao carregar acima de 0,10 ou rolando acima de 0,25 é ponto aberto. Conserto na causa, nunca fade por cima. Primeira causa achada: fonte embutida trocando (agora `font-display:block` no arquivo único e `swap` na versão no ar).
- **Versão no ar:** busca antecipada da próxima página (speculation rules, só prefetch) e aviso de peso (página 150 KB, CSS 100 KB, JS 300 KB, fontes 160 KB, comprimidos).
- **Fotos para pedir ao cliente:** o resumo lista o que falta de foto própria e grava `Fotos para pedir ao cliente.txt` para mandar a ele.
- **Lote 3D 2:** `e-tunel` (etapas num corredor em profundidade, preso à rolagem; celular vira carrossel) e `fx-rl-foco` (foto ganha cor e foco ao subir, com rolagem nativa do CSS e sem script; navegador sem suporte mostra a foto parada).
Não entrou, por brigar com o padrão do Eliel: capa parada, proibir vidro e rótulo, menos efeito em geral, qualquer coisa que siga o mouse.

## 10. Efeito conforme o formulário, capas novas e parte de baixo variada (29/dez/2026)
O Eliel olhou o site de teste 2 e apontou três coisas: a capa parecida com a do outro site, a parte de baixo quase igual e pouco 3D para um cliente que tinha marcado "efeitos marcantes".
- **Nível de efeito** (`nivel_fx` no compor.py): `discreto` (o cliente marcou discretos), `marcante` (marcou marcantes) ou `equilibrado` (sem resposta, como na prévia pelo número). Cada nível tem um mínimo de **momentos**, que são as partes da página inicial em 3D ou presas à rolagem: discreto 0, equilibrado 2, marcante 4 (fora a capa). Faltou momento: o sorteio troca a peça daquele lugar por uma em 3D, nesta ordem: etapas, chamada, áreas, quem atende, onde atende. No marcante a capa é sempre uma das de 3D (`CAPAS_3D`) e as seções chegam inclinadas ou em folhas. O que saiu vai para `escolhas.json` (`nivel_notas`).
- **A conferência cobra o nível** (`vida.py --nivel`, chamado pelo fazer.py): conta as partes em 3D ou presas da página inicial montada. Abaixo do mínimo do nível pedido é ponto aberto; no marcante, capa sem 3D também; no discreto, mais de duas partes em 3D também.
- **Site mais calmo só no discreto**: a regra de tirar a entrada de uma seção sim, uma não (`acalma`) deixou de valer para o equilibrado e o marcante.
- **Capas novas, sem retrato do cliente**: `c-leque` (título no meio, leque de quadros em 3D embaixo), `c-biombo` (quatro painéis de foto dobrados em ziguezague), `c-cartas` (três cartas das áreas que se revezam em 3D). Os quadros usam as áreas e, se faltar, os assuntos de dentro delas, cada um com a foto e o link da página dele.
- **Composição da capa não repete** (`FAMILIA_CAPA`): lado, centro ou cheia. A capa do site novo sai de uma família diferente da do site anterior, quando existe uma que caiba.
- **Quem atende sem retrato** tinha um jeito só (painel com o ano). Agora são três: `p-painel` (o de antes), `p-cartao` (cartão de visita em 3D, verso com desde quando advoga e a formação; só entra com um desses dados) e `p-frase` (frase em letra grande com foto de escritório em arco).
- **Onde atende**: `o-vitrine` (mapa em faixa larga que se levanta em 3D, cartão do endereço por cima) entra no padrão ao lado do `o-mapa`; regulagem `rg_onde` (mapa à direita ou à esquerda).
- **Chamada final**: `ch-portas` (duas portas que se abrem em 3D); regulagem `rg_cham` (texto à esquerda ou no meio); a foto da chamada muda de um cliente para o outro (era sempre a primeira da lista).
- **Rodapé**: `r-fichas` (três fichas em cima com endereço, horário e contato; logo, frase e colunas embaixo).
- **Parecido** (`memoria.py`): o limite caiu de 55% para 40% e a parte de baixo (onde atende, chamada, rodapé) passou a pesar como as outras. Com `--novo-layout`, o layout anterior do próprio cliente conta como o último site feito, para o novo sair diferente dele.
- Regra para peça nova de capa: o bloco de CSS de cada capa tem a própria regra de colunas (o bloco de outra capa não é carregado junto).
- **Consertos que saíram do teste deste lote**: a capa de texto invertido (`rg_capa=inv`) usava `order` e pulava de coluna com a internet lenta (0,29); agora tem lugar fixo na grade. A segunda montagem pedida pelo analista volta o registro ao de antes da primeira, para sortear as mesmas peças. `c-palco` sem retrato sobe para cima do título no celular (a capa abria parada). Cliente fictício de teste (telefones 11900000000 e 19900000000) não entra na memória dos sites.
- **Conferido em 29/dez**: site de teste 2 refeito com `--novo-layout` (SEM PONTO ABERTO, 26% parecido com o site de teste 1) e bateria dos clientes 1 e 3. Os clientes 2, 4, 5 e 6 da bateria não foram rodados depois deste lote.

## 11. Celular: skill separada e regras de nascença (29/dez/2026)
O Eliel abriu o site de teste no celular e reprovou o leque de fotos em cima do título. A conferência de celular passou a ser de outra skill, a **site-celular**, que roda depois desta e olha os prints em tamanho real. O que ela decidiu para as peças daqui já entra na montagem (bloco `celular-regras` do pecas.css, cópia de `regras/site-completo.css` da site-celular):
- capa no celular começa pelo título, a frase e o botão; leque, cartas, biombo e colagem de áreas saem (as áreas vêm logo abaixo); camadas, arco, selo e tríptico vão para depois do texto. A conferência de vida deixou de exigir movimento na primeira tela do celular;
- onde atende no celular: endereço e botões primeiro, mapa depois, sem etiqueta em cima do pino;
- chamada com portas: no celular o texto fica à vista, sem portas;
- fatos da lei no celular: palavra em cima, explicação embaixo;
- a faixa de fatos do topo das páginas internas ficava invisível no computador (entrava em 3D por baixo de uma caixa que corta): corrigido.
Depois de montar o site: rodar a skill site-celular nele antes de entregar.

## 12. Menu de celular, barra de baixo e capa com fundo no celular (30/dez/2026)
O Eliel reprovou o menu do celular (lista de 8 nomes): "muito simples". O padrão são os menus dos modelos dele. Agora todo site já sai com:
- **menu de celular** com busca, áreas em quadros com foto, assuntos, atalhos com ícone, "não sei qual é o meu caso" e WhatsApp e Ligar presos embaixo (`scripts/menu_cel.py`, o mesmo arquivo da skill site-celular; roda no fim do compor.py);
- **barra de baixo** no celular (Início, Áreas, Ligar, WhatsApp) no lugar do botão redondo flutuante; o WhatsApp manda a mensagem pronta da página aberta;
- **capa do celular com foto de fundo** quando a capa é leque, cartas, biombo ou colagem (a primeira foto, escurecida, com zoom lento).
No computador nada muda: o menu de tela cheia e a barra são só do celular. Mudou o `menu_cel.py` ou as regras num lugar, copiar para a outra skill.
- (30/dez, depois da segunda pesquisa de skills) O menu virou janela de verdade (resto inerte, Esc e botão voltar fecham), o contato preso sai da frente com o teclado aberto, a barra e o carrossel de áreas valem até 960 px, a galeria presa só liga de 961 px para cima (`motor.js`), e há regras para o celular deitado e para o celular de 320. A skill site-celular mede tudo isso (dez telas, estados abertos, velocidade); rodar ela antes de entregar.

## 13. Formulário online, bateria e três erros de origem (31/dez/2026)
- **Ficha do formulário online** ligada de ponta a ponta (`scripts/ficha.py`, seção 2). Antes a skill só lia os três .docx; a tarefa automática montava a entrada à mão e campos como frase, equipe, sábado e "o que não quer" se perdiam.
- **Título partido com hífen na capa** ("Advo-cacia imobi-liária", seis linhas, botões fora da primeira tela): eram dois erros somados. A capa invertida (`rg-capa-inv`) trocava as colunas de lugar sem trocar a largura, e o texto caía na coluna estreita; e o conserto automático de "título cortado" (`telas.py`) mandava partir a palavra. Agora a capa invertida troca também a largura; o conserto DIMINUI A LETRA até a palavra mais comprida caber; o `telas.py` mede palavra por palavra (palavra em duas linhas ou mais larga que a coluna); e título de capa e de topo de página nunca aceita hífen automático.
- **Foto de fundo da capa lida como sumida no celular** (leque, cartas, biombo, colagem): as caixas em volta da foto ficavam com tamanho zero. Agora ocupam a capa.
- **Duas faixas na cor da logo coladas** no fundo claro (bloco de números e chamada final): a seção antes da chamada final passa para o tom `alt2`.
- **Conferência de gosto**: chamada com foto (`ch-camera`, `ch-foto`) conta como seção com foto de fundo.
- **Capa de janela** (`c-janela`): o movimento próprio passou de 24 s para 13 s (a capa ficava quase parada no computador).
- **Dicionário**: neoplasia, contracheque, contábil/contábeis e print/prints.
- **Áreas do formulário que são o mesmo modelo** ("Direito de Família" e "Inventário e Sucessões"): saíam duas páginas com o mesmo texto, título e descrição. Agora viram uma área só (`estrutura.py`), com os serviços somados; e situação repetida no funil ("Quero me divorciar" em dois quadros) é tirada.
- **Conferência de dados**: a OAB dos sócios e da equipe é dado do cliente (não é mais "OAB diferente"); cidade vizinha do cliente que por acaso é a cidade do modelo não é mais sobra do modelo.
- **Seção inclinada ao chegar** (`fx-cn-inclina`): passava 6 px da tela e cortava a borda do quadro; agora uma escala segura a largura.
- **Foto de fundo da capa no celular** (colagem): a caixa encolhia para largura zero por causa do alinhamento ao centro; agora estica.
- **Medida de movimento ao rolar** (`vida.py`): tela dentro de uma parte presa à rolagem conta como viva (só se mexe enquanto a pessoa rola; o site com duas partes presas era reprovado por ter movimento demais).
- **Página inicial com todas as partes marcadas e página de contato** passavam do limite de telas no celular: na inicial, equipe, números e avaliações ficam compactos (a versão inteira está na página do escritório) e o contato respira menos.
- **Bateria**: rodar SEMPRE sozinha, sem outra conferência pesada ao mesmo tempo (a máquina carregada dobra o tempo e muda as medidas de movimento).

## Erros consertados na origem, achados pela skill site-erros (30/dez/2026)
A site-erros rodou nos dois sites de teste, que tinham fechado SEM PONTO ABERTO, e achou erros de verdade. Consertados aqui,
para o próximo site já nascer certo (bloco `erros-raiz` do `pecas/pecas.css`, carregado no `compor.py` antes das regras de celular):
- topo das páginas internas sobre foto clara: véu mais forte do lado do texto e rótulo mais claro (caminho, rótulo e parágrafo quase sumiam);
- fatos da lei: palavra comprida ("Compartilhada") não parte mais em duas linhas, a letra é que diminui; título não hifeniza sozinho ("pla-nos");
- quadro de assunto que fica largo (área com um assunto só, ou quadro que sobra na fileira) pede a foto maior (antes saía embaçada);
- descrição do Google não termina mais em "pelo.", "sem.", "sobre." (lista de palavras de ligação maior no `etapa1/scripts/extras.py`);
- rodapé dos fatos da lei segue o gênero do cliente ("a conversa com a advogada").
Conferido só com a montagem rápida do site de teste 2 e a conferência de vida (sem falha). A bateria dos seis clientes não foi rodada depois disso.
Depois de montar um site, rodar a site-celular e, por último, a site-erros.

## Décima rodada: o que a leitura do texto inteiro e a bateria acharam (01/jan/2027, noite)
A revisão da site-erros foi feita de verdade num site de teste (texto lido inteiro) e a bateria dos 6 clientes foi rodada de novo. Tudo abaixo estava passando nas conferências automáticas.
- **Título do Google cortado**: "… presencial e on-lin" (o corte tirava letras, não palavras), "… Advocacia do" e "… Advocacia do Cons". Todo corte de título agora é por palavra inteira e sem palavra de ligação no fim (cidades.py, etapa1/extras.py, artigos_proprios.py, estrutura.py, página 404).
- **Descrição da página inicial com dois pontos finais** (".."): tirado na etapa 1 e na montagem.
- **Título do escritório colado** ("Escritório de advocacia em Curitiba Moreira Lins…"): o título em duas partes do modelo vira "parte 1: parte 2" (motor/conteudo.py).
- **Artigo próprio**: a mensagem do WhatsApp era a do artigo do modelo (falava de outro assunto); agora cita o assunto do artigo. "Fontes oficiais" mostrava um artigo de lei só; agora traz todos os citados (site-artigos, conferir.py). O link solto com o nome do artigo do modelo, no fim de cada resposta das perguntas, sai inteiro.
- **Página de perguntas**: o título era o do primeiro grupo do modelo com o contador grudado ("Atendimento e primeiro contato 4"). O contato mostra só 4 perguntas e leva à página de perguntas (as mesmas 10 nas duas era página repetida).
- **Política, termos e cookies**: o título repetia o primeiro item, havia o link "Todas as perguntas" e parte ficava atrás de "Ver mais perguntas". Saíram.
- **Termos de uso**: "A lista de documentos… Eles não são" virou "Ela não é".
- **Página de cidade**: "Consumidor, com a mesma atenção…" virou "Direito do Consumidor, com…".
- **Quadro de assunto**: "Em Curitiba e on-line Bancos e…" ganhou o ponto entre os dois pedaços. **Faixa com foto**: nome comprido saía cortado em letra grande ("Advogado de Direito…"); agora entra a cidade ou "Atendimento".
- **Página de artigos**: título de nível 2 escondido antes dos quadros (o Google via pulo de H1 para H3).
- **Chamada com câmera**: o botão ficava invisível e clicável antes de o texto aparecer; agora só recebe clique quando aparece.
- **Abertura rápida da página interna** (ROTA_CEDO): no cabeçalho em faixa o texto subia aos trancos enquanto o arquivo chegava (pulo de 0,21 no celular). O cabeçalho agora só aparece quando chegou inteiro. Medido: pulo 0.
- **Passo de tamanhos**: título com palavra sozinha que o equilíbrio não resolvia ("Advogado perto de / Sabará") ganha o destaque em itálico sem quebra, só naquela página e em tela larga.
- **Conferência de gosto**: duas seções do mesmo fundo com uma faixa de foto de largura inteira entre elas não são vizinhas (era alarme falso).
- **Modelo de Consumidor** (kit): o parágrafo final da página de compras on-line falava de planos de saúde; corrigido no modelo.
- **Modelos novos por área (kit, 01/jan 13h38)**: os 11 modelos ganharam as páginas de apoio primeira consulta, áreas de atuação e documentos, que o motor lê como área. Com a lista de áreas do cliente elas saíam; sem a lista (cliente só com o número ou a descrição) ficavam no site com texto colado ("escritórioO"), link repetido e a conta de áreas errada ("4 áreas" num escritório de uma). Agora o passo de estrutura roda SEMPRE e tira as três. Achado na bateria: os clientes 2, 3, 4 e 5 não têm lista de áreas.
- **Montagem reaproveitada esconde conserto**: mudança em etapa1/ ou motor/ só aparece montando do zero (apagar `etapa1` e `trabalho` da pasta do site, ou a pasta `site` do cliente da bateria). A bateria de 01/jan passou duas vezes com a montagem antiga antes de mostrar as falhas.
- **Mais de 8 quadros com foto num bloco**: os 8 primeiros ficam em quadro e o resto vira uma linha de links ("Também: …"), nos blocos de assuntos e de cartões.
- **Grade com 5 quadros**: o conserto de tamanhos punha 3 + 2 e a varredura reprovava a linha que não fecha. Agora os quadros da última linha ficam mais largos e fecham a linha.
- **Título com palavra sozinha**: a conta das linhas juntava pelo topo e o itálico (4 px mais alto) virava outra linha; era alarme falso. Agora junta pelo meio do texto.
- **Varredura**: número igual em dois quadros da faixa de números ("5 assuntos", "5 cidades") não é título repetido.
- **Banco de fatos da lei**: chave de anotação do arquivo (`_conferido`) parava a montagem quando a página não casava com nenhuma área.
- **Título de capítulo** (formato capítulos): não parte mais a palavra ("finan-ciamento").
- **Dicionário**: carteirinha.

