// followup.js — lista quem está numa lista ("Site enviado" ou "Proposta enviada") e quanto tempo faz da última mensagem (colar no javascript_tool, trocando LISTA).
// Devolve JSON: [{titulo, quando, dias, nossa, nao_lida, preview}]. nossa = a última mensagem da conversa é nossa (tem o tique de enviada).
// Candidato a follow-up: nossa = true, nao_lida = false e dias >= 1. Abrir a conversa e conferir antes de mandar (o registro diz qual passo vai).
// Não abre nenhuma conversa. No fim volta o filtro para "Tudo".
const LISTA = 'Site enviado';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const norm = t => (t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const clica = el => ['mousedown', 'mouseup', 'click'].forEach(t => el.dispatchEvent(new MouseEvent(t, { bubbles: true, cancelable: true, view: window })));
const filtro = txt => [...document.querySelectorAll('#side button, #side [role="tab"]')].find(b => norm(b.innerText.trim()).startsWith(norm(txt)));
async function abreLista(nome) {
  let f = filtro(nome); if (f) { clica(f); await sleep(1500); return true; }
  const mais = [...document.querySelectorAll('#side button')].find(b => /Mais listas/i.test(b.getAttribute('aria-label') || b.innerText));
  if (!mais) return false;
  clica(mais); await sleep(700);
  const it = [...document.querySelectorAll('[role="menuitem"], [role="application"] li, div[role="button"]')].find(e => e.innerText.trim() === nome);
  if (!it) { document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); return false; }
  clica(it); await sleep(1500); return true;
}
const SEM = ['domingo', 'segunda', 'terca', 'quarta', 'quinta', 'sexta', 'sabado'];
function dias(q) {
  const n = norm(q).trim(); const hoje = new Date(); hoje.setHours(0, 0, 0, 0);
  if (/^\d{1,2}:\d{2}$/.test(n)) return 0;
  if (n.startsWith('ontem')) return 1;
  const w = SEM.findIndex(s => n.startsWith(s)); if (w >= 0) { let d = (hoje.getDay() - w + 7) % 7; return d || 7; }
  const m = n.match(/^(\d{2})\/(\d{2})\/(\d{4})/); if (m) return Math.round((hoje - new Date(+m[3], +m[2] - 1, +m[1])) / 864e5);
  return -1;
}
if (!(await abreLista(LISTA))) { JSON.stringify({ erro: 'lista nao encontrada: ' + LISTA }); }
else {
  const pane = document.querySelector('#pane-side'); const visto = new Map();
  for (let i = 0; i < 10; i++) {
    for (const r of document.querySelectorAll('#pane-side [role="row"], #pane-side [role="listitem"]')) {
      const ls = r.innerText.split('\n').map(s => s.trim()).filter(Boolean);
      if (!ls.length || visto.has(ls[0])) continue;
      const nl = ls.some(l => /mensage(m|ns) n[aã]o lida/i.test(l));
      const h = ls.findIndex((l, k) => k > 0 && /^(\d{1,2}:\d{2}|ontem|segunda|terça|terca|quarta|quinta|sexta|sábado|sabado|domingo|\d{2}\/\d{2}\/\d{4})/i.test(l));
      const quando = h > 0 ? ls[h] : '';
      const nossa = !!r.querySelector('[data-icon^="msg-dblcheck"], [data-icon^="msg-check"], [data-icon*="status-dblcheck"], [data-icon*="status-check"], [data-icon^="msg-time"]');
      visto.set(ls[0], { titulo: ls[0], quando, dias: dias(quando), nossa, nao_lida: nl, preview: ls.slice(h > 0 ? h + 1 : 1).filter(l => !/^\d+$/.test(l) && !/n[aã]o lida/i.test(l)).join(' ').slice(0, 120) });
    }
    const a = pane.scrollTop; pane.scrollTop += 700; await sleep(500); if (pane.scrollTop === a) break;
  }
  pane.scrollTop = 0; const t = filtro('Tudo'); if (t) clica(t);
  JSON.stringify([...visto.values()]);
}
