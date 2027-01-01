(function(){
var ID="",PEDIR=true,CLIQUES=false,AVISO=true,POL="politica-de-privacidade.html",CK="es-cookies",w=window,d=document;
var ler=function(){try{return localStorage.getItem(CK)}catch(e){return null}},por=function(v){try{localStorage.setItem(CK,v)}catch(e){}};
w.dataLayer=w.dataLayer||[];w.gtag=w.gtag||function(){dataLayer.push(arguments)};
var ok=function(){var v=ler();return v==="sim"||(v===null&&!PEDIR)};
if(ID){gtag("consent","default",{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:ok()?"granted":"denied"});gtag("js",new Date());gtag("config",ID);
 addEventListener("load",function(){setTimeout(function(){var s=d.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id="+ID;d.head.appendChild(s)},1200)})}
var troca=function(v){por(v);if(ID)gtag("consent","update",{analytics_storage:v==="sim"?"granted":"denied"});
 if(v==="nao")d.cookie.split(";").forEach(function(c){var n=c.split("=")[0].trim();if(/^_ga/.test(n))["",location.hostname,"."+location.hostname.replace(/^www\./,"")].forEach(function(h){d.cookie=n+"=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/"+(h?";domain="+h:"")})})};
if(CLIQUES)addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(!a)return;var h=a.href||"";
 var t=/wa\.me\/|api\.whatsapp\.com|^whatsapp:/i.test(h)?"clique_whatsapp":/^tel:/i.test(h)?"clique_telefone":/^mailto:/i.test(h)?"clique_email":/google\.[^/]+\/maps|maps\.app\.goo\.gl|maps\.google|waze\.com/i.test(h)?"clique_mapa":"";
 if(t)gtag("event",t,{pagina:location.pathname,texto_do_botao:(a.textContent||"").trim().slice(0,60)})},true);
if(ID)try{if(!sessionStorage.getItem("es-ia")){var o=(new URLSearchParams(location.search).get("utm_source")||"")+" "+(d.referrer?new URL(d.referrer).hostname:""),q=[["ChatGPT",/chatgpt\.com|chat\.openai\.com/],["Perplexity",/perplexity\.ai/],["Gemini",/gemini\.google\.com/],["Copilot",/copilot\.microsoft\.com/],["Claude",/claude\.ai/]].filter(function(x){return x[1].test(o)})[0];
 if(q){sessionStorage.setItem("es-ia",q[0]);gtag("event","visita_ia",{assistente:q[0],pagina:location.pathname})}}}catch(e){}
var est=function(e,o){for(var k in o)e.style.setProperty(k,o[k]);return e};
function mostra(){if(d.getElementById("es-cookies"))return;var c=d.createElement("div");c.id="es-cookies";c.setAttribute("role","region");c.setAttribute("aria-label","Aviso de cookies");
 est(c,{position:"fixed",left:"16px",bottom:"16px","z-index":"2147483000","max-width":"min(430px,calc(100vw - 32px))",padding:"18px 20px",background:"#061228",color:"#F6F3EC",border:"1px solid #E9B44C","border-radius":"14px","box-shadow":"0 18px 50px rgba(0,0,0,.4)",font:"400 16px/1.5 inherit","font-size":"16px"});
 var p=est(d.createElement("p"),{margin:"0 0 14px",color:"#F6F3EC","font-size":"16px","line-height":"1.5"});p.append(PEDIR?"Usamos cookies para contar as visitas e melhorar o site. Você escolhe. ":"Usamos cookies para contar as visitas e melhorar o site. Se preferir, recuse. ");
 if(POL){var l=est(d.createElement("a"),{color:"#E9B44C","text-decoration":"underline"});l.href=POL;l.textContent="Política de privacidade";p.append(l)}
 var b=est(d.createElement("div"),{display:"flex",gap:"10px"}),bt=function(t,v,cheio){var x=est(d.createElement("button"),{flex:"1","min-height":"46px",padding:"10px 14px",border:"1px solid #E9B44C","border-radius":"8px",background:cheio?"#E9B44C":"transparent",color:cheio?"#111111":"#F6F3EC","font-size":"16px","font-family":"inherit",cursor:"pointer"});x.type="button";x.textContent=t;x.onclick=function(){troca(v);c.remove()};b.append(x)};
 bt("Recusar","nao");bt("Aceitar","sim",1);c.append(p,b);d.body.append(c)}
var ini=function(){d.querySelectorAll("[data-es-cookies]").forEach(function(x){x.addEventListener("click",mostra)});if(AVISO&&ler()===null)setTimeout(mostra,1800)};
if(d.readyState==="loading")d.addEventListener("DOMContentLoaded",ini);else ini();
})();
