/* BIBLIOTECA DE EFEITOS - parte em JavaScript (um trecho por efeito, entre @id e @fim). Roda depois do motor.
   Ideias do 21st.dev (referencias/efeitos.md) refeitas do zero; nada de código de fora. */

/*@fx-base*/
const FX={R:matchMedia('(prefers-reduced-motion: reduce)').matches,HOV:matchMedia('(hover: hover) and (pointer: fine)').matches,
  $$:(s,r=document)=>[...r.querySelectorAll(s)],
  CARTOES:'.cartao,.ec-it,.bk-as,.om-card,.pf-card,.ar-it',
  /* segue o ponteiro dentro de um elemento, um quadro por vez */
  segue(el,cb){let t=0,ev=null;el.addEventListener('pointermove',e=>{ev=e;if(!t){t=requestAnimationFrame(()=>{t=0;const b=el.getBoundingClientRect();cb(ev.clientX-b.left,ev.clientY-b.top,b)})}},{passive:true})},
  poe(el,cls,tag){if(el.querySelector(':scope>.'+cls))return;const i=document.createElement(tag||'i');i.className=cls;i.setAttribute('aria-hidden','true');el.appendChild(i);return i}};
/*@fim*/

/*@fx-tit-brilho*/
(()=>{if(FX.R)return;const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const em=e.target;setTimeout(()=>em.classList.add('fx-brilha'),1500);io.unobserve(em)}}),{threshold:.6});
  FX.$$('h1 em,h2 em').forEach(em=>io.observe(em))})();
/*@fim*/

/*@fx-q-luz*/
(()=>{if(!FX.HOV||FX.R)return;FX.$$(FX.CARTOES).forEach(c=>{if(getComputedStyle(c).position==='static')c.style.position='relative';c.classList.add('fx-tem-luz');FX.poe(c,'fx-luz');
  FX.segue(c,(x,y)=>{c.style.setProperty('--mx',x+'px');c.style.setProperty('--my',y+'px')})})})();
/*@fim*/

/*@fx-q-borda*/
(()=>{if(FX.R)return;FX.$$(FX.CARTOES).forEach(c=>{if(getComputedStyle(c).position==='static')c.style.position='relative';c.classList.add('fx-tem-borda');FX.poe(c,'fx-borda')})})();
/*@fim*/

/*@fx-q-incl*/
(()=>{if(!FX.HOV||FX.R)return;FX.$$(FX.CARTOES).forEach(c=>{if(c.closest('[data-car]')&&innerWidth<861)return;if(getComputedStyle(c).position==='static')c.style.position='relative';
  c.classList.add('fx-tem-incl');FX.poe(c,'fx-reflexo');
  if(c.parentElement)c.parentElement.style.perspective='1100px';
  /* gira em volta de um eixo que acompanha o ponteiro (propriedade rotate: não briga com a entrada ao rolar) */
  FX.segue(c,(x,y,b)=>{const px=x/b.width-.5,py=y/b.height-.5,m=Math.hypot(px,py)||1e-4;c.classList.add('fx-mexe');c.style.setProperty('--ax',(-py/m).toFixed(3));c.style.setProperty('--ay',(px/m).toFixed(3));c.style.setProperty('--ang',(m*14).toFixed(2)+'deg');c.style.setProperty('--mx',x+'px');c.style.setProperty('--my',y+'px')});
  c.addEventListener('pointerleave',()=>{c.classList.remove('fx-mexe');c.style.setProperty('--ang','0deg')})})})();
/*@fim*/

/*@fx-bt-luz*/
(()=>{if(!FX.HOV||FX.R)return;FX.$$('.bt').forEach(b=>FX.segue(b,(x,y)=>{b.style.setProperty('--bx',x+'px');b.style.setProperty('--by',y+'px')}))})();
/*@fim*/

/*@fx-bt-feixe*/
(()=>{FX.$$('.capa .bt:not(.bt-l):not(.bt-t),section.ch-foto .bt:not(.bt-l),section.ch-gigante .bt:not(.bt-l),section.ch-iris .bt:not(.bt-l),.rd-marca .bt:not(.bt-l)').forEach(b=>{b.style.overflow='visible';FX.poe(b,'fx-feixe')})})();
/*@fim*/

/*@fx-fundo*/
/* camada de fundo nas faixas de cor (capa, faixas na cor da logo, partes com fundo 2, chamada); o efeito escolhido desenha nela */
(()=>{const sel='.capa,section.faixa-m,section.sec.alt,section.ch-gigante,section.ch-iris,header.pcab.h-lado';
  FX.$$(sel).forEach(s=>{if(s.querySelector(':scope>.fx-fundo'))return;s.classList.add('fx-com-fundo');const f=document.createElement('div');f.className='fx-fundo';f.setAttribute('aria-hidden','true');
    if(document.body.classList.contains('fx-fd-aurora'))f.innerHTML='<i></i><i></i><i></i>';s.prepend(f);
    if(FX.HOV&&!FX.R)FX.segue(s,(x,y)=>{f.style.setProperty('--fx',x+'px');f.style.setProperty('--fy',y+'px')})});
  /* a aurora só se mexe com a parte na tela (não gasta o processador fora dela) */
  if(document.body.classList.contains('fx-fd-aurora')){const io=new IntersectionObserver(es=>es.forEach(e=>e.target.querySelectorAll('i').forEach(i=>i.style.animationPlayState=e.isIntersecting?'running':'paused')));
    FX.$$('.fx-fundo').forEach(f=>{f.querySelectorAll('i').forEach(i=>{i.style.animationPlayState='paused'});io.observe(f)})}})();
/*@fim*/

/*@fx-tx-acende*/
/* as frases de abertura das partes acendem palavra por palavra ao rolar (o motor já sabe acender o que tem data-hl) */
(()=>{if(FX.R)return;FX.$$('section.sec .cab>p.lead,section.sec .cab>p.mudo,.pr-txt>p.mudo:first-of-type').forEach(p=>{if(!p.closest('[data-hl]')&&p.textContent.length>60)p.setAttribute('data-hl','')})})();
/*@fim*/

/*@fx-pg-entra*/
/* na troca de página, o começo da página nova entra subindo (na primeira abertura não, para a página abrir na hora) */
addEventListener('hashchange',()=>document.body.classList.add('fx-troca'),{once:true});
/*@fim*/

/*@fx-pg-leitura*/
/* fio de leitura das páginas internas (na página inicial fica zerado) */
(()=>{const b=document.createElement('i');b.className='fx-lei';b.setAttribute('aria-hidden','true');document.body.appendChild(b);let t=0;
const f=()=>{t=0;const pg=document.querySelector('section.pg:not([hidden])'),home=!pg||!pg.dataset.rota,h=document.documentElement.scrollHeight-innerHeight;b.style.transform='scaleX('+(home||h<=0?0:Math.min(1,Math.max(0,scrollY/h)))+')'};
addEventListener('scroll',()=>{if(!t)t=requestAnimationFrame(f)},{passive:true});addEventListener('hashchange',()=>setTimeout(f,80));f()})();
/*@fim*/
