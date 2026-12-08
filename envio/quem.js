// quem.js — na aba do WhatsApp: devolve o número deste WhatsApp (o que está logado), para saber qual navegador é qual.
const w = (localStorage.getItem('last-wid-md') || localStorage.getItem('last-wid') || '').replace(/"/g, '');
const numero = (w.match(/^(\d{10,15})/) || [])[1] || '';
JSON.stringify({ numero, carregado: !!document.querySelector('#pane-side') });
