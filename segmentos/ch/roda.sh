# roda.sh <seg> [passo inicial] — leva o padrão novo para o modelo do segmento
set -e; export SEG=$1; CH=/home/claude/seg/ch; D=/home/claude/seg/$SEG; mkdir -p $D; cd $D; DE=${2:-0}
p(){ echo "--- $1"; }
if [ $DE -le 0 ]; then p passo0; bash /home/claude/seg/passo0.sh $SEG; cd $D; python3 $CH/pz.py orig.html orig.html; fi
if [ $DE -le 1 ]; then p faz; cp $CH/{ex.py,nova.css,nova.js,fundo.css,cel.css,cel.js} .; cp $CH/corverde.py cor.py; python3 ex.py >/dev/null; python3 $CH/faz_s.py; python3 $CH/ouro_s.py; fi
if [ $DE -le 2 ]; then p fundo; python3 $CH/fundo.py | tail -2; fi
if [ $DE -le 3 ]; then p cel; python3 $CH/cel_s.py; fi
if [ $DE -le 4 ]; then p rev; python3 $CH/rev.py celular.html r1.html > rev.log; grep -c "NAO ACHEI" rev.log || true; fi
if [ $DE -le 5 ]; then p lay; python3 $CH/lay_s.py r1.html r2.html; fi
if [ $DE -le 6 ]; then p cor; python3 $CH/cor_s.py r2.html r3.html; fi
if [ $DE -le 7 ]; then p mel; python3 $CH/mel_s.py r3.html r4.html; fi
if [ $DE -le 8 ]; then p var; python3 $CH/var_s.py r4.html r5.html; fi
