#!/usr/bin/env python3
"""modelo.py <conteudo.json> <entrada.json> <saida modelo.json> [--fotos f1,f2,...] [--logo arquivo]
Modelo neutro do site (o que toda base precisa), a partir do conteúdo tirado do site montado pelo kit."""
import re,sys,json,unicodedata,urllib.parse
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI']
def slug(s):
    s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    return re.sub(r'[^a-z0-9]+','-',s).strip('-')
def rota_de(h):
    if not h: return None
    if h.startswith('#/'): return h[2:]
    return None
def tipo(r):
    if r=='': return 'home'
    if r=='404': return '404'
    if r.startswith('conteudos/'): return 'artigo'
    if r in('conteudos','ferramentas','contato','o-escritorio'): return r
    if r=='perguntas-frequentes': return 'faq'
    if r in('politica-de-privacidade','termos-de-uso'): return 'legal'
    if 'online' in r: return 'online'
    if re.search(r'(^|-)em-[a-z]',r) or r.startswith('advog'): return 'cidade'
    return 'assunto' if '/' in r else 'area'
def p_curto(h): return h.split(':')[0][:44]
def grupo(b,sig=None,minimo=2):
    gs=[g for g in b.get('grupos',[]) if (sig is None or g['sig'].startswith(sig)) and g['n']>=minimo]
    return gs[0]['itens'] if gs else []
def main(fc,fe,fo):
    C=json.load(open(fc,encoding='utf-8')); E=json.load(open(fe,encoding='utf-8'))
    R={r['rota']:r for r in C['rotas']}
    def B(rota,cls):
        for b in R.get(rota,{}).get('blocos',[]):
            if cls in b['cls'].split() or cls in b['cls']: return b
        return None
    ld=C['ld_site'][0]; ad=ld.get('address',{})
    tel=re.sub(r'\D','',E['telefone']); wa=C['dados']['wa']
    cid=ad.get('addressLocality') or ''; uf=ad.get('addressRegion') or ''
    partes=[x.strip() for x in re.split(r'\s+-\s+|,\s*(?=\d{5}-)',E.get('endereco') or '') if x.strip()]
    bairro=(C['meta'].get('geo.placename') or '').split(',')[0].strip() if ',' in (C['meta'].get('geo.placename') or '') else ''
    oab=E.get('oab')
    cli={'nome':E['nome'],'pessoa':E.get('pessoa'),'curta':E.get('curta') or E['nome'],'genero':E.get('genero','m'),
         'cidade':cid,'uf':uf,'bairro':bairro,'rua':ad.get('streetAddress'),'cep':ad.get('postalCode'),
         'tel':tel,'tel_fmt':E['telefone'],'wa':wa,'oab':(f'OAB/{uf} {oab}' if oab else None),
         'email':E.get('email'),'instagram':E.get('instagram'),'horario':E.get('horario'),
         'site':C['dados'].get('site') or C.get('canonical'),'slug':slug(E['nome']),'ola':C['dados']['waPadrao'].split('.')[0]+'.',
         'waPadrao':C['dados']['waPadrao'],'cidades':[c['name'] for c in (lambda a:a if isinstance(a,list) else [a])(ld.get('areaServed') or []) if isinstance(c,dict) and c.get('@type')=='City' and c.get('name') and c['name']!=cid],
         'maps':('https://www.google.com/maps/search/?api=1&query='+urllib.parse.quote(', '.join(x for x in [ad.get('streetAddress'), f"{cid} - {uf}" if cid else '', ad.get('postalCode')] if x))) if ad.get('streetAddress') or cid else None}
    M={'cli':cli,'ld_site':C['ld_site'],'ld':C['ld'],'meta':C['meta'],'termos':C['dados'].get('termos',{})}
    # situações (funil)
    fc_=C.get('fotoCaso',{})
    sits=[]
    for i,t in enumerate(C['dados'].get('triagem',[])):
        res=t.get('res',{})
        sits.append({'id':slug(t['titulo'])[:40],'num':ROM[i],'titulo':t['titulo'],'curto':t['titulo'],'area':t.get('area'),
            'perguntas':t.get('perguntas',[]),'foto':(re.search(r'photo-[\w-]+',fc_.get(t['id'],'')) or [None])[0] if fc_.get(t['id']) else None,
            'resultado':{'rota':res.get('caminho') or '','titulo':res.get('nome') or t['titulo'],'passos':res.get('passos',[]),'documentos':res.get('docs',[]),'prazo':res.get('prazo') or '','nome':res.get('nome') or ''},
            'whatsapp':t.get('wa') or cli['waPadrao']})
    M['situacoes']=sits
    M['docs']=[{'id':slug(d['titulo']),'t':d['titulo'],'rota':d.get('caminho') or '','wa':f"{cli['ola']} Quero orientação sobre {d['titulo'].lower()} e já separei alguns documentos.",'itens':d['itens']} for d in C['dados'].get('docs',[])]
    # página inicial
    h=R['']; capa=B('','cr-capa') or h['blocos'][0]
    # 29/dez/2026: a chamada era o parágrafo MAIS COMPRIDO da capa. Com nome e horário longos, o cartão de assinatura ("Escritório · OAB/SP ... Segunda a quinta...")
    # ficava maior que a chamada de verdade e ia para a capa do site. Assinatura, OAB e horário não são chamada.
    _ps=[x for x in capa['ps'] if not re.search(r'OAB|\d{1,2}h\b|\d{4,5}-\d{4}',x)] or capa['ps']
    lead=max(_ps,key=len) if _ps else ''
    M['home']={'title':h['title'],'desc':h['desc'],'h1':h['h1'],'lead':lead,'wa':h['wa']}
    t=B('','cr-terr')
    M['assuntos']=[{'t':i['t'],'d':i['d'],'rota':rota_de(i['href']),'foto':i['foto']} for i in grupo(t,'article')] if t else []
    M['assuntos_h2']=t['h2'] if t else ''
    e=B('','cr-etapas')
    M['etapas']={'olho':e['olho'],'h2':e['h2'],'sub':(e['ps'] or [''])[0],'itens':[{'t':i['t'],'d':i['d'],'lis':i['lis']} for i in grupo(e,'article') if i['lis']]} if e else None
    p=B('','cr-prazos'); M['prazos']={'olho':p['olho'],'h2':p['h2'],'ps':p['ps']} if p else None
    mp=B('','cr-mapa')
    M['online']={'olho':mp['olho'],'h2':mp['h2'],'paineis':[{'t':i['t'],'d':i['d']} for i in grupo(mp,'div.mp-p')]} if mp else None
    ch=B('','hm-chamada'); M['chamada']={'olho':ch['olho'],'h2':ch['h2'],'p':(ch['ps'] or [''])[0]} if ch else None
    # páginas
    pags=[]
    for r in C['rotas']:
        if r['rota']=='': continue
        tp=tipo(r['rota']); bl=r['blocos']; topo=bl[0] if bl else {}
        pg={'rota':r['rota'],'tipo':tp,'title':r['title'],'desc':r['desc'],'h1':r['h1'],'wa':r['wa'],'olho':topo.get('olho',''),
            'lead':(max(topo.get('ps') or [''],key=len)),'pontos':topo.get('lis',[]),'foto':topo.get('foto'),'blocos':[]}
        for b in bl[1:]:
            c=b['cls']
            if 'cr-secnav' in c or 'hm-faixa' in c or b['n']<40: continue
            k='texto'
            if b['faq']: k='faq'
            if 'cr-mesa' in c: k='funil'
            elif 'cr-ga' in c or 'cr-es-areas' in c or 'cr-ct-areas' in c: k='assuntos'
            elif 'cr-docs' in c or 'fq-faixa-s' in c: k='docs'
            elif 'cr-pza' in c: k='prazo'
            elif 'cr-ch' in c or 'chamada' in c: k='chamada'
            elif 'ps-abas' in c: k='abas'
            elif 'lc-saber' in c: k='cartoes'
            elif 'cr-quem' in c: k='quem'
            elif 'cr-compr' in c: k='compromissos'
            elif 'cr-onde' in c or 'ct-chegar' in c: k='onde'
            elif 'art-leia' in c or 'cr-mosaico' in c or (b['olho'] in('Para ler','Leia também')): k='artigos'
            elif 'ct-portas' in c: k='portas'
            elif 'ct-como' in c: k='como'
            elif 'ct-mont' in c: k='montador'
            elif 'bb-trilhas' in c: k='trilhas'
            elif 'art-fim' in c: k='fim'
            o={'k':k,'olho':b['olho'],'h2':b['h2'],'ps':b['ps'],'lis':b['lis'],'faq':b['faq'],'html':b.get('html',''),'foto':b.get('foto')}
            if k=='abas': o['itens']=[{'t':i['t'],'d':i['d'],'lis':i['lis'],'ps':i['ps'],'wa':None} for i in grupo(b,'div.ab-p')]
            if k=='cartoes': o['itens']=[{'t':i['t'],'d':i['d'],'foto':i['foto'],'rota':rota_de(i['href'])} for g in b['grupos'][:1] for i in g['itens']]
            if k=='docs': o['listas']=[g['itens'] for g in b['grupos'] if g['sig'].startswith('ul')]; o['abas']=[i['t'] for i in grupo(b,'button')]
            pg['blocos'].append(o)
        pags.append(pg)
    M['paginas']=pags
    M['artigos']=[{'t':p['h1'],'rota':p['rota'],'foto':p['foto'],'resumo':p['lead'],'area':p['olho'],'pontos':p['pontos']} for p in pags if p['tipo']=='artigo']
    M['cidades']=[{'nome':re.split(r'\bem\s+',p['h1'].split(':')[0].split(' com ')[0])[-1].strip(),'rota':p['rota'],'h1':p['h1']} for p in pags if p['tipo']=='cidade']
    vistos=set(); cs=[]
    for x in M['cidades']:
        if x['nome'] in vistos: x['nome']=p_curto(x['h1'])
        vistos.add(x['nome']); cs.append(x)
    M['cidades']=cs
    fq=[p for p in pags if p['tipo']=='faq']
    M['faq']=[q for b in (fq[0]['blocos'] if fq else []) for q in b['faq']]
    M['areas']=[{'nome':p['olho'] if p['olho'] not in('','Área de atuação') else p['h1'].split(':')[0],'h1':p['h1'],'rota':p['rota'],'lead':p['lead'],
                 'assuntos':[q for q in pags if q['tipo']=='assunto' and q['rota'].startswith(p['rota']+'/')]} for p in pags if p['tipo']=='area']
    for a in M['areas']:
        a['nome']=a['h1'].split(':')[0].strip()
        a['assuntos']=[{'t':q['h1'],'rota':q['rota'],'lead':q['lead']} for q in a['assuntos']]
    # cartão de assunto leva à página DELE: quando o site montado manda vários cartões para a mesma página, cada um vai para a página
    # do assunto com o nome mais parecido; sem página própria, vai para a página da área (nunca para a página de outro assunto)
    rotas_assunto=[p['rota'] for p in pags if p['tipo']=='assunto']; area0=next((p['rota'] for p in pags if p['tipo']=='area'),'')
    def perto(t):
        pt=set(w for w in slug(t).split('-') if len(w)>3); melhor,nota=None,0
        for r in rotas_assunto:
            pr=set(w for w in r.split('/')[-1].split('-') if len(w)>3); n=len(pt&pr)/max(1,len(pt))
            if n>nota: melhor,nota=r,n
        return melhor if nota>=.5 else None
    from collections import Counter
    for lista in [M['assuntos']]+[b.get('itens',[]) for p in pags for b in p['blocos'] if b.get('k')=='cartoes']:
        rep=Counter(x.get('rota') for x in lista)
        for x in lista:
            if x.get('rota') and rep[x['rota']]>1:
                x['rota']=perto(x['t']) or (x['rota'].split('/')[0] if '/' in x['rota'] else area0) or x['rota']
            elif not x.get('rota') and x.get('t'): x['rota']=perto(x['t'])   # cartão sem link que é o nome de um assunto vira link para a página dele
    json.dump(M,open(fo,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    return M
if __name__=='__main__':
    M=main(*sys.argv[1:4])
    print(json.dumps(M['cli'],ensure_ascii=False)[:900])
    print('situações',[(s['id'],s['foto']) for s in M['situacoes']][:4]); print('assuntos',[a['t'] for a in M['assuntos']]); print('etapas',len(M['etapas']['itens']) if M['etapas'] else 0)
    print('artigos',M['artigos'][0]['t'] if M['artigos'] else None,'| cidades',M['cidades'],'| faq',len(M['faq']),'| áreas',[(a['nome'],[x['t'] for x in a['assuntos']]) for a in M['areas']])
    for p in M['paginas']: print(' ',p['rota'][:44].ljust(44),p['tipo'].ljust(10),[b['k'] for b in p['blocos']])
