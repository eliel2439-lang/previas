# Segmentos no padrão novo (pedido de 01/jan/2027) — notas de andamento
Pedido: 15 modelos por segmento 100% iguais ao site padrão (preto e dourado, bases/base-m.html = rev/r4.html), só muda o conteúdo. Azul-noite foi só teste, fica fora.
11 existentes (kit/modelos, versão antiga) + 4 novos: cível, servidor público e concursos, agrário, militar.
## Como funciona
- /home/claude/seg/ch = a linha: roda.sh <seg> [passo] refaz no modelo antigo do segmento as mesmas etapas do modelo geral
  (passo0 monta Gustavo + pz.py prazos na home; faz_s; ouro_s; fundo; cel_s; rev; lay_s; cor_s (gerado por mk_cor.py); mel_s). Saída: seg/<seg>/r4.html
- /home/claude/seg/dados/<seg>.py = conteúdo do segmento: SEG (key,nome,slug,curto,pz_h2,prazos,caminhos,frentes,sit_fora), TERR (4 frentes -> abas), PROB (páginas por problema), ART (artigos curtos)
  formato de PROB/ART = /home/claude/rev/dados_pg.py (+ campos novos: docs, art, porta, ico)
- conferir: node /home/claude/kit/teste.js <abs>; python3 ch/codigo.py <arq> (código igual ao geral); python3 ch/esq.py <arq>; ch/folha.py, ch/sh.py (prints)
## Feito (01/jan, tarde)
- Os 11 segmentos existentes rodam na linha inteira: `bash ch/roda.sh <seg> 0` -> seg/<seg>/r5.html (passo 8 = var_s.py: página da área com a variação "trabalhista" do geral). 31 rotas, 0 erro (teste.js) em todos os testados.
- Conteúdo novo escrito em dados/<seg>.py: criminal, bancário, previdenciário, imobiliário, trânsito, empresarial, saúde (2 páginas por problema + 2 artigos curtos + 4 prazos + TERR). Consumidor, trabalhista e família reaproveitam PROB/ART do modelo geral (ch/dados_pg.py). Tributário sem PROB/ART (igual ao geral).
- Fotos reprovadas no banco (cara de outro país) trocadas por fotos já vistas: SEG['fotos'] nos módulos. SEG['conserta'] = consertos de texto do modelo antigo (saúde, bancário).
- Ferramentas: ch/folha.py (tiras do celular), ch/sh.py (telas avulsas), ch/esq.py (esqueleto x geral), ch/codigo.py (código x geral), ch/aba.py (texto das abas do modelo antigo), ch/thumbs.py (folha de fotos), ch/testa.sh.
## Falta
- 4 segmentos novos (cível, servidor público e concursos, agrário, militar): criar modelo antigo clonando um segmento (ex. criminal) com todos os textos trocados, depois rodar a linha. Leis conferidas na fonte.
- Revisão: "sem aba" (botão Ler a página completa não entrou em algumas abas); conferir PC; site-celular/site-erros rápidos; conferir textos novos (ortografia).
- Kit: trocar kit/modelos/modelo-<seg>.html pelos r5 (dados Gustavo), base.py (AREAS + perfil base-m.json para modelos), confere.py/teste, LEIA-ME, publicar (git push origin HEAD:kit). Avisar: a faixa de prazo clara com letra clara nas páginas de consumidor/civil do modelo geral é defeito antigo do geral.
- Entregar: folha com os 15 + resumo. Atualizar memória não é preciso (passe de fundo).

## 01/jan/2027 — os 11 segmentos no padrão novo entraram em kit/modelos
- Os modelos antigos (entrada desta linha) e o perfil antigo base-area.json (Claudson/Mauá) estão no commit b4596f7 do ramo kit: `git show b4596f7:modelos/modelo-criminal.html`.
- base-area.json agora é o perfil do Gustavo (igual ao base-m.json, arquivo = ../modelos/modelo-{area}.html).
- Esta pasta é cópia de /home/claude/seg (ch = linha, dados = conteúdo por segmento). Os caminhos nos scripts apontam para /home/claude/seg e /home/claude/rev/r4.html (= bases/base-m.html).
