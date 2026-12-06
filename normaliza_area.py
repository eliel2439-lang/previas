# normaliza_area.py — prepara os modelos por área (dados de exemplo do Claudson, Mauá - SP) para a troca de dados do monta.py.
# Roda uma vez só sobre cada modelo. uso: python3 normaliza_area.py entrada.html saida.html
import re, sys
IN, OUT = sys.argv[1], sys.argv[2]
s = open(IN, encoding='utf-8').read()
n = {}
def sub(pat, rep, flags=0, nome=None):
    global s
    s, k = re.subn(pat, rep, s, flags=flags); n[nome or pat[:30]] = k
MAIL = 'atendimento@claudsonadv.com.br'
# e-mail do exemplo: sai das frases e dos dados do Google; onde e o proprio contato, fica marcado [e-mail]
sub(r' ou pelo e-mail ' + re.escape(MAIL), '', nome='frase e-mail')
sub(r',\s*"email":\s*"' + re.escape(MAIL) + '"', '', nome='ld email')
sub(r'EMAIL%3BTYPE%3DWORK%3Aatendimento%40claudsonadv\.com\.br%0D%0A', '', nome='vcard email')
sub(re.escape(MAIL), '[e-mail]', nome='[e-mail]')
# Instagram do exemplo
sub(r'<li>(?:(?!</li>).)*?instagram\.com/claudson\.adv(?:(?!</li>).)*?</li>', '', flags=re.S, nome='instagram')
sub(r',\s*"sameAs":\s*\["https://www\.instagram\.com/claudson\.adv/"\]', '', nome='ld instagram')
sub(r'URL%3Ahttps%3A//www\.instagram\.com/claudson\.adv/%0D%0A', '', nome='vcard instagram')
sub(r'(/\*[^*]*?)(?:,\s*)?(?:do |com a foto do )?Dr\. Claudson([^*]*\*/)', r'\1\2', nome='comentarios css')
# descricao das fotos do Claudson -> texto generico (o monta troca nome e cidade)
sub(r'alt="Claudson dos Santos Ramos[^"]*"', 'alt="Marca do advogado Claudson dos Santos Ramos, em Mauá - SP"', nome='alt fotos')
sub(r'fotos novas do Dr\. Claudson', 'fotos novas', nome='comentario')
# bairro do exemplo vira marcador (o monta troca pelo bairro do cliente em todo lugar)
for a in ['Parque São Vicente', 'Parque%20S%C3%A3o%20Vicente', 'parque sao vicente']:
    sub(re.escape(a), '[bairro]' if '%' not in a else '%5Bbairro%5D', nome='bairro ' + a[:8])
# regiao com artigo
for a, b in [('no Grande ABC', 'na região'), ('do Grande ABC', 'da região'), ('pelo Grande ABC', 'pela região'), ('o Grande ABC', 'a região')]:
    sub(re.escape(a), b, nome=a)
# vizinhas com nome curto no texto
sub(r'São Bernardo(?! do Campo)(?=[,. ])', 'São Bernardo do Campo', nome='sao bernardo')
sub(r'São Caetano(?! do Sul)(?=[,. ])', 'São Caetano do Sul', nome='sao caetano')
# titulos em palavras separadas: junta numa palavra so os nomes que o monta troca
TOK = ['Claudson dos Santos Ramos', 'Claudson Ramos Advocacia', 'Claudson Ramos', 'São Bernardo do Campo', 'São Caetano do Sul', 'Santo André',
       'Ribeirão Pires', 'Rio Grande da Serra', 'Parque São Vicente', 'Grande ABC', 'São Paulo']
PW = r'<span class="pw"><span class="pi" style="--i:(\d+)">([^<]*)</span></span>'
def junta(m):
    run = m.group(0)
    itens = re.findall(PW, run)
    pal = [w for _, w in itens]
    out, i = [], 0
    while i < len(itens):
        feito = False
        for k in range(min(6, len(pal) - i), 1, -1):
            t = ' '.join(p.strip() for p in pal[i:i + k])
            if t in TOK:
                fim = pal[i + k - 1][len(pal[i + k - 1].rstrip()):]
                out.append(f'<span class="pw"><span class="pi" style="--i:{itens[i][0]}">{t}{fim}</span></span>'); i += k; feito = True; n['junta'] = n.get('junta', 0) + 1; break
        if not feito:
            out.append(f'<span class="pw"><span class="pi" style="--i:{itens[i][0]}">{pal[i]}</span></span>'); i += 1
    return ' '.join(out)
s = re.sub(PW + r'(?:\s*' + PW + r')+', junta, s)
open(OUT, 'w', encoding='utf-8').write(s)
print({k: v for k, v in n.items() if v})
