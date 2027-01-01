A='direito-bancario'; R,B,D='revisao-de-contratos-e-juros','busca-e-apreensao-de-veiculos','dividas-consignado-e-golpes'
SEG=dict(key='cons',nome='Direito Bancário',slug=A,curto='Bancário',pz_h2=('Prazos em contratos com banco:','veículo, desistência e reparação'),
 prazos=[('5','dias',5,'Para pagar a dívida pendente e ter o veículo de volta depois da apreensão.','Decreto-Lei 911/1969, art. 3º, § 2º',A+'/'+B),
  ('7','dias',7,'Para desistir de empréstimo ou cartão contratado por telefone ou pela internet.','Código de Defesa do Consumidor, art. 49',A+'/'+R),
  ('15','dias',15,'Para apresentar a defesa no processo de busca e apreensão.','Decreto-Lei 911/1969, art. 3º, § 3º',A+'/'+B),
  ('5','anos',1825,'Para pedir reparação por dano causado por falha no serviço do banco.','Código de Defesa do Consumidor, art. 27',A+'/'+D)],
 conserta=[('<h3>Superendividamento e negativação</h3>','<h3>Dívidas e negativação</h3>')],caminhos=('Acordo','Banco','Justiça'),frentes=('Contratos','Veículos','Dívidas','Fraudes'))
TERR=[[(R,0),(R,2)],[(B,0),(B,1),(B,2)],[(D,2),(D,0),(R,1)],[(D,1),(D,3)]]
CDC='https://www.planalto.gov.br/ccivil_03/leis/l8078compilado.htm'
import sys; sys.path.insert(0,'/home/claude/seg/ch'); import dados_pg as G
_px=dict(next(p for p in G.PROB if p['nome']=='Golpe do Pix')); _px.update(r=A+'/golpe-do-pix',pai=A+'/'+D,ar='cons',porta=3,ico='escudo')
PROB=[
 dict(r=A+'/busca-e-apreensao',pai=A+'/'+B,aba='Busca e apreensão',porta=1,ico='chave',nome='Busca e apreensão',assunto='busca e apreensão do veículo',art='a',foto='sit:1',alt='',fdoc=49,
  tt='Busca e apreensão de veículo em Congonhinhas: prazos e defesa',
  desc='Advogado para busca e apreensão de veículo financiado em Congonhinhas: notificação, prazo de 5 dias para pagar, 15 dias para a defesa e documentos. Presencial e on-line.',
  h1=['Busca e apreensão:','os prazos depois que o carro é levado'],
  lead='No financiamento, o atraso pode levar o banco a pedir o veículo na Justiça. Escolha abaixo a frase que combina com o seu momento.',
  sit=[['Recebi a notificação de atraso','No financiamento com alienação fiduciária, o atraso comprovado por notificação permite ao banco pedir a busca e apreensão (Decreto-Lei 911/1969, arts. 2º, § 2º, e 3º). É o momento de conferir o valor cobrado e negociar.','Recebi uma notificação de atraso do financiamento do veículo.'],
       ['O oficial de Justiça levou o carro','A partir da apreensão, há 5 dias para pagar a dívida pendente e ter o veículo de volta e 15 dias para apresentar a defesa (Decreto-Lei 911/1969, art. 3º, §§ 2º e 3º).','Meu veículo foi apreendido pelo banco.'],
       ['Estou com parcelas atrasadas e quero evitar a apreensão','Antes do processo ainda é possível renegociar. Guarde os boletos pagos e peça a planilha da dívida por escrito.','Estou com parcelas do financiamento atrasadas e quero evitar a apreensão.'],
       ['Acho que o valor cobrado está errado','A defesa pode discutir o valor cobrado, os encargos e a regularidade da notificação. Para isso é preciso o contrato e os comprovantes do que foi pago.','Acho que o valor cobrado no financiamento do veículo está errado.']],
  fatos=[['5','dias','Prazo para pagar a dívida pendente e ter o veículo de volta depois da apreensão.','Decreto-Lei 911/1969, art. 3º, § 2º'],
         ['15','dias','Prazo para apresentar a defesa no processo de busca e apreensão.','Decreto-Lei 911/1969, art. 3º, § 3º'],
         ['Vale o CDC','','O Código de Defesa do Consumidor se aplica aos bancos e às financeiras.','Superior Tribunal de Justiça, Súmula 297']],
  passos=[['Conversa e leitura do contrato','O escritório entende em que ponto está a cobrança.'],['Conferência da dívida','Parcelas pagas, encargos e a planilha apresentada pelo banco.'],['Negociação ou defesa','Conforme o prazo e o que os documentos mostram.'],['Prazos depois da apreensão','5 dias para pagar e 15 dias para a defesa.'],['Acompanhamento','O escritório acompanha o processo até o fim.']],
  faq=[['O banco pode pegar o carro sem avisar?','O atraso precisa ser comprovado, em regra por carta enviada ao endereço do contrato (Decreto-Lei 911/1969, art. 2º, § 2º). Com isso, o juiz pode mandar apreender logo no início do processo.'],
       ['Se eu pagar, recebo o carro de volta?','A lei fala em pagar a integralidade da dívida pendente, segundo os valores apresentados pelo banco, em 5 dias (Decreto-Lei 911/1969, art. 3º, § 2º). O que entra nessa conta precisa ser conferido no caso.'],
       ['Quando os prazos começam a contar?','A partir do cumprimento da ordem do juiz, ou seja, da apreensão do veículo.'],
       ['Quais documentos ajudam na defesa?','Contrato, boletos pagos, a notificação recebida e a planilha da dívida apresentada pelo banco.']]),
 _px]
ART=[
 dict(s='desconto-de-consignado-que-nao-contratei',foto='sit:3',alt='',t='Desconto de consignado que não contratei: o que fazer',
  d='O que conferir quando aparece um desconto de empréstimo, cartão ou seguro que você não contratou, o que pedir ao banco e o que separar.',pg=A+'/'+D,assunto='desconto indevido no consignado',min=3,
  res=['Desconto que não foi contratado pode ser contestado.','Para quem recebe do INSS, o extrato fica no Meu INSS.','O que foi pago sem ser devido pode voltar em dobro.'],
  c=[['O que conferir primeiro',['Descontos de empréstimo, cartão ou seguro que não foram contratados podem ser contestados.','Para quem recebe benefício do INSS, o extrato de empréstimos consignados fica no Meu INSS.']],
     ['O que pedir ao banco',['L:Cópia do contrato que gerou o desconto|Suspensão dos descontos|Devolução do que já foi descontado','Registre a reclamação por escrito e guarde o protocolo.']],
     ['Devolução em dobro',['O valor cobrado e pago indevidamente deve ser devolvido em dobro, salvo engano justificável (Código de Defesa do Consumidor, art. 42, parágrafo único).']],
     ['O que separar',['P:Extrato de empréstimos consignados.|Extratos da conta ou do benefício.|Contrato do empréstimo, se tiver.|Protocolos das reclamações.']]],
  cit='Reclamação por escrito e protocolo guardado ajudam a mostrar o que aconteceu.',fontes=[['Código de Defesa do Consumidor, art. 42',CDC]]),
 dict(s='superendividamento-como-renegociar',foto='sit:2',alt='',t='Superendividamento: como funciona a renegociação',
  d='O que a lei chama de superendividamento, como é a renegociação com todos os credores, o que fica de fora e o que separar.',pg=A+'/'+D,assunto='superendividamento',min=3,
  res=['A lei protege quem, de boa-fé, não consegue pagar sem comprometer o básico.','O plano de pagamento pode ter até 5 anos.','Financiamento de imóvel e dívida com garantia real ficam de fora.'],
  c=[['O que é',['Superendividado é quem, de boa-fé, não consegue pagar as dívidas de consumo sem comprometer o mínimo para viver (Código de Defesa do Consumidor, art. 54-A, § 1º). A Lei 14.181/2021 trouxe o tema para o Código.']],
     ['Como é a renegociação',['O consumidor pode pedir uma audiência com todos os credores e apresentar um plano de pagamento de até 5 anos, preservando o mínimo para viver (Código de Defesa do Consumidor, art. 104-A).']],
     ['O que fica de fora',['L:Dívidas com garantia real|Financiamento de imóvel|Crédito rural']],
     ['O que separar',['P:Lista das dívidas, com credor e valor.|Contratos e extratos.|Comprovantes de renda.|Comprovantes das despesas básicas.']]],
  cit='O plano precisa caber na renda e preservar o básico da família.',fontes=[['Código de Defesa do Consumidor, arts. 54-A e 104-A',CDC],['Lei 14.181/2021','https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14181.htm']]),
]
