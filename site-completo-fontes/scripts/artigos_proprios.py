# -*- coding: utf-8 -*-
"""Troca os artigos do modelo da área pelos artigos escritos para ESTE cliente pela skill site-artigos.
uso: python3 scripts/artigos_proprios.py trabalho/modelo.json artigos-para-o-site.json [--semente N]
Os artigos do modelo saem (página, quadro e dados estruturados); entram os do cliente, com resumo, exemplos, perguntas rápidas, fontes oficiais e foto ligada ao assunto."""
import json, re, sys, os, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import banco
mp, ap = sys.argv[1], sys.argv[2]; sem = int(sys.argv[sys.argv.index('--semente') + 1]) if '--semente' in sys.argv else 7
M = json.load(open(mp, encoding='utf-8')); A = json.load(open(ap, encoding='utf-8'))
if not A: print('artigos próprios: nenhum aprovado, ficam os do modelo'); sys.exit(0)
velhos = [p for p in M['paginas'] if p['tipo'] == 'artigo']; base = velhos[0] if velhos else {}
if not velhos: print('artigos próprios: a estrutura deste site ficou sem artigos (cliente sem blog, site enxuto ou pouco texto): nada entra'); sys.exit(0)
cli = M.get('cliente') or {}; ids = {a['rota'] for a in A}; B = banco.carrega(); usadas = []
def links(h):
    def tr(m):
        alvo = m.group(1)
        if alvo == 'contato': return m.group(0)
        return f'<a href="#/conteudos/{alvo}">{m.group(2)}</a>' if alvo in ids else m.group(2)     # artigo que não entrou neste site: fica só o texto
    return re.sub(r'<a href="#/([a-z0-9-]+)">(.*?)</a>', tr, h)
novas, quadros = [], []
pos = next((i for i, p in enumerate(M['paginas']) if p['tipo'] == 'artigo'), len(M['paginas']))
for n, a in enumerate(A):
    rota = 'conteudos/' + a['rota']
    foto = banco.foto_por_texto(a['t'] + ' ' + a.get('busca', '') + ' ' + a['resumo'], sem + n, tirar=tuple(usadas), B=B) or base.get('foto')
    if foto: usadas.append(foto)
    fontes = '<ul>' + ''.join(f'<li><a href="{H.escape(x["url"])}" rel="noopener">{H.escape(x["lei"])}</a></li>' for x in a['fontes']) + '</ul>'
    rv = '/'.join(reversed((a.get('revisado') or '').split('-')))
    quem = f"Texto revisado em {rv}. Traz a regra geral da lei e não substitui a análise do caso."
    blocos = [dict(k='texto', olho='', h2='', ps=[], lis=[], faq=[], html=links(a['corpo_html']), foto=None),
              dict(k='fim', olho='', h2='', ps=[quem], lis=[], faq=[dict(q='Fontes oficiais', a=fontes)], html='', foto=None)]
    if a.get('rapidas'): blocos.append(dict(k='faq', olho='Dúvidas', h2='Perguntas rápidas', ps=[], lis=[], faq=[dict(q=x['q'], a=f'<p>{H.escape(x["a"], quote=False)}</p>') for x in a['rapidas']], html='', foto=None))
    blocos.append(dict(k='artigos', olho='Leia também', h2='Mais artigos', ps=[], lis=[], faq=[], html='', foto=None))
    nome = cli.get('pessoa') or cli.get('nome') or ''
    p = dict(rota=rota, tipo='artigo', title=(a['t'] + (f' | {nome}' if nome and len(a['t']) + len(nome) < 58 else ''))[:65], desc=a['descricao'], h1=a['t'], wa=base.get('wa') or '', olho=a['area'], lead=a['resumo'], pontos=a.get('pontos') or [], foto=foto, blocos=blocos, proprio=True)
    novas.append(p); quadros.append(dict(t=a['t'], rota=rota, foto=foto, resumo=a['resumo'], area=a['area'], pontos=a.get('pontos') or []))
    ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': a['t'], 'name': a['t'], 'description': a['descricao'], 'dateModified': (a.get('revisado') or '') + '-01', 'wordCount': a.get('palavras'), 'citation': [x['url'] for x in a['fontes']]}]
    if a.get('faq'): ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': x['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': x['a']}} for x in a['faq'][:8]]})
    M.setdefault('ld', {})[rota] = ld
fora = {p['rota'] for p in velhos}
M['paginas'] = [p for p in M['paginas'] if p['tipo'] != 'artigo']; M['paginas'][pos:pos] = novas
M['artigos'] = quadros
for r in fora: M.get('ld', {}).pop(r, None)
for p in M['paginas']:                      # links das outras páginas para artigos do modelo que saíram: vão para a página de conteúdos
    for b in p.get('blocos') or []:
        if b.get('html'):
            for r in fora: b['html'] = b['html'].replace(f'"#/{r}"', '"#/conteudos"')
json.dump(M, open(mp, 'w', encoding='utf-8'), ensure_ascii=False)
print(f'artigos próprios: {len(novas)} entraram no lugar de {len(velhos)} do modelo')
