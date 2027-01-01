(()=>{"use strict";
const D=JSON.parse(document.getElementById('dados').textContent);
const R=matchMedia('(prefers-reduced-motion: reduce)').matches;
const HOV=matchMedia('(hover: hover) and (pointer: fine)').matches;
const doc=document.documentElement,body=document.body;
const DISC=body.classList.contains('mov-discreto');   /* efeitos discretos: sem cortina, sem cursor, sem inércia, sem paralaxe */
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const waL=m=>'https://wa.me/'+D.wa+'?text='+encodeURIComponent(m||D.waPadrao);
if(!R)body.classList.add('fx');
/* ---------- rotas ---------- */
const pgs=$$('section.pg'),porRota={};pgs.forEach(p=>porRota[p.dataset.rota]=p);
const mDesc=$('meta[name="description"]'),mCan=$('link[rel="canonical"]'),mOgT=$('meta[property="og:title"]'),mOgD=$('meta[property="og:description"]'),mOgU=$('meta[property="og:url"]'),ldP=$('#ld-pagina');
let atual=null;const cort=document.createElement('div');cort.className='cortina';cort.setAttribute('aria-hidden','true');
const nomeSite=($('meta[property="og:site_name"]')||{}).content||'';cort.innerHTML='<span>'+nomeSite.replace(/[&<>"]/g,'')+'</span>';body.appendChild(cort);
/* modo "no ar": uma página por arquivo (D.arq = rota -> arquivo); rota de outro arquivo troca de arquivo */
const ARQ=D.arq||null,PAG=doc.dataset.pag||'';
function arqDe(r){let x=r;if(x&&!(x in ARQ)&&D.redir&&D.redir[x]!==undefined)x=Array.isArray(D.redir[x])?D.redir[x][0]:D.redir[x];while(x&&!(x in ARQ))x=x.indexOf('/')>0?x.replace(/\/[^\/]*$/,''):'';return ARQ[x]||ARQ['']}
function rotaDe(){let h=decodeURIComponent(__loc.hash.replace(/^#\/?/,'')).split('?')[0].replace(/\/$/,'');
  if(ARQ){if(!h||h===PAG)return{r:PAG};if(!porRota[h]){const a=document.getElementById(h);if(a&&a.closest('section.pg'))return{r:PAG,ancora:a};location.replace(arqDe(h));return null}}
  if(h&&!porRota[h]&&D.redir&&D.redir[h])h=D.redir[h][0];
  if(h&&!porRota[h]){const a=document.getElementById(h);if(a&&a.closest('section.pg'))return{r:a.closest('section.pg').dataset.rota,ancora:a}}
  if(h&&porRota[h]===undefined&&D.redir&&D.redir[h]!==undefined){const d=D.redir[h],t=Array.isArray(d)?d[0]:d;return{r:porRota[t]!==undefined?t:''}}   /* página que saiu: leva à página certa */
  return{r:porRota[h]!==undefined?h:(h?'404':'')}}
function mostra(){const q=rotaDe();if(!q)return;const {r,ancora}=q;const p=porRota[r]||porRota['404'];if(!p)return;
  if(atual!==p){if(atual&&!R&&!DISC){cort.classList.remove('vai');void cort.offsetWidth;cort.classList.add('vai')}pgs.forEach(x=>{const on=x===p;x.hidden=!on;x.classList.toggle('atual',on)});atual=p;
    const t=p.dataset.title||document.title;document.title=t;if(mOgT)mOgT.content=t;
    if(p.dataset.desc){if(mDesc)mDesc.content=p.dataset.desc;if(mOgD)mOgD.content=p.dataset.desc}
    if(!ARQ){const u=(D.site||'').replace(/\/$/,'')+'/'+(r?'#/'+r:'');if(mCan)mCan.href=u;if(mOgU)mOgU.content=u;
      if(ldP){const l=D.ld&&D.ld[r];ldP.textContent=l?JSON.stringify(l):'{}'}}
    $$('[data-rota-link]').forEach(a=>a.classList.toggle('ativo',a.getAttribute('href')===(ARQ?ARQ[r]:'#/'+r)));
    fecha();window.scrollTo(0,0);requestAnimationFrame(()=>{prepara(p);rolou()});}
  if(ancora)setTimeout(()=>ancora.scrollIntoView({behavior:R?'auto':'smooth',block:'start'}),60)}
addEventListener('hashchange',mostra);
if(ARQ&&!R){ /* troca de arquivo com cortina: cobre ao clicar, descobre ao chegar */
  if(document.referrer.indexOf(location.origin)===0)cort.classList.add('vai');
  document.addEventListener('click',e=>{const a=e.target.closest('a[href]');if(!a||e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||a.target||a.hasAttribute('download'))return;
    const u=new URL(a.href,location.href);if(u.origin!==location.origin||u.pathname===location.pathname||!/(\.html|\/)$/.test(u.pathname))return;
    e.preventDefault();cort.classList.remove('vai');cort.classList.add('cobre');setTimeout(()=>{location.href=u.href},320)});
  addEventListener('pageshow',e=>{if(e.persisted)cort.classList.remove('cobre')})}
/* ---------- menu ---------- */
function fecha(){body.classList.remove('menu-aberto');$$('[data-menu]').forEach(b=>b.setAttribute('aria-expanded','false'))}
$$('[data-menu]').forEach(b=>b.addEventListener('click',()=>{const a=!body.classList.contains('menu-aberto');body.classList.toggle('menu-aberto',a);$$('[data-menu]').forEach(x=>x.setAttribute('aria-expanded',a))}));
addEventListener('keydown',e=>{if(e.key==='Escape')fecha()});
$$('.mn a').forEach(a=>a.addEventListener('click',fecha));
/* sumário que acompanha a leitura */
$$('[data-sum]').forEach(sm=>{const bs=$$('[data-ir]',sm);const io2=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)bs.forEach(b=>{const on=b.dataset.ir===e.target.id;b.classList.toggle('ativo',on);if(on&&sm.scrollWidth>sm.clientWidth)sm.scrollTo({left:b.offsetLeft-20,behavior:R?'auto':'smooth'})})}),{rootMargin:'-25% 0px -65% 0px'});
  bs.forEach(b=>{const a=document.getElementById(b.dataset.ir);if(a)io2.observe(a)})});
$$('[data-ir]').forEach(b=>b.addEventListener('click',e=>{const a=document.getElementById(b.dataset.ir);if(a){e.preventDefault();a.scrollIntoView({behavior:R?'auto':'smooth',block:'start'})}}));
/* ---------- quebra em palavras e letras ---------- */
function quebra(el,letra,linha){if(el.dataset.q)return;el.dataset.q=1;let i=0;
  const walk=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3){const f=document.createDocumentFragment();
      c.textContent.split(/(\s+)/).forEach(w=>{if(!w)return;if(/^\s+$/.test(w)){f.appendChild(document.createTextNode(w));return}
        const o=document.createElement('span');o.className='w';
        if(letra){[...w].forEach(ch=>{const s=document.createElement('span');s.textContent=ch;s.style.setProperty('--i',i++);o.appendChild(s)})}
        else{const s=document.createElement('span');s.textContent=w;s.style.setProperty('--i',i++);o.appendChild(s)}
        f.appendChild(o)});c.replaceWith(f)}else if(c.nodeType===1&&c.tagName!=='BR')walk(c)})};
  const lab=el.textContent.replace(/\s+/g,' ').trim();if(!el.getAttribute('aria-label'))el.setAttribute('aria-label',lab);walk(el);
  $$('.w',el).forEach(w=>w.setAttribute('aria-hidden','true'));
  if(linha){let topo=null,l=-1;$$('.w',el).forEach(w=>{const t=w.offsetTop;if(topo===null||Math.abs(t-topo)>4){l++;topo=t}w.firstChild.style.setProperty('--i',l)})}}
function hl(el){if(el.dataset.q)return;el.dataset.q=1;
  const walk=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3){const f=document.createDocumentFragment();c.textContent.split(/(\s+)/).forEach(w=>{if(!w)return;if(/^\s+$/.test(w)){f.appendChild(document.createTextNode(w));return}const s=document.createElement('span');s.className='hw'+(n.tagName==='EM'?' dest':'');s.textContent=w;f.appendChild(s)});c.replaceWith(f)}else if(c.nodeType===1)walk(c)})};walk(el)}
/* ---------- aparecer ao rolar ---------- */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('vis');io.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px',threshold:.12});
/* o que aparece por recorte tem área zero antes de aparecer: observa sem limite mínimo */
const io0=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('vis');io0.unobserve(e.target)}}),{rootMargin:'0px 0px -6% 0px',threshold:0});
const _perto=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){_perto.unobserve(e.target);const f=e.target._prep;e.target._prep=null;f&&f()}}),{rootMargin:'0px 0px 120% 0px'});
function perto(el,f){el._prep=f;_perto.observe(el)}
function prepara(raiz){
  /* receita do analista de efeitos: seção morta ganha a entrada em sequência dos blocos dela */
  $$('[data-fxa~="mais"]',raiz).forEach(sc=>{const w=sc.querySelector('.wrap')||sc;if(!w.querySelector('[data-rev],[data-stg]'))w.setAttribute('data-stg','')});
  $$('[data-stg]',raiz).forEach(g=>[...g.children].forEach((c,i)=>{c.style.setProperty('--i',i);if(!c.hasAttribute('data-rev'))c.setAttribute('data-rev','')}));
  /* quebrar títulos em palavras pesa: o que está na primeira tela é feito na hora; o resto, quando chega perto da tela */
  const vh=innerHeight*1.15;
  $$('[data-split]',raiz).forEach(el=>{if(R)return;const f=()=>quebra(el,el.dataset.split==='letra',el.dataset.split==='linha');if(el.getBoundingClientRect().top<vh)f();else perto(el,f)});
  $$('[data-hl]',raiz).forEach(el=>{if(R)return;const f=()=>hl(el);if(el.getBoundingClientRect().top<vh)f();else perto(el,f)});
  $$('[data-rev],[data-split]',raiz).forEach(el=>{if(R)el.classList.add('vis');else(el.dataset.rev==='clip'?io0:io).observe(el)});
  $$('[data-car]',raiz).forEach(carrossel);
  $$('[data-hs]',raiz).forEach(horizontal);
}
/* ---------- rolagem: progresso, topo, destaque de palavras, paralaxe, seções com progresso ---------- */
const prog=$('.prog'),topo=$('header.topo');let ultY=0,tic=false;
function rolou(){tic=false;const y=scrollY,H=doc.scrollHeight-innerHeight;
  if(prog)prog.style.transform='scaleX('+(H>0?y/H:0)+')';
  if(topo){topo.classList.toggle('sol',y>40);if(topo.dataset.esconde!==undefined)topo.classList.toggle('some',y>ultY&&y>420&&!body.classList.contains('menu-aberto'))}
  ultY=y;if(R||!atual)return;const vh=innerHeight;
  $$('[data-prog]',atual).forEach(el=>{const b=el.getBoundingClientRect();if(b.bottom<-vh||b.top>vh*2)return;
    const p=Math.min(1,Math.max(0,(vh-b.top)/(vh*.9)));el.style.setProperty('--p',p.toFixed(4));
    const sobra=b.height-vh;const fim=Math.min(1,Math.max(0,-b.top/(sobra>vh*.5?sobra:vh*.55)));el.style.setProperty('--q',fim.toFixed(4))});
  $$('[data-hl]',atual).forEach(el=>{const b=el.getBoundingClientRect();if(b.top>vh||b.bottom<0)return;const ws=$$('.hw',el);
    const p=Math.min(1,Math.max(0,(vh*.85-b.top)/(b.height+vh*.35)));const n=Math.round(p*ws.length);ws.forEach((w,i)=>w.classList.toggle('on',i<n))});
  if(!DISC)$$('[data-px]',atual).forEach(el=>{const b=el.getBoundingClientRect();if(b.bottom<0||b.top>vh)return;const c=(b.top+b.height/2-vh/2);el.style.transform='translate3d(0,'+(c*-(+el.dataset.px)).toFixed(1)+'px,0)'});
  $$('[data-hs]',atual).forEach(hsPasso);
}
addEventListener('scroll',()=>{if(!tic){tic=true;requestAnimationFrame(rolou)}},{passive:true});
addEventListener('resize',()=>{$$('[data-hs]').forEach(horizontal);rolou()});
/* ---------- galeria horizontal presa (computador) / carrossel (celular) ---------- */
function horizontal(s){const pista=$('.hs-pista',s);if(!pista)return;
  if(R||innerWidth<900||innerHeight<520){s.style.height='';pista.style.transform='';s.classList.remove('hs-on');return}
  s.classList.add('hs-on');const extra=pista.scrollWidth-pista.parentElement.clientWidth;s.dataset.extra=extra;s.style.height=(innerHeight+Math.max(0,extra))+'px'}
function hsPasso(s){if(!s.classList.contains('hs-on'))return;const b=s.getBoundingClientRect();const ex=+s.dataset.extra||0;const p=Math.min(1,Math.max(0,-b.top/Math.max(1,b.height-innerHeight)));
  $('.hs-pista',s).style.transform='translate3d('+(-ex*p).toFixed(1)+'px,0,0)';s.style.setProperty('--p',p.toFixed(4))}
function carrossel(c){if(c.dataset.ok)return;c.dataset.ok=1;const pts=c.nextElementSibling&&c.nextElementSibling.classList.contains('car-pts')?c.nextElementSibling:null;if(!pts)return;
  let itens=[],bs=[];const faz=()=>{itens=[...c.children].filter(x=>!x.classList.contains('fn-fora'));pts.innerHTML=itens.map((_,i)=>'<button type="button" aria-label="Ir para o item '+(i+1)+'"></button>').join('');
  bs=[...pts.children];bs.forEach((b,i)=>b.addEventListener('click',()=>c.scrollTo({left:itens[i].offsetLeft-c.offsetLeft,behavior:R?'auto':'smooth'})))};
  const marca=()=>{const x=c.scrollLeft+c.clientWidth/2;let k=0;itens.forEach((it,i)=>{if(it.offsetLeft-c.offsetLeft<=x)k=i});bs.forEach((b,i)=>b.classList.toggle('on',i===k))};
  c._refaz=()=>{faz();c.scrollLeft=0;marca()};faz();c.addEventListener('scroll',marca,{passive:true});marca()}
/* cartão que vira (p-vira): o botão vira o cartão e troca o próprio texto */
$$('[data-vira-bt]').forEach(b=>b.addEventListener('click',()=>{const c=b.closest('.pvr').querySelector('[data-vira]');const on=c.classList.toggle('virado');b.setAttribute('aria-pressed',on);b.querySelector('span').textContent=on?'Ver a foto':b.dataset.t}));
/* ---------- ponteiro: inclinação 3D, ímã, luz que segue, foto que segue ---------- */
if(HOV&&!R){
  if(!DISC)$$('[data-tilt]').forEach(el=>{const f=+el.dataset.tilt||8;el.addEventListener('pointermove',e=>{const b=el.getBoundingClientRect();const x=(e.clientX-b.left)/b.width-.5,y=(e.clientY-b.top)/b.height-.5;el.style.setProperty('--rx',(-y*f).toFixed(2)+'deg');el.style.setProperty('--ry',(x*f).toFixed(2)+'deg')});el.addEventListener('pointerleave',()=>{el.style.setProperty('--rx','0deg');el.style.setProperty('--ry','0deg')})});
  if(!DISC)$$('[data-mag]').forEach(el=>{el.addEventListener('pointermove',e=>{const b=el.getBoundingClientRect();el.style.transform='translate('+((e.clientX-b.left-b.width/2)*.18).toFixed(1)+'px,'+((e.clientY-b.top-b.height/2)*.28).toFixed(1)+'px)'});el.addEventListener('pointerleave',()=>{el.style.transform=''})});
  $$('[data-spot]').forEach(el=>el.addEventListener('pointermove',e=>{const b=el.getBoundingClientRect();el.style.setProperty('--mx',(e.clientX-b.left)+'px');el.style.setProperty('--my',(e.clientY-b.top)+'px')}));
  $$('[data-segue]').forEach(l=>{const fig=$('.segue',l);if(!fig)return;l.addEventListener('pointermove',e=>{const b=l.getBoundingClientRect();fig.style.transform='translate3d('+(e.clientX-b.left)+'px,'+(e.clientY-b.top)+'px,0) translate(-50%,-50%)'});
    $$('[data-img]',l).forEach(it=>it.addEventListener('pointerenter',()=>{const im=$('img',fig);if(im.dataset.cur!==it.dataset.img){im.src=it.dataset.img;im.dataset.cur=it.dataset.img}l.classList.add('segue-on')}));l.addEventListener('pointerleave',()=>l.classList.remove('segue-on'))});
}
/* ---------- base de movimento: rolagem com inércia, cursor, botões ---------- */
if(HOV&&!R&&!DISC){
  /* rolagem com inércia (só roda do mouse; teclado, barra e âncoras seguem normais) */
  let alvo=scrollY,pos=scrollY,anda=false,ultAuto=0;const lim=()=>doc.scrollHeight-innerHeight;
  const passo=()=>{if(!anda)return;pos+=(alvo-pos)*.11;if(Math.abs(alvo-pos)<.6){pos=alvo;anda=false}ultAuto=performance.now();scrollTo(0,pos);if(anda)requestAnimationFrame(passo)};
  const rolavel=n=>{while(n&&n!==body&&n!==doc){if(n.scrollHeight>n.clientHeight+2&&/(auto|scroll)/.test(getComputedStyle(n).overflowY))return true;n=n.parentElement}return false};
  addEventListener('wheel',e=>{if(e.ctrlKey||e.defaultPrevented||body.classList.contains('menu-aberto')||Math.abs(e.deltaX)>Math.abs(e.deltaY)||rolavel(e.target))return;
    e.preventDefault();if(!anda){alvo=pos=scrollY}const d=e.deltaMode===1?e.deltaY*32:e.deltaMode===2?e.deltaY*innerHeight:e.deltaY;
    alvo=Math.max(0,Math.min(lim(),alvo+d));if(!anda){anda=true;requestAnimationFrame(passo)}},{passive:false});
  addEventListener('scroll',()=>{if(anda&&performance.now()-ultAuto>80)anda=false;if(!anda){alvo=pos=scrollY}},{passive:true});
  addEventListener('hashchange',()=>{anda=false});addEventListener('keydown',()=>{anda=false});
  doc.classList.add('inercia');
  /* cursor: ponto e anel que acompanha; cresce nos links; vira "Ver" nas fotos */
  const cur=document.createElement('div');cur.className='cur';cur.setAttribute('aria-hidden','true');cur.innerHTML='<i></i><b></b>';body.appendChild(cur);
  const ci=cur.firstChild,cb=cur.lastChild;let mx=-99,my=-99,ax=-99,ay=-99,vivo=false;
  const anel=()=>{ax+=(mx-ax)*.18;ay+=(my-ay)*.18;cb.style.transform='translate3d('+ax.toFixed(1)+'px,'+ay.toFixed(1)+'px,0)';if(Math.abs(mx-ax)+Math.abs(my-ay)>.3)requestAnimationFrame(anel);else vivo=false};
  addEventListener('pointermove',e=>{if(e.pointerType!=='mouse')return;mx=e.clientX;my=e.clientY;ci.style.transform='translate3d('+mx+'px,'+my+'px,0)';cur.classList.add('on');if(!vivo){vivo=true;requestAnimationFrame(anel)}},{passive:true});
  document.addEventListener('pointerleave',()=>cur.classList.remove('on'));
  document.addEventListener('pointerover',e=>{const a=e.target.closest('a,button,[role=tab],summary,label,select,input,textarea');const foto=a&&a.querySelector('img')&&!a.classList.contains('bt');
    cur.classList.toggle('link',!!a&&!foto);cur.classList.toggle('rot',!!foto);cb.textContent=foto?'Ver':''});
  /* botões: o texto troca rolando para cima */
  $$('.bt').forEach(b=>{[...b.childNodes].forEach(n=>{if(n.nodeType===3&&n.textContent.trim()){const t=n.textContent.trim();const r=document.createElement('span');r.className='bt-r';
    const a=document.createElement('span');a.textContent=t;const c=document.createElement('span');c.textContent=t;c.setAttribute('aria-hidden','true');r.append(a,c);n.replaceWith(r)}})});
}
/* ---------- marquee: pausa ---------- */
$$('[data-mapa]').forEach(m=>{const b=m.querySelector('.om-abrir');if(b)b.addEventListener('click',()=>{const f=document.createElement('iframe');f.src=m.dataset.mapa;f.title=m.dataset.mapaT||'Mapa';f.loading='lazy';f.referrerPolicy='no-referrer-when-downgrade';f.allowFullscreen=true;m.appendChild(f);m.classList.add('aberto')})});
$$('[data-pausa]').forEach(b=>b.addEventListener('click',()=>{const m=b.closest('.marq-box').querySelector('.marq');const p=m.classList.toggle('pausa');b.setAttribute('aria-pressed',p);b.textContent=p?'Continuar':'Pausar'}));
/* ---------- funil: situação, perguntas, mensagem pronta ---------- */
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
$$('[data-funil]').forEach(F=>{const P=$('.fn-painel',F);const modo=F.dataset.funil;let s=null,res=[],k=0;
  const ir=i=>{s=D.sit[i];res=[];k=0;$$('.fn-op',F).forEach(b=>b.setAttribute('aria-pressed',+b.dataset.s===i));F.dataset.passo=2;F.classList.add('fn-ativo');passo();if(innerWidth<900||modo==='lista')P.scrollIntoView({behavior:R?'auto':'smooth',block:'nearest'})};
  const passo=()=>{if(!s)return;const q=s.perguntas[k];
    if(!q){fim();return}
    const hist=res.map((r,i)=>'<div class="fn-res"><span>'+esc(s.perguntas[i].rot||s.perguntas[i].q)+'</span><b>'+esc(r)+'</b></div>').join('');
    P.innerHTML='<div class="fn-topo"><span class="fn-sit">'+esc(s.titulo)+'</span><span class="fn-cont">'+(k+1)+' de '+s.perguntas.length+'</span></div><div class="fn-barra"><i style="width:'+(k/s.perguntas.length*100)+'%"></i></div>'+(modo==='conversa'?hist:'')+
      '<p class="fn-q">'+esc(q.q)+'</p><div class="fn-ops">'+q.op.map((o,i)=>'<button type="button" class="fn-r" data-i="'+i+'">'+esc(o)+'</button>').join('')+'</div>'+(k?'<button type="button" class="fn-volta">Voltar</button>':'');
    $$('.fn-r',P).forEach(b=>b.addEventListener('click',()=>{res[k]=q.op[+b.dataset.i];k++;passo()}));const v=$('.fn-volta',P);if(v)v.addEventListener('click',()=>{k--;res.length=k;passo()});P.classList.remove('fn-entra');void P.offsetWidth;P.classList.add('fn-entra')};
  const fim=()=>{F.dataset.passo=3;const r=s.resultado||{};const linhas=s.perguntas.map((q,i)=>(q.rot||q.q)+': '+res[i]);
    const msg=(s.whatsapp||D.waPadrao)+'\n\nSituação: '+s.titulo+'\n'+linhas.join('\n');
    P.innerHTML='<div class="fn-topo"><span class="fn-sit">'+esc(s.titulo)+'</span><span class="fn-cont">Pronto</span></div><div class="fn-barra"><i style="width:100%"></i></div>'+
      '<h3 class="fn-h">'+esc(r.titulo||'O que fazer agora')+'</h3>'+(r.passos&&r.passos.length?'<ol class="fn-passos">'+r.passos.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ol>':'')+
      (r.documentos&&r.documentos.length?'<p class="fn-dt">Documentos para separar</p><ul class="fn-docs">'+r.documentos.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>':'')+
      (r.prazo?'<p class="fn-prazo">'+esc(r.prazo)+'</p>':'')+
      '<div class="bts"><a class="bt" target="_blank" rel="noopener" href="'+waL(msg)+'">'+D.icoWa+'Enviar no WhatsApp</a>'+(r.rota&&porRota[r.rota]!==undefined?'<a class="bt bt-l" href="#/'+esc(r.rota)+'">Ver a página</a>':'')+'</div><button type="button" class="fn-volta">Recomeçar</button>';
    $('.fn-volta',P).addEventListener('click',()=>{k=0;res=[];F.dataset.passo=2;passo()});P.classList.remove('fn-entra');void P.offsetWidth;P.classList.add('fn-entra')};
  $$('.fn-op',F).forEach(b=>b.addEventListener('click',()=>ir(+b.dataset.s)));
});
/* ---------- números que contam ao aparecer (fatos da lei, números do escritório) ---------- */
if(!R){const ioC=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;ioC.unobserve(e.target);const el=e.target,fim=+el.dataset.conta;if(!fim||el.hasAttribute('data-ano'))return;/* ano não conta: no meio da contagem mostrava um ano errado */const ini=el.hasAttribute('data-ano')?fim-28:0,t0=performance.now(),dur=1300;
  const f=t=>{const p=Math.min(1,(t-t0)/dur),q=1-Math.pow(1-p,3);el.textContent=Math.round(ini+(fim-ini)*q);if(p<1)requestAnimationFrame(f)};requestAnimationFrame(f)}),{threshold:.6});
  $$('[data-conta]').forEach(e=>ioC.observe(e))}
/* ---------- documentos: marcar o que já tem ---------- */
$$('[data-docs]').forEach(B=>{const it=$$('.doc-i',B),a=$('.doc-wa',B),c=$('.doc-c',B);const tema=B.dataset.docs;
  const at=()=>{const tem=it.filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.t),falta=it.filter(b=>b.getAttribute('aria-pressed')!=='true').map(b=>b.dataset.t);
    if(c)c.textContent=tem.length?tem.length+' de '+it.length+' separados':'Nenhum documento marcado';
    a.href=waL(D.waPadrao+'\n\nAssunto: '+tema+(tem.length?'\nJá tenho: '+tem.join(', '):'')+(falta.length?'\nAinda falta: '+falta.join(', '):''))};
  it.forEach(b=>b.addEventListener('click',()=>{b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true');at()}));at()});
/* ---------- montar a mensagem (contato) ---------- */
$$('[data-mont]').forEach(f=>{const a=$('.mont-wa',f),pv=$('.mont-pv',f);const at=()=>{const v=n=>{const e=f.elements[n];return e?e.value.trim():''};
    let m=D.waPadrao;if(v('assunto'))m+='\n\nAssunto: '+v('assunto');if(v('onde'))m+='\nAtendimento: '+v('onde');if(v('hora'))m+='\nMelhor horário: '+v('hora');if(v('caso'))m+='\n\n'+v('caso');
    a.href=waL(m);if(pv)pv.textContent=m};f.addEventListener('input',at);f.addEventListener('change',at);f.addEventListener('submit',e=>{e.preventDefault();a.click()});at()});
/* ---------- abas ---------- */
$$('[data-abas]').forEach(A=>{const bs=$$('[role=tab]',A),ps=$$('[role=tabpanel]',A);const v=i=>{bs.forEach((b,j)=>{b.setAttribute('aria-selected',j===i);b.tabIndex=j===i?0:-1});ps.forEach((p,j)=>p.hidden=j!==i)};
  bs.forEach((b,i)=>{b.addEventListener('click',()=>v(i));b.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowDown'){e.preventDefault();bs[(i+1)%bs.length].focus();v((i+1)%bs.length)}if(e.key==='ArrowLeft'||e.key==='ArrowUp'){e.preventDefault();bs[(i-1+bs.length)%bs.length].focus();v((i-1+bs.length)%bs.length)}})});v(0)});
/* ---------- etapas: a ativa conforme a rolagem ---------- */
const ioE=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const g=e.target.closest('[data-etapas]');$$('[data-e]',g).forEach(x=>x.classList.toggle('on',x===e.target));const n=$('.et-n',g);if(n)n.textContent=e.target.dataset.e;if(e.target.dataset.k!==undefined)g.dataset.at=e.target.dataset.k}}),{rootMargin:'-45% 0px -45% 0px'});
$$('[data-etapas] [data-e]').forEach(x=>ioE.observe(x));
/* ---------- abas por área nas situações ---------- */
$$('.fn-abas').forEach(ab=>{const g=$('.fn-grade',ab.closest('section'));ab.addEventListener('click',e=>{const b=e.target.closest('.fn-aba');if(!b)return;$$('.fn-aba',ab).forEach(x=>x.setAttribute('aria-pressed',x===b));const a=b.dataset.aba;$$('.fn-op',g).forEach(o=>o.classList.toggle('fn-fora',!!a&&o.dataset.area!==a&&o.dataset.area!=='atendimento'));if(g&&g._refaz)g._refaz()})});
/* ---------- aberto agora: pelo horário do cliente, no fuso de Brasília ---------- */
$$('.cp-st[data-hor]').forEach(el=>{let H;try{H=JSON.parse(el.dataset.hor)}catch(e){return}
  const sp=new Date(new Date().toLocaleString('en-US',{timeZone:'America/Sao_Paulo'}));const dw=sp.getDay(),mn=sp.getHours()*60+sp.getMinutes();
  const jan=d=>H.x&&H.x[d]?H.x[d]:(H.d.indexOf(d)>-1?[H.i,H.f]:null);const hh=m=>Math.floor(m/60)+'h'+(m%60?String(m%60).padStart(2,'0'):'');
  const N=['domingo','segunda','terça','quarta','quinta','sexta','sábado'];const w=jan(dw);let t='',on=false;
  if(w&&mn>=w[0]&&mn<w[1]){if(H.a&&mn>=H.a[0]&&mn<H.a[1])t='Pausa para o almoço · volta às '+hh(H.a[1]);else{on=true;t='Aberto agora · até as '+hh(w[1])}}
  else for(let k=0;k<8;k++){const d=(dw+k)%7,j=jan(d);if(j&&(k>0||mn<j[0])){t='Fechado agora · abre '+(k===0?'hoje':k===1?'amanhã':N[d])+' às '+hh(j[0]);break}}
  if(t){$('span',el).textContent=t;el.classList.toggle('aberto',on)}});
/* ---------- cliques medidos: viram eventos no Google Analytics 4 (WhatsApp, telefone, e-mail, mapa, avaliações, situação escolhida) ---------- */
(()=>{const pg=()=>__loc.hash.replace(/^#\/?/,'')||location.pathname.replace(/^\/|\.html$/g,'')||'inicio';
  const ev=(n,p)=>{try{window.dataLayer=window.dataLayer||[];(function(){window.dataLayer.push(arguments)})('event',n,Object.assign({pagina:pg()},p||{}))}catch(e){}};
  document.addEventListener('click',e=>{const a=e.target.closest('a,button');if(!a)return;const h=a.getAttribute('href')||'';const sec=a.closest('section,header,footer');
    const local=sec?((sec.className||'').split(' ').find(c=>/^(capa|s-|a-|e-|p-|o-|ch-|rodape|topo|pcab|bk)/.test(c))||sec.tagName.toLowerCase()):(a.className||'').split(' ')[0];
    if(a.dataset.ev)ev(a.dataset.ev,{local});else if(/wa\.me|api\.whatsapp/.test(h))ev('clique_whatsapp',{local});else if(h.slice(0,4)==='te'+'l:')ev('clique_telefone',{local});
    else if(h.slice(0,7)==='mail'+'to:')ev('clique_email',{local});else if(/google\.[a-z.]+\/maps|maps\.google|waze\.com/.test(h)||a.classList.contains('om-abrir'))ev('clique_mapa',{local});
    else if(a.classList.contains('fn-op'))ev('situacao_escolhida',{situacao:((a.querySelector('.fn-t')||a).textContent||'').trim().slice(0,90),local})},true)})();
/* ---------- celular: perguntas mostram 5 e abrem o resto; texto longo abre com "Continuar lendo" ---------- */
$$('.fq-lista').forEach(l=>{const q=l.querySelectorAll(':scope>.fq');const b=l.parentElement.querySelector('.fq-mais-bt');if(q.length>5&&b){l.classList.add('fq-corta');b.textContent='Ver mais '+(q.length-5)+(q.length-5>1?' perguntas':' pergunta');b.addEventListener('click',()=>{l.classList.remove('fq-corta');b.remove()})}else if(b)b.remove()});
$$('ul.fm-lista').forEach(u=>{if(u.closest('.pr-form'))return;const li=u.querySelectorAll(':scope>li');if(li.length<4)return;u.classList.add('fm-corta');const b=document.createElement('button');b.type='button';b.className='pf-mais fm-mais';b.textContent='Ver toda a formação (+'+(li.length-2)+')';u.after(b);b.addEventListener('click',()=>{u.classList.remove('fm-corta');b.remove()})});
$$('.pr-form').forEach(f=>{const li=f.querySelectorAll('li');if(li.length<4)return;f.classList.add('pf-corta');const b=document.createElement('button');b.type='button';b.className='pf-mais';b.textContent='Ver toda a formação (+'+(li.length-2)+')';f.appendChild(b);b.addEventListener('click',()=>{f.classList.remove('pf-corta');b.remove()})});
if(matchMedia('(max-width:860px)').matches)$$('article.texto, .pf-corpo .texto, .bk .texto').forEach(t=>{const n=(t.innerText||t.textContent||'').trim().split(/\s+/).length;if(n<150)return;t.classList.add('tx-corta');const b=document.createElement('button');b.type='button';b.className='bt bt-l tx-mais';b.textContent='Continuar lendo';t.after(b);const abre=()=>{t.classList.remove('tx-corta');b.remove()};b.addEventListener('click',abre);const pg=t.closest('section.pg');if(pg)pg.addEventListener('click',e=>{if(e.target.closest('.pf-sum a,.pa-sum a,[href^="#cap"],[data-cap]'))abre()},true)});
/* ---------- início ---------- */
mostra();rolou();
requestAnimationFrame(()=>body.classList.add('pronto'));
})();

(()=>{
const FX={R:matchMedia('(prefers-reduced-motion: reduce)').matches,HOV:matchMedia('(hover: hover) and (pointer: fine)').matches,
  $$:(s,r=document)=>[...r.querySelectorAll(s)],
  CARTOES:'.cartao,.ec-it,.bk-as,.om-card,.pf-card,.ar-it',
  /* segue o ponteiro dentro de um elemento, um quadro por vez */
  segue(el,cb){let t=0,ev=null;el.addEventListener('pointermove',e=>{ev=e;if(!t){t=requestAnimationFrame(()=>{t=0;const b=el.getBoundingClientRect();cb(ev.clientX-b.left,ev.clientY-b.top,b)})}},{passive:true})},
  poe(el,cls,tag){if(el.querySelector(':scope>.'+cls))return;const i=document.createElement(tag||'i');i.className=cls;i.setAttribute('aria-hidden','true');el.appendChild(i);return i}};


/* camada de fundo nas faixas de cor (capa, faixas na cor da logo, partes com fundo 2, chamada); o efeito escolhido desenha nela */
(()=>{const sel='.capa,section.faixa-m,section.sec.alt,section.ch-gigante,section.ch-iris,header.pcab.h-lado';
  FX.$$(sel).forEach(s=>{if(s.querySelector(':scope>.fx-fundo'))return;s.classList.add('fx-com-fundo');const f=document.createElement('div');f.className='fx-fundo';f.setAttribute('aria-hidden','true');
    if(document.body.classList.contains('fx-fd-aurora'))f.innerHTML='<i></i><i></i><i></i>';s.prepend(f);
    if(FX.HOV&&!FX.R)FX.segue(s,(x,y)=>{f.style.setProperty('--fx',x+'px');f.style.setProperty('--fy',y+'px')})});
  /* a aurora só se mexe com a parte na tela (não gasta o processador fora dela) */
  if(document.body.classList.contains('fx-fd-aurora')){const io=new IntersectionObserver(es=>es.forEach(e=>e.target.querySelectorAll('i').forEach(i=>i.style.animationPlayState=e.isIntersecting?'running':'paused')));
    FX.$$('.fx-fundo').forEach(f=>{f.querySelectorAll('i').forEach(i=>{i.style.animationPlayState='paused'});io.observe(f)})}})();


(()=>{if(FX.R)return;const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const em=e.target;setTimeout(()=>em.classList.add('fx-brilha'),1500);io.unobserve(em)}}),{threshold:.6});
  FX.$$('h1 em,h2 em').forEach(em=>io.observe(em))})();


/* na troca de página, o começo da página nova entra subindo (na primeira abertura não, para a página abrir na hora) */
addEventListener('hashchange',()=>document.body.classList.add('fx-troca'),{once:true});
})();