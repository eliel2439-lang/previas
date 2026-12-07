// foto.js — na conversa aberta, abre os dados do contato e a foto de perfil grande (colar no javascript_tool).
// Devolve "foto aberta" (fazer em seguida o zoom 448,94,1088,734 com scale 1 e save_to_disk, depois Esc)
// ou "sem foto" (o site usa as iniciais). Se der erro, abrir pelos cliques de sempre (topo da conversa, depois a foto).
const sleep = ms => new Promise(r => setTimeout(r, ms));
const clica = el => ['mousedown', 'mouseup', 'click'].forEach(t => el.dispatchEvent(new MouseEvent(t, { bubbles: true, cancelable: true, view: window })));
const head = document.querySelector('#main header');
if (!head) { 'sem conversa aberta'; }
else {
  const alvo = head.querySelector('[role="button"]') || head.querySelector('img') || head;
  clica(alvo);
  let img = null;
  for (let k = 0; k < 20 && !img; k++) {
    await sleep(250);
    img = [...document.querySelectorAll('img')].find(i => /pps\.whatsapp\.net|blob:/.test(i.src) && i.getBoundingClientRect().width >= 90 && i.getBoundingClientRect().left > window.innerWidth * 0.6);
  }
  if (!img) { 'sem foto'; }
  else { clica(img); await sleep(1800); 'foto aberta'; }
}
