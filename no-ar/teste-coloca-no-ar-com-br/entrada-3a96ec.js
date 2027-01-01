(function(){
var C={"f": {"": "index.html", "direito-de-familia": "direito-de-familia.html", "direito-trabalhista": "direito-trabalhista.html", "direito-previdenciario": "direito-previdenciario.html", "conteudos/quanto-tempo-demora-um-divorcio": "quanto-tempo-demora-um-divorcio.html", "conteudos/fui-demitido-e-nao-recebi": "fui-demitido-e-nao-recebi.html", "conteudos/beneficio-do-inss-negado": "beneficio-do-inss-negado.html", "conteudos/revisao-da-pensao-alimenticia": "revisao-da-pensao-alimenticia.html", "conteudos/trabalho-sem-carteira-assinada": "trabalho-sem-carteira-assinada.html", "conteudos/bpc-loas-para-idoso": "bpc-loas-para-idoso.html", "advocacia-em-guarulhos": "advocacia-em-guarulhos.html", "advogado-em-ferraz-de-vasconcelos": "advogado-em-ferraz-de-vasconcelos.html", "advogado-em-sao-caetano-do-sul": "advogado-em-sao-caetano-do-sul.html", "advogado-em-mairipora": "advogado-em-mairipora.html", "advogado-em-sao-paulo": "advogado-em-sao-paulo.html", "advogado-em-poa": "advogado-em-poa.html", "atendimento-juridico-online": "atendimento-juridico-online.html", "o-escritorio": "o-escritorio.html", "conteudos": "conteudos.html", "perguntas-frequentes": "perguntas-frequentes.html", "contato": "contato.html", "politica-de-privacidade": "politica-de-privacidade.html", "termos-de-uso": "termos-de-uso.html", "politica-de-cookies": "politica-de-cookies.html"}, "a": {}, "px": "#/", "ini": ""},F=C.f,A=C.a,P=document.documentElement.getAttribute("data-arq-rota")||"",ESTE=F[P],PX=C.px,INI=C.ini;
var limpo=function(){return location.pathname+location.search};
function dec(h){try{return decodeURIComponent(h)}catch(e){return h}}
function rota(h){h=dec(h||"");if(h===""||h==="#"||h===PX)return INI;if(h.indexOf(PX)!==0)return null;return h.slice(PX.length).replace(/\/+$/,"")}
function destino(h){var r=rota(h);if(r===null)return null;if(Object.prototype.hasOwnProperty.call(F,r))return{f:F[r],p:1,h:""};
 if(Object.prototype.hasOwnProperty.call(A,r))return{f:F[A[r]],p:0,h:dec(h)};
 if(PX==="#")return null;
 var b=r.split("~")[0],t=b;if(b!==r&&Object.prototype.hasOwnProperty.call(F,b))return{f:F[b],p:0,h:dec(h)};
 while(t.indexOf("/")>0){t=t.slice(0,t.lastIndexOf("/"));if(Object.prototype.hasOwnProperty.call(F,t))return{f:F[t],p:0,h:dec(h)}}
 return{f:F[INI],p:0,h:"",x:1}}
var ir=function(d,troca){var u=(d.f==="index.html"?"./"+(location.protocol==="file:"?"index.html":""):d.f)+d.h;if(troca)location.replace(u);else location.href=u};
var BASE=P===INI?"":PX+P,V=BASE,rs=history.replaceState,ps=history.pushState;
var h0=location.hash;
if(h0){var d0=destino(h0);if(d0){if(d0.f!==ESTE){ir(d0,1);return}if(d0.p||d0.x){V=d0.x?BASE:h0;try{rs.call(history,history.state,"",limpo())}catch(e){}}}}
window.__loc={get hash(){return location.hash||V},set hash(h){h=String(h);if(h&&h.charAt(0)!=="#")h="#"+h;var d=destino(h);
 if(d&&d.f!==ESTE)ir(d);else if(h!==window.__loc.hash)location.hash=h}};
function aoTrocar(e){var h=location.hash;if(!h){V=BASE;return}var d=destino(h);if(!d)return;
 if(d.f!==ESTE){e.stopImmediatePropagation();if(e.type==="hashchange")ir(d,1);return}
 if(d.p&&e.type==="hashchange"){V=h;rs.call(history,history.state,"",limpo())}}
addEventListener("popstate",aoTrocar,true);addEventListener("hashchange",aoTrocar,true);
function hist(o){return function(st,t,u){if(typeof u==="string"&&u.charAt(0)==="#"){var d=destino(u);if(d&&d.p&&d.f===ESTE){V=u;u=limpo()}else u=limpo()+u}return arguments.length<3?o.call(history,st,t):o.call(history,st,t,u)}}
history.replaceState=hist(rs);history.pushState=hist(ps);
var EP=Element.prototype,ga=EP.getAttribute;EP.getAttribute=function(n){if(this.tagName==="A"&&(n==="href")){var v=ga.call(this,"data-h");if(v!==null)return v}return ga.call(this,n)};
var hd=Object.getOwnPropertyDescriptor(HTMLAnchorElement.prototype,"hash");
Object.defineProperty(HTMLAnchorElement.prototype,"hash",{configurable:true,get:function(){var v=ga.call(this,"data-h");return v!==null?v:hd.get.call(this)},set:hd.set});
var K={},RX=/\[href([\^$*~|]?=)\s*("[^"]*"|'[^']*')\s*\]/g;
function sel(s){if(typeof s!=="string"||s.indexOf("[href")<0||s.indexOf("#")<0)return s;return K[s]||(K[s]=s.replace(RX,function(m,o,v){return v.indexOf("#")===1?":is("+m+",[data-h"+o+v+"])":m}))}
[[EP,["querySelector","querySelectorAll","closest","matches"]],[Document.prototype,["querySelector","querySelectorAll"]],[DocumentFragment.prototype,["querySelector","querySelectorAll"]]].forEach(function(x){x[1].forEach(function(n){var o=x[0][n];x[0][n]=function(s){return o.call(this,sel(s))}})});
addEventListener("click",function(e){if(e.defaultPrevented||e.button||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;var a=e.target.closest&&e.target.closest("a[data-h]");if(!a||a.target==="_blank")return;
 var d=destino(ga.call(a,"data-h"));if(!d)return;if(d.f===ESTE){e.preventDefault();return}
 if(a.hasAttribute("data-aba")||a.hasAttribute("data-ancora")){var o={};[].forEach.call(a.attributes,function(t){if(t.name.indexOf("data-")===0)o[t.name]=t.value});try{sessionStorage.setItem("es-pedido",JSON.stringify([ESTE===d.f?"":d.f,o]))}catch(x){}}});
addEventListener("load",function(){var q=null;try{q=JSON.parse(sessionStorage.getItem("es-pedido")||"null");sessionStorage.removeItem("es-pedido")}catch(e){}
 if(q&&q[0]===ESTE)setTimeout(function(){var a=document.createElement("a");a.hidden=true;for(var k in q[1])a.setAttribute(k,q[1][k]);EP.setAttribute.call(a,"href",q[1]["data-h"]);document.body.appendChild(a);a.click();a.remove()},450)});
var fixo=null;function foto(){var o={t:document.title,m:[],l:[]};document.querySelectorAll('meta[name],meta[property],link[rel="canonical"]').forEach(function(x){var n=x.tagName==="LINK"?"href":"content";o.m.push([x,n,ga.call(x,n)])});document.querySelectorAll('script[type="application/ld+json"]').forEach(function(x){o.l.push([x,x.textContent])});return o}
function guarda(){if(!fixo)return;if(document.title!==fixo.t)document.title=fixo.t;fixo.m.forEach(function(x){if(ga.call(x[0],x[1])!==x[2])x[0].setAttribute(x[1],x[2])});
 var vis=fixo.l.map(function(x){return x[0]});document.querySelectorAll('script[type="application/ld+json"]').forEach(function(x){var i=vis.indexOf(x);if(i<0)x.textContent="{}";else if(x.textContent!==fixo.l[i][1])x.textContent=fixo.l[i][1]})}
window.__fixa=function(){fixo=foto()};
document.addEventListener("DOMContentLoaded",function(){guarda();setTimeout(guarda,0)});addEventListener("load",function(){guarda();setTimeout(guarda,1200)});
})();
