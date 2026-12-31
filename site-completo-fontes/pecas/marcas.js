/*@mk-base*/
const MK=(()=>{const R=matchMedia('(prefers-reduced-motion: reduce)').matches,HOV=matchMedia('(hover: hover) and (pointer: fine)').matches;
 /* laço que só roda com a capa na tela e a aba aberta */
 /* no celular: metade dos quadros e pausa enquanto a pessoa rola, para a rolagem ficar lisa */
 let rolou=0;if(!HOV)addEventListener('scroll',()=>{rolou=performance.now()},{passive:true});
 function laco(el,fn){let vis=true,anda=false,n=0;const t0=performance.now();
   const vai=()=>{if(!anda&&vis&&!document.hidden){anda=true;requestAnimationFrame(f)}};
   function f(t){if(!vis||document.hidden){anda=false;return}n++;if(HOV||(n%2===0&&t-rolou>140))fn((t-t0)/1000);requestAnimationFrame(f)}
   new IntersectionObserver(es=>{vis=es[0].isIntersecting;vai()}).observe(el);document.addEventListener('visibilitychange',vai);vai()}
 /* ponteiro em coordenadas 0..1 da área, suavizado */
 function ponteiro(el){const p={x:.62,y:.5,tx:.62,ty:.5,on:0,ton:0,v:0};
   const mv=(cx,cy)=>{const b=el.getBoundingClientRect();p.tx=(cx-b.left)/b.width;p.ty=(cy-b.top)/b.height;p.ton=1};
   el.addEventListener('pointermove',e=>mv(e.clientX,e.clientY),{passive:true});
   el.addEventListener('pointerdown',e=>mv(e.clientX,e.clientY),{passive:true});
   el.addEventListener('pointerleave',()=>{p.ton=0},{passive:true});
   p.passo=(k=.1)=>{const ox=p.x,oy=p.y;p.x+=(p.tx-p.x)*k;p.y+=(p.ty-p.y)*k;p.on+=(p.ton-p.on)*.06;p.v=p.v*.88+Math.hypot(p.x-ox,p.y-oy)*6};return p}
 function gl(cv,fs){let g;try{g=cv.getContext('webgl',{alpha:true,antialias:false,premultipliedAlpha:true,powerPreference:'low-power'})}catch(e){}if(!g)return null;
   const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw new Error(g.getShaderInfoLog(o));return o};
   const pr=g.createProgram();
   try{g.attachShader(pr,sh(g.VERTEX_SHADER,'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}'));g.attachShader(pr,sh(g.FRAGMENT_SHADER,fs));g.linkProgram(pr);if(!g.getProgramParameter(pr,g.LINK_STATUS))return null}catch(e){return null}
   g.useProgram(pr);const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),g.STATIC_DRAW);
   const a=g.getAttribLocation(pr,'p');g.enableVertexAttribArray(a);g.vertexAttribPointer(a,2,g.FLOAT,false,0,0);const U={};
   return{g,u:n=>U[n]||(U[n]=g.getUniformLocation(pr,n)),draw(){g.viewport(0,0,cv.width,cv.height);g.drawArrays(g.TRIANGLE_STRIP,0,4)}}}
 function tam(cv,esc){const d=Math.min(devicePixelRatio||1,1.5)*esc;const w=Math.max(2,Math.round(cv.clientWidth*d)),h=Math.max(2,Math.round(cv.clientHeight*d));if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}return d}
 function cor(n){const c=getComputedStyle(document.documentElement).getPropertyValue(n).trim();const m=c.match(/^#([0-9a-f]{6})$/i);if(!m)return[.85,.74,.5];const x=parseInt(m[1],16);return[(x>>16&255)/255,(x>>8&255)/255,(x&255)/255]}
 return{R,HOV,laco,ponteiro,gl,tam,cor}})();
/*@fim*/

/*@mk-manchas*/
/* manchas de luz na cor da logo que seguem o mouse (ideia: capacete e manchas do site do Lando Norris) */
(()=>{const cv=document.querySelector('.mk-manchas');if(!cv||MK.R)return;const area=cv.closest('section');
 const W=MK.gl(cv,`precision mediump float;varying vec2 v;uniform float t,ar,on;uniform vec2 m;uniform vec3 c;
  float bola(vec2 p,vec2 o,float r){vec2 d=p-o;d.x*=ar;return r*r/(dot(d,d)+.0004);}
  void main(){vec2 p=v;float f=bola(p,m,.13+.05*on);
   for(int i=0;i<5;i++){float k=float(i);vec2 o=vec2(.56+.34*sin(t*.11*(1.+k*.37)+k*1.9),.5+.33*cos(t*.09*(1.+k*.29)+k*2.4));o=mix(o,m,.22*on);f+=bola(p,o,.075+.025*sin(t*.45+k*1.3));}
   float a=smoothstep(.97,1.03,f);float n=smoothstep(1.15,2.8,f);vec3 col=mix(c,min(c*1.2+.08,1.),n);gl_FragColor=vec4(col*a,a);}`);
 if(!W){cv.remove();return}const c=MK.cor('--ac'),p=MK.ponteiro(area);cv.classList.add('ok');
 MK.laco(area,t=>{MK.tam(cv,MK.HOV?.8:.5);p.passo(.075);let mx=p.x,my=1-p.y;
   if(p.on<.5){mx=mx*p.on*2+(.62+.22*Math.sin(t*.31))*(1-p.on*2);my=my*p.on*2+(.48+.2*Math.cos(t*.23))*(1-p.on*2)}
   const g=W.g;g.uniform1f(W.u('t'),t);g.uniform1f(W.u('ar'),cv.width/cv.height);g.uniform1f(W.u('on'),p.on);g.uniform2f(W.u('m'),mx,my);g.uniform3f(W.u('c'),c[0],c[1],c[2]);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);W.draw()})})();
/*@fim*/

/*@mk-revela*/
/* outra foto aparece onde o mouse passa e muda a cada visita (ideia: capacete do Lando Norris, que troca a cada recarga) */
(()=>{const L=document.querySelector('.mk-rev');if(!L)return;const area=L.closest('section'),im=L.querySelector('img');
 let fs=[];try{fs=JSON.parse(L.dataset.fotos||'[]')}catch(e){}if(fs.length){const f=fs[Math.floor(Math.random()*fs.length)];im.srcset=f.srcset;im.src=f.src}
 if(MK.R){L.style.setProperty('--r','0px');return}
 const p=MK.ponteiro(area);let r=0;
 MK.laco(area,t=>{p.passo(.12);const b=area.getBoundingClientRect(),lb=L.getBoundingClientRect();let x=p.x*b.width+b.left-lb.left,y=p.y*b.height+b.top-lb.top,alvo;
   if(MK.HOV){alvo=p.on>.05?(Math.min(b.width,b.height)*.2+Math.min(p.v,1)*120)*p.on:0}
   else{x=lb.width*(.62+.26*Math.sin(t*.35));y=lb.height*(.45+.22*Math.sin(t*.27+1.2));alvo=Math.min(lb.width,lb.height)*.34}
   r+=(alvo-r)*.09;const w=r*(1+.05*Math.sin(t*3.1));
   L.style.setProperty('--mx',x.toFixed(1)+'px');L.style.setProperty('--my',y.toFixed(1)+'px');L.style.setProperty('--r',Math.max(0,w).toFixed(1)+'px')})})();
/*@fim*/

/*@mk-liquida*/
/* a foto ondula como água onde o mouse passa (ideia: efeitos de vidro e líquido da OFF+BRAND e da Lusion) */
(()=>{const cv=document.querySelector('.mk-liq');if(!cv||MK.R)return;const area=cv.closest('section'),base=cv.parentElement.querySelector('img');if(!base)return;
 const W=MK.gl(cv,`precision mediump float;varying vec2 v;uniform sampler2D tx;uniform vec2 m;uniform float t,on,ar,iar,f;
  vec2 cobre(vec2 u){vec2 s=ar>iar?vec2(1.,iar/ar):vec2(ar/iar,1.);return (u-.5)*s+.5;}
  void main(){vec2 u=vec2(v.x,1.-v.y);vec2 d=u-m;d.x*=ar;float r=length(d);vec2 dir=d/(r+.0001);
   float onda=sin(r*30.-t*4.2)*exp(-r*5.)*.024*on*f;
   vec2 lento=vec2(sin(u.y*5.+t*.55),cos(u.x*4.-t*.47))*.0035*f;vec2 q=u+dir*onda+lento;float ab=exp(-r*8.)*.005*on;
   vec3 c=vec3(texture2D(tx,cobre(q+dir*ab)).r,texture2D(tx,cobre(q)).g,texture2D(tx,cobre(q-dir*ab)).b);gl_FragColor=vec4(c,1.);}`);
 if(!W){cv.remove();return}const g=W.g;const im=new Image();im.crossOrigin='anonymous';
 im.onload=()=>{try{const tx=g.createTexture();g.bindTexture(g.TEXTURE_2D,tx);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,im);
   [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T].forEach(k=>g.texParameteri(g.TEXTURE_2D,k,g.CLAMP_TO_EDGE));g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR)}catch(e){cv.remove();return}
   const p=MK.ponteiro(area),iar=im.naturalWidth/im.naturalHeight;let pr=0;
   MK.laco(area,t=>{MK.tam(cv,MK.HOV?.8:.55);p.passo(.1);const b=area.getBoundingClientRect(),lb=cv.getBoundingClientRect();
     let mx=(p.x*b.width+b.left-lb.left)/lb.width,my=(p.y*b.height+b.top-lb.top)/lb.height,on=p.on;
     if(!MK.HOV){mx=.5+.3*Math.sin(t*.4);my=.5+.25*Math.cos(t*.33);on=.55}
     g.uniform1f(W.u('t'),t);g.uniform1f(W.u('on'),on);g.uniform1f(W.u('ar'),cv.width/cv.height);g.uniform1f(W.u('iar'),iar);g.uniform1f(W.u('f'),MK.HOV?1:.7);g.uniform2f(W.u('m'),mx,my);W.draw();
     if(!pr){pr=1;cv.classList.add('ok')}})};
 im.onerror=()=>cv.remove();im.src=base.currentSrc||base.src})();
/*@fim*/

/*@mk-letreiro*/
/* nome gigante que se monta letra por letra e foge do mouse (ideia: tipografia cinética dos Sites do Ano) */
(()=>{const L=document.querySelector('.mk-letreiro');if(!L)return;const sp=L.querySelector('span');const txt=sp.textContent;sp.textContent='';
 const ls=[...txt].map((ch,i)=>{const s=document.createElement('i');s.textContent=ch===' '?'\u00a0':ch;s.style.setProperty('--d',(i*.045).toFixed(3)+'s');
   s.style.setProperty('--y',(60+Math.random()*90).toFixed(0)+'%');s.style.setProperty('--r',((Math.random()-.5)*50).toFixed(1)+'deg');sp.appendChild(s);return s});
 const cabe=()=>{sp.style.fontSize='100px';const w=sp.scrollWidth;if(w)sp.style.fontSize=Math.min(100*L.clientWidth/w*.98,window.innerHeight*.42)+'px'};
 cabe();addEventListener('resize',cabe);if(document.fonts)document.fonts.ready.then(cabe);
 if(MK.R){L.classList.add('vis');return}
 new IntersectionObserver((es,o)=>{if(es[0].isIntersecting){L.classList.add('vis');o.disconnect()}},{threshold:.2}).observe(L);
 if(!MK.HOV)return;const area=L.closest('section');let mx=-1e4,my=-1e4;const off=ls.map(()=>({x:0,y:0}));
 area.addEventListener('pointermove',e=>{mx=e.clientX;my=e.clientY},{passive:true});area.addEventListener('pointerleave',()=>{mx=my=-1e4},{passive:true});
 setTimeout(()=>{L.classList.add('livre');MK.laco(L,()=>{ls.forEach((s,i)=>{const b=s.getBoundingClientRect();const cx=b.left+b.width/2-off[i].x,cy=b.top+b.height/2-off[i].y;
   const dx=cx-mx,dy=cy-my,d=Math.hypot(dx,dy),R=Math.max(140,b.height*.9);let tx=0,ty=0;if(d<R){const k=(1-d/R)**2*b.height*.35;tx=dx/(d||1)*k;ty=dy/(d||1)*k}
   off[i].x+=(tx-off[i].x)*.14;off[i].y+=(ty-off[i].y)*.14;s.style.translate=off[i].x.toFixed(1)+'px '+off[i].y.toFixed(1)+'px'})})},ls.length*45+1300)})();
/*@fim*/

/*@mk-particulas*/
/* a logo (ou as iniciais) desenhada com partículas que se espalham no mouse e voltam (ideia: partículas das experiências da Lusion e da OFF+BRAND) */
(()=>{const cv=document.querySelector('.mk-part');if(!cv)return;const box=cv.parentElement,area=cv.closest('section'),x=cv.getContext('2d');if(!x)return;
 const fonte=box.querySelector('img.mono'),txt=box.querySelector('.mono-t');const c=MK.cor('--ac');const corS='rgba('+c.map(v=>Math.round(v*255)).join(',')+',';
 let P=[],W=0,H=0,d=1;
 function monta(){d=MK.tam(cv,1);W=cv.width;H=cv.height;if(W<10)return;const o=document.createElement('canvas');o.width=W;o.height=H;const ox=o.getContext('2d');
   const lado=Math.min(W,H)*.62;
   if(fonte&&fonte.complete&&fonte.naturalWidth){const r=fonte.naturalWidth/fonte.naturalHeight;const w=r>1?lado:lado*r,h=r>1?lado/r:lado;ox.drawImage(fonte,(W-w)/2,(H-h)/2,w,h)}
   else{const t=(txt?txt.textContent:'')||'•';ox.fillStyle='#fff';ox.textAlign='center';ox.textBaseline='middle';const ff=getComputedStyle(document.documentElement).getPropertyValue('--ft')||'serif';
     let fz=lado;ox.font='italic 400 '+fz+'px '+ff;const mw=ox.measureText(t).width;if(mw>lado*1.25){fz*=lado*1.25/mw;ox.font='italic 400 '+fz+'px '+ff}ox.fillText(t,W/2,H/2)}
   const dd=ox.getImageData(0,0,W,H).data;const passo=Math.max(2,Math.round(Math.sqrt(W*H/(MK.HOV?7000:3800))));P=[];
   for(let yy=0;yy<H;yy+=passo)for(let xx=0;xx<W;xx+=passo){if(dd[(yy*W+xx)*4+3]>110){const a=Math.random()*6.283,rr=Math.random()*Math.max(W,H)*.6;
     P.push({hx:xx,hy:yy,x:MK.R?xx:W/2+Math.cos(a)*rr,y:MK.R?yy:H/2+Math.sin(a)*rr,vx:0,vy:0,s:(Math.random()*.9+1.1)*d,a:Math.random()*.5+.5})}}
   if(!P.length)return;box.classList.add('mk-part-ok');desenha(0)}
 let mx=-1e4,my=-1e4;area.addEventListener('pointermove',e=>{const b=cv.getBoundingClientRect();mx=(e.clientX-b.left)*d;my=(e.clientY-b.top)*d},{passive:true});area.addEventListener('pointerleave',()=>{mx=my=-1e4},{passive:true});
 function desenha(t){x.clearRect(0,0,W,H);const R=70*d;x.fillStyle=corS+'.9)';
   for(const q of P){if(!MK.R){const dx=q.x-mx,dy=q.y-my,dist=dx*dx+dy*dy;if(dist<R*R){const k=(1-Math.sqrt(dist)/R)*3.2;q.vx+=dx/(Math.sqrt(dist)+1)*k;q.vy+=dy/(Math.sqrt(dist)+1)*k}
     const fl=MK.HOV?0:Math.sin(t*1.3+q.hx*.03)*1.2*d;q.vx+=(q.hx+fl-q.x)*.045;q.vy+=(q.hy-q.y)*.045;q.vx*=.84;q.vy*=.84;q.x+=q.vx;q.y+=q.vy}
     x.fillRect(q.x,q.y,q.s,q.s)}}
 const ini=()=>{monta();if(!MK.R)MK.laco(area,desenha)};if(fonte&&!fonte.complete)fonte.addEventListener('load',ini,{once:true});else if(document.fonts)document.fonts.ready.then(ini);else ini();
 let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(monta,200)})})();
/*@fim*/

/*@mk-portal*/
/* a foto da capa vira uma janela em 3D que acompanha o mouse, com brilho que corre por cima (ideia: retratos-portal do site da INK Games) */
(()=>{const area=document.querySelector('.com-portal');if(!area||MK.R)return;const alvo=area.querySelector('.cp-fig,.cp-fundo');if(!alvo)return;alvo.classList.add('mk-pt');
 const im=alvo.querySelector('img');const p=MK.ponteiro(area);const forte=alvo.classList.contains('cp-fig')?9:3.2;
 MK.laco(area,t=>{let rx,ry,gx,gy;if(MK.HOV){p.passo(.08);rx=(p.y-.5)*-forte*p.on;ry=(p.x-.5)*forte*p.on;gx=p.x;gy=p.y}
   else{const b=area.getBoundingClientRect();const q=Math.min(1,Math.max(0,-b.top/Math.max(1,b.height)));rx=forte*.8*(1-q)*Math.sin(t*.5)*.5+q*forte*.6;ry=forte*.6*Math.sin(t*.4);gx=.5+.3*Math.sin(t*.4);gy=.4}
   alvo.style.setProperty('--rx',rx.toFixed(2)+'deg');alvo.style.setProperty('--ry',ry.toFixed(2)+'deg');alvo.style.setProperty('--gx',(gx*100).toFixed(1)+'%');alvo.style.setProperty('--gy',(gy*100).toFixed(1)+'%');
   if(im)im.style.translate=(-ry*1.6).toFixed(1)+'px '+(rx*1.6).toFixed(1)+'px'})})();
/*@fim*/
