// desmarca.js — na aba do painel (Acesso 1): desfaz o registro de um contato que o proximo.js registrou mas que NÃO foi enviado
// (WhatsApp caiu, QR code, bloqueio, travou antes de enviar). Não usar para número inválido: esse fica marcado para não voltar.
const CIDADE = 'Belém', ID = 'id-do-contato';
const r = await fetch('/api/data', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'unmark_contact', seg: 'advogado', uf: 'PA', city: CIDADE, contactId: ID }) });
r.ok ? 'desmarcado' : 'erro ' + r.status;
