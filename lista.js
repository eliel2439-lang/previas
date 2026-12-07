// lista.js — põe a conversa do cliente na lista "Site enviado" (colar no javascript_tool, trocando NUM).
// NUM = o fim do número como aparece na lista de conversas (ex.: '9999-4345').
// Devolve: "ok" | "ja estava" | "sem lista" (criar a lista "Site enviado" uma vez pelo menu, do jeito manual) | "nao achei a conversa"
// Nunca clica em "Site enviado" se ela já estiver marcada (clicar de novo tiraria a conversa da lista).
const NUM = '9999-4345';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const fecha = () => document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
const row = [...document.querySelectorAll('#pane-side [role="row"]')].find(r => r.innerText.includes(NUM));
if (!row) { 'nao achei a conversa'; }
else {
  const cel = row.querySelector('[role="gridcell"]') || row;
  const rc = cel.getBoundingClientRect();
  cel.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true, view: window, button: 2, clientX: rc.x + 60, clientY: rc.y + rc.height / 2 }));
  await sleep(700);
  const menu = () => [...document.querySelectorAll('[role="menuitem"], [role="application"] li, div[role="button"]')];
  const item = menu().find(e => /^(Adicionar à lista|Mudar lista)/.test(e.innerText.trim()));
  if (!item) { fecha(); 'menu nao abriu'; }
  else {
    ['mouseover', 'mouseenter', 'mousedown', 'mouseup', 'click'].forEach(t => item.dispatchEvent(new MouseEvent(t, { bubbles: true, cancelable: true, view: window })));
    await sleep(700);
    const se = menu().find(e => e.innerText.trim() === 'Site enviado');
    if (!se) { fecha(); 'sem lista'; }
    else if (se.getAttribute('aria-checked') === 'true' || se.querySelector('[data-icon*="check"]')) { fecha(); 'ja estava'; }
    else { ['mousedown', 'mouseup', 'click'].forEach(t => se.dispatchEvent(new MouseEvent(t, { bubbles: true, cancelable: true, view: window }))); await sleep(500); 'ok'; }
  }
}
