/* layout 31/dez */
(() => {
  'use strict';
  const $ = (s, c = document) => c.querySelector(s), $$ = (s, c = document) => [...c.querySelectorAll(s)];
  /* mosaico: o primeiro quadro grande e os últimos largos para fechar a fileira */
  const mosaico = window.lxMosaico = l => {
    const v = $$(':scope>li', l).filter(x => !x.classList.contains('nv-off')), n = v.length; $$(':scope>li', l).forEach(x => x.classList.remove('lx-g', 'lx-l', 'lx-t'));
    if (n < 3) { l.classList.remove('lx-m'); return; }
    l.classList.add('lx-m'); v[0].classList.add('lx-g');
    const falta = (4 - (n + 3) % 4) % 4; if (falta === 3) v[n - 1].classList.add('lx-t'); else v.slice(n - falta).forEach(x => falta && x.classList.add('lx-l'));
  };
  $$('.cr-mesa .hc-lista').forEach(mosaico);
  /* logo em relevo no lugar da foto repetida */
  const lg = $('.nv-assina>:first-child'); if (lg) $$('.lx-selo').forEach(s => { const c = lg.cloneNode(true); c.removeAttribute('id'); s.append(c); });
  /* portas das áreas */
  $$('.lx-portas').forEach(p => {
    const ps = $$('.lx-p', p), larga = () => innerWidth > 980;
    const abre = k => ps.forEach((x, i) => { x.classList.toggle('on', i === k); $('.lx-abre', x).setAttribute('aria-expanded', String(i === k)); $('.lx-d', x).toggleAttribute('inert', i !== k); });
    ps.forEach((x, i) => $('.lx-abre', x).addEventListener('click', () => abre(!larga() && x.classList.contains('on') ? -1 : i)));
    ps.forEach((x, i) => x.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && larga()) { clearTimeout(p._t); p._t = setTimeout(() => abre(i), 90); } }));
    abre(0); p.classList.add('lx-js');
    new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { p.classList.add('vis'); o.disconnect(); } }), { threshold: .12 }).observe(p);
  });
  /* título da capa: nome de cidade comprido diminui para caber */
  const h1 = $('.cr-capa .cc-h1'), foto = !document.querySelector('.cr-capa .cc-ret img[alt^="Marca"]');
  const cabe = () => { if (!h1 || !h1.offsetParent) return; h1.style.removeProperty('--lxf'); if (innerWidth <= 980) return;
    const w = Math.max(...$$('.ln>span', h1).map(s => s.offsetWidth)), max = innerWidth * (foto ? .5 : .62); if (w > max) h1.style.setProperty('--lxf', (max / w).toFixed(3)); };
  cabe(); document.fonts && document.fonts.ready.then(cabe); addEventListener('resize', cabe); addEventListener('hashchange', () => setTimeout(cabe, 80));
  /* chamada: a foto abre quando chega */
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('lx-vis'); io.unobserve(e.target); } }), { threshold: .15 });
  $$('.nv-final,.cr-ch,.lx-prazo').forEach(e => io.observe(e));
})();
