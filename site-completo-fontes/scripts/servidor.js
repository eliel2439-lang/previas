const http=require('http'),fs=require('fs'),path=require('path'),zlib=require('zlib');const root=process.argv[2],port=+process.argv[3];
const T={'.html':'text/html; charset=utf-8','.webp':'image/webp','.mp4':'video/mp4','.woff2':'font/woff2','.png':'image/png','.jpg':'image/jpeg','.ico':'image/x-icon','.xml':'application/xml','.txt':'text/plain'};
http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u.endsWith('/'))u+='index.html';const f=path.join(root,u);
fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}const ext=path.extname(f);const h={'Content-Type':T[ext]||'application/octet-stream','Cache-Control':'max-age=600'};
if(/html|xml|txt/.test(ext)&&/gzip/.test(q.headers['accept-encoding']||'')){h['Content-Encoding']='gzip';b=zlib.gzipSync(b,{level:6})}r.writeHead(200,h);r.end(b)})}).listen(port);
