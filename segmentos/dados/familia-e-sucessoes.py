A='direito-civil'; F='familia-e-sucessoes'
SEG=dict(key='civ',nome='Família e Sucessões',slug=A,curto='Família',pz_h2=('Prazos de família e herança:','pensão e inventário'),
 prazos=[('3','dias',3,'Para o devedor pagar, provar que pagou ou justificar, na cobrança de pensão com pedido de prisão.','Código de Processo Civil, art. 528',A+'/pensao-alimenticia'),
  ('2','meses',60,'Para abrir o inventário depois do falecimento.','Código de Processo Civil, art. 611',A+'/inventario'),
  ('12','meses',365,'Para concluir o inventário, contados da abertura. O juiz pode prorrogar.','Código de Processo Civil, art. 611',A+'/inventario'),
  ('2','anos',730,'Para cobrar cada parcela de pensão vencida.','Código Civil, art. 206, § 2º',A+'/pensao-alimenticia')],
 caminhos=('Acordo','Cartório','Justiça'),frentes=('Divórcio','Filhos','Inventário','Testamento'))
TERR=[[(F,0)],[(F,2),(F,1)],[(F,3)],[(F,None,'Testamento e planejamento')]]
import sys; sys.path.insert(0,'/home/claude/seg/ch'); import dados_pg as G
PROB=[dict(p,porta={'Divórcio':0,'Pensão alimentícia':1,'Inventário':2}[p['nome']]) for p in G.PROB if p['ar']=='civ']; ART=[dict(x) for x in G.ART if x['ar']=='civ']
