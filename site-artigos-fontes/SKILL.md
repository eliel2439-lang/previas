---
name: site-artigos
description: Escreve os artigos do blog do site de um cliente da ES (advocacia) a partir de fichas de fatos conferidas na lei, um mapa de artigos por área e os dados do próprio cliente, e confere cada artigo (lei citada, números, OAB, cara de IA, estrutura para o Google, tamanho e parecido com o de outros clientes). Use quando o Eliel pedir os artigos de um site, "faz os artigos", "coloca 10 a 15 artigos", ou para criar o mapa e as fichas de uma área nova.
---
# Artigos dos sites (ES Soluções Digitais)

## A ideia
O que se guarda e se reaproveita é a PESQUISA (fichas de fatos lidas na fonte oficial), nunca o texto pronto. Cada artigo é escrito de novo para cada cliente.

## REGRA FIXA: nada se repete entre sites
O assunto pode ser o mesmo (todo advogado de família precisa falar de pensão). O que NUNCA se repete de um site para outro:
1. **O conjunto de artigos.** O mapa tem mais artigos do que um site leva (Família: 21; cada site leva 12). A pauta escolhe primeiro os ligados aos serviços do cliente e depois os MENOS usados em outros sites.
2. **O ângulo e o formato.** Cada artigo tem 3 ângulos (para quem o texto fala) e há 5 formatos (guia, passo a passo, situações, dúvidas, certo e errado). A pauta dá a cada site um par que nenhum outro site usou naquele artigo. São 15 pares por artigo; quando acabarem, a pauta avisa e é hora de criar ângulos novos no mapa.
3. **Título, abertura, subtítulos e texto.** A conferência trava o artigo se o título passar de 60% igual, os subtítulos de 50%, a abertura de 15% ou o texto de 20% em relação ao mesmo artigo de QUALQUER outro site. Medida real (01/jan/2027): dois artigos de verdade sobre guarda compartilhada, com ângulos e formatos diferentes, deram texto 11%, abertura 3%, subtítulos 0% e título 33%; cópia dá 100%. Dentro do mesmo site, dois artigos não passam de 25% iguais.
4. **Uma busca, um artigo por site.** Dois artigos do mesmo grupo (ex.: pensão atrasada e prisão por pensão) nunca vão para o mesmo site: várias páginas para variações da mesma busca é o que o Google chama de conteúdo em massa.
Como funciona por baixo: ao fechar (`--fechar`), a skill grava em `kit/artigos-feitos/<area>/<artigo>.json` só códigos (do texto, da abertura, dos subtítulos, do título, o ângulo e o formato), sem texto e sem dado de cliente. Sem o `--fechar` a regra não enxerga aquele site: fechar é obrigatório em todo site entregue. O mesmo cliente refeito mantém o ângulo e o formato dele.

## O que tem aqui
- `dados/mapa/<area>.json`: os artigos da área (busca, título base, perguntas, fatos, vizinhos, ângulos, grupo, palavras que ligam ao serviço do cliente).
- `dados/fatos/<area>.json`: as fichas (fato em palavras simples, lei com número, link da fonte oficial, data da leitura, números com unidade, cuidado) e as `pendencias` (o que não foi conferido e não entra).
- `dados/regras.json`: limites de repetição, formatos, palavras barradas pela OAB, frases de texto pronto.
- `referencias/pesquisa.md`: o que foi estudado (skills, Google, estudos) e o que virou regra.
- `dados/escrita-ia.json`: os vícios de escrita de IA em português, por categoria.
- `scripts/pauta.py`, `scripts/conferir.py`, `scripts/duvidas.py`, `scripts/escrita_ia.py`, `scripts/comum.py`.
Áreas prontas: 15 (lista e números na seção "Áreas com mapa e fichas").

## Passo a passo (a pasta da skill na conta é só leitura: copiar antes)
```
[ -d /home/claude/site-artigos ] || cp -r <pasta desta skill> /home/claude/site-artigos
cd /home/claude/site-artigos; S=/home/claude/sites/<cliente>/artigos-do-blog
python3 scripts/pauta.py entrada.json --saida $S          # a mesma entrada.json da site-completo; [--quantos 12]
#   eu escrevo cada artigo em $S/artigos/<id>.md, seguindo o ângulo e o formato da pauta
python3 scripts/conferir.py $S                            # repete até SEM PONTO ABERTO (no máximo 3 voltas por artigo)
python3 scripts/conferir.py $S --fechar                   # OBRIGATÓRIO: grava a impressão digital; depois commit e push do kit
```
Sai `artigos-para-o-site.json` (rota, título, descrição, resumo, HTML com resumo, exemplos, perguntas e fontes oficiais, perguntas para os dados estruturados) e `conferencia.md`. Artigo que não passa em 3 voltas fica de fora e vira ponto aberto, com o motivo. Sai também `perguntas-para-o-advogado.md` (ver "Na prática do escritório").

## Dúvidas reais do cliente (antes da pauta, quando der)
Os artigos ficam melhores e mais diferentes de um site para outro quando respondem o que as pessoas DAQUELE cliente perguntam. Coleta, com a extensão do Chrome, na aba que o Eliel já tem aberta:
1. **Perfil do Google do cliente:** a parte de perguntas e respostas e as avaliações que trazem uma dúvida ou um assunto ("me ajudou no inventário da minha mãe" vira "inventário de mãe falecida").
2. **Search Console, com o site no ar há 28 dias ou mais:** Desempenho, consultas, ordenadas por impressões; pegar as que são pergunta ou assunto jurídico.
3. **O que o advogado contou** no formulário ou na conversa ("o que mais chega é pensão atrasada").
Gravar em `duvidas-reais.json` como `[{"texto": "...", "fonte": "perfil-google | avaliacao | search-console | advogado", "vezes": N}]`, só o ASSUNTO em palavras minhas: sem nome de pessoa, sem copiar avaliação, nada disso vai para o kit. WhatsApp do cliente não é fonte.
```
python3 scripts/duvidas.py $S/duvidas-reais.json --area familia --saida $S     # antes do pauta.py
```
A pauta passa a escolher primeiro os artigos com dúvida real, dá o ângulo que combina com ela e leva até 5 dúvidas por artigo; a conferência cobra que pelo menos 2 sejam respondidas em subtítulo ou em pergunta rápida. O que não casa com nenhum artigo sai em `duvidas-sem-artigo.md`: é candidato a artigo novo no mapa, e só entra depois de ter ficha conferida na fonte. Sem dúvidas reais, tudo funciona como antes.

## Cara de IA: diagnóstico em duas passadas
`scripts/escrita_ia.py` (roda dentro do `conferir.py`; sozinho: `python3 scripts/escrita_ia.py artigo.md`). Primeira passada: aponta o trecho e a categoria. Segunda: eu reescrevo SÓ o que foi apontado e rodo de novo. Categorias, em português (lista em `dados/escrita-ia.json`): abertura de aquecimento, importância vaga, metacomentário, vocabulário de texto pronto, falsa agência, fecho genérico, certeza sem base ("sempre terá direito", "automaticamente": em texto de lei isso também é risco de afirmar demais), contraste decorativo ("não é X, é Y"), frases picadas em sequência, pergunta e resposta no meio do parágrafo, conectivos demais, advérbios em -mente demais, listas de três em excesso e ritmo igual. Trecho GRAVE tira 3 pontos; aviso tira 1.
Cuidados: a lista é triagem, quem decide sou eu; tirar um vício não pode criar outro (não trocar "vale ressaltar" por "cabe lembrar"); o conserto é dizer o fato, não achar sinônimo. Vício novo que o Eliel apontar entra em `dados/escrita-ia.json`.

## Como escrever cada artigo
```
---
titulo: (30 a 60 letras, com as palavras da busca; diferente do título base e de qualquer outro site)
descricao: (110 a 160 letras)
resumo: (uma frase para o quadro do artigo)
autor: Nome do advogado, OAB/UF 000.000
revisado: AAAA-MM
angulo: (número da pauta)
formato: (da pauta)
---
Abertura de 3 a 5 linhas que já responde à busca e diz para quem o texto é (o ângulo).

## Em poucas palavras
- 3 a 5 pontos, cada um uma frase completa.

## Subtítulo em forma de pergunta?
Primeiro parágrafo: a resposta, em até 65 palavras. Depois a explicação.

Exemplo: situação hipotética do dia a dia, sem nome, sem caso real, sem resultado.

## Perguntas rápidas
**Pergunta curta?** Resposta em até 60 palavras.
```
Ordem do artigo: abertura, "Em poucas palavras", 6 subtítulos ou mais (60% em pergunta), "Na prática do escritório" quando houver, fecho levando ao contato, "Perguntas rápidas" (3 a 5). As fontes oficiais entram sozinhas no fim.
Regras de conteúdo:
- Só afirmação de lei que está nas fichas da pauta, com o artigo ao lado ("Código Civil, art. 1.584, § 2º"). Prazo, idade e percentual só os das fichas. Sem valor em reais, cálculo, simulador, estatística, caso ganho ou promessa.
- O `cuidado` da ficha manda. Explicar com as próprias palavras: copiar a frase da ficha perde ponto.
- O ângulo muda de verdade o texto: a abertura, os exemplos e a ordem das perguntas falam com aquela pessoa. O formato muda a organização (`formato_como` na pauta).
- Pelo menos 2 exemplos ("Exemplo:"), sempre hipotéticos e diferentes dos usados em outros artigos do mesmo site.
- **Na prática do escritório:** só com resposta do advogado (entrada, `pratica: {"id-do-artigo": "resposta"}`), com as palavras dele, arrumadas. É o que mais diferencia o artigo (experiência de quem atende). Sem resposta, o bloco NÃO existe: inventar experiência é trava.
- Para leigo: frases de até 20 palavras em média, parágrafo de até 90, termo jurídico explicado na hora, sem travessão, sem frase de texto pronto.
- Cidade do cliente pelo menos 2 vezes, sem inventar fórum, bairro ou dado local. Serviço só o que ele informou. Quem escreve com a OAB.
- Ligar para 3 artigos vizinhos ou mais (`[texto](#/id)`), só os que estão na pauta deste site.
- Tamanho: apoio 1.200 a 1.900 palavras; principal 2.000 a 2.800.
- Provimento 205/2021 da OAB: informar, nunca captar.

## O que a conferência mede (100 pontos; fecha com 88 e nenhuma trava)
- Lei e fatos, 25. TRAVAS: artigo de lei, lei, resolução ou tema fora das fichas; número com unidade fora das fichas; valor em reais.
- Google e respostas com IA, 20: título, descrição, subtítulos, resposta primeiro, abertura, links internos. TRAVA: link para página que não está neste site.
- O que torna único e útil, 20: quadro "Em poucas palavras", 2 exemplos, "Perguntas rápidas", ângulo e formato da pauta, "Na prática do escritório" quando o advogado respondeu. TRAVA: prática sem resposta do advogado.
- Cliente, 10. Escrita, 15 (TRAVA: palavra barrada pela OAB). Tamanho, 10.
- Repetição: as TRAVAS da regra fixa.
Limites honestos: a conferência vê SE o artigo de lei citado está na ficha e se os números batem, não o sentido da frase; e confere que o ângulo e o formato estão declarados, não se o texto os seguiu. As duas leituras são de quem escreve.

## Validade das fichas e revisão
Ficha lida há mais de 180 dias não entra na pauta. Para revisar sem esquecer:
```
python3 scripts/revisar.py --aviso 30          # o que venceu ou vence em 30 dias, agrupado por página oficial, e as pendências
#   reler cada página oficial uma vez (busca e leitura de página), conferir cada fato dela, corrigir o que mudou
python3 scripts/revisar.py --relido familia l10406compilada     # marca a data de hoje nos fatos daquela página
```
Rodar no começo de todo site e sempre que sair lei nova na área. Reler é leitura minha na fonte: o comando só organiza o que reler. Depois de revisar: commit e push do kit e avisar o Eliel de que a skill mudou.

## Criar uma área nova
1. Listar 12 a 15 buscas reais da área, uma por artigo, sem duas buscas para o mesmo assunto. Um artigo principal que liga para todos.
2. Para cada afirmação, abrir a fonte oficial (planalto.gov.br, cnj.jus.br, portal.stf.jus.br, gov.br) com a busca e a leitura de página. Só vira ficha o que foi lido nesta data. O que não deu para ler vai em `pendencias`.
3. Regra estadual ou municipal (custas, ITCMD, prazo de órgão local) não vira ficha geral.
4. Gravar mapa e fichas, escrever um artigo de amostra, rodar a conferência e mostrar ao Eliel antes de seguir.

## Regras que não mudam
Uma página por área, com os serviços dentro; artigo é conteúdo de apoio, nunca página de serviço. Só leitura na pesquisa: não instalar nem executar skill ou código achado. Nada inventado. Se a ficha não cobre, o artigo não fala.

## Como entra no site (site-completo)
Gravar a saída em `<pasta do site>/artigos-do-blog/` (ou apontar `artigos_proprios` na entrada para o `artigos-para-o-site.json`). O `fazer.py` da site-completo acha o arquivo sozinho e roda `scripts/artigos_proprios.py`: os artigos do modelo da área saem e entram os do cliente, cada um com página própria (`#/conteudos/<id>`), quadro "Em resumo" com os pontos, exemplos em destaque, "Perguntas rápidas", fontes oficiais, foto já vista ligada ao assunto e dados estruturados (Article e FAQPage). Link para artigo que não entrou naquele site vira texto. A pauta lê a mesma `entrada.json` da site-completo (pessoa, OAB, cidade do endereço, áreas e o que cada área inclui).
Ordem num site novo: `pauta.py` → escrever → `conferir.py` → `fazer.py` da site-completo → site fechado → `conferir.py --fechar` e push do kit.

## Áreas com mapa e fichas (01/jan/2027): 15
administrativo, bancário, civil, condominial, consumidor, criminal, digital, empresarial, família e sucessões, imobiliário, previdenciário, saúde, trabalhista, trânsito e tributário. São 248 artigos no mapa e 647 fichas, todas lidas no site do Planalto (e, em Família, também no STF e no CNJ). Cada `dados/fatos/<area>.json` diz em `como` quais leis foram lidas e em `pendencias` o que NÃO foi lido e por isso não tem artigo.
- O nome da área que o cliente escreveu é casado com o mapa pelos termos de `casa` (ganha o mapa com mais termos achados). Área sem nenhum termo (ambiental, militar, eleitoral...) fica sem artigo próprio e o resumo avisa.
- Cliente com várias áreas: os 12 artigos são divididos por igual entre elas, sempre com o artigo principal de cada uma.
- Administrativo: as Leis 8.112 e 9.784 são federais. Todo artigo dessa área avisa que servidor de estado ou município segue o estatuto próprio.
- Criminal: as leis penais mudaram várias vezes de 2024 a 2026. Antes de escrever, reler a ficha e o `obs` de cada fato; nunca calcular pena, progressão ou prescrição de caso concreto.

## O que ainda falta (01/jan/2027)
- As fichas vêm do resumo que a leitura de página devolve, não da letra da lei. A conferência confere número de artigo e números, não o sentido: por isso o texto do artigo nunca vai além do que a ficha diz.
- Nas 13 áreas novas, só Consumidor teve artigo escrito e conferido de ponta a ponta (3 artigos, num cliente de teste, com as quatro skills em sequência; a conferência barrou um número que não estava nas fichas, como deve). Nas outras, o mapa, as fichas e a pauta foram testados (12 artigos por área), mas o primeiro artigo de cada uma ainda vai ser escrito no primeiro cliente.
- Pendências por área (o que falta ler na fonte) estão em cada arquivo de fichas: súmulas do STJ (bancário), resoluções da ANS (saúde) e da ANPD (digital), decisões do STF sobre plataformas, maconha e nomeação em concurso, usucapião em cartório, aposentadoria especial, divórcio em cartório com filhos menores.
- Um site inteiro com os 12 artigos ainda não foi escrito.
- A coleta das dúvidas reais pela extensão do Chrome está descrita, mas ainda não foi feita num cliente de verdade.
- O diagnóstico de cara de IA pode deixar passar vício que não está na lista.
- Imagens dentro do artigo não existem aqui.

## Fontes oficiais (01/jan/2027)
A lista de fontes do artigo junta todos os artigos de lei citados da mesma lei numa linha ("CDC: arts. 6º, VIII; 18, § 1º; 26"). Antes ficava só o último e parecia que o texto inteiro vinha de um artigo.

