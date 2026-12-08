// proximo.js — na aba do painel (Acesso 1): registra o PRÓXIMO contato de cada cidade pedida e devolve o link para enviar.
// Faz o mesmo que o botão "Abrir WhatsApp": registra no painel (send_contact) e monta a mensagem com a mensagem-padrão do painel,
// trocando [NOME DA EMPRESA], [NOME DO VENDEDOR] e [CIDADE] igual ao painel. Nunca altera a mensagem.
// PEDIDOS: um item por WhatsApp desta volta. Devolve [{wa, cidade, nome, telefone, link}] ou {wa, cidade, erro}.
// link = https://web.whatsapp.com/send?phone=...&text=... (navegar a aba do WhatsApp para ele).
const PEDIDOS = [{ wa: 'WhatsApp 1', cidade: 'Belém' }];
const UF = 'PA', SEG = 'advogado';
const api = async (q) => { const r = await fetch('/api/data?' + q, { credentials: 'same-origin' }); if (!r.ok) throw new Error('painel ' + r.status); return r.json(); };
const post = async (body) => { const r = await fetch('/api/data', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.error || ('painel ' + r.status)); return j; };
function normalizaTelefone(raw) { let d = String(raw || '').replace(/\D/g, ''); d = d.replace(/^0+/, ''); if (d && d.length <= 11) d = '55' + d; return d; }
function aplicaTemplate(template, contato, cidade, vendedor) {
  const e = String(contato?.nome || '').trim(), v = String(vendedor || '').trim(), c = String(cidade || '').trim();
  const s = [[/\[\s*NOME\s+DA\s+EMPRESA\s*\]/gi, e], [/\{\s*NOME\s+DA\s+EMPRESA\s*\}/gi, e], [/\[\s*NOME_EMPRESA\s*\]/gi, e], [/\{\s*NOME_EMPRESA\s*\}/gi, e], [/\[\s*EMPRESA\s*\]/gi, e], [/\{\s*EMPRESA\s*\}/gi, e], [/\[\s*NOME\s*\]/gi, e], [/\{\s*NOME\s*\}/gi, e],
    [/\[\s*NOME\s+DO\s+VENDEDOR\s*\]/gi, v], [/\{\s*NOME\s+DO\s+VENDEDOR\s*\}/gi, v], [/\[\s*NOME_VENDEDOR\s*\]/gi, v], [/\{\s*NOME_VENDEDOR\s*\}/gi, v], [/\[\s*VENDEDOR\s*\]/gi, v], [/\{\s*VENDEDOR\s*\}/gi, v],
    [/\[\s*CIDADE\s*\]/gi, c], [/\{\s*CIDADE\s*\}/gi, c]];
  return s.reduce((t, [p, val]) => t.replace(p, val), String(template || ''));
}
window.__pulados = window.__pulados || {};
const est = window.__estadoPA || (window.__estadoPA = await api(`mode=state&seg=${SEG}&uf=${UF}`));
const saida = [];
if (!String(est.mensagem || '').trim()) saida.push({ erro: 'mensagem-padrão do painel vazia: parar e avisar o Eliel' });
else for (const p of PEDIDOS) {
  try {
    let achou = null;
    for (let off = 0; off < 20000 && !achou; off += 1500) {
      const d = await api(`mode=city&seg=${SEG}&uf=${UF}&city=${encodeURIComponent(p.cidade)}&offset=${off}&limit=1500`);
      const lista = d.city?.contatos || [];
      for (const c of lista) {
        if (c.enviado || window.__pulados[c.id]) continue;
        if (!/^55\d{10,11}$/.test(normalizaTelefone(c.telefone))) { window.__pulados[c.id] = 'telefone inválido'; saida.push({ wa: p.wa, cidade: p.cidade, pulado: c.nome, motivo: 'telefone inválido: ' + c.telefone }); continue; }
        achou = c; break;
      }
      if (lista.length < 1500) break;
    }
    if (!achou) { saida.push({ wa: p.wa, cidade: p.cidade, erro: 'lista da cidade acabou' }); continue; }
    const r = await post({ action: 'send_contact', seg: SEG, uf: UF, city: p.cidade, contactId: achou.id });
    if (!r.ok) throw new Error('não registrou');
    const msg = aplicaTemplate(est.mensagem, achou, p.cidade, est.vendedor);
    saida.push({ wa: p.wa, cidade: p.cidade, id: achou.id, nome: achou.nome, telefone: achou.telefone, link: `https://web.whatsapp.com/send?phone=${normalizaTelefone(achou.telefone)}&text=${encodeURIComponent(msg)}` });
  } catch (e) { saida.push({ wa: p.wa, cidade: p.cidade, erro: String(e.message || e) }); }
}
JSON.stringify(saida);
