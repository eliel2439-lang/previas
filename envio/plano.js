// plano.js — na aba do painel (Acesso 1 já logado): lista as cidades do Pará com contatos que ainda faltam.
// Só lê, não registra nada. Devolve JSON {vendedor, mensagem_ok, cidades:[{nome,total,enviados,faltam,status}]}, da que mais falta para a que menos falta.
const UF = 'PA', SEG = 'advogado';
const r = await fetch(`/api/data?mode=state&seg=${SEG}&uf=${UF}`, { credentials: 'same-origin' });
if (!r.ok) { JSON.stringify({ erro: 'painel respondeu ' + r.status + ' (deslogado? o Eliel entra no Acesso 1)' }); }
else {
  const d = await r.json();
  const cidades = Object.entries(d.cidades || {}).map(([nome, c]) => ({ nome, total: c.contatosCount || 0, enviados: c.contatosEnviadosCount || 0, faltam: (c.contatosCount || 0) - (c.contatosEnviadosCount || 0), status: c.status || '' }))
    .filter(c => c.faltam > 0).sort((a, b) => b.faltam - a.faltam);
  JSON.stringify({ vendedor: d.vendedor || '', mensagem_ok: !!String(d.mensagem || '').trim(), total_cidades: cidades.length, cidades: cidades.slice(0, 60) });
}
