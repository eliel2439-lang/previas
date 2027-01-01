A='direito-do-consumidor'; C,S,O='conflitos-bancarios-e-financeiros','planos-de-saude-e-seguros','compras-online-e-golpes-digitais'
SEG=dict(key='cons',nome='Direito do Consumidor',slug=A,curto='Consumidor',pz_h2=('Prazos do consumidor:','desistência, defeito e reparação'),
 prazos=[('7','dias',7,'Para desistir de uma compra feita pela internet ou fora da loja.','Código de Defesa do Consumidor, art. 49',A+'/'+O),
  ('30','dias',30,'Para reclamar de defeito aparente em produto ou serviço não durável.','Código de Defesa do Consumidor, art. 26, I',A+'/'+O),
  ('90','dias',90,'Para reclamar de defeito aparente em produto ou serviço durável.','Código de Defesa do Consumidor, art. 26, II',A+'/'+O),
  ('5','anos',1825,'Para pedir reparação por dano causado por produto ou serviço.','Código de Defesa do Consumidor, art. 27',A+'/'+C)],
 caminhos=('Acordo','Procon','Justiça'),frentes=('Bancos','Dívidas','Saúde','Internet'))
TERR=[[(C,0)],[(C,1),(C,2)],[(S,0),(S,1),(S,2)],[(O,0),(O,1),(O,2),(O,3)]]
import sys; sys.path.insert(0,'/home/claude/seg/ch'); import dados_pg as G
PROB=[dict(p,porta={'Nome negativado':1,'Golpe do Pix':3}[p['nome']]) for p in G.PROB if p['ar']=='cons']; ART=[dict(x) for x in G.ART if x['ar']=='cons']
