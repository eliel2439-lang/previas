# testa.sh seg... — teste de rotas de cada segmento (em paralelo)
for s in "$@"; do (echo "$s: $(timeout 170 node /home/claude/kit/teste.js /home/claude/seg/$s/r5.html | tail -1)") & done; wait
