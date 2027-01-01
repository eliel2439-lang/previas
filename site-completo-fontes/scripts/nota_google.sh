#!/bin/bash
# Nota do Google (Lighthouse, celular) em uma ou mais páginas da pasta separada.
# uso: nota_google.sh PASTA_SITE pagina1.html [pagina2.html ...]
# Precisa de `npm i lighthouse` na pasta de trabalho (NODE_PATH ou rodar de dentro dela). Sobe o servidor com gzip sozinho.
DIR="$(cd "$(dirname "$0")" && pwd)"; SITE="$1"; shift; PORTA=8961
node "$DIR/servidor.js" "$SITE" $PORTA & SRV=$!; sleep 1
CH=${CHROME_PATH:-/usr/bin/google-chrome}
LH=$(command -v lighthouse || echo "./node_modules/.bin/lighthouse")
for u in "$@"; do
  CHROME_PATH="$CH" timeout 240 "$LH" "http://localhost:$PORTA/$u" --quiet --chrome-flags="--headless=new --no-sandbox" --output=json --output-path="./lh-$u.json" --only-categories=performance,seo,accessibility,best-practices >/dev/null 2>&1
  node -e "const r=require(process.argv[1]);console.log(process.argv[2],Object.values(r.categories).map(c=>c.id+':'+Math.round(c.score*100)).join(' '),'| LCP',r.audits['largest-contentful-paint'].displayValue,'| TBT',r.audits['total-blocking-time'].displayValue,'| CLS',r.audits['cumulative-layout-shift'].displayValue)" "$(pwd)/lh-$u.json" "$u"
done
kill $SRV
