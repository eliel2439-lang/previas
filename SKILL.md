---
name: previa-automatica
description: Rodada automática de prévias de site da ES Soluções Digitais. Passa nos WhatsApps do Eliel, acha quem liberou o envio ("pode enviar"), monta o site no modelo certo, publica a prévia, envia a mensagem padrão e o link, marca a conversa e deixa o resumo. Use em toda rodada agendada de prévias, ou quando o Eliel pedir para rodar as prévias.
---

# Prévia automática (ES Soluções Digitais)

O Eliel prospecta advogados pelo WhatsApp. Ele pergunta se pode enviar um site sem compromisso. Quando o cliente libera, esta rodada monta a prévia e manda para ele. Cada cliente leva uns 3 a 4 minutos.

## Regras fixas (valem sempre)
- **Senha:** nunca digitar senha nem escolher senha salva. Se o painel estiver deslogado, usar a busca no Google e avisar no resumo.
- **O que pode ser enviado ao cliente:** só a mensagem padrão e o link da prévia (seção "Envio"). Nada mais.
  - Se o cliente perguntou preço, domínio, prazo ou qualquer outra coisa, não responder: vai para o resumo. Quem responde é o Eliel.
- **Liberação:** vale qualquer "sim" simples depois da mensagem em que o Eliel pede para enviar o site ("pode enviar", "pode", "pode sim", "posso", "claro", "envia", "ok", "pode enviar o link", "manda", "por favor", "Pode, por favor").
  - Resposta com dúvida, condição ou recusa não é liberação.
- **Sem repetir:** conversa que já está na lista "Site enviado", ou telefone que o `registro.py` aponta como enviado, é pulada.
- **Dados:**
  - nunca inventar; o que faltar fica marcado: [número], [CEP], [bairro], [e-mail];
  - trocar todos os dados do modelo, sem sobra (o `confere.py` tem que dar SOBRAS 0);
  - leis do modelo não mudam;
  - advocacia segue o Provimento 205/2021 da OAB.
- **Foto:** sem foto da pessoa, o site usa as iniciais (o `finaliza.py` faz sozinho). Nunca usar foto de outra pessoa.
- **Erro:** se um passo falhar duas vezes, pular o cliente, não enviar nada para ele e anotar no resumo. Nunca enviar link de site que não abriu.

## 1. Preparar a sessão (uma vez por rodada)
1. Repositório das prévias: `add_repo` eliel2439-lang/previas com `access: "push"`, depois clonar em /home/claude/previas.
2. Kit: `git clone --depth 1 -b kit https://github.com/eliel2439-lang/previas /home/claude/kit`
3. Rodar `bash /home/claude/kit/prepara.sh`. Tem que terminar com "python ok", "node ok" e "modelo".
4. Trava, para duas rodadas não mandarem para o mesmo cliente:
   - rodar `cd /home/claude/previas && python3 /home/claude/kit/registro.py trava`;
   - se der TRAVADO, outra rodada está em andamento: encerrar dizendo isso no resumo;
   - se der OK, fazer commit e push de rodada.json.
5. Identidade de commit: user.name "eliel2439-lang", user.email "eliel2439-lang@users.noreply.github.com".

## Ordem rápida (sempre em lote, nunca um cliente do começo ao fim)
O site leva menos de 30 s para montar; o tempo vai em navegador, esperas e passos soltos. Por isso:
1. **Varrer primeiro, sem montar:** passar em todos os WhatsApps anotando cada liberação (telefone, nome do WhatsApp) e salvando a foto de perfil (zoom).
2. **Painel de todos numa chamada só** (aba do painel já logada):
   `const r={}; for (const q of ['997019557','999563848']) r[q]=await (await fetch('/api/data?mode=search_contacts&q='+q+'&seg=advogado',{credentials:'same-origin'})).json(); JSON.stringify(r)`
3. **Google só quando o nome do painel não diz a área** (ex.: "Advogado Previdenciarista" já diz). Uma busca por cliente.
4. **Ficha sem digitar:** `python3 cliente.py '<item do painel>' --foto <foto> --desc "<descrição do Google>" --origem "WhatsApp N"`.
   - Ele tira marca, pessoa, gênero, área, endereço, slug e o modo sem endereço.
   - Linhas `CONFIRA` pedem uma olhada (gênero pelo nome, pessoa ou escritório); corrigir com `--genero`, `--pessoa`, `--curta`, `--marca`, `--escritorio`, `--modelo`.
5. **Montar e publicar todos de uma vez:** `python3 lote.py /home/claude/clientes/a.json b.json ...`
   - Monta em paralelo, confere, testa, registra e faz um push só. Linha `ERRO` = não enviar aquele cliente.
6. **Enquanto o GitHub publica (~1 min):** já abrir a primeira conversa. Conferir cada link numa aba só (navegar de um para o outro).
7. **Enviar com um passo por mensagem:** no mesmo `browser_batch`, um `javascript_tool` que **para tudo** se a conversa estiver errada, e só depois o Enter:
   `const h=document.querySelector('#main header').innerText, f=document.querySelector('#main footer').innerText; if(!h.includes('9956-3848') || !f.includes('lucas-canabarro')) throw new Error('conversa errada'); 'ok'`
8. **Grupo Gustavo no fim:** todos os números da rodada de uma vez (o WA7 tem o grupo).
9. **Aba do WhatsApp:** usar a que já está no grupo de abas. Abrir aba nova custa 30 a 60 s por navegador (e tira o WhatsApp da aba do Eliel, que passa a mostrar "Usar nesta janela").

## 2. Passar nos WhatsApps
- `list_connected_browsers` mostra os navegadores (um por WhatsApp). Passar em todos, um de cada vez, com `select_browser`.
- Se um navegador não responder, anotar no resumo e seguir para o próximo.
- Em cada navegador:
  1. Pegar as abas com `tabs_context_mcp`.
     - Se o grupo já tiver uma aba do WhatsApp, usar essa (não abrir outra).
     - Senão, abrir web.whatsapp.com numa aba nova e esperar de 30 a 60 s, até a lista de conversas aparecer (ela assume a sessão do WhatsApp daquele navegador, sem QR).
     - Se aparecer "WhatsApp está aberto em outra janela", clicar em "Usar aqui".
  2. Clicar no filtro "Não lidas". Grupos são ignorados.
  3. Para cada conversa não lida, abrir e ler as últimas mensagens com screenshot ou `get_page_text`.
     - Candidato: o Eliel pediu para enviar o site e a última resposta do cliente é uma liberação (veja as Regras fixas).
     - Outras respostas (preço, dúvida, recusa) vão para o resumo, sem resposta.
  4. Antes de montar, conferir:
     - se a conversa já está na lista "Site enviado": é só clicar no filtro "Site enviado" no topo da lista de conversas e ver se ela aparece;
     - o telefone, com `python3 /home/claude/kit/registro.py checa <telefone>` (rodar dentro de /home/claude/previas).
     - Se já recebeu, pular.
  5. Processar um cliente de cada vez (seção 3) e só então ir para o próximo.

## 3. Um cliente
### A. Telefone e foto (WhatsApp)
- O telefone vem do topo da conversa ou dos dados do contato (clicar no nome no topo).
- Foto:
  1. nos dados do contato, clicar na foto de perfil;
  2. com ela aberta grande, usar `zoom` na área da foto com `scale: 1` e `save_to_disk: true` (o caminho salvo é a foto);
  3. fechar com Esc.
- Só vale foto de pessoa (rosto). Logo, desenho ou foto sem rosto contam como "sem foto".
- O JavaScript não consegue baixar a foto do WhatsApp; use sempre o zoom.

### B. Dados (painel)
- Numa aba do painel https://painel-de-contabilidade.vercel.app/ (Acesso 1 já logado), rodar no `javascript_tool`:
  `await (await fetch('/api/data?mode=search_contacts&q=NUMERO_SEM_DDD&seg=advogado',{credentials:'same-origin'})).json()`
- Devolve nome, telefone e endereço. Usar sempre o endereço; a cidade e a UF do painel podem estar erradas.
- Se não estiver logado, usar o Google (passo C) com o telefone e anotar "painel deslogado" no resumo.

### C. Google (descrição e área)
- Abrir `https://www.google.com/search?q=` com nome + endereço + telefone juntos e ler com `get_page_text`.
- Pegar:
  - a descrição do perfil, que define a área (tabela abaixo);
  - o nome do advogado, se o nome da empresa não tiver;
  - o que faltar do endereço (bairro, CEP).
- Se aparecer CAPTCHA, não resolver: seguir só com os dados do painel.

| Palavras na descrição | modelo |
|---|---|
| família, divórcio, pensão, guarda, inventário, herança, sucessões | familia-e-sucessoes |
| trabalhista, trabalho, rescisão, CLT | trabalhista |
| tributário, impostos, IRPF, fiscal | tributario |
| consumidor | consumidor |
| criminal, criminalista, penal | criminal |
| previdenciário, INSS, aposentadoria, BPC/LOAS | previdenciario |
| bancário, revisional, juros, financiamento, superendividamento | bancario |
| imobiliário, imóveis, usucapião, condomínio, aluguel | imobiliario |
| trânsito, CNH, multas | transito |
| empresarial, empresas, societário | empresarial |
| saúde, plano de saúde, erro médico | saude |
| sem descrição, ou "advocacia em geral" | geral |

- Se a descrição tiver várias áreas, usar a primeira, que é a principal.
- **Outro segmento** (contabilidade, clínica…): ainda não é automático. Não enviar nada e anotar no resumo como "pedido de outro segmento".

### D. JSON do cliente (/home/claude/clientes/<slug>.json)
```json
{"genero":"m|f","modelo":"<da tabela>","marca":"Nome do escritório como no Google",
 "pessoa":"Nome Completo","titulo":"Dr.|Dra.","pessoa_curta":"Nome Sobrenome",
 "vcard_nome":"Sobrenome%3BNomes%20do%20meio","dominio":"nomesobrenome.adv.br","iniciais":"NS","letras":["N","S"],
 "rua_longa":"Rua Exemplo","rua_curta":"R. Exemplo","numero":"123","bairro":"Centro","cep":"00000-000",
 "tel":"DDNNNNNNNNN","cidade":"Cidade","uf":"UF","foto":"/caminho/da/foto.png ou omitir",
 "olho":"Nome Sobrenome · Cidade, UF","slug":"nome-do-escritorio"}
```
- **genero:** pelo nome, pelo "Dra." ou pelo "advogada" da descrição.
- **Escritório sem nome de advogado** (ex.: "Silva e Souza Advogados"):
  - pôr `"escritorio": true` e `"titulo": ""`;
  - pessoa igual à marca;
  - pessoa_curta com o nome curto do escritório.
- **Faltou dado:** o número vira "[número]", o CEP "[CEP]" e o bairro "[bairro]".
- **Sem endereço** (painel sem endereço e o Google não mostra): montar e enviar mesmo assim, **sem nenhum endereço e sem cidade** no site. Nunca usar a cidade do painel nem a do DDD no site.
  - No JSON: `"sem_endereco": true`, `"olho": "Nome Sobrenome · Advogada"` (ou Advogado), rua/número/bairro/CEP como marcadores.
  - `cidade` e `uf` no JSON são só internas, para o `monta.py` rodar (pode ser a cidade principal do DDD); o `semendereco.py` apaga tudo dela.
  - Ordem: `monta.py` → `semendereco.py C.json site.html` (tem que dar CIDADE/ENDERECO 0) → `confere.py` → `finaliza.py` → `teste.js`.
  - O `semendereco.py` tira as páginas de cidade, o mapa, o "como chegar", os cartões de endereço, o endereço dos dados estruturados e do vCard, e ajusta as frases ("presencial e on-line").
  - No resumo: "enviado sem endereço".
- **rua_curta:** abreviar Avenida → Av., Rua → R., Doutor → Dr.
- **olho:** até 28 caracteres, para caber em uma linha no celular. Se passar, usar o nome mais curto.
- **slug:** minúsculas, sem acento, com hífen. Se já existir em /home/claude/previas, acrescentar a cidade.

### E. Montar, conferir e publicar (pasta /home/claude/kit)
1. `python3 monta.py C.json site.html` (1 s).
   - Cliente sem endereço: logo depois, `python3 semendereco.py C.json site.html` (CIDADE/ENDERECO 0).
2. `python3 confere.py C.json site.html`:
   - tem que dar SOBRAS 0;
   - se sobrar algo, corrigir no site.html e conferir de novo;
   - linha "UF?" com texto de lei do modelo pode ficar.
3. `python3 finaliza.py C.json site.html` (fotos ou iniciais, cartão do WhatsApp e prévia em /home/claude/previas/<slug>; 10 a 40 s).
4. `node teste.js /home/claude/previas/<slug>/index.html` tem que dar ERROS 0.
5. Publicar e registrar (dentro de /home/claude/previas):
   - registrar com `python3 /home/claude/kit/registro.py marca <telefone> <slug> "<nome do WhatsApp/navegador>"`;
   - `git add <slug> enviados.json`;
   - commit "Prévia: <marca>";
   - push.
6. Esperar uns 75 s, abrir https://eliel2439-lang.github.io/previas/<slug>/ numa aba e confirmar que o site abriu com o nome do cliente. Se der 404, esperar mais 30 s e tentar de novo, até 3 vezes.

### F. Envio (na conversa do cliente)
0. Antes de digitar e antes de cada Enter, conferir com JavaScript que o topo da conversa (`#main header`) é o número do cliente. Abrir a conversa pela busca e pelo `find` (clique no item da lista), nunca por coordenada solta: um clique que não troca de conversa faz a mensagem cair na conversa errada.
1. Mensagem padrão, digitando cada parágrafo e usando `key` "shift+Enter shift+Enter" entre eles (Enter sozinho envia):
   - parágrafo 1: "Segue o seu site. É um modelo inicial, só para você ter uma ideia de como ficaria. Cores, serviços e layout, tudo pode ser ajustado."
   - parágrafo 2: "Dá uma olhada e depois me fala o que achou."
   - Enter para enviar.
2. Em outra mensagem, só o link https://eliel2439-lang.github.io/previas/<slug>/ e Enter.
3. Conferir no screenshot que as duas mensagens saíram.

### G. Lista "Site enviado"
1. Abrir o menu da conversa (clique direito nela na lista, ou a setinha que aparece ao passar o mouse) e escolher "Adicionar à lista".
2. Marcar "Site enviado".
3. Se a lista não existir nesse WhatsApp, criar com "Nova lista", com esse nome exato.

### H. Grupo "Gustavo"
1. Buscar "Gustavo" na pesquisa do WhatsApp e abrir o grupo com esse nome.
2. Enviar só o número do cliente, como aparece no topo da conversa dele (ex.: +55 31 99951-1172). Sem texto e sem link.
3. Se o grupo não existir nesse WhatsApp, postar o número pelo WhatsApp de outro navegador que tenha o grupo "Gustavo" (procurar "Gustavo" na busca de cada um até achar) e anotar no resumo por qual foi.

## Rafisa (clientes dos vendedores)
- O grupo "Rafisa" fica no **WA7** (o WhatsApp Business que também tem o grupo Gustavo).
- Lá o Guilherme e o Luiz Guilherme postam o print do contato de cada cliente que pediu site. Cada print = um cliente.
- Para cada print:
  1. Número: o do print.
  2. Foto: no WA7, botão "Nova conversa" (use `find` "Nova conversa button"), digitar o número com DDD (ex.: 55996509916) e clicar no resultado. É mais rápido que o link `send?phone=` (que recarrega o WhatsApp, 30 a 60 s). Nunca digitar nada na conversa. Clicar no topo, esperar os dados do contato, clicar na foto, zoom (scale 1, save_to_disk), Esc. Não apertar Esc antes da foto abrir: Esc fecha a conversa.
  3. Painel, `cliente.py` com `--origem "Rafisa (Guilherme)"` e `lote.py`, como na ordem rápida.
     - Tudo no navegador do WA7 (ele tem o painel logado): uma aba do WhatsApp e uma aba do painel. Trocar de navegador custa passos extras.
     - Conferir se os links já estão no ar pela aba do painel, numa chamada só (a aba do WhatsApp bloqueia esse fetch):
       `const ok=async(s,n)=>{for(let i=0;i<12;i++){try{const r=await fetch('https://eliel2439-lang.github.io/previas/'+s+'/?t='+Date.now(),{cache:'no-store'});if(r.ok&&(await r.text()).includes(n))return s+': no ar'}catch(e){} await new Promise(x=>setTimeout(x,3000))}return s+': ainda não'}; (await Promise.all([ok('<slug>','<nome>')])).join(' | ')`
  4. Responder **no grupo Rafisa**: clique direito no print do cliente, "Responder", digitar **só o link**. Antes do Enter, o `javascript_tool` confere: o topo é "Rafisa", a caixa tem o slug e o número de quem postou o print.
- Não vai a mensagem padrão, não vai nada direto ao cliente, não entra na lista "Site enviado" nem no grupo Gustavo. Quem encaminha ao cliente é o vendedor.

## 4. Fim da rodada
1. `python3 /home/claude/kit/registro.py solta`, depois commit e push de rodada.json.
2. Fechar as abas que a rodada abriu, menos o WhatsApp. Voltar o filtro da lista de conversas para "Tudo".
3. Resumo com `SendUserMessage`, curto, por WhatsApp/navegador:
   - **Enviados:** marca, cidade, modelo usado e link;
   - **Para o Eliel responder:** quem perguntou preço, domínio ou outra coisa, com o que a pessoa perguntou;
   - **Pulados ou com erro:** o motivo (sem dados, outro segmento, site não abriu, navegador fora do ar, painel deslogado…).
   - Se não houve nada novo, dizer em uma linha.

## Arquivos do kit
- **Scripts:**
  - `monta.py` troca os dados;
  - `confere.py` procura sobras;
  - `finaliza.py` faz fotos ou iniciais, cartão, prévia e zip;
  - `teste.js` abre todas as páginas;
  - `registro.py` cuida da trava e dos enviados;
  - `cliente.py` faz a ficha do cliente a partir do resultado do painel;
  - `lote.py` monta, confere, testa e publica vários clientes de uma vez;
  - `semendereco.py` tira cidade e endereço (cliente sem endereço);
  - `prepara.sh` instala o necessário.
- **Modelos:**
  - `bases/` tem o modelo geral (base-m masculino, base-f feminino) e o perfil dos modelos por área (base-area.json);
  - `modelos/` tem os 11 modelos por área.
- **Apoio:**
  - `femin.py` passa os modelos por área para o feminino;
  - `escritorio.py` faz o texto de escritório;
  - `mono.py` faz as iniciais;
  - `dados/` tem os municípios do IBGE com DDD.
