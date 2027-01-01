(()=>{const $$=(s,c=document)=>[...c.querySelectorAll(s)];
requestAnimationFrame(()=>requestAnimationFrame(()=>document.documentElement.classList.remove('mel-esp')));
/* capa no celular: título de ponta a ponta e tela cheia; as áreas saem das portas da própria página */
const tx=document.querySelector('.nv-ato .cc-txt'),cp=document.querySelector('.nv-ato .cr-capa');
if(tx&&cp){const h1=tx.querySelector('.cc-h1'),ac=tx.querySelector('.acoes'),foto=!cp.querySelector('.cc-ret img[alt^="Marca"]');
const po=$$('.lx-portas .lx-p').slice(0,4).map(p=>[p.querySelector('.lx-abre'),p.querySelector('a.btn-ouro')]).filter(x=>x[0]&&x[1]);
if(po.length>1){const n=document.createElement('nav');n.className='cc-ar';n.setAttribute('aria-label','Áreas de atuação');po.forEach(([t,a])=>{const l=document.createElement('a');l.href=a.getAttribute('href');l.append(t.textContent.trim().replace(/^Direito\s+(d[oae]\s+)?/,''));l.insertAdjacentHTML('beforeend','<svg aria-hidden="true"><use href="#i-seta"></use></svg>');n.append(l)});ac.after(n)}
const ls=$$('.ln',h1),sb=tx.querySelector('.cc-sub'),nav=tx.querySelector('.cc-ar');
/* retrato: rosto inteiro entre os botões e a barra, e do tamanho certo quando a capa vira o quadro "Quem atende" */
const enq=()=>{const f=cp.querySelector('.cc-ret'),i=f&&f.querySelector('img'),q=document.querySelector('.nv-qf'),r=q&&q.querySelector('.cr-ret'),a=tx.offsetTop+sb.offsetTop+sb.offsetHeight+10;cp.style.setProperty('--rt',a+'px');
if(!foto||!i||!i.dataset.rosto||!f.offsetHeight)return;const [x,y,h]=i.dataset.rosto.split(',').map(Number),F=f.offsetHeight,G=F*i.naturalWidth/i.naturalHeight,L=innerWidth,bar=document.querySelector('.barra'),B=innerHeight-(bar?bar.offsetHeight+16:80);
const t=(y-.7*h)*F,q2=(y+.6*h)*F,S=Math.min((B-a)/(q2-t),L*.66/(h*F)),v={ss:S,xs:L/2-f.offsetLeft-x*G*S,ys:a-S*t};
f.classList.add('enq');if(r)r.classList.add('enq');const bw=q.offsetWidth,bh=q.offsetHeight,E=Math.max(.94*bh/(.84*F-t),1);v.se=E;v.xe=q.getBoundingClientRect().left+bw/2-f.offsetLeft-x*G*E;v.ye=.08*bh-10-E*t;
f.classList.add('enq');for(const k in v)f.style.setProperty('--'+k,v[k].toFixed(k[0]==='s'?4:1)+(k[0]==='s'?'':'px'));
const Rr=document.getElementById('cr-ret-b'),d=(Rr&&Rr.dataset.rosto||i.dataset.rosto).split(',').map(Number);if(r){const R=r.offsetHeight||F,g=r.offsetWidth||G,t2=(d[1]-.7*d[2])*R,e=E*(h*F)/(d[2]*R);r.classList.add('enq');r.style.setProperty('--se',e.toFixed(4));r.style.setProperty('--xe',(bw/2-d[0]*g*e).toFixed(1)+'px');r.style.setProperty('--ye',(.08*bh-10-e*t2).toFixed(1)+'px')}};
const m=()=>{if(innerWidth>760||!tx.offsetHeight)return;const L=tx.clientWidth-2*parseFloat(getComputedStyle(tx).paddingLeft);h1.classList.add('uma');tx.classList.remove('aperta');if(nav)nav.style.display='';h1.style.setProperty('--fh','30px');
const w=Math.max(...ls.map(e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().width}),1);let f=Math.min(foto?52:66,30*L/w*.985);if(f<31){h1.classList.remove('uma');f=34}h1.style.setProperty('--fh',f+'px');
if(!foto){const cabe=()=>tx.scrollHeight<=tx.clientHeight+1;if(!cabe())tx.classList.add('aperta');const f0=f;let g=0;while(!cabe()&&f>30&&g++<40){f-=1;h1.style.setProperty('--fh',f+'px')}if(!cabe()&&nav){nav.style.display='none';h1.style.setProperty('--fh',f0+'px')}}
enq()};m();addEventListener('resize',m);document.fonts&&document.fonts.ready.then(m);setTimeout(m,700)}
/* fotos emolduradas: o rosto nunca corta, em qualquer tamanho de quadro */
const fr=()=>$$('img[data-rosto]').forEach(i=>{const s=getComputedStyle(i);if(!i.offsetHeight||s.objectFit!=='cover'||!i.naturalWidth)return;const [,y,h]=i.dataset.rosto.split(',').map(Number),B=i.offsetHeight,H=Math.max(B,i.offsetWidth*i.naturalHeight/i.naturalWidth);if(H-B<2)return;const p=((y-.82*h)*H-.07*B)/(H-B),z=((y+.7*h)*H-.98*B)/(H-B);i.style.objectPosition='50% '+(100*Math.max(0,Math.min(1,Math.max(p,Math.min(z,p+.3))))).toFixed(1)+'%'});
fr();addEventListener('load',fr);addEventListener('resize',fr);addEventListener('hashchange',()=>setTimeout(fr,500));
/* documentos no celular: abre num assunto só */
const f=$$('.cx-df button'),g=$$('.cx-dgr');
const so=a=>{f.forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.f===a)));g.forEach(x=>x.hidden=x.dataset.a!==a)};
if(f.length>1&&innerWidth<=760){so(f[1].dataset.f);document.addEventListener('click',e=>{const a=e.target.closest('a[data-ancora^="doc-"]');if(!a)return;const d=document.getElementById(a.dataset.ancora),z=d&&d.closest('.cx-dgr');if(z)so(z.dataset.a)},true)}
})();
