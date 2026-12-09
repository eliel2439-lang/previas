---
name: previa-automatica
description: Rodada automática de prévias de site da ES Soluções Digitais. Passa nos WhatsApps do Eliel, acha quem liberou o envio ("pode enviar"), monta o site no modelo certo, publica a prévia, envia a mensagem padrão e o link, marca a conversa e deixa o resumo. Use quando o Eliel pedir na conversa para rodar as prévias. Não roda por tarefa agendada.
---

# Prévia automática (ES Soluções Digitais)

O Eliel prospecta advogados pelo WhatsApp. Ele pergunta se pode enviar um site sem compromisso. Quando o cliente libera, esta rodada monta a prévia e manda para ele. Cada cliente leva uns 3 a 4 minutos.

## Regras fixas (valem sempre)
- **Senha:** nunca digitar senha nem escolher senha salva. Se o painel estiver deslogado, usar a busca no Google e avisar no resumo.
- **O que pode ser enviado ao cliente:** só a mensagem padrão e o link da prévia (seção "Envio"). Nada mais.
  - Exceção: pergunta de preço, quando o envio de preço estiver ligado (seção "Preço"), com aviso no grupo Gustavo.
  - Exceção: "gostei" e "como funciona" depois do site (seção "Respostas 'gostei' e 'como funciona'"), com aviso no grupo Gustavo. Fora isso, se o cliente perguntou domínio, prazo ou qualquer outra coisa, não responder: vai para o resumo. Quem responde é o Eliel.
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

## Abas (vale para toda rodada)
- A rodada só roda quando o Eliel pede, na própria conversa em que ele pediu. Nunca por tarefa agendada: uma sessão nova não enxerga as abas que já estão abertas e acaba abrindo outro WhatsApp em cada navegador.
- Em cada navegador, `tabs_context_mcp` primeiro. Se o grupo de abas já tem uma aba de web.whatsapp.com, usar sempre essa. Se ela mostrar "Usar nesta janela", clicar e esperar uns 30 s.
- Só se o navegador não tiver nenhuma aba do WhatsApp no grupo: `tabs_context_mcp` com `createIfEmpty` e abrir o WhatsApp nessa mesma aba vazia. Nunca duas abas de WhatsApp no mesmo navegador.
- A aba do WhatsApp nunca é fechada: ela fica para a próxima rodada. No fim, fechar só as outras (painel, Google, prévias).

## Preço (automático) — vale só se existir /home/claude/kit/precos/ativo
Sem o arquivo `precos/ativo`, o preço não é enviado: a pergunta vai para o resumo, como qualquer outra.

**Só o preço vai sozinho ao cliente.** Quando a mensagem do cliente pergunta o preço ("quanto fica?", "qual o valor?"), sozinha ou junto com domínio, hospedagem, manutenção, pagamento ou Google, vão três envios separados: `precos/mensagem-preco-1.txt`, `precos/mensagem-preco-2.txt` e o PDF. Mais nada.
**Do preço para a frente, quem responde é o Eliel.** Qualquer outra pergunta ou objeção, antes ou depois do preço, não é respondida: vai para o resumo.

**Aviso no grupo Gustavo para tudo o que é com o Eliel.** Toda resposta de cliente que não é liberação do site, pergunta de preço, "gostei" nem "como funciona" (domínio, prazo, "quero fechar", "achei caro", desconto, "me liga", qualquer dúvida) não é respondida, mas vira aviso no grupo Gustavo na mesma rodada: `Responder: <número do cliente> (WhatsApp N) - <assunto em 2 ou 3 palavras>`. Um aviso por cliente por pergunta nova; nunca link nem texto do cliente no grupo. Mesma conferência antes do Enter (topo começa com "Gustavo", caixa tem o número).

**Logo depois de mandar o preço, postar no grupo Gustavo** (o mesmo grupo onde vai o número de quem recebeu o site; se aquele WhatsApp não tiver o grupo, postar por outro que tenha):
- texto: `Preço enviado: <número do cliente> (WhatsApp N)`;
- antes do Enter, `javascript_tool` conferindo que o topo começa com "Gustavo" e a caixa tem o número;
- nunca mandar link nem o texto do preço no grupo.

**E mudar a conversa de lista:** `lista.js` com `POR = 'Proposta enviada'` e `TIRA = 'Site enviado'` (sai de "Site enviado", entra em "Proposta enviada"). Se a lista "Proposta enviada" não existir naquele WhatsApp, criar uma vez com "Nova lista", com esse nome exato (seção G).

**Como decidir:** o `varre.js` devolve `pergunta = {assuntos, eliel, motivo}` em `apos_site` e `outras` (regra de `precos/classifica.js`). Só vale quando `assuntos` tem `preco` e `eliel` é false. É pista: abrir a conversa, ler as últimas mensagens do cliente e só mandar se for mesmo pergunta de preço e o Eliel tiver oferecido o site naquela conversa. Desconto, "achei caro", "faz por X", "quero fechar", loja virtual etc. não são pergunta de preço: vão para o Eliel.

**Regras do envio do preço:**
- Os textos vão exatamente como estão nos arquivos. Nunca inventar, nunca negociar, nunca mudar valor.
- Uma vez por cliente: `cd /home/claude/previas && python3 /home/claude/kit/registro.py preco <telefone>` antes (se aparecer `preco` depois de JA, não mandar: vai para o resumo) e `registro.py preco-marca <telefone> "WhatsApp N" preco` depois, com commit e push de enviados.json.
- PRECO_VENCIDO (passou de `precos/validade.txt`): não mandar e avisar o Eliel que precisa do texto e do PDF novos.
- Envio: `javascript_tool` que trava se o topo não for o número do cliente; cada mensagem digitada parágrafo por parágrafo com `key` "shift+Enter shift+Enter" entre eles; conferir que a caixa começa com o início do arquivo; Return. PDF: botão de anexar, "Documento", `file_upload` com `/mnt/user-data/outputs/Proposta Comercial.pdf` (se não existir, copiar de `precos/Proposta Comercial.pdf`), conferir o nome na prévia e o topo, Return.
- No resumo da rodada: "Preço enviado: <nome ou número> (WhatsApp N)".

## Respostas "gostei" e "como funciona" (automáticas, só depois do site)
Valem só para quem já recebeu o site (lista "Site enviado", `apos_site` do `varre.js`). Antes do site, nada disso: aviso no grupo Gustavo. Decidir lendo as últimas mensagens do cliente na conversa, não só pela prévia.
- **Só aprovação, sem pergunta** ("gostei", "ficou bom", "show", "top", "muito bom", "legal", "bacana", um joinha sozinho): mandar `respostas-auto/gostei.txt`.
- **Pede explicação** ("como funciona?", "mais informações", "me explica", "quero saber mais", "gostei, como funciona?"): mandar `respostas-auto/como-funciona.txt`. Se o cliente responder "sim, manda os valores" depois dele, é pergunta de preço (seção "Preço").
- **A mesma mensagem também pergunta o preço:** vai só o preço (seção "Preço"), que já cobre domínio, hospedagem, manutenção e pagamento. Com o preço desligado: aviso no grupo Gustavo.
- **Qualquer outra coisa junto** (cor, foto, mudança no site, "não gostei", "já tenho site", prazo, fechar, ligar, reunião): não responder; aviso no grupo Gustavo. Na dúvida, não responder e avisar.
- **Uma vez cada, por cliente:** antes, `cd /home/claude/previas && python3 /home/claude/kit/registro.py preco <telefone>`. Se `gostei` ou `como-funciona` já aparecer depois de JA, não mandar de novo (aviso no Gustavo). Quem já recebeu o "como funciona" não recebe o "gostei". Depois, `registro.py preco-marca <telefone> "WhatsApp N" gostei` (ou `como-funciona`), commit e push de enviados.json.
- **Envio:** texto exatamente como está no arquivo, parágrafo por parágrafo com `key` "shift+Enter shift+Enter" entre eles, com a trava de sempre (`javascript_tool` que confere o número no topo e o começo do texto na caixa) antes do Return.
- **Aviso no grupo Gustavo, logo depois:** `Respondido (gostei): <número do cliente> (WhatsApp N)` ou `Respondido (como funciona): <número do cliente> (WhatsApp N)`. Nunca link nem texto do cliente.
- A conversa continua na lista "Site enviado". O cliente respondeu, então `registro.py parar <telefone>` (sai do follow-up; daí para a frente é com o Eliel, menos o preço).
- No resumo da rodada: "Gostei respondido" / "Como funciona respondido": número (WhatsApp N).

## Follow-up (só para quem ficou em silêncio) — só quando o Eliel pede na conversa
**A rodada de prévias nunca manda follow-up.** Ele sai só quando o Eliel fala na conversa:
- "follow-up do site": passa em todos os WhatsApps, só na lista "Site enviado";
- "follow-up da proposta": passa em todos os WhatsApps, só na lista "Proposta enviada".
Cada comando faz uma passada só, manda o passo que cada cliente tem direito naquele dia e termina com o resumo. Nunca no meio de um envio de prospecção (o envio recarrega o WhatsApp); se a conferência das prévias estiver rodando a cada 10 min, o follow-up entra entre uma rodada e outra.

**Quem recebe:** conversa da lista "Site enviado" ou "Proposta enviada" em que a última mensagem é nossa e o cliente não respondeu nada depois. Respondeu qualquer coisa (até "obrigado"): `registro.py parar <telefone>` e nunca mais follow-up automático; daí é com o Eliel. Se o Eliel escreveu na conversa algo que não é nosso texto automático, ele assumiu: `parar` também.

**Sequência (no máximo um passo por dia para cada cliente; se o comando for dado duas vezes no mesmo dia, ninguém recebe dois):**

| Lista | Passo 1 (1 dia depois) | Passo 2 (1 dia depois do 1) | Passo 3 (1 dia depois do 2) |
|---|---|---|---|
| Site enviado | `followup/site-1.txt` | `followup/site-2.txt` (trocar [link] pelo link da prévia: `https://eliel2439-lang.github.io/previas/<slug>/`, o slug vem do `registro.py fu`) | áudio: **quem manda é o Eliel**. Eu não envio nada; só listo no resumo |
| Proposta enviada | `followup/preco-1.txt` | `followup/preco-2.txt` | áudio: **quem manda é o Eliel**. Eu não envio nada; só listo no resumo |

- Eu mando só os passos 1 e 2. Nunca envio áudio. No resumo, listar "Dia do áudio" com número e WhatsApp de quem recebeu o passo 2 há 1 dia ou mais e continua em silêncio, para o Eliel mandar o áudio na mão. Depois disso, nada mais automático para aquele cliente.
- Quando o preço vai, o follow-up do site para e começa o do preço (a conversa muda de lista).
- `preco-2.txt` tem a data da promoção: depois de `precos/validade.txt`, não mandar e avisar o Eliel.
- Vale também quando o preço foi o Eliel que mandou na mão (a conversa tem o PDF "Proposta Comercial" ou o texto de preço): pôr na lista "Proposta enviada" e seguir daí.

**Como fazer em cada WhatsApp (um de cada vez, na aba do WhatsApp que já está no grupo):**
1. `followup.js` com `LISTA = 'Site enviado'` (comando "follow-up do site") ou `LISTA = 'Proposta enviada'` (comando "follow-up da proposta"). Candidatos: `nossa: true`, `nao_lida: false`, `dias >= 1`. WhatsApp sem candidato: ir para o próximo.
2. Para cada candidato: abrir a conversa, pegar o número no topo, `cd /home/claude/previas && python3 /home/claude/kit/registro.py fu <telefone>`.
   - `PARADO` com data: pular.
   - Passo a mandar = `FU_SITE` (ou `FU_PRECO`) + 1, e só se o último passo (ou o envio do site/preço) foi em outro dia. Passo 3: não enviar, só pôr na lista "Dia do áudio" do resumo. Passo 4 ou mais: pular.
   - Conferir nas últimas mensagens que o cliente não respondeu nada depois da nossa última mensagem. Se respondeu, `parar` e pular.
3. Enviar o texto exatamente como está no arquivo, com a trava de sempre (`javascript_tool` que confere o número no topo e o começo do texto na caixa antes do Return).
4. `registro.py fu-marca <telefone> site|preco <passo>`, commit e push de enviados.json.
5. Resumo no fim do comando, por WhatsApp: quantos receberam o passo 1 e o 2, a lista "Dia do áudio" (número e WhatsApp) e quem foi pulado porque respondeu (esses são para o Eliel ver).

## 1. Preparar a sessão (uma vez por rodada)
1. Repositório das prévias: `add_repo` eliel2439-lang/previas com `access: "push"`, depois clonar em /home/claude/previas.
2. Kit: `git clone --depth 1 -b kit https://github.com/eliel2439-lang/previas /home/claude/kit`
3. Rodar `bash /home/claude/kit/prepara.sh`. Tem que terminar com "python ok", "node ok" e "modelo".
4. Trava, para duas rodadas não mandarem para o mesmo cliente:
   - a rodada só acontece quando o Eliel pede na conversa. Nesse caso rodar `cd /home/claude/previas && python3 /home/claude/kit/registro.py trava --manual`;
   - tarefa agendada ou qualquer rodada que o Eliel não pediu na própria conversa usa `registro.py trava` sem `--manual` e nunca passa da pausa;
   - se der TRAVADO (pausado ou outra rodada em andamento): encerrar sem fazer nada no navegador, sem mensagem e sem notificação;
   - se der OK, fazer commit e push de rodada.json.
5. Identidade de commit: user.name "eliel2439-lang", user.email "eliel2439-lang@users.noreply.github.com".

## Ordem rápida (sempre em lote, nunca um cliente do começo ao fim)
O site leva menos de 30 s para montar; o tempo vai em navegador, esperas e passos soltos. Meta: 5 clientes em 5 WhatsApps em uns 12 a 15 min.
Os scripts `.js` do kit são colados inteiros no `javascript_tool` (ler o arquivo e passar o texto). Se um deles der erro ou devolver algo estranho, fazer aquele passo do jeito manual das seções 2 e 3.

### Passo 1. Varrer cada WhatsApp (2 chamadas por WhatsApp, mais 1 por cliente)
1. `select_browser`, `tabs_context_mcp` e usar a aba do WhatsApp que já está no grupo de abas, como manda a seção "Abas" (abrir aba nova custa 30 a 60 s e tira o WhatsApp da aba do Eliel).
2. Colar `varre.js`. Ele devolve:
   - `status: "recarregando"` ou `"carregando"`: esperar uns 30 s e rodar de novo;
   - `aceites`: quem liberou, já com número, marca (tirada da mensagem do Eliel), `ja_enviado`, `tem_pedido` e as últimas mensagens;
   - `apos_site`: quem já recebeu o site (lista "Site enviado") e respondeu depois. O script não abre essas conversas, então continuam não lidas no WhatsApp do Eliel;
   - `outras`: as não lidas que não são liberação (vão para o resumo, sem resposta). Conferir os números de `outras` com `registro.py checa`: se der JA_ENVIADO, também é resposta depois do site (cliente que recebeu antes de existir a lista).
3. Olhar cada aceite: só vale se `tem_pedido` for true, `ja_enviado` false e `conversa_certa` true. Confirmar também com `registro.py checa`.
4. Foto de cada aceite, num `browser_batch` só: abrir a conversa (busca pelo número e clique no resultado), colar `foto.js`; se ele devolver "foto aberta", `zoom` 448,94,1088,734 (scale 1, save_to_disk) e `key` Escape. "sem foto" = iniciais.
   - Não apertar Esc antes de a foto abrir: Esc fecha a conversa.
5. Ir para o próximo WhatsApp.

### Passo 2. Dados e fichas, logo depois da varredura
1. **Painel de todos numa chamada só** (aba do painel já logada; o navegador do WA7 tem):
   `const r={}; for (const q of ['997019557','999563848']) r[q]=await (await fetch('/api/data?mode=search_contacts&q='+q+'&seg=advogado',{credentials:'same-origin'})).json(); JSON.stringify(r)`
2. **Google só quando o nome do painel não diz a área.** Usar a marca que o `varre.js` devolveu, mais o endereço e o telefone. Uma busca por cliente. A descrição pode trazer a OAB (`"oab"` no JSON).
3. **Ficha sem digitar:** `python3 cliente.py '<item do painel>' --foto <foto> --desc "<descrição do Google>" --origem "WhatsApp N"` (um comando por cliente, todos no mesmo Bash).
   - Linhas `CONFIRA` pedem uma olhada (gênero pelo nome, pessoa ou escritório); corrigir com `--genero`, `--pessoa`, `--curta`, `--marca`, `--escritorio`, `--modelo`.

### Passo 3. Montar por trás e já ir enviando
1. Rodar `python3 lote.py /home/claude/clientes/a.json b.json ...` **em segundo plano** (Bash com `run_in_background`). Ele monta até 5 em paralelo, confere, testa, registra e faz um push só (uns 40 a 80 s). Pode rodar mais de um lote ao mesmo tempo: a publicação tem trava.
2. **Enquanto ele roda:** postar os números no grupo Gustavo (todos de uma vez, no WA7) e ir para o WhatsApp do primeiro cliente.
3. Quando o lote terminar (a notificação chega sozinha): linha `ERRO` = não enviar aquele cliente.
4. **Conferir os links pela aba do painel**, numa chamada só (ela espera até ~35 s; se der "ainda não", rodar de novo). A aba do WhatsApp bloqueia esse teste.
   `const ok=async(s,n)=>{for(let i=0;i<12;i++){try{const r=await fetch('https://eliel2439-lang.github.io/previas/'+s+'/?t='+Date.now(),{cache:'no-store'});if(r.ok&&(await r.text()).includes(n))return s+': no ar'}catch(e){} await new Promise(x=>setTimeout(x,3000))}return s+': ainda não'}; (await Promise.all([ok('<slug>','<nome>')])).join(' | ')`

### Passo 4. Enviar: um `browser_batch` por cliente
Na ordem, no mesmo `browser_batch` (troque NUM pelo fim do número, ex. 9999-4345, e SLUG pelo slug):
1. `left_click` na busca (300,86), `type` NUM, `wait` 2.
2. `javascript_tool`: `const r=[...document.querySelectorAll('#pane-side [role="row"]')].find(x=>x.innerText.includes('NUM')); if(!r) throw new Error('conversa nao achada'); const c=r.querySelector('[role="gridcell"]')||r; ['mousedown','mouseup','click'].forEach(t=>c.dispatchEvent(new MouseEvent(t,{bubbles:true,cancelable:true,view:window}))); 'ok'`
3. `wait` 2, `left_click` na caixa de mensagem (1000,732).
4. `type` o parágrafo 1, `key` "shift+Enter shift+Enter", `type` o parágrafo 2 (texto na seção F).
5. `javascript_tool` (trava se estiver errado): `const h=document.querySelector('#main header').innerText, f=document.querySelector('#main footer').innerText; if(!h.includes('NUM') || !f.startsWith('Segue o seu site')) throw new Error('conversa errada'); 'ok'`
6. `key` Return, `wait` 1, `type` o link, `wait` 3.
7. `javascript_tool`: `const h=document.querySelector('#main header').innerText, f=document.querySelector('#main footer').innerText; if(!h.includes('NUM') || !f.includes('SLUG')) throw new Error('conversa errada'); 'ok'`
8. `key` Return, `wait` 2, `left_click` no X da busca (477,86), `wait` 1.
9. `javascript_tool` com `lista.js` (trocando NUM; `POR = 'Site enviado'`, `TIRA = ''`): "ok" ou "ja estava" = certo; "sem lista" = criar a lista "Site enviado" uma vez pelo menu (seção G); outro resultado = fazer a seção G do jeito manual.
O `browser_batch` para no primeiro erro: se parou numa trava, nada foi enviado depois dela. Olhar o screenshot e resolver.

### Passo 5. Fim
Seção 4 (soltar a trava, fechar abas extras, resumo).

## 2. Passar nos WhatsApps
- `list_connected_browsers` mostra os navegadores (um por WhatsApp). Passar em todos, um de cada vez, com `select_browser`.
- Se um navegador não responder, anotar no resumo e seguir para o próximo.
- Em cada navegador:
  1. Pegar as abas com `tabs_context_mcp`.
     - Se o grupo já tiver uma aba do WhatsApp, usar essa (não abrir outra).
     - Senão (só nesse caso), `tabs_context_mcp` com `createIfEmpty`, abrir web.whatsapp.com nessa aba vazia e esperar de 30 a 60 s, até a lista de conversas aparecer (ela assume a sessão do WhatsApp daquele navegador, sem QR).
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

### G. Listas "Site enviado" e "Proposta enviada"
1. Abrir o menu da conversa (clique direito nela na lista, ou a setinha que aparece ao passar o mouse) e escolher "Adicionar à lista".
2. Site enviado: marcar "Site enviado". Preço enviado: marcar "Proposta enviada" e desmarcar "Site enviado".
3. Se a lista não existir nesse WhatsApp, criar com "Nova lista", com o nome exato.
4. Cada conversa fica numa lista só, a da etapa em que está.

### H. Grupo "Gustavo"
1. Buscar "Gustavo" na pesquisa do WhatsApp e abrir o grupo com esse nome.
2. Enviar só o número do cliente, como aparece no topo da conversa dele (ex.: +55 31 99951-1172). Sem texto e sem link.
3. Se o grupo não existir nesse WhatsApp, postar o número pelo WhatsApp de outro navegador que tenha o grupo "Gustavo" (procurar "Gustavo" na busca de cada um até achar) e anotar no resumo por qual foi.

## Grupos de vendedores (Rafisa, Raquel, Marcos ou outro)
- Os vendedores mandam no grupo deles o pedido de cada cliente: **número digitado, print ou cartão de contato**. Cada pedido = um cliente.
- Onde fica cada grupo: Rafisa no **WA7** (o WhatsApp Business que também tem o grupo Gustavo). Grupo que não se sabe onde fica: procurar o nome na busca de cada WhatsApp até achar, e anotar no resumo em qual estava.
- O grupo **Gustavo** não é grupo de vendedor: lá só vão os números da rodada do Eliel, nunca link.
- Pedidos novos: os que ainda não têm resposta com link. Em dúvida, `registro.py checa <telefone>`.
- Número: texto ou cartão de contato, ler com `javascript_tool` (`#main [role="row"]`); print, ler com `zoom`.
- Para cada cliente:
  1. Foto: no mesmo WhatsApp, botão "Nova conversa" (`find` "Nova conversa button"), digitar o número com DDD (ex.: 55996509916) e clicar no resultado. É mais rápido que o link `send?phone=`, que recarrega o WhatsApp (30 a 60 s). Nunca digitar nada na conversa. Clicar no topo, esperar os dados do contato, clicar na foto, zoom (scale 1, save_to_disk), Esc. Não apertar Esc antes da foto abrir: Esc fecha a conversa.
  2. Painel, `cliente.py` com `--origem "Grupo <nome> (<vendedor>)"` e `lote.py`, como na ordem rápida.
     - Tudo no mesmo navegador quando ele tiver o painel logado (o do WA7 tem): uma aba do WhatsApp e uma aba do painel.
     - Conferir se os links já estão no ar pela aba do painel, numa chamada só (a aba do WhatsApp bloqueia esse fetch):
       `const ok=async(s,n)=>{for(let i=0;i<12;i++){try{const r=await fetch('https://eliel2439-lang.github.io/previas/'+s+'/?t='+Date.now(),{cache:'no-store'});if(r.ok&&(await r.text()).includes(n))return s+': no ar'}catch(e){} await new Promise(x=>setTimeout(x,3000))}return s+': ainda não'}; (await Promise.all([ok('<slug>','<nome>')])).join(' | ')`
  3. Responder **no grupo do vendedor**: clique direito no pedido (número, print ou cartão), "Responder", digitar **só o link**. Antes do Enter, o `javascript_tool` confere: o topo é o nome do grupo, a caixa tem o slug e o número (ou nome) de quem mandou o pedido.
- Não vai a mensagem padrão, não vai nada direto ao cliente, não entra na lista "Site enviado" nem no grupo Gustavo. Quem encaminha ao cliente é o vendedor.

## 4. Fim da rodada
1. `python3 /home/claude/kit/registro.py solta`, depois commit e push de rodada.json.
2. Fechar as abas que a rodada abriu, menos o WhatsApp, que nunca fecha (fica para a próxima rodada). Voltar o filtro da lista de conversas para "Tudo".
3. Resumo com `SendUserMessage`, curto. **Só entra o que o Eliel precisa ver ou fazer.** Nada de lista de "obrigado", "oi", recusas, respostas automáticas ou propaganda.
   - **Responderam depois do site ou do preço** (vem primeiro; são os clientes quentes): WhatsApp, nome ou número, o que a pessoa escreveu e uma **sugestão de resposta** pronta para copiar.
     - A sugestão segue a skill `mensagem-cliente-whatsapp`, se ela estiver disponível; senão: curta, direta, sem emoji, sem elogio, tratando por "você", sem adiantar o que a pessoa não perguntou.
     - **Nunca enviar** a sugestão ao cliente. Não abrir essas conversas (ficam não lidas).
   - **Enviados:** marca, cidade (ou "sem endereço"), modelo e link.
   - **Para o Eliel responder:** só cliente que perguntou algo de verdade (preço, domínio, prazo, como funciona) ou demonstrou interesse com condição. Com o que a pessoa perguntou.
   - **Problemas:** só o que travou a rodada ou um cliente (WhatsApp deslogado, painel deslogado, site que não abriu, outro segmento), em uma linha cada.
   - **Fica de fora:** "obrigado", "oi", "ok" sem pedido, recusas ("já tenho site", "sem interesse"), respostas automáticas, mensagens de empresa/propaganda, conversas pessoais.
   - **Se não houve nada disso:** não mandar mensagem nem notificação. Rodada sem novidade é silenciosa.
   - Notificação (`PushNotification`) só quando houver enviado, cliente para responder ou problema; o texto segue o mesmo filtro.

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
  - `varre.js` varre um WhatsApp numa chamada; `foto.js` abre a foto de perfil; `lista.js` põe a conversa na lista "Site enviado" ou "Proposta enviada"; `followup.js` lista quem está em silêncio numa lista (colar no `javascript_tool`);
  - `prepara.sh` instala o necessário.
- **Modelos:**
  - `bases/` tem o modelo geral (base-m masculino, base-f feminino) e o perfil dos modelos por área (base-area.json);
  - `modelos/` tem os 11 modelos por área.
- **Apoio:**
  - `femin.py` passa os modelos por área para o feminino;
  - `escritorio.py` faz o texto de escritório;
  - `mono.py` faz as iniciais;
  - `dados/` tem os municípios do IBGE com DDD.
