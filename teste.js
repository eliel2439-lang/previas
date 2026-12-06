const { chromium, devices } = require('playwright');
const fs = require('fs');
const file = process.argv[2], shots = process.argv[3] || '';
(async () => {
  const html = fs.readFileSync(file, 'utf8');
  const rotas = [...new Set([...html.matchAll(/data-rota="([^"]*)"/g)].map(m => m[1]))];
  const ph = fs.readFileSync('' + require('path').join(__dirname, 'ref', 'placeholder.webp') + '');
  const b = await chromium.launch();
  let erros = 0;
  for (const [nome, ctxOpt] of [['pc', { viewport: { width: 1440, height: 900 } }], ['cel', { ...devices['iPhone 13'] }]]) {
    const ctx = await b.newContext(ctxOpt);
    await ctx.route(/^https?:\/\/(?!localhost)/, r => r.request().resourceType() === 'image' ? r.fulfill({ body: ph, contentType: 'image/webp' }) : r.abort());
    const p = await ctx.newPage();
    const errs = [];
    p.on('pageerror', e => errs.push(String(e)));
    p.on('console', m => { if (m.type() === 'error' && !/net::|Failed to load resource/.test(m.text())) errs.push(m.text()); });
    await p.goto('file://' + file);
    await p.waitForTimeout(800);
    for (const r of rotas) {
      await p.evaluate(h => { location.hash = '#/' + h; }, r);
      await p.waitForTimeout(250);
      const info = await p.evaluate(() => {
        const pg = document.querySelector('.pg.atual') || document.querySelector('section.pg:not([hidden])');
        const h1 = pg ? pg.querySelectorAll('h1').length : -1;
        const ov = document.documentElement.scrollWidth - innerWidth;
        return { h1, ov, t: document.title };
      });
      if (info.h1 !== 1 || info.ov > 1) { erros++; console.log(nome, '#/' + r, JSON.stringify(info)); }
    }
    if (errs.length) { erros += errs.length; console.log(nome, 'JS:', errs.slice(0, 5)); }
    if (shots) {
      await p.evaluate(() => { location.hash = '#/'; }); await p.waitForTimeout(1500);
      await p.screenshot({ path: `${shots}-${nome}.png` });
    }
    await ctx.close();
  }
  console.log('rotas', rotas.length, 'ERROS', erros);
  await b.close();
})();
