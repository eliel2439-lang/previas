# O que foi estudado e o que virou regra (01/jan/2027)
Só leitura: nenhuma skill foi instalada nem executada. As skills foram lidas pela descrição pública; o código delas não foi aberto.

## Skills de artigo
- claude-blog (AgriciDaniel), blog-write: 2.000 a 2.500 palavras; abertura de 100 a 150 palavras; quadro de pontos principais; cada seção começa respondendo em 40 a 60 palavras; 60 a 70% dos subtítulos em pergunta; parágrafos de 40 a 80 palavras; FAQ de 3 a 5; 5 a 10 links internos; pelo menos 2 marcas de informação própria (dado original, experiência); 12 modelos de artigo conforme a intenção da busca; nota de 100 pontos e até 3 voltas, na terceira entrega o diagnóstico e não o rascunho.
  Virou: quadro "Em poucas palavras", resposta primeiro, perguntas rápidas, formatos de artigo, exemplos e prática do escritório, nota e 3 voltas.
  Não entrou: 8 a 12 estatísticas por artigo, gráficos e vídeos (aqui nada é inventado e estatística não entra em artigo de advogado).
- seo-geo-claude-skills (content-writer): fluxo de 12 passos e padrão de qualidade próprio; a página pública só mostra o resumo. Nada além do que o claude-blog já trouxe.
- seo-content-writer (várias cópias): palavra-chave no título e nos subtítulos, FAQ para trecho em destaque. Já coberto.

## Google (fonte oficial)
- Conteúdo útil e feito para pessoas; avaliar "quem, como e por quê". Virou: autor com OAB, data de revisão, fontes oficiais no fim.
- Guia de IA na Busca (2026): o que vale é conteúdo que não é genérico (visão de quem entende ou viveu o assunto); se qualquer um ou uma IA escreveria igual, falta ponto de vista. Não precisa de arquivo especial, de texto picado nem de escrever "para IA". Criar muitas páginas para variações da mesma busca viola a política de conteúdo em massa; mais páginas não melhoram o site.
  Virou: "Na prática do escritório" (só com resposta do advogado), ângulo por site, um artigo por busca em cada site, 12 artigos por site em vez de encher.
## Estudos sobre ser citado por IA
- GEO (2023): citar fontes, números e citações aumentaria a presença na resposta.
- Estudo de 2026 (Virginia Tech e Zhejiang, em laboratório): esses três ajustes quase não mudaram a chance de ser citado; o que ajudou foi deixar a página mais fácil de entender e corrigir o motivo específico de ela perder.
  Virou: medida de frase curta e parágrafo curto; nenhuma regra de "encher de número".
## Marketing jurídico no Brasil
- Projuris, Easyjur, Conjur, Jus: palavra-chave no título e no primeiro parágrafo, responder logo na abertura, 800 a 2.000 palavras, linguagem do cliente e não do colega, tema que importa para o cliente, exemplos práticos, Provimento 205/2021.
## O que não deu para confirmar
Blogs de advogado brasileiros que de fato ranqueiam (sem ferramenta de posição); o texto integral do Provimento 205/2021; o interior das skills (só a descrição).

## Skills de tirar cara de IA do texto (01/jan/2027, só leitura)
- stop-slop (hardikpandya): corta abertura de aquecimento, muleta de ênfase, jargão, advérbio, declaração vaga e metacomentário; evita contraste binário, lista de negação, frase picada, falsa agência e voz passiva; nota em 5 eixos, revisa abaixo de 35 de 50.
- anti-slop-writing (adewale): "detalhe concreto vence importância inflada"; o lint é só triagem; o próprio projeto mede excesso de apontamento e admite que não provou melhora geral (os textos ficaram mais longos).
- unslop (theclaymethod): auditoria primeiro, reescrita só quando pedida; a página pública não mostra o catálogo.
- Reportagens brasileiras sobre texto de IA: travessão, oposições, frases curtas em série, estrutura igual, excesso de conectivos ("além disso", "em suma", "vale ressaltar", "dessa forma").
Virou: `scripts/escrita_ia.py` e `dados/escrita-ia.json`, com as categorias adaptadas ao português e ao texto jurídico, em duas passadas. Não entrou: proibir todo advérbio e toda voz passiva (em português e em texto de lei isso piora), e nota subjetiva de "autenticidade".
