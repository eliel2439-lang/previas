// lista.js — põe a conversa do cliente numa lista do WhatsApp e, se pedido, tira de outra (colar no javascript_tool, trocando as 3 constantes).
// Site enviado:  POR = 'Site enviado',     TIRA = ''
// Preço enviado: POR = 'Proposta enviada', TIRA = 'Site enviado'
// NUM = o fim do número como aparece na lista de conversas (ex.: '9999-4345').
// Devolve: "ok" | "ja estava" | "sem lista <nome>" (criar a lista uma vez pelo menu "Nova lista", do jeito manual) | "menu nao abriu" | "nao achei a conversa"
// Nunca clica numa lista que já está marcada (clicar de novo tiraria a conversa). Se der erro, fazer do jeito manual.
const NUM = '9999-4345';
const POR = 'Site enviado';
const TIRA = '';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const fecha = () => document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
const clica = el => ['mouseover', 'mouseenter', 'mousedown', 'mouseup', 'click'].forEach(t => el.dispatchEvent(new MouseEvent(t, { bubbles: true, cancelable: true, view: window })));
const itens = () => [...document.querySelectorAll('[role="menuitem"], [role="menuitemcheckbox"], [role="application"] li, div[role="button"]')];
const marcado = el => el.getAttribute('aria-checked') === 'true' || !!el.querySelector('[data-icon*="check"]') || !!el.querySelector('input[type="checkbox"]:checked');
async function menuListas() {
  const row = [...document.querySelectorAll('#pane-side [role="row"]')].find(r => r.innerText.includes(NUM));
  if (!row) return 'nao achei a conversa';
  const cel = row.querySelector('[role="gridcell"]') || row; const rc = cel.getBoundingClientRect();
  cel.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true, view: window, button: 2, clientX: rc.x + 60, clientY: rc.y + rc.height / 2 }));
  await sleep(700);
  const item = itens().find(e => /^(Adicionar à lista|Mudar lista|Listas)/.test(e.innerText.trim()));
  if (!item) { fecha(); return 'menu nao abriu'; }
  clica(item); await sleep(700); return '';
}
async function acha(nome) { return itens().find(e => e.innerText.trim() === nome); }
let res = await menuListas();
if (!res) {
  const por = await acha(POR);
  if (!por) { fecha(); res = 'sem lista ' + POR; }
  else if (marcado(por)) { fecha(); res = 'ja estava'; }
  else { clica(por); await sleep(600); fecha(); res = 'ok'; }
  if (TIRA && (res === 'ok' || res === 'ja estava')) {
    await sleep(500);
    const r2 = await menuListas();
    if (!r2) { const tira = await acha(TIRA); if (tira && marcado(tira)) { clica(tira); await sleep(600); } fecha(); }
  }
}
res;
