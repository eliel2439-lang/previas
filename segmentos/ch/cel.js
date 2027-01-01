/* rodada 11: efeitos do celular (nada prende a rolagem; só trabalha o que está na tela) */
(() => {
  'use strict';
  const $ = (s, c = document) => c.querySelector(s), $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const CEL = matchMedia('(max-width:760px)'), RM = matchMedia('(prefers-reduced-motion:reduce)').matches; if (RM) return;
  const lim = (v, a, b) => Math.max(a, Math.min(b, v)), suave = t => t * t * (3 - 2 * t), T = [];
  const ve = r => r.height && r.bottom > -40 && r.top < innerHeight + 40;
  let alvoY = 0;
  /* capa vira quadro */
  const ato = $('.nv-ato'), qf = $('.nv-qf');
  if (ato && qf) {
    const capa = $('.cr-capa', ato), cena = $('.nv-cena', ato), ret = $('.cc-ret', ato);
    T.push(() => {
      if (!ato.offsetParent && !capa.offsetHeight) return;
      const r = qf.getBoundingClientRect(), vh = capa.offsetHeight, s = scrollY; if (s > vh * 2.4) return;
      const cr = capa.getBoundingClientRect(), alvo = alvoY || (alvoY = parseFloat(getComputedStyle(qf.parentElement.parentElement).paddingTop) || 82), topo = r.top - cr.top, vw = innerWidth;
      const p = lim(s / vh, 0, 1), e = suave(p), fim = topo <= alvo + .5;
      const rt = ret.offsetTop, largo = vw - r.right;
      return () => {
      qf.classList.toggle('on', fim); capa.classList.toggle('nv-troca', fim);
      const po = (k, v) => cena.style.setProperty(k, v.toFixed(1) + 'px');
      po('--it', e * alvo); po('--ib', Math.max(0, vh - topo - r.height)); po('--il', e * r.left); po('--ir', e * largo); po('--rr', lim(s / (vh * .3), 0, 1) * 30);
      capa.style.setProperty('--q', e.toFixed(3)); capa.style.setProperty('--ot', lim(1 - s / (vh * .3), 0, 1).toFixed(3)); capa.style.setProperty('--ty', (-s * .35).toFixed(1) + 'px');
      cena.style.setProperty('--fy', (e * alvo).toFixed(1) + 'px'); ret.style.setProperty('--ry0', (e * (alvo + 10 - rt)).toFixed(1) + 'px');
      capa.classList.toggle('nv-fora', s > vh * .32); };
    });
  }
  /* posição de um carrossel: qual está no meio */
  const pos = (c, its) => { const L = c.getBoundingClientRect(), cx = L.left + L.width / 2; let k = 0, f = 0, m = 1e9; const rs = its.map(i => { const r = i.getBoundingClientRect(); return r.left + r.width / 2; }); rs.forEach((x, i) => { if (Math.abs(x - cx) < m) { m = Math.abs(x - cx); k = i; } }); const pas = rs.length > 1 ? Math.abs(rs[1] - rs[0]) || 1 : 1; f = (cx - rs[0]) / pas; return { k, f, d: rs.map(x => (x - cx) / pas) }; };
  const liga = (c, fn) => { let q = 0; const g = () => { q = 0; if (CEL.matches) fn(); }; c.addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(g); }, { passive: true }); addEventListener('resize', g); return g; };
  /* etapas */
  const et = $('section.cr-etapas .et-pista');
  if (et) {
    const cs = $$('.et-c', et); let ult = -1, na = false;
    const g = () => { const k = na ? pos(et, cs).k : -1; if (k === ult) return; ult = k; cs.forEach((c, i) => c.classList.toggle('nv-on', i === k)); };
    liga(et, g);
    new IntersectionObserver(es => { if (!CEL.matches) return; na = es[0].isIntersecting; g(); }, { threshold: .45 }).observe(et);
  }
  /* roda das áreas */
  const pn = $('.cr-terr .ct-paineis');
  if (pn) {
    const its = $$('.ct-p', pn), n = its.length, C = 2 * Math.PI * 126, arco = C / n, rd = document.createElement('div');
    if (n > 1 && n < 9) {
      rd.className = 'nv-roda'; rd.setAttribute('aria-hidden', 'true');
      rd.innerHTML = '<div><svg class="a" viewBox="0 0 270 270">' + its.map((_, i) => `<circle cx="135" cy="135" r="126" stroke-dasharray="${(arco - 16).toFixed(1)} ${(C - arco + 16).toFixed(1)}" transform="rotate(${(360 / n * i - 90 - 180 / n + 8 / 126 * 57.3).toFixed(2)} 135 135)"/>`).join('') + '</svg>' + its.map((p, i) => { const u = $('.cr-simb use', p); return `<i style="--a:${(360 / n * i).toFixed(2)}"><svg viewBox="0 0 24 24"><use href="${u ? u.getAttribute('href') : '#i-balanca'}"></use></svg></i>`; }).join('') + '</div>';
      pn.before(rd); const gi = rd.firstChild, ar = $$('circle', rd), ic = $$('i', rd);
      const g = liga(pn, () => { const p = pos(pn, its); gi.style.setProperty('--g', (-p.f * 360 / n).toFixed(2) + 'deg'); ar.forEach((a, i) => a.classList.toggle('on', i === p.k)); ic.forEach((a, i) => a.classList.toggle('on', i === p.k)); });
      setTimeout(g, 300); addEventListener('hashchange', () => setTimeout(g, 700));
    }
  }
  /* situações */
  $$('.cr-mesa:not(.cr-mesa2) .hc-lista').forEach(l => {
    const lis = $$(':scope>li', l);
    const g = liga(l, () => { if (!l.offsetWidth || $('.hc-funil.on', l)) return; const vs = lis.filter(x => !x.classList.contains('nv-off')); if (!vs.length) return; const p = pos(l, vs);
      vs.forEach((x, i) => { const d = lim(p.d[i], -1.2, 1.2); x.style.setProperty('--r3', (d * -20).toFixed(1) + 'deg'); x.style.setProperty('--s3', (1 - Math.abs(d) * .1).toFixed(3)); x.style.setProperty('--x3', (d * -22).toFixed(1) + 'px'); x.classList.toggle('meio', i === p.k); }); });
    l.classList.add('nv-dedo'); setTimeout(g, 400); $$('.nv-cam button').forEach(b => b.addEventListener('click', () => setTimeout(g, 60))); addEventListener('hashchange', () => setTimeout(g, 700));
  });
  /* frase, mapa, linhas e moldura */
  const fr = $('.nv-frase'), fi = fr && $('img', fr);
  if (fi) T.push(() => { const r = fr.getBoundingClientRect(); if (!ve(r)) return; const y = (lim((r.top + r.height / 2 - innerHeight / 2) / innerHeight, -1, 1) * -70).toFixed(1); return () => fi.style.setProperty('--y', y + 'px'); });
  const mp = $('.cr-mapa'), mc = mp && $('.mp-cena', mp);
  if (mc) {
let mAnt = -1; T.push(() => { const r = mp.getBoundingClientRect(); if (!ve(r)) return; const y = mc.offsetTop + r.top, m = +suave(lim((innerHeight * .98 - y) / (innerHeight * .5), 0, 1)).toFixed(2); if (m === mAnt) return; mAnt = m; return () => { mc.style.setProperty('--m', m); mc.classList.toggle('nv-pe', m >= 1); }; });
    mc.addEventListener('click', () => { if (!CEL.matches || !mp.classList.contains('toque')) return; const a = $$('.mp-aba', mp), k = a.findIndex(b => b.getAttribute('aria-selected') === 'true'); a[k ? 0 : 1] && a[k ? 0 : 1].click(); });
  }
  const md = $('.nv-mold'); if (md) T.push(() => { const r = md.parentElement.getBoundingClientRect(); if (!ve(r)) return; const d = lim((innerHeight * .8 - r.top) / (r.height * .72), 0, 1).toFixed(2); return () => md.style.setProperty('--d', d); });
  let q = 0; const roda = () => { q = 0; if (CEL.matches) T.map(f => f()).forEach(w => w && w()); }, pede = () => { if (!q) q = requestAnimationFrame(roda); };
  addEventListener('scroll', pede, { passive: true }); addEventListener('resize', pede); addEventListener('hashchange', () => { setTimeout(pede, 60); setTimeout(pede, 800); }); pede(); setTimeout(pede, 500);
})();
