#!/bin/bash
# prepara.sh — deixa a sessao nova pronta para montar previas (roda uma vez no comeco de cada rodada; leva ~1 min na primeira vez)
python3 -c "import rembg, onnxruntime, cv2" 2>/dev/null || pip install -q --break-system-packages rembg onnxruntime opencv-python-headless 2>&1 | tail -1
mkdir -p ~/.u2net
[ -s ~/.u2net/u2net_human_seg.onnx ] || curl -sL -o ~/.u2net/u2net_human_seg.onnx https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx
python3 -c "import rembg, cv2; print('python ok')" && node -e "require('playwright'); console.log('node ok')" && ls -la ~/.u2net/u2net_human_seg.onnx | awk '{print "modelo", $5}'
