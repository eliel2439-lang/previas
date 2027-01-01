/* rodada 9: capa que vira quadro, dois caminhos, frase, filme das etapas, parte clara, lista de áreas */
(() => {
  'use strict';
  const $ = (s, c = document) => c.querySelector(s), $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const R = document.documentElement, RM = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const lim = (v, a, b) => Math.max(a, Math.min(b, v)), suave = t => t * t * (3 - 2 * t);
  const tarefas = [];
  /* chegada */
  if (R.classList.contains('nv-ab')) {
    const fim = () => R.classList.remove('nv-ab');
    setTimeout(fim, innerWidth <= 760 ? 1600 : 2600);
    ['pointerdown', 'wheel', 'keydown', 'touchmove'].forEach(e => addEventListener(e, fim, { once: true, passive: true }));
  }
  /* capa que encolhe */
  const ato = $('.nv-ato');
  if (ato) {
    const capa = $('.cr-capa', ato), cena = $('.nv-cena', ato), ret = $('.cc-ret', ato), quem = $('.nv-quem', ato), raiz = R;
    tarefas.push(() => {
      if (RM || !ato.offsetParent) return;
      const y = scrollY, vh = capa.offsetHeight, vw = R.clientWidth;
      if (y > vh * 1.6 && ato._fim) return; ato._fim = y > vh * 1.6;
      if (vw > 980) {
        const q = suave(lim(y / (vh * .72), 0, 1)), g = lim(vw * .05, 20, 56), dir = Math.max(g, (vw - 1240) / 2), W = 480, tp = 98, bx = 44;
        const v = { it: q * tp, ir: q * dir, ib: q * bx, il: q * (vw - dir - W), rr: q * 34 };
        for (const k in v) cena.style.setProperty('--' + k, v[k].toFixed(1) + 'px');
        capa.style.setProperty('--q', q.toFixed(4));
        const meio = ret.offsetLeft + ret.offsetWidth / 2; ret.style.setProperty('--dx', (q * (vw - dir - W / 2 - meio)).toFixed(1) + 'px');
        capa.classList.toggle('nv-fora', q > .5);
      } else {
        const q = lim(y / (vh * .7), 0, 1), i = (q * 16).toFixed(1) + 'px';
        ['it', 'ir', 'ib', 'il'].forEach(k => cena.style.setProperty('--' + k, i)); cena.style.setProperty('--rr', (q * 30).toFixed(1) + 'px');
        capa.style.removeProperty('--q'); ret.style.removeProperty('--dx'); capa.classList.remove('nv-fora');
      }
    });
  }
  /* entrou na tela */
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('vis'); io.unobserve(e.target); } }), { threshold: .35 });
  $$('.nv-assina,.nv-arco').forEach(e => io.observe(e));
  /* dois caminhos */
  $$('.nv-cam').forEach(cam => {
    const sec = cam.closest('.cr-mesa'), lista = $('.hc-lista', sec), lis = $$(':scope>li', lista), bts = $$('button', cam);
    const poe = (v, rola) => {
      let n = 0;
      bts.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === v)));
      const pts = $$('.cr-dots i', sec);
      lis.forEach((li, i) => { const on = li.dataset.p === 'a' || li.dataset.p === v; li.classList.toggle('nv-off', !on); if (pts[i]) pts[i].style.display = on ? '' : 'none'; li.classList.toggle('nv-baixo', on && n % 2 === 1); if (on) n++; });
      lista.classList.toggle('nv-3', n === 3); lista.scrollTo({ left: 0 }); lista.dispatchEvent(new Event('scroll'));
      if (rola && innerWidth <= 760) lista.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' });
    };
    bts.forEach(b => b.addEventListener('click', () => poe(b.dataset.v, true)));
    setTimeout(() => poe('v'), 0);
  });
  /* frase */
  $$('.nv-frase').forEach(f => {
    const ps = $$('span', f);
    tarefas.push(() => { const r = f.getBoundingClientRect(); if (!r.height || r.top > innerHeight || r.bottom < 0) return;
      const p = lim((innerHeight * .82 - r.top - r.height * .3) / (innerHeight * .5), 0, 1); ps.forEach((s, i) => s.classList.toggle('on', RM || p >= (i + .5) / ps.length)); });
  });
  /* etapas como filme */
  const et = $('section.cr-etapas');
  if (et && !RM) {
    const cs = $$('.et-c', et), nos = $$('.et-trilho b', et), barra = $('.et-barra', et); let ult = -1;
    tarefas.push(() => {
      if (innerWidth <= 980 || !et.offsetParent) { ult = -1; return; }
      const r = et.getBoundingClientRect(), pal = $('.et-palco', et).offsetHeight; if (r.top > innerHeight || r.bottom < 0) return;
      const p = lim(-r.top / Math.max(1, r.height - pal - innerWidth * .09), 0, 1), k = Math.min(cs.length - 1, Math.floor(p * cs.length * .999));
      barra.style.setProperty('--nvp', lim(p * cs.length / 4, 0, 1).toFixed(3));
      if (k === ult) return; ult = k;
      cs.forEach((c, i) => { c.classList.toggle('nv-on', i === k); c.classList.toggle('nv-foi', i < k); c.toggleAttribute('inert', i !== k); });
      nos.forEach((n, i) => n.classList.toggle('nv-on', i <= k));
    });
    addEventListener('resize', () => { if (innerWidth <= 980) cs.forEach(c => c.removeAttribute('inert')); });
  }
  /* parte clara */
  const claros = $$('.cr-prazos'); claros.forEach(s => tarefas.push(() => { const r = s.getBoundingClientRect(); if (!r.height) return; s.classList.toggle('nv-claro', RM || r.top < innerHeight * .72); }));
  /* lista de áreas */
  $$('.nv-la').forEach(l => {
    const lis = $$('li', l), fita = $('.nv-fita', l), larga = () => innerWidth > 980;
    const poe = k => { lis.forEach((x, i) => { x.classList.toggle('on', i === k); $('button', x).setAttribute('aria-expanded', String(i === k)); }); if (k >= 0) fita.style.setProperty('--k', k); };
    lis.forEach((x, i) => {
      x.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && larga()) poe(i); });
      x.addEventListener('focusin', () => { if (larga()) poe(i); });
      $('button', x).addEventListener('click', () => { if (larga()) location.hash = $('a', x).getAttribute('href').slice(1); else poe(x.classList.contains('on') ? -1 : i); });
    });
  });
  let q = 0; const roda = () => { q = 0; tarefas.forEach(f => f()); }, pede = () => { if (!q) q = requestAnimationFrame(roda); };
  addEventListener('scroll', pede, { passive: true }); addEventListener('resize', () => { if (ato) ato._fim = 0; pede(); }); addEventListener('hashchange', () => { if (ato) ato._fim = 0; setTimeout(pede, 60); setTimeout(pede, 800); });
  if (ato) ato._fim = 0; roda(); setTimeout(roda, 400);
})();
