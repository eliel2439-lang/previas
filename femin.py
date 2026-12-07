# femin.py — passa um modelo por area para o feminino (o site e da advogada). Nao mexe em rotas, ids e links.
import re, urllib.parse
REGRAS = [
    (r'\b([Aa])o Dr\. ', lambda m: ('À' if m.group(1) == 'A' else 'à') + ' Dra. '),
    (r'\b([Dd])o Dr\. ', lambda m: m.group(1) + 'a Dra. '),
    (r'\b([Pp])elo Dr\. ', lambda m: m.group(1) + 'ela Dra. '),
    (r'\b([Oo]) Dr\. ', lambda m: ('A' if m.group(1) == 'O' else 'a') + ' Dra. '),
    (r'\bDr\. (?=[A-ZÀ-Ý])', 'Dra. '),
    (r'\b([Aa])o advogado\b(?![-/])', lambda m: ('À' if m.group(1) == 'A' else 'à') + ' advogada'),
    (r'\b([Dd])o advogado\b(?![-/])', lambda m: m.group(1) + 'a advogada'),
    (r'\b([Nn])o advogado\b(?![-/])', lambda m: m.group(1) + 'a advogada'),
    (r'\b([Pp])elo advogado\b(?![-/])', lambda m: m.group(1) + 'ela advogada'),
    (r'\b([Uu])m advogado\b(?![-/])', lambda m: m.group(1) + 'ma advogada'),
    (r'\b([Ss])eu advogado\b(?![-/])', lambda m: ('S' if m.group(1) == 'S' else 's') + 'ua advogada'),
    (r'\b([Oo]) advogado\b(?![-/])', lambda m: ('A' if m.group(1) == 'O' else 'a') + ' advogada'),
    (r'(?<![\w/-])([Aa])dvogado(?![\w-])', lambda m: m.group(1) + 'dvogada'),
    (r'(?<![\w/-])ADVOGADO(?![\w-])', 'ADVOGADA'),
    (r'\b([Aa])dvogada (\w+)ário\b', lambda m: m.group(1) + 'dvogada ' + m.group(2) + 'ária'),
]
def texto(t):
    for a, b in REGRAS: t = re.sub(a, b, t)
    return t
def feminino(s):
    partes = re.split(r'(data:[a-z/+;]+base64,[A-Za-z0-9+/=]+)', s)
    out = []
    for i, p in enumerate(partes):
        if i % 2: out.append(p); continue
        # mensagens prontas e textos codificados em links (wa.me ?text=, mailto ?subject=/body=)
        p = re.sub(r'([?&](?:text|subject|body)=)((?:[A-Za-z0-9._~-]|%[0-9A-Fa-f]{2})+)', lambda m: m.group(1) + urllib.parse.quote(texto(urllib.parse.unquote(m.group(2))), safe=''), p)
        out.append(entre_spans(texto(p)))
    return ''.join(out)
# titulos quebrados em palavras (uma palavra por span): "um | advogada", "Advogada | previdenciário"
PW = r'(</span></span>\s*(?:<span class="dest">\s*)?<span class="pw"><span class="pi" style="--i:\d+">)'
ART = {'um': 'uma', 'o': 'a', 'do': 'da', 'no': 'na', 'pelo': 'pela', 'ao': 'à', 'seu': 'sua'}
def entre_spans(p):
    p = re.sub(r'>(Um|um|O|o|Do|do|No|no|Pelo|pelo|Ao|ao|Seu|seu) ' + PW + r'(?=advogada)',
               lambda m: '>' + (ART[m.group(1).lower()].capitalize() if m.group(1)[0].isupper() else ART[m.group(1).lower()]) + ' ' + m.group(2), p)
    p = re.sub(r'>([Aa])dvogada ' + PW + r'(\w+)ário\b', lambda m: '>' + m.group(1) + 'dvogada ' + m.group(2) + m.group(3) + 'ária', p)
    return p
if __name__ == '__main__':
    import sys
    s = open(sys.argv[1], encoding='utf-8').read(); open(sys.argv[2], 'w', encoding='utf-8').write(feminino(s))
