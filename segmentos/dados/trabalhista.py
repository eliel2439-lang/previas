A='direito-trabalhista'; R,E='reclamacoes-trabalhistas','defesa-de-empresas-e-compliance'
SEG=dict(key='trab',nome='Direito Trabalhista',slug=A,curto='Trabalhista',pz_h2=('Prazos trabalhistas:','rescisão, ação e recurso'),
 prazos=[('8','dias',8,'Para recorrer da sentença trabalhista ao Tribunal Regional do Trabalho.','CLT, art. 895',A+'/'+E),
  ('10','dias',10,'Para a empresa pagar as verbas da rescisão, contados do término do contrato.','CLT, art. 477, § 6º',A+'/rescisao'),
  ('2','anos',730,'Para entrar com a ação trabalhista depois da saída do emprego.','Constituição Federal, art. 7º, XXIX',A+'/rescisao'),
  ('5','anos',1825,'Período de trabalho que a ação alcança, contado para trás.','Constituição Federal, art. 7º, XXIX',A+'/'+R)],
 caminhos=('Acordo','Audiência','Recurso'),frentes=('Rescisão','Jornada','Vínculo','Empresas'))
TERR=[[(R,0)],[(R,1)],[(R,3),(R,2)],[(E,0),(E,1)]]
import sys; sys.path.insert(0,'/home/claude/seg/ch'); import dados_pg as G
PROB=[dict(p,porta={'Rescisão':0,'Horas extras':1}[p['nome']]) for p in G.PROB if p['ar']=='trab']; ART=[dict(x) for x in G.ART if x['ar']=='trab']
