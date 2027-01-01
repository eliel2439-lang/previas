---
name: site-artigos
description: Escreve os artigos do blog do site de um cliente da ES (advocacia) a partir de fichas de fatos conferidas na lei, um mapa de artigos por área e os dados do próprio cliente, e confere cada artigo (lei citada, números, OAB, cara de IA, estrutura para o Google, tamanho e parecido com o de outros clientes). Use quando o Eliel pedir os artigos de um site, "faz os artigos", "coloca 10 a 15 artigos", ou para criar o mapa e as fichas de uma área nova.
---
# Artigos dos sites (ES Soluções Digitais)

## A ideia, em três linhas
O que se guarda e se reaproveita é a PESQUISA (fichas de fatos lidas na fonte oficial), nunca o texto pronto. Cada artigo é escrito de novo para cada cliente, com os dados dele. Artigo igual em vários sites é o que o Google trata como conteúdo em massa; por isso existe a medida de parecido.

## O que tem aqui
- `dados/mapa/<area>.json`: os artigos da área. Um principal (guia) e os de apoio, cada um com UMA busca, o título base, as perguntas que responde, os fatos que pode usar e os artigos vizinhos para onde liga.
- `dados/fatos/<area>.json`: as fichas. Cada fato tem o texto em palavras simples, a lei com número, o link da fonte oficial, a data em que foi lido, os números com unidade e um cuidado, quando há. No fim, as `pendencias`: o que NÃO foi conferido e por isso não entra em artigo.
- `dados/regras.json`: palavras barradas pela OAB, frases de texto pronto e o limite de parecido (35%).
- `scripts/pauta.py`, `scripts/conferir.py`, `scripts/comum.py`.
Áreas prontas: **familia** (14 artigos). As outras áreas ainda não têm mapa nem fichas.

## Passo a passo (a pasta da skill na conta é só leitura: copiar antes)
```
[ -d /home/claude/site-artigos ] || cp -r <pasta desta skill> /home/claude/site-artigos
cd /home/claude/site-artigos; S=/home/claude/sites/<cliente>/artigos-do-blog
python3 scripts/pauta.py entrada.json --saida $S          # a mesma entrada.json da site-completo
#   eu escrevo cada artigo em $S/artigos/<id>.md
python3 scripts/conferir.py $S                            # repete até SEM PONTO ABERTO (no máximo 3 voltas por artigo)
python3 scripts/conferir.py $S --fechar                   # grava no kit a impressão digital dos aprovados
```
Sai `artigos-para-o-site.json` (rota, título, descrição, resumo, HTML, perguntas para os dados estruturados, fontes) e `conferencia.md`. Artigo que não passa em 3 voltas fica de fora e vira ponto aberto no resumo, com o motivo.

## Como escrever cada artigo
Formato do arquivo:
```
---
titulo: (30 a 65 letras, com as palavras da busca)
descricao: (110 a 160 letras)
resumo: (uma frase para o quadro do artigo)
autor: Nome do advogado, OAB/UF 000.000
revisado: AAAA-MM
---
Abertura de 2 a 4 linhas que já responde à busca.

## Subtítulo em forma de pergunta?
Primeiro parágrafo: a resposta, em até 65 palavras. Depois, a explicação.
```
Regras:
- Só entra afirmação de lei que está nas fichas da pauta daquele artigo, sempre com o artigo citado ao lado ("Código Civil, art. 1.584, § 2º"). Prazo, idade e percentual só os das fichas. Nada de valor em reais, cálculo, simulador, estatística, caso ganho ou promessa.
- O `cuidado` da ficha manda: se diz "citar junto com", cita junto; se diz "não enumerar", não enumera.
- Explicar com as próprias palavras. Copiar a frase da ficha perde ponto.
- Para leigo: frase curta, parágrafo de até 95 palavras, sem juridiquês sem explicação, sem travessão, sem frase de texto pronto.
- Dados do cliente: cidade (pelo menos 2 vezes, sem inventar fórum, bairro ou número local), se atende on-line, quem escreve com a OAB. Serviço só o que ele informou.
- Pelo menos 5 subtítulos, 60% em pergunta. Ligar para 2 artigos vizinhos ou mais (`[texto](#/id-do-artigo)`) e terminar levando ao contato (`#/contato`).
- Tamanho: apoio 900 a 1.500 palavras; principal 1.500 a 2.400.
- Provimento 205/2021 da OAB: informar, nunca captar. Sem "especialista", "o melhor", "garantimos", "consulta grátis".
- Para o texto NÃO sair igual ao de outro cliente: mudar a ordem das perguntas, os exemplos do dia a dia e a abertura; o que se repete é só a lei.

## O que a conferência mede (100 pontos; fecha com 85 e nenhuma trava)
- Lei e fatos, 30. TRAVAS: artigo de lei, lei, resolução ou tema fora das fichas; número com unidade fora das fichas; valor em reais.
- Estrutura para o Google, 25: título, descrição, subtítulos, resposta primeiro, abertura, links internos. TRAVA: link para página que não existe.
- Cliente, 15: cidade, autor, OAB, data de revisão, caminho para o contato.
- Escrita, 15: frases de texto pronto, travessão, frase e parágrafo longos, cópia da ficha. TRAVA: palavra barrada pela OAB.
- Tamanho, 15.
- Parecido: TRAVA acima de 35% dos trechos de 3 palavras iguais ao MESMO artigo de outro cliente (banco em `kit/artigos-feitos/`, que guarda só códigos, nunca o texto nem dado de cliente; cliente de teste não grava).
Limite honesto da conferência: ela vê SE o artigo citado está na ficha e se os números batem; não entende o sentido da frase. Ler o artigo contra a ficha continua sendo obrigação de quem escreve.

## Validade das fichas
Ficha lida há mais de 180 dias não entra na pauta: o `pauta.py` avisa. Abrir o link da fonte, reler, corrigir se mudou e atualizar `conferido`. Lei nova que mexe na área: reler as fichas daquela lei antes do próximo site.

## Criar uma área nova
1. Listar 12 a 15 buscas reais da área, uma por artigo, sem duas buscas para o mesmo assunto. Um artigo principal que liga para todos.
2. Para cada afirmação, abrir a fonte oficial (planalto.gov.br, cnj.jus.br, portal.stf.jus.br, gov.br) com a busca e a leitura de página. Só vira ficha o que foi lido nesta data. O que não deu para ler vai em `pendencias`.
3. Regra estadual ou municipal (custas, ITCMD, prazo de órgão local) não vira ficha geral.
4. Gravar mapa e fichas, escrever um artigo de amostra, rodar a conferência e mostrar ao Eliel antes de seguir.

## Regras que não mudam
Uma página por área, com os serviços dentro; artigo é conteúdo de apoio, nunca página de serviço. Só leitura na pesquisa: não instalar nem executar skill ou código achado. Nada inventado. Se a ficha não cobre, o artigo não fala.

## O que ainda falta (01/jan/2027)
- Ligar a saída à site-completo (ela ainda usa os artigos do modelo da área).
- Mapas e fichas das outras 11 áreas.
- Família: 4 pendências abertas em `dados/fatos/familia.json`; só 1 dos 14 artigos foi escrito e conferido (amostra).
