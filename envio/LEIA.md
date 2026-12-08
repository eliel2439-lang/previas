# Envio de prospecção no Pará (skill central-whatsapp)
- `plano.js` (painel): cidades do Pará com contatos sobrando. Só lê.
- `quem.js` (WhatsApp): número logado naquele navegador.
- `numeros.json`: número -> nome e limite de mensagens. O Eliel passa a lista.
- `proximo.js` (painel): registra o próximo contato de cada cidade pedida (igual ao botão "Abrir WhatsApp") e devolve o link com a mensagem-padrão do painel.
- `envia.js` (WhatsApp, depois de navegar para o link): confere o nome da empresa na caixa e envia.
- `desmarca.js` (painel): desfaz o registro de quem não chegou a receber (WhatsApp caiu, QR code, bloqueio).
O passo a passo está na skill central-whatsapp.
