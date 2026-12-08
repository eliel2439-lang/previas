// varre.js — varredura de UM WhatsApp numa chamada só (colar inteiro no javascript_tool, na aba do WhatsApp).
// Devolve JSON: {status, aceites:[{numero, titulo, preview, marca, ja_enviado, tem_pedido, ultimas}], apos_site:[{titulo, quando, mensagem}], outras:[...]}
//   apos_site = quem ja recebeu o site ou o preco (listas "Site enviado" e "Proposta enviada") e respondeu depois. NAO abre essas conversas: ficam nao lidas.
//   pergunta = {assuntos, eliel, motivo}: o que o cliente perguntou (preco, dominio, hospedagem, manutencao, pagamento, prazo, google, dono).
//   eliel: true = nao responder (vai para o resumo). Conferir abrindo a conversa antes de responder.
//   status "recarregando": a aba estava em "Usar nesta janela"; esperar ~30 s e rodar de novo.
//   status "carregando": o WhatsApp ainda nao abriu; esperar e rodar de novo.
// So abre (e marca como lida) a conversa que parece liberacao. As outras ficam como estao (vao para o resumo).
// Se der erro, fazer a varredura do jeito manual (filtro "Nao lidas", ler, abrir).
const sleep = ms => new Promise(r => setTimeout(r, ms));
const norm = t => (t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const usar = [...document.querySelectorAll('button')].find(b => /Usar nesta janela|Usar aqui/.test(b.innerText));
if (usar) { usar.click(); JSON.stringify({ status: 'recarregando' }); }
else if (!document.querySelector('#pane-side')) { JSON.stringify({ status: 'carregando' }); }
else {
  const clica = el => ['mousedown', 'mouseup', 'click'].forEach(t => el.dispatchEvent(new MouseEvent(t, { bubbles: true, cancelable: true, view: window })));
  const filtro = txt => [...document.querySelectorAll('#side button, #side [role="tab"]')].find(b => norm(b.innerText.trim()).startsWith(norm(txt)));
  const naoLida = t => /mensage(m|ns) n[aã]o lida/i.test(t);
  // 1) respostas depois do site ou do preço: conversas das listas "Site enviado" e "Proposta enviada" com mensagem nao lida
  //    (NAO abre: continuam nao lidas para o Eliel). Lista escondida em "Mais listas" tambem vale.
  const abreLista = async nome => {
    let f = filtro(nome); if (f) { clica(f); await sleep(1500); return true; }
    const mais = [...document.querySelectorAll('#side button')].find(b => /Mais listas/i.test(b.getAttribute('aria-label') || b.innerText));
    if (!mais) return false;
    clica(mais); await sleep(700);
    const it = [...document.querySelectorAll('[role="menuitem"], [role="application"] li, div[role="button"]')].find(e => e.innerText.trim() === nome);
    if (!it) { document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); return false; }
    clica(it); await sleep(1500); return true;
  };
  const apos_site = []; const listas = {};
  for (const nome of ['Site enviado', 'Proposta enviada']) {
    listas[nome] = await abreLista(nome);
    if (!listas[nome]) continue;
    for (const r of document.querySelectorAll('#pane-side [role="row"], #pane-side [role="listitem"]')) {
      if (!naoLida(r.innerText)) continue;
      const ls = r.innerText.split('\n').map(s => s.trim()).filter(Boolean).filter(l => !naoLida(l));
      const h = ls.findIndex((l, k) => k > 0 && /^(\d{1,2}:\d{2}|ontem|hoje|segunda|terça|terca|quarta|quinta|sexta|sábado|sabado|domingo|\d{2}\/\d{2}\/\d{4})/i.test(l));
      apos_site.push({ titulo: ls[0], lista: nome, quando: h > 0 ? ls[h] : '', mensagem: ls.slice(h > 0 ? h + 1 : 1).filter(l => !/^\d+$/.test(l)).join(' ') });
    }
  }
  const fSE = listas['Site enviado'];
  // classificacao das perguntas (copia de precos/classifica.js)
  const ASSUNTOS = {
    preco: /\b(quanto (fica|custa|e|sai|seria|cobra|ficaria|custaria|sairia|voce cobra)|qual (o |e o |seria o )?(valor|preco|investimento)|valor|valores|preco|precos|investimento|orcamento|custo)\b/,
    dominio: /\b(dominio|registro ?br|\.com(\.br)?|endereco do site|link proprio)\b/,
    hospedagem: /\b(hospedagem|hospedar|hospeda|mensalidade|mensal|por mes|taxa|anuidade|cobranca todo mes)\b/,
    manutencao: /\b(manutencao|suporte|alterac\w*|alterar depois|mudar depois|atualizar depois|trocar depois|se eu precisar (mudar|alterar|trocar))\b/,
    pagamento: /\b(parcel\w*|pix|cartao|forma(s)? de pagamento|como (e o|funciona o)? ?pagamento|como pago|como (eu )?pago|entrada|a vista|boleto)\b/,
    prazo: /\b(prazo|quanto tempo|quando fica pronto|fica pronto quando|demora|em quantos dias|entrega em)\b/,
    google: /\b(perfil (no |do )?google|google meu negocio|google maps|atualizacao do (perfil|google)|o que e (essa|a) atualizacao)\b/,
    dono: /\b((o )?site (e|fica|vai ser) meu|no meu nome|fica comigo|sou dono)\b/
  };
  const ELIEL = /\b(desconto|caro|barato|menos|abaixa|faz por|fechar|fechado|fecho|vamos fazer|pode fazer|contrato|vou pensar|pensar|depois (te|eu) (falo|aviso|retorno)|loja|ecommerce|e-commerce|blog|wordpress|e-?mail|instagram|trafego|anuncio|logo|cor|cores|foto minha|minha foto|nao gostei|ja tenho|nao tenho interesse|sem interesse|nao quero|nao preciso|golpe|confi\w*|cnpj|nota fiscal|reuniao|ligar|ligacao|audio)\b/;
  function classifica(texto) {
    const n = norm(texto).replace(/\s+/g, ' ').trim();
    if (!n) return { assuntos: [], eliel: true, motivo: 'vazio' };
    if (n.length > 160) return { assuntos: [], eliel: true, motivo: 'mensagem longa' };
    const assuntos = Object.keys(ASSUNTOS).filter(k => ASSUNTOS[k].test(n));
    const bloqueio = n.match(ELIEL);
    if (bloqueio) return { assuntos, eliel: true, motivo: 'fala de "' + bloqueio[0] + '"' };
    if (!assuntos.length) return { assuntos, eliel: true, motivo: 'nao e pergunta da tabela' };
    return { assuntos, eliel: false, motivo: '' };
  }
  apos_site.forEach(a => { a.pergunta = classifica(a.mensagem); });
  const jaRecebeu = new Set(apos_site.map(a => a.titulo));
  // 2) liberacoes: filtro "Nao lidas"
  const fNL = filtro('Não lidas'); if (fNL) { clica(fNL); await sleep(1500); }
  const pane = document.querySelector('#pane-side');
  const visto = new Map();
  for (let i = 0; i < 6; i++) {
    for (const r of document.querySelectorAll('#pane-side [role="row"], #pane-side [role="listitem"]')) {
      const linhas = r.innerText.split('\n').map(s => s.trim()).filter(Boolean).filter(l => !/mensage(m|ns) n[aã]o lida/i.test(l));
      if (!linhas.length) continue;
      const titulo = linhas[0];
      const grupo = !!r.querySelector('[data-icon*="group"]') || r.innerHTML.includes('group-filled') || linhas.some(l => l.startsWith('~'));
      const hora = linhas.findIndex((l, k) => k > 0 && /^(\d{1,2}:\d{2}|ontem|hoje|segunda|terça|terca|quarta|quinta|sexta|sábado|sabado|domingo|\d{2}\/\d{2}\/\d{4})/i.test(l));
      const preview = linhas.slice(hora > 0 ? hora + 1 : 1).filter(l => !/^\d+$/.test(l)).join(' ');
      if (!visto.has(titulo)) visto.set(titulo, { titulo, preview, grupo, el: r });
    }
    const antes = pane.scrollTop; pane.scrollTop += 700; await sleep(500); if (pane.scrollTop === antes) break;
  }
  pane.scrollTop = 0;
  const NEG = /\b(nao|sem interesse|ja tenho|no momento|agradeco mas|obrigad[oa],? mas|dispenso|nao precisa|nao quero)\b/;
  const POS = /\b(pode|claro|ok|okay|manda|mande|envia|envie|enviar|sim|por favor|quero|aceito|blz|beleza|show|com certeza|fique a vontade|fica a vontade|bora|vamos)\b/;
  const aceita = t => { const n = norm(t); return n.length > 0 && n.length <= 60 && !n.includes('?') && !NEG.test(n) && POS.test(n); };
  const aceites = [], outras = [];
  for (const it of visto.values()) {
    if (it.grupo || jaRecebeu.has(it.titulo)) continue;
    if (!aceita(it.preview)) { outras.push({ titulo: it.titulo, preview: it.preview, pergunta: classifica(it.preview) }); continue; }
    const cel = it.el.querySelector('[role="gridcell"]') || it.el;
    clica(cel);
    let h = '';
    for (let k = 0; k < 16; k++) { await sleep(250); h = (document.querySelector('#main header') || { innerText: '' }).innerText; if (h.includes(it.titulo)) break; }
    const msgs = [...document.querySelectorAll('#main [role="row"]')].map(m => m.innerText.replace(/\n+/g, ' ').trim()).filter(Boolean);
    const todas = msgs.join(' \n ');
    const pedido = msgs.find(m => /Posso te enviar o link|criei uma demonstra/i.test(m)) || '';
    const marca = (pedido.match(/Encontrei a (.+?) no Google/) || [])[1] || '';
    aceites.push({
      numero: h.split('\n')[0], titulo: it.titulo, preview: it.preview, marca,
      ja_enviado: /eliel2439-lang\.github\.io\/previas|Segue o seu site/.test(todas),
      tem_pedido: !!pedido, conversa_certa: h.includes(it.titulo), ultimas: msgs.slice(-4).map(m => m.slice(0, 160))
    });
  }
  const fT = filtro('Tudo'); if (fT) clica(fT);
  JSON.stringify({ status: 'ok', aceites, apos_site, outras, listas });
}
