/* cores e páginas 31/dez */
(() => {
  'use strict';
  const $$ = (s, c = document) => [...c.querySelectorAll(s)], RM = matchMedia('(prefers-reduced-motion:reduce)').matches;
  /* tons que mudam ao rolar */
  const T = '.tom-azul,.tom-creme,.cr-mapa,.cr-docs,.lx-areas';
  if (RM) $$(T).forEach(e => e.classList.add('on'));
  else { const io = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('on', e.isIntersecting || e.boundingClientRect.top < 0)), { rootMargin: '0px 0px -28% 0px' }); $$(T).forEach(e => io.observe(e)); }
  /* foto chega em dourado e ganha cor */
  if (!RM) {
    const F = '.lx-chf,.cx-docs img,.cx-lg img,.cx-et img,.cx-ar img,.cx-topo .cx-f,.es-fundo img';
    const io = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return; const i = e.target; io.unobserve(i); const v = () => { i.classList.add('fc-in'); i.classList.remove('fc'); }; i.complete ? v() : (i.addEventListener('load', v, { once: true }), setTimeout(v, 2500)); }), { threshold: .2 });
    $$(F).filter(i => i.closest('.pg')).forEach(i => { i.classList.add('fc'); io.observe(i); });
  }
  /* situações */
  $$('[data-cx]').forEach(g => { const is = $$('.cx-i', g); is.forEach(i => i.querySelector('button').addEventListener('click', () => { const era = i.classList.contains('on') && innerWidth <= 980; is.forEach(x => { const l = x === i && !era; x.classList.toggle('on', l); x.querySelector('button').setAttribute('aria-expanded', String(l)); }); })); });
  /* documentos: filtro e abrir pelo link */
  $$('.cx-df button').forEach(b => b.addEventListener('click', () => { $$('.cx-df button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); $$('.cx-dgr').forEach(g => g.hidden = !!b.dataset.f && g.dataset.a !== b.dataset.f); }));
  document.addEventListener('click', e => { const a = e.target.closest('a[data-ancora^="doc-"]'); if (!a) return; $$('.cx-dgr').forEach(g => g.hidden = false); $$('.cx-doc[open]').forEach(d => d.open = false); const d = document.getElementById(a.dataset.ancora); if (d && d.tagName === 'DETAILS') d.open = true; }, true);
})();
