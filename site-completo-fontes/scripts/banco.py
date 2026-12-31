#!/usr/bin/env python3
"""banco.py - banco de fotos já vistas (etapa1/dados/banco-fotos.json): 239 fotos de banco olhadas uma por uma, com o tema,
se tem rosto e se serve (ok), se tem cara de outro país ou texto em inglês (fora) ou se é preto e branco (pb).

Para que serve:
1. variar as fotos entre clientes da mesma área: foto de um tema que tem várias fotos equivalentes (celular, documentos, assinatura,
   aperto de mão, agenda, chamada de vídeo, mãos de idoso, família, obra, chaves de casa, trânsito, cartão, livros de Direito...)
   é trocada por outra do mesmo tema, escolhida pelo número do cliente (sempre a mesma para o mesmo cliente, outra para o próximo);
2. a folha de fotos marca as que já estão no banco: só as novas precisam ser vistas, e o site que só usa fotos do banco já sai com as fotos vistas;
3. fotos para as peças que pedem foto ligada a um assunto fixo (etapas do atendimento: celular, agenda, documentos, aperto de mão).
Foto nova vista e aprovada: acrescentar no banco com o tema; reprovada: status "fora"."""
import json, os, random, re
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ = f'{SK}/etapa1/dados/banco-fotos.json'
# temas em que as fotos são equivalentes entre si (trocar uma pela outra não muda o sentido do texto)
TROCAVEIS = {'celular', 'documentos', 'assinatura', 'acordo', 'agenda', 'online', 'idoso', 'familia', 'trabalho-obra', 'imovel', 'transito',
             'banco-cartao', 'justica', 'hospital', 'calculo', 'comercio', 'reuniao', 'trabalho-escritorio'}

def carrega():
    try: return json.load(open(ARQ, encoding='utf-8'))
    except Exception: return {}

def vista(fid, B=None):
    B = carrega() if B is None else B
    return (B.get(fid) or {}).get('status') == 'ok'

def do_tema(tema, B=None, sem_rosto=True, tirar=()):
    B = carrega() if B is None else B
    return [k for k, v in B.items() if v.get('status') == 'ok' and v['temas'][0] == tema and not (sem_rosto and v.get('rosto')) and k not in tirar]

def slots(M):
    """todos os lugares do conteúdo que guardam uma foto de banco: (dono, chave)"""
    out = []
    for q in M.get('assuntos', []): out.append((q, 'foto'))
    for q in M.get('situacoes', []): out.append((q, 'foto'))
    for a in M.get('artigos', []): out.append((a, 'foto'))
    for p in M.get('paginas', []):
        out.append((p, 'foto'))
        for b in p.get('blocos', []):
            if isinstance(b.get('foto'), str): out.append((b, 'foto'))
            for it in b.get('itens') or []:
                if isinstance(it, dict) and isinstance(it.get('foto'), str): out.append((it, 'foto'))
    return [(d, k) for d, k in out if isinstance(d.get(k), str) and d[k].startswith('photo-')]

def varia(M, semente, taxa=.65):
    """troca parte das fotos por outras do mesmo tema já vistas, pelo número do cliente; a mesma foto do modelo vira a mesma foto nova
    em todo o site (o cartão e a página do assunto continuam com a mesma imagem). Devolve quantas trocou."""
    B = carrega()
    if not B: return 0
    rnd = random.Random(str(semente))
    ss = slots(M); usadas = {d[k] for d, k in ss}
    mapa = {}
    for x in sorted(usadas):
        b = B.get(x)
        if not b or b.get('status') != 'ok' or b['temas'][0] not in TROCAVEIS or rnd.random() > taxa: continue
        cands = [y for y in do_tema(b['temas'][0], B) if y not in usadas and y not in mapa.values()]
        if not cands: continue
        mapa[x] = cands[rnd.randrange(len(cands))]
    for d, k in ss:
        if d[k] in mapa: d[k] = mapa[d[k]]
    for a in M.get('artigos', []):   # o artigo usa a mesma foto da página dele
        p = next((p for p in M.get('paginas', []) if p.get('rota') == a.get('rota')), None)
        if p and p.get('foto'): a['foto'] = p['foto']
    return len(mapa)

ETAPAS = [   # palavras do texto da etapa -> tema da foto (a primeira que casar)
    (r'whats|telefone|liga|mensagem|conta o caso|contato|fala', 'celular'),
    (r'marcad|agenda|hor[aá]rio|data|conversa .*marc', 'agenda'),
    (r'v[ií]deo|on-?line|chamada', 'online'),
    (r'document|l[eê]|an[aá]lise|confer|papel|prazo', 'documentos'),
    (r'assin|contrat|procura[çc]', 'assinatura'),
    (r'orienta|caminho|acordo|proposta|resposta|decide|define|segue|acompanha', 'acordo'),
]
def fotos_etapas(itens, semente, tirar=()):
    """uma foto ligada a cada etapa (sem rosto, sem repetir); None se alguma etapa não casar com um tema"""
    B = carrega(); rnd = random.Random(str(semente) + 'etapas'); out = []; usadas = set(tirar)
    for it in itens:
        tx = (it.get('t', '') + ' ' + it.get('d', '')).lower(); tema = None
        for rx, t in ETAPAS:
            if re.search(rx, tx): tema = t; break
        cands = [y for y in do_tema(tema, B) if y not in usadas] if tema else []
        if not cands: return None
        y = cands[rnd.randrange(len(cands))]; usadas.add(y); out.append(y)
    return out

TEMAS_TEXTO = [   # palavras do texto de um quadro -> tema da foto (o mais específico primeiro)
    (r'invent[aá]rio|heran[cç]a|testament|sucess|partilha', 'heranca'),
    (r'div[oó]rcio|pens[aã]o aliment|guarda|fam[ií]lia|uni[aã]o est[aá]vel|filho', 'familia'),
    (r'contrato|assinatura|procura[cç]', 'assinatura'),
    (r'banc|empr[eé]stimo|juros|negativ|cart[aã]o|financiament|d[ií]vida|endivid', 'banco-cartao'),
    (r'plano de sa[uú]de|hospital|cirurgia|m[eé]dic|incapacidade|doen[cç]a|aux[ií]lio|per[ií]cia|laudo', 'hospital'),
    (r'compra|internet|consumidor|produto|entrega|loja', 'compra-online'),
    (r'aposentad|idade|idos|bpc|loas|benef[ií]cio|inss|previd', 'idoso'),
    (r'empresa|compliance|empregador|neg[oó]cio|societ', 'empresa'),
    (r'trabalh|empregad|rescis|hora extra|demiss|carteira', 'trabalho-obra'),
    (r'im[oó]ve|aluguel|despejo|usucapi|condom[ií]nio|escritura', 'imovel'),
    (r'tr[aâ]nsito|multa|cnh|habilita|ve[ií]culo|acidente de', 'transito'),
    (r'acordo|negocia|media[cç]|concilia', 'acordo'),
    (r'criminal|pris[aã]o|flagrante|pol[ií]cia|inqu[eé]rito|j[uú]ri', 'justica'),
    (r'tributo|imposto|fiscal|receita', 'calculo'),
    (r'documento|certid|ferramenta|checklist|lista', 'documentos'),
    (r'on-?line|v[ií]deo|dist[aâ]ncia|remot', 'online'),
    (r'contato|whatsapp|telefone|mensagem', 'celular'),
]
def foto_por_texto(texto, semente, tirar=(), B=None):
    """foto já vista ligada ao texto de um quadro sem foto (sem rosto, sem repetir na página); None se nenhuma palavra casar"""
    B = carrega() if B is None else B; t = (texto or '').lower()
    for rx, tema in TEMAS_TEXTO:
        if re.search(rx, t):   # a primeira palavra que casa decide o assunto; sem foto livre dele, só temas vizinhos (nunca o assunto de outra regra)
            for tm in [tema] + VIZINHOS.get(tema, []):
                cs = [y for y in do_tema(tm, B) if y not in tirar] or [k for k, v in B.items() if v.get('status') == 'ok' and tm in v['temas'] and not v.get('rosto') and k not in tirar]
                if cs: return cs[random.Random(str(semente) + t[:40]).randrange(len(cs))]
            return None
    return None
VIZINHOS = {'hospital': ['saude', 'remedio', 'pericia'], 'heranca': ['documentos'], 'familia': ['apoio', 'idoso'], 'empresa': ['reuniao', 'trabalho-escritorio', 'comercio'],
            'trabalho-obra': ['trabalho-industria', 'trabalho-escritorio'], 'compra-online': ['entrega', 'banco-cartao'], 'banco-cartao': ['calculo'], 'idoso': ['apoio'],
            'assinatura': ['acordo', 'documentos'], 'imovel': ['chave'], 'justica': ['documentos'], 'acordo': ['assinatura'], 'calculo': ['tributario', 'documentos']}
