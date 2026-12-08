// envia.js — na aba do WhatsApp, logo depois de navegar para o link do proximo.js: confere e envia a mensagem que já está na caixa.
// Troque NOME pelo nome da empresa (vem do proximo.js). Devolve: "enviada" | "numero invalido" | "qr" | "bloqueio" | "texto errado" | "nao carregou" | "nao confirmou".
// Nunca muda o texto. Só clica em Enviar se a caixa tiver o nome da empresa.
const NOME = 'Nome da Empresa';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const norm = t => (t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/\s+/g, ' ').trim();
const clica = el => ['mousedown', 'mouseup', 'click'].forEach(t => el.dispatchEvent(new MouseEvent(t, { bubbles: true, cancelable: true, view: window })));
let res = 'nao carregou';
for (let i = 0; i < 60; i++) {
  await sleep(500);
  const corpo = document.body.innerText || '';
  const usar = [...document.querySelectorAll('button')].find(b => /Usar nesta janela|Usar aqui/.test(b.innerText)); if (usar) { clica(usar); continue; }
  if (document.querySelector('canvas[aria-label]') && !document.querySelector('#pane-side')) { res = 'qr'; break; }
  if (/banid|restrit|sua conta foi|account is banned|temporariamente/i.test(corpo) && !document.querySelector('#main')) { res = 'bloqueio'; break; }
  if (/n[uú]mero de telefone compartilhado.*inv[aá]lido|n[aã]o est[aá] no whatsapp|invalid/i.test(corpo)) {
    const ok = [...document.querySelectorAll('button')].find(b => /^OK$/i.test(b.innerText.trim())); if (ok) clica(ok);
    res = 'numero invalido'; break;
  }
  const ok = [...document.querySelectorAll('[role="dialog"] button, div[data-animate-modal-popup] button')].find(b => /^OK$/i.test(b.innerText.trim())); if (ok && /Meta AI/i.test(corpo)) { clica(ok); continue; }
  const caixa = document.querySelector('#main footer [contenteditable="true"]');
  if (caixa && norm(caixa.innerText).length > 10) {
    if (!norm(caixa.innerText).includes(norm(NOME).slice(0, 25))) { res = 'texto errado'; break; }
    const antes = document.querySelectorAll('#main [role="row"]').length;
    const btn = document.querySelector('#main footer button[aria-label="Enviar"], #main footer button[aria-label="Send"]') || document.querySelector('#main footer [data-icon="send"], #main footer [data-icon="wds-ic-send-filled"]')?.closest('button');
    if (!btn) continue;
    clica(btn);
    res = 'nao confirmou';
    for (let k = 0; k < 20; k++) { await sleep(500); if (norm(caixa.innerText).length === 0 && document.querySelectorAll('#main [role="row"]').length > antes) { res = 'enviada'; break; } }
    break;
  }
}
res;
