# Gera og.jpg 1200x630 a partir do proprio site (fontes, cores, foto da capa)
import re, sys, subprocess, json
site, out, nome, sub = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
s = open(site, encoding='utf-8').read()
ff = '\n'.join(re.findall(r'@font-face\{[^}]*\}', s))
foto = re.search(r'<img alt="[^"]*" decoding="async" fetchpriority="high" height="1135" (?:data-rosto="[^"]*" )?src="(data:image/[^"]+)"', s).group(1)
h1 = re.search(r'<h1 class="cc-h1">(.*?)</h1>', s, re.S).group(1)
h1 = re.sub(r'<(?!/?em)[^>]+>', ' ', h1); h1 = re.sub(r'\s+', ' ', h1).strip()
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>{ff}
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;overflow:hidden;background:radial-gradient(700px 500px at 78% 30%,#3a2d0c 0%,#0f0f11 60%),#0A0A0B;font-family:"Fraunces",serif;color:#F5F1E8;position:relative}}
.g{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,203,50,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(255,203,50,.07) 1px,transparent 1px);background-size:60px 60px;mask-image:linear-gradient(90deg,#000 0%,transparent 70%)}}
.f{{position:absolute;right:20px;bottom:0;height:610px;-webkit-mask-image:linear-gradient(#000 80%,transparent)}}
.t{{position:absolute;left:70px;top:110px;width:640px}}
.o{{font:700 20px/1 system-ui,sans-serif;letter-spacing:.22em;text-transform:uppercase;color:#FFCB32}}
.n{{font-size:68px;line-height:1.02;margin-top:22px;font-weight:500}}
.l{{width:90px;height:3px;background:linear-gradient(90deg,#FFE08A,#C9962B);margin:30px 0}}
.h{{font-size:34px;line-height:1.2;color:#E8E2D4}} .h em{{color:#FFCB32}}
</style></head><body><div class="g"></div><img class="f" src="{foto}"><div class="t"><div class="o">{sub}</div><div class="n">{nome}</div><div class="l"></div><div class="h">{h1}</div></div></body></html>'''
open('/tmp/og.html', 'w', encoding='utf-8').write(html)
js = '''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});await p.goto('file:///tmp/og.html');await p.waitForTimeout(600);await p.screenshot({path:process.argv[2],type:'jpeg',quality:88});await b.close();})();'''
open('/tmp/og.js', 'w').write(js)
subprocess.run(['node', '/tmp/og.js', out], check=True)
print('ok', h1)
