A='direito-tributario'; I,P,N,E='isencao-de-irpf-doencas-graves','isencoes-pcd','recuperacao-inss-acima-teto','tributacao-e-recuperacao-empresarial'
SEG=dict(key='trib',nome='Direito Tributário',slug=A,curto='Tributário',pz_h2=('Prazos em impostos:','defesa e devolução'),
 prazos=[('30','dias',30,'Para apresentar a defesa contra o auto de infração federal.','Decreto 70.235/1972, art. 15',A+'/'+E),
  ('120','dias',120,'Para entrar com mandado de segurança contra o ato da autoridade.','Lei 12.016/2009, art. 23',A+'/'+E),
  ('2','anos',730,'Para pedir na Justiça a anulação da decisão que negou a devolução do imposto.','Código Tributário Nacional, art. 169',A+'/'+I),
  ('5','anos',1825,'Para pedir de volta o tributo pago a mais ou sem ser devido.','Código Tributário Nacional, art. 168',A+'/'+I)],
 caminhos=('Receita','Recurso','Justiça'),frentes=('IRPF','PCD','INSS','Empresas'))
TERR=[[(I,0),(I,1),(I,2)],[(P,0),(P,1),(P,2)],[(N,0),(N,1)],[(E,0),(E,1)]]
PROB=[];ART=[]
