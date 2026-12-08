// classifica.js — separa o que o cliente perguntou (mesma funcao colada no varre.js).
// Devolve { assuntos: [...], eliel: true/false, motivo }. eliel = true: nao responder, vai para o resumo.
const norm = t => (t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const ASSUNTOS = {
  preco: /\b(quanto (fica|custa|e|sai|seria|cobra|ficaria|custaria|sairia|voce cobra)|qual (o |e o |seria o )?(valor|preco|investimento)|valor|valores|preco|precos|investimento|orcamento|custo)\b/,
  dominio: /\b(dominio|registro ?br|\.com(\.br)?|endereco do site|link proprio)\b/,
  hospedagem: /\b(hospedagem|hospedar|hospeda|mensalidade|mensal|por mes|taxa|anuidade|cobranca todo mes)\b/,
  manutencao: /\b(manutencao|suporte|alterac\w*|alterar depois|mudar depois|atualizar depois|trocar depois|se eu precisar (mudar|alterar|trocar))\b/,
  pagamento: /\b(parcel\w*|pix|cartao|forma(s)? de pagamento|como (e o|funciona o)? ?pagamento|como pago|como (eu )?pago|entrada|a vista|boleto)\b/,
  prazo: /\b(prazo|quanto tempo|quando fica pronto|fica pronto quando|demora|em quantos dias|entrega em)\b/,
  google: /\b(perfil (no |do )?google|google meu negocio|google maps|atualizacao do (perfil|google)|o que e (essa|a) atualizacao)\b/,
  dono: /\b((o )?site (e|fica|vai ser) meu|no meu nome|fica comigo|sou dono)\b/
};
const ELIEL = /\b(desconto|caro|barato|menos|abaixa|faz por|fechar|fechado|fecho|vamos fazer|pode fazer|contrato|vou pensar|pensar|depois (te|eu) (falo|aviso|retorno)|loja|ecommerce|e-commerce|blog|wordpress|e-?mail|instagram|trafego|anuncio|logo|cor|cores|foto minha|minha foto|nao gostei|ja tenho|nao tenho interesse|sem interesse|nao quero|nao preciso|golpe|confi\w*|cnpj|nota fiscal|reuniao|ligar|ligacao|audio)\b/;
function classifica(texto) {
  const n = norm(texto).replace(/\s+/g, ' ').trim();
  if (!n) return { assuntos: [], eliel: true, motivo: 'vazio' };
  if (n.length > 160) return { assuntos: [], eliel: true, motivo: 'mensagem longa' };
  const assuntos = Object.keys(ASSUNTOS).filter(k => ASSUNTOS[k].test(n));
  const bloqueio = n.match(ELIEL);
  if (bloqueio) return { assuntos, eliel: true, motivo: 'fala de "' + bloqueio[0] + '"' };
  if (!assuntos.length) return { assuntos, eliel: true, motivo: 'nao e pergunta da tabela' };
  return { assuntos, eliel: false, motivo: '' };
}
if (typeof module !== 'undefined') module.exports = { classifica, norm };
