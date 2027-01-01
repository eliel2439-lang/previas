# Kit prévia rápida (ES Soluções Digitais)

Fluxo por cliente (alvo: ~2 min):
1. Painel (1 chamada, sem clicar): numa aba de https://painel-de-contabilidade.vercel.app/ já logada (Acesso 1), rodar no javascript_tool:
   `await (await fetch('/api/data?mode=search_contacts&q=NUMERO_SEM_DDD&seg=advogado',{credentials:'same-origin'})).json()`
   Devolve nome, telefone e endereço. Nunca digitar senha: se não estiver logado, pedir ao Eliel para entrar.
   (O painel guarda uf/cidadeNome de prospecção, que pode não ser a cidade real: usar sempre o endereço.)
2. Google (1 passo): buscar nome + telefone + endereço juntos e ler a página como texto; descrição define o modelo de área.
3. WhatsApp (aba fixa, não recarregar): buscar o número com hífen (ex. 9650-0333), abrir a conversa, abrir os dados do contato,
   clicar na foto e salvar com zoom (scale 1, save_to_disk). Sem foto de perfil: capa via sobreposição com a URL do background-image.
4. `python3 monta.py cliente.json site.html` (1 s) → `python3 confere.py cliente.json site.html` (SOBRAS 0)
   → `python3 finaliza.py cliente.json site.html` (fotos, cartão og, prévia em /home/claude/previas/<slug>, zip) → `node teste.js`.
5. Publicar: git add/commit/push no repositório previas (GitHub conectado). O link abre ~40-70 s depois.

6. Mensagem padrão que acompanha o link da prévia (só enviar quando o Eliel liberar o envio):
   "Segue o seu site. É um modelo inicial, só para você ter uma ideia de como ficaria. Cores, serviços e layout, tudo pode ser ajustado.

   Dá uma olhada e depois me fala o que achou."

7. Depois de enviar a prévia, colocar a conversa na lista "Site enviado" do WhatsApp (criar a lista nesse WhatsApp se ainda não existir).
   Conversa que já está na lista "Site enviado" é pulada (não recebe prévia de novo).

7b. Depois de enviar, postar no grupo "Gustavo" daquele WhatsApp só o número do cliente (sem link, sem texto).
7c. Liberação do cliente: qualquer "sim" simples depois do pedido de enviar o site ("pode enviar", "pode", "posso", "claro",
   "envia", "ok", "pode enviar o link"). Pergunta de preço, domínio ou outra coisa não é liberação: vai para o resumo.
7d. Painel: login do Acesso 1 dura 60 dias (mudança no painel em 06/dez/2026). Se cair, o Eliel entra de novo.

8. Cliente de outro segmento (contabilidade ou outra área): usar a MESMA estrutura e o mesmo layout do site; só os textos mudam para o segmento.

Arquivos: bases/ (modelo padrão M e F + perfis .json), ref/ (fotos de referência, haar.xml, fundos em cache), dados/ (municípios IBGE com coordenadas e DDD).
modelos/: os 11 modelos por área (família e sucessões, trabalhista, tributário, consumidor, criminal, previdenciário, bancário,
imobiliário, trânsito, empresarial, saúde). Desde 01/jan/2027 estão no MESMO padrão do modelo geral (mesmo layout, cores e código; só o
conteúdo é da área) e com os dados de exemplo do Gustavo Molonha (Congonhinhas - PR), perfil bases/base-area.json.
Como foram gerados e como gerar um segmento novo: pasta segmentos/ (NOTAS.md).
Modelo por área: no JSON do cliente, "modelo": "criminal" (etc.) ou "geral". Feminino e escritório saem sozinhos.
Sem foto: o finaliza.py põe as iniciais (mono.py) nos 17 espaços de foto.
O passo a passo completo da rodada automática está em SKILL.md.

Modelo geral (31/dez/2026): 57 páginas, preto e dourado com azul-noite e creme, páginas por problema, "Primeira consulta", "Para empresas" e
"Documentos". Masculino e feminino saem do mesmo modelo. Página do advogado (rota o-advogado): só aparece se o JSON tiver
"perfil": {"texto": [...], "formacao": [...], "atuacao": [...]}, com o que o cliente mandou; sem isso não entra.
Conferir a cada mudança de lei: jornada (EC 141/2026: 42 h desde 16/12/2026 e 40 h em 16/12/2027) em "Horas extras" e "Para empresas".
