# -*- coding: utf-8 -*-
import json, re, os
R = '/home/claude/site-artigos/dados'; HOJE = '2027-01-01'; P = 'https://www.planalto.gov.br/ccivil_03/'
F = dict(cdc=P+'leis/l8078compilado.htm', d7962=P+'_ato2011-2014/2013/decreto/d7962.htm', l9656=P+'leis/l9656.htm', ctn=P+'leis/l5172compilado.htm',
 lef=P+'leis/l6830.htm', lc123=P+'leis/lcp/lcp123.htm', l7713=P+'leis/l7713compilada.htm', l4591=P+'leis/l4591.htm', l8245=P+'leis/l8245.htm',
 cc=P+'leis/2002/l10406compilada.htm', cpc=P+'_ato2015-2018/2015/lei/l13105compilada.htm', clt=P+'decreto-lei/del5452compilado.htm',
 l8213=P+'leis/l8213cons.htm', ec103=P+'constituicao/emendas/emc/emc103.htm', loas=P+'leis/l8742compilado.htm', ctb=P+'leis/l9503compilado.htm',
 cpp=P+'decreto-lei/del3689compilado.htm', cp=P+'decreto-lei/del2848compilado.htm', l9099=P+'leis/l9099.htm', l11340=P+'_ato2004-2006/2006/lei/l11340.htm',
 lep=P+'leis/l7210.htm', l11343=P+'_ato2004-2006/2006/lei/l11343.htm', l11101=P+'_ato2004-2006/2005/lei/l11101.htm', l9279=P+'leis/l9279.htm',
 l10820=P+'leis/2003/l10.820.htm', dl911=P+'decreto-lei/1965-1988/del0911.htm', l9514=P+'leis/l9514.htm', l14690=P+'_ato2023-2026/2023/lei/l14690.htm',
 lgpd=P+'_ato2015-2018/2018/lei/l13709.htm', mci=P+'_ato2011-2014/2014/lei/l12965.htm', l8036=P+'leis/l8036consol.htm', l12506=P+'_ato2011-2014/2011/lei/l12506.htm',
 l4090=P+'leis/l4090.htm', l4749=P+'leis/l4749.htm', l7998=P+'leis/l7998.htm', l12016=P+'_ato2007-2010/2009/lei/l12016.htm', l9784=P+'leis/l9784.htm',
 l8112=P+'leis/l8112cons.htm', l8429=P+'leis/l8429.htm', l14133=P+'_ato2019-2022/2021/lei/l14133.htm', l6766=P+'leis/l6766.htm', l6015=P+'leis/l6015compilada.htm', cpc0=P+'_ato2015-2018/2015/lei/l13105compilada.htm')
UN = r'\d[\d.,]*\s*(?:%|por cento|dias? úteis|dias?|meses|mês|anos?|horas?|minutos?|salários? mínimos?|reais|vezes|pontos?|km/h|parcelas?|m²|hectares|contribuições|membros|sócios?)|R\$\s*[\d.,]+'
def arts_de(lei):
    o = []
    for m in re.finditer(r'arts?\.\s*([^§;(]+)', lei):
        o += [x.rstrip('.') for x in re.findall(r'\d[\d.]*(?:-[A-Z])?', m.group(1))]
    return list(dict.fromkeys(o))
def area(cod, nome, casa, como, fatos, artigos, pend=()):
    fs, ids = [], set()
    for f in fatos:
        fid, fk, lei, t = f[:4]; obs = f[4] if len(f) > 4 else ''
        assert fid not in ids, fid; ids.add(fid); a = arts_de(lei); assert a, (fid, lei)
        fs.append(dict(id=fid, t=t, lei=lei, arts=a, fonte=F[fk], conferido=HOJE, nums=[x.strip().rstrip('.,') for x in re.findall(UN, t)], obs=obs, status='ok'))
    As, aids = [], [x[0] for x in artigos]; assert len(set(aids)) == len(aids)
    for x in artigos:
        aid, papel, busca, tit, pergs, fat, liga, ang, ch = x[:9]
        d = dict(id=aid, papel=papel, busca=busca, titulo=tit, perguntas=pergs, fatos=fat.split(), liga=liga.split(), angulos=ang, chaves=[c.strip() for c in ch.split(',') if c.strip()])
        if len(x) > 9: d['grupo'] = x[9]
        for i in d['fatos']: assert i in ids, (aid, i)
        for i in d['liga']: assert i in aids, (aid, 'liga', i)
        assert len(d['fatos']) >= 4, (aid, 'poucos fatos'); assert len(ang) == 3, aid; assert len(pergs) >= 4, aid
        As.append(d)
    assert sum(a['papel'] == 'principal' for a in As) == 1 and len(As) >= 12, (cod, len(As))
    usados = {i for a in As for i in a['fatos']}; sobra = ids - usados
    json.dump(dict(area=cod, nome=nome, casa=casa, artigos=As), open(f'{R}/mapa/{cod}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(dict(area=cod, nome=nome, conferido=HOJE, como=como, fatos=fs, pendencias=[dict(id=a, assunto=b, porque=c) for a, b, c in pend]), open(f'{R}/fatos/{cod}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{cod}: {len(As)} artigos, {len(fs)} fatos, {len(pend)} pendências' + (f' · fatos sem artigo: {sorted(sobra)}' if sobra else ''))
