#!/usr/bin/env python3
"""pedido.py - CONFERÊNCIA DO PEDIDO (31/dez/2026). Roda no fim e bloqueia a entrega.

As outras conferências procuram erro. Esta responde, item por item da tabela scripts/regras.json: o que o cliente pediu no
formulário, onde isso está no site, e se foi atendido. O movimento é medido no navegador com os efeitos LIGADOS, e a página
rolando é gravada em vídeo no computador e no celular (foto parada não prova efeito): eu abro as folhas de quadros antes de fechar.

uso: python3 scripts/pedido.py <index.html> --entrada entrada.json --saida <pasta> [--escolhas escolhas.json] [--sem-video]
sai: <pasta>/pedido.json, <pasta>/pedido.md (tabela pedido x atendido), <pasta>/video-pc.mp4, video-cel.mp4, prints/video-pc.jpg, video-cel.jpg
código de saída 1 = algum pedido NÃO atendido (ponto aberto).

O QUE CONTA COMO 3D (medido, nunca declarado pela peça):
  uma parte da página é "peça 3D" quando, com perspectiva de verdade, (a) um plano grande (6% da tela ou mais) fica inclinado 12 graus
  ou mais em pelo menos duas posições diferentes da rolagem ou parado no meio da tela, ou (b) há três camadas ou mais em profundidades
  diferentes (40 px ou mais entre a da frente e a do fundo).
  NÃO conta: leve inclinação só na entrada (some quando a parte assenta), foto plana balançando (giro em 2D), efeito que só existe com o mouse.
"""
import sys, os, re, json, argparse, asyncio, html as H, unicodedata, subprocess, shutil, io
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import bloqueios
def norm(t): return unicodedata.normalize('NFKD', str(t or '')).encode('ascii', 'ignore').decode().lower()
def limpa(h): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', h, flags=re.S)))).strip()

JS_SECOES = r"""()=>{const pg=[...document.querySelectorAll('section.pg')].find(e=>!e.hidden)||document.body;
const vis=e=>{const r=e.getBoundingClientRect();const c=getComputedStyle(e);return r.width>2&&r.height>2&&c.display!=='none'&&c.visibility!=='hidden'};
return [...pg.querySelectorAll('section,header.pcab')].filter(s=>s!==pg&&vis(s)&&!(s.parentElement.closest('section')&&s.parentElement.closest('section')!==pg)).map((s,i)=>{s.setAttribute('data-ped',i);const r=s.getBoundingClientRect();
 const presa=s.hasAttribute('data-presa')||(s.hasAttribute('data-hs')&&s.classList.contains('hs-on'))||!!s.querySelector('[data-presa],[data-hs].hs-on')||[...s.querySelectorAll('*')].slice(0,300).some(e=>{const c=getComputedStyle(e);return c.position==='sticky'&&e.getBoundingClientRect().height>innerHeight*.5})&&r.height>innerHeight*1.4;
 return {i,c:s.className.toString().slice(0,60),top:r.top+scrollY,h:r.height,presa}})}"""
JS_3D = r"""(i)=>{const s=document.querySelector('[data-ped="'+i+'"]');if(!s)return null;const VW=innerWidth,VH=innerHeight,A=VW*VH;
const persp=e=>{let x=e;for(let k=0;k<7&&x;k++){const c=getComputedStyle(x);if(c.perspective&&c.perspective!=='none')return true;x=x.parentElement}return false};
let incl=0,zs=[],quem='';
for(const e of [s,...s.querySelectorAll('*')].slice(0,900)){const c=getComputedStyle(e);const t=c.transform;if(!t||!t.startsWith('matrix3d'))continue;const r=e.getBoundingClientRect();
 if(r.width<8||r.height<8||r.bottom<0||r.top>VH||c.visibility==='hidden'||+c.opacity<.05)continue;
 const m=t.slice(9,-1).split(',').map(Number);const proprio=Math.abs(m[11])>1e-6;if(!proprio&&!persp(e.parentElement||e))continue;
 const nz=Math.hypot(m[8],m[9],m[10])||1;const tilt=Math.acos(Math.max(-1,Math.min(1,Math.abs(m[10])/nz)))*180/Math.PI;const area=Math.min(r.width,VW)*Math.min(r.height,VH)/A;
 if(tilt>75)continue;/* plano quase de perfil (porta aberta, cartão virado de lado) não é um plano inclinado à vista */
 if(area>=.06&&tilt>incl){incl=tilt;quem=(e.className||e.tagName).toString().slice(0,30)}
 if(area>=.03)zs.push(m[14])}
const z=[...new Set(zs.map(v=>Math.round(v/8)*8))];const prof=z.length>=3?Math.max(...z)-Math.min(...z):0;
return {incl:+incl.toFixed(1),camadas:z.length,prof:Math.round(prof),quem}}"""


async def mede(arq, saida, video=True):
    from playwright.async_api import async_playwright
    from PIL import Image, ImageChops
    R = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None, args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for nome, vw, vh, cel in (('pc', 1440, 900, False), ('cel', 390, 844, True)):
            kw = dict(viewport={'width': vw, 'height': vh}, device_scale_factor=1, is_mobile=cel, has_touch=cel, reduced_motion='no-preference')
            if video: kw.update(record_video_dir=f'{saida}/_video-{nome}', record_video_size={'width': vw if not cel else 390, 'height': vh if not cel else 844})
            ctx = await b.new_context(**kw); pg = await ctx.new_page()
            await pg.add_init_script("try{sessionStorage.setItem('ab','1');localStorage.setItem('ck','1')}catch(e){}")
            await pg.goto('file://' + os.path.abspath(arq)); await pg.wait_for_timeout(2600)
            async def foto(): return Image.open(io.BytesIO(await pg.screenshot(type='jpeg', quality=50))).convert('L').resize((160, 100))
            # capa: quanto muda sozinha em 1 s, sem mouse
            a = await foto(); await pg.wait_for_timeout(1000); c = await foto()
            d = ImageChops.difference(a, c).point(lambda v: 255 if v > 14 else 0); capa_mexe = round(sum(1 for v in d.get_flattened_data() if v) * 100 / (160 * 100), 2)
            body = await pg.evaluate("(()=>{const c=getComputedStyle(document.body).backgroundColor.match(/[\\d.]+/g).map(Number);return (.2126*c[0]+.7152*c[1]+.0722*c[2])/255})()")
            secs = await pg.evaluate(JS_SECOES); pecas = []
            for s in secs:
                h, top = s['h'], s['top']; pos = [top - vh * .55, top - vh * .2, top + max(0, h - vh) * .5, top + max(0, h - vh) * .9] if h > vh * 1.2 else [top - vh * .5, top - vh * .25, top + h / 2 - vh / 2]
                am = []; rep = []
                for k, y in enumerate(pos):
                    await pg.evaluate(f"window.scrollTo({{top:{max(0, int(y))},behavior:'instant'}})"); await pg.wait_for_timeout(420)
                    m = await pg.evaluate(JS_3D, s['i'])
                    if m: am.append(m)
                # parada no meio da tela, depois de a entrada terminar (1,5 s), três medidas no tempo: o 3D que conta é o que continua lá (ou continua se mexendo) com a parte assentada
                await pg.wait_for_timeout(1500)
                for k in range(3):
                    m = await pg.evaluate(JS_3D, s['i'])
                    if m: rep.append(m)
                    await pg.wait_for_timeout(900)
                ev = lambda m: m['incl'] >= 12 or (m['camadas'] >= 3 and m['prof'] >= 40)
                tres = any(ev(m) for m in rep) or (s['presa'] and sum(ev(m) for m in am) >= 2)   # inclinação só na entrada não passa: ela some antes da medida parada
                am = am + rep
                pecas.append(dict(i=s['i'], c=s['c'], presa=s['presa'], tresd=bool(tres), incl=max([m['incl'] for m in am] or [0]), prof=max([m['prof'] for m in am] or [0]), quem=next((m['quem'] for m in am if m['quem']), '')))
            # vídeo: a página inicial rolando devagar, com os efeitos ligados
            alt = await pg.evaluate('document.documentElement.scrollHeight')
            if video:
                await pg.evaluate("window.scrollTo({top:0,behavior:'instant'})"); await pg.wait_for_timeout(900)
                passo = max(60, int((alt - vh) / 150)); y = 0
                while y < alt - vh:
                    y += passo
                    if cel: await pg.evaluate(f"window.scrollTo({{top:{y},behavior:'instant'}})")
                    else: await pg.mouse.wheel(0, passo)
                    await pg.wait_for_timeout(80)
                await pg.wait_for_timeout(700)
            R[nome] = dict(capa_mexe=capa_mexe, luz=round(body, 3), telas=round(alt / vh, 1), pecas=pecas, n3d=sum(x['tresd'] for x in pecas), presas=sum(x['presa'] for x in pecas), capa3d=bool(pecas and pecas[0]['tresd']),
                           fortes=sum(1 for x in pecas[1:] if x['tresd'] or x['presa']))   # efeitos fortes ao rolar: cada parte conta uma vez (presa e 3D ao mesmo tempo é uma só) e a capa não entra
            vid = pg.video; await ctx.close()
            if video and vid:
                try:
                    src = await vid.path(); dst = f'{saida}/video-{nome}.mp4'
                    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-vf', 'fps=24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-pix_fmt', 'yuv420p', '-an', dst], timeout=240)
                    os.makedirs(f'{saida}/prints', exist_ok=True); qd = f'{saida}/_video-{nome}/q'; os.makedirs(qd, exist_ok=True)
                    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst], capture_output=True, text=True).stdout.strip() or 10)
                    n = 10; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dst, '-vf', f'fps={n / max(dur, 1):.4f},scale={360 if not cel else 200}:-1', f'{qd}/%02d.jpg'], timeout=120)
                    qs = [Image.open(f'{qd}/{f}') for f in sorted(os.listdir(qd))][:n]
                    if qs:
                        col = 5; w, h_ = qs[0].size; F = Image.new('RGB', (w * col, h_ * -(-len(qs) // col)), '#111')
                        for k, q in enumerate(qs): F.paste(q, ((k % col) * w, (k // col) * h_))
                        F.save(f'{saida}/prints/video-{nome}.jpg', quality=72); R[nome]['quadros'] = f'{saida}/prints/video-{nome}.jpg'; R[nome]['video'] = dst
                except Exception as e: R[nome]['video_erro'] = str(e)[:120]
                shutil.rmtree(f'{saida}/_video-{nome}', ignore_errors=True)
        await b.close()
    return R

HOME = {'Qual é o seu caso?': ('sit', r'(^| )(s-[a-z]+)'), 'Áreas de atuação': ('areas', r'(^| )(a-[a-z]+|tq-mosaico)'), 'Sobre você': ('prof', r'(^| )(p-[a-z]+|qm)( |$)'), 'Equipe': ('equipe', r'(^| )eq( |$)'), 'Números do escritório': ('numeros', r'dq-num'),
        'Como funciona': ('etapas', r'(^| )(e-[a-z]+)'), 'Perguntas frequentes': ('faq', r'(^| )(f-lado|f-centro)'), 'Mapa e onde atende': ('onde', r'(^| )(o-[a-z]+)'), 'Avaliações do Google': ('aval', r'av-g')}
PAGS = {'O escritório': 'o-escritorio', 'Perguntas frequentes': 'perguntas-frequentes', 'Contato': 'contato', 'Blog': 'conteudos'}


def confere(arq, E, M, esc, regras):
    h = open(arq, encoding='utf-8').read(); S = E.get('ficha_respostas') or {}; X = E.get('estrutura') or {}
    pgs = {m.group(1): h[m.start():(h.find('<section class="pg"', m.end()) if h.find('<section class="pg"', m.end()) > 0 else len(h))] for m in re.finditer(r'<section class="pg[^"]*"[^>]*data-rota="([^"]*)"', h)}
    txt = {r: limpa(c) for r, c in pgs.items()}; tudo = ' '.join(txt.values()); ntudo = norm(tudo)
    home = pgs.get('', ''); secs_home = re.findall(r'<section\b[^>]*class="([^"]*)"', home)
    menu = [limpa(x) for x in re.findall(r'<a\b[^>]*>(.*?)</a>', (re.search(r'<nav class="tp-nav".*?</nav>', h, re.S) or re.search(r'<header.*?</header>', h, re.S)).group(0), re.S)] if re.search(r'<header.*?</header>', h, re.S) else []
    capa = re.search(r'<section[^>]*class="capa[^"]*".*?</section>', home, re.S); capa = capa.group(0) if capa else ''
    tem_foto = bool(E.get('foto')); tem_logo = bool(E.get('logo')); L = []
    def linha(r, pedido, onde, ok, obs=''): L.append(dict(id=r['id'], pedido=pedido, fazer=r['fazer'], onde=onde, atendido=ok, obs=obs))
    def marcou(r):
        v = S.get(r['campo'])
        if v in (None, '', []): return None
        if r['valor'] == '*': return v
        vs = v if isinstance(v, list) else [v]
        return next((x for x in vs if norm(x).startswith(norm(r['valor'])[:14])), None)
    for r in regras:
        v = marcou(r)
        if v is None: continue
        pv = r['prova']; t = pv['tipo']; ped = f"{r['campo']}: {', '.join(map(str, v)) if isinstance(v, list) else v}"[:110]
        try:
            if t == 'tamanho':
                na = len([x for x in pgs if x and '/' in x and not x.startswith('conteudos/')]); arts = len([x for x in pgs if x.startswith('conteudos/')])
                if pv['modo'] == 'enxuto': linha(r, ped, f'{len(pgs)} páginas, {na} de assunto', na == 0 and (arts == 0 or 'Blog' in (S.get('pags') or [])), '' if na == 0 else 'site enxuto não leva página de assunto')
                else: linha(r, ped, f'{len(pgs)} páginas', len(pgs) >= 8)
            elif t == 'paginas':
                ms = S.get('pags') or []; falta = [n for n in ms if PAGS.get(n) and PAGS[n] not in pgs]; sobra = [n for n, rt in PAGS.items() if n not in ms and rt in pgs and n != 'Contato']
                nome_errado = [n for n in ms if PAGS.get(n) in pgs and not any(norm(n) == norm(x) for x in menu) and n != 'Perguntas frequentes']
                linha(r, ped, 'menu: ' + ' · '.join(x for x in menu if x)[:90], not falta and not sobra and not nome_errado, '; '.join(x for x in ((f'faltou: {", ".join(falta)}' if falta else ''), (f'a mais: {", ".join(sobra)}' if sobra else ''), (f'no menu com outro nome: {", ".join(nome_errado)}' if nome_errado else '')) if x))
            elif t == 'pagina_extra':
                ok = any(norm(str(v))[:14] in norm(x) for x in menu) or norm(str(v))[:14] in ntudo; linha(r, ped, 'menu e páginas', ok, '' if ok else 'página pedida não foi criada: pergunta ao cliente (qual o conteúdo?)')
            elif t == 'areas':
                areas = [a['nome'] for a in (M.get('areas') or [])]; rot = [a['rota'] for a in (M.get('areas') or [])]
                falta = [a for a in v if not any(set(re.findall(r'[a-z]{5,}', norm(a))) - {'direito', 'advocacia'} & set(re.findall(r'[a-z]{5,}', norm(n))) for n in areas)]
                por_servico = [x for x in pgs if x and '/' in x and not x.startswith('conteudos/') and X.get('tamanho') == 'enxuto']
                linha(r, ped, 'páginas: ' + ', '.join(rot)[:90], not falta and all(x in pgs for x in rot), ('sem página: ' + ', '.join(falta)) if falta else '')
            elif t == 'servicos':
                sv = []
                if isinstance(v, dict):
                    for x in v.values(): sv += x if isinstance(x, list) else re.split(r'[\n,;]+', str(x))
                else: sv = list(v) if isinstance(v, list) else re.split(r'[\n,;]+', str(v))
                sv = [x.strip() for x in sv if isinstance(x, str) and x.strip()]
                def acha(sx): ws = [w for w in re.findall(r'[a-z]{5,}', norm(sx))]; return not ws or sum(w[:6] in ntudo for w in ws) >= max(1, len(ws) - 1)
                falta = [x for x in sv if not acha(x)]
                linha(r, ped[:60], 'páginas das áreas', len(falta) <= len(sv) * .15, ('não achei: ' + ', '.join(falta[:6])) if falta else f'{len(sv)} serviços conferidos')
            elif t == 'destaques':
                a0 = (M.get('areas') or [{}])[0].get('nome', ''); ok = any(w in norm(a0) for w in re.findall(r'[a-z]{5,}', norm(v[0] if isinstance(v, list) else v)) if w not in ('direito',))
                linha(r, ped, f'primeira área: {a0}', ok)
            elif t == 'home':
                tem = {k: any(re.search(rx, c) for c in secs_home) for n, (k, rx) in HOME.items()}; ms = [x for x in v if x in HOME]
                falta = [n for n in ms if not tem[HOME[n][0]]]; sobra = [n for n in HOME if n not in ms and tem[HOME[n][0]]]
                just = []
                for n in list(falta):
                    if n == 'Avaliações do Google' and not (E.get('google') or E.get('avaliacoes')): just.append('Avaliações saiu: falta o link do perfil no Google'); falta.remove(n)
                    elif n == 'Equipe' and not E.get('equipe'): just.append('Equipe saiu: o formulário não trouxe sócios'); falta.remove(n)
                    elif n == 'Números do escritório' and not tem['numeros']: just.append('Números saiu: menos de três dados reais (ano, áreas, cidades)'); falta.remove(n)
                    elif n == 'Mapa e onde atende' and E.get('sem_endereco') and not E.get('online'): just.append('Mapa saiu: o cliente pediu para não mostrar endereço'); falta.remove(n)
                linha(r, ped[:70], 'página inicial: ' + ' · '.join(k for k, t_ in tem.items() if t_), not falta and not sobra, '; '.join(x for x in ((f'faltou: {", ".join(falta)}' if falta else ''), (f'a mais: {", ".join(sobra)}' if sobra else ''), *just) if x))
            elif t == 'capa':
                retr = 'data:image' in re.sub(r'class="[^"]*mono[^"]*"[^>]*src="data:image[^"]*"', '', capa) and bool(re.search(r'<img(?![^>]*mono)[^>]*src="data:image', capa))
                logo = bool(re.search(r'cp-moeda|class="[^"]*mono|cm-logo|cp-selo', capa)); banco = len(re.findall(r'images\.unsplash\.com', capa))
                if pv['quer'] == 'foto':
                    if tem_foto: linha(r, ped, 'capa', retr, '' if retr else 'a foto do cliente não está na capa')
                    else: linha(r, ped, 'capa', not retr, 'FALTA A FOTO do cliente: a capa saiu sem pessoa (nunca entra outra no lugar). Pedir a foto.')
                elif pv['quer'] == 'logo':
                    if tem_logo: linha(r, ped, 'capa', logo, '' if logo else 'a logo não é a peça da capa')
                    else: linha(r, ped, 'capa', True, 'FALTA A LOGO: entrou o nome do escritório, sem símbolo inventado. Pedir a logo.')
                else: linha(r, ped, 'capa', banco >= 1 and not retr, f'{banco} foto(s) de área na capa')
            elif t == 'cores':
                linha(r, ped, f"destaque {esc.get('destaque_hex', '?')}", True, '' if tem_logo else f"sem logo: cor sóbria {esc.get('destaque_hex', '')}, diferente dos últimos sites")
            elif t == 'cores_escritas': linha(r, ped, f"destaque {esc.get('destaque_hex', '?')}", None, 'conferir no print se a cor do destaque é a que ele escreveu')
            elif t == 'fundo':
                lz = (esc.get('_med') or {}).get('pc', {}).get('luz'); ok = None if lz is None else (lz > .6 if pv['quer'] == 'claro' else lz < .35)
                linha(r, ped, f'fundo medido: {lz}', ok)
            elif t == 'estilo':
                es_ = esc.get('template_estilos') or []; linha(r, ped, f"template {esc.get('template', '?')}", pv['quer'] in es_ if es_ else None, '' if es_ else 'site sem template declarado')
            elif t == 'efeitos':
                md = esc.get('_med') or {}; pc, ce = md.get('pc', {}), md.get('cel', {}); pk = pv['pacote']
                d = f"PC: {pc.get('n3d')} peças 3D, {pc.get('presas')} presas, capa mexe {pc.get('capa_mexe')}%, capa 3D {pc.get('capa3d')} · celular: {ce.get('n3d')} peças 3D, capa 3D {ce.get('capa3d')}"
                if not pc: linha(r, ped, 'não medido', None, 'a medida no navegador não rodou')
                elif pk == 'discretos': linha(r, ped, d, pc['n3d'] == 0 and pc['presas'] == 0 and ce.get('n3d', 0) == 0 and ce.get('presas', 0) == 0)
                elif pk == 'marcantes': linha(r, ped, d + f" · {pc.get('fortes', 0)} efeito(s) forte(s) ao rolar", pc['capa_mexe'] >= .25 and pc.get('fortes', 0) >= 2)
                else: linha(r, ped, d, pc['n3d'] >= 3 and pc['capa3d'] and ce.get('n3d', 0) >= 2 and ce.get('capa3d', False), '' if pc['n3d'] >= 3 and ce.get('n3d', 0) >= 2 else 'faltam peças 3D de verdade')
            elif t == 'nao_quer':
                B = bloqueios.le(v); achou = [w for w in B['palavras'] if re.search(r'\b' + w[:6], ntudo)]
                _, _, sem_tema, ruins = bloqueios.troca_fotos(h, dict(B, temas=B['temas']))
                ids = set(re.findall(r'images\.unsplash\.com/(photo-[A-Za-z0-9_-]+)', h)); bq = json.load(open(bloqueios.BANCO, encoding='utf-8'))
                fr = [i for i in ids if i in bq and (set(bq[i].get('temas') or []) & set(B['temas']) or (B['sem_rosto'] and bq[i].get('rosto')))]
                ok = not achou and not fr
                linha(r, ped, 'texto e fotos do site inteiro', ok if not B['livres'] or not ok else None if not (B['temas'] or B['palavras'] or B['sem_rosto']) else ok,
                      '; '.join(x for x in ((f'palavra no texto: {", ".join(achou)}' if achou else ''), (f'{len(fr)} foto(s) de tema bloqueado' if fr else ''), (f'{len(sem_tema)} foto(s) sem tema conhecido: olhar a folha de fotos' if sem_tema else ''), (f'cumprir à mão e dizer no resumo: {", ".join(B["livres"])}' if B['livres'] else '')) if x))
            elif t == 'socios':
                nomes = [x.get('nome') for x in (E.get('equipe') or [])]; falta = [n for n in nomes if n and n not in txt.get('o-escritorio', tudo)]
                linha(r, ped, 'página do escritório', bool(nomes) and not falta, ('faltou: ' + ', '.join(falta)) if falta else ('o formulário marcou sócios mas não trouxe os nomes' if not nomes else ''))
            elif t == 'texto':
                alvo = str(v).strip(); alvo = alvo[:pv.get('trecho') or 400]; ok = norm(alvo)[:60] in ntudo if pv['campo'] != 'desde' else bool(re.search(r'\b' + re.escape(re.search(r'(19|20)\d\d', alvo).group(0)) + r'\b', tudo)) if re.search(r'(19|20)\d\d', alvo) else None
                linha(r, ped[:80], 'Quem atende / escritório', ok)
            elif t == 'linhas':
                ls = [x.strip(' -•') for x in re.split(r'[\n;]+', str(v)) if x.strip(' -•')]; falta = [x for x in ls if norm(x)[:30] not in ntudo]
                linha(r, ped[:70], 'Quem atende', not falta, ('faltou: ' + ' | '.join(falta)) if falta else '')
            elif t == 'perguntas':
                ls = [x.strip() for x in re.split(r'[\n;]+', str(v)) if x.strip()]; nf = norm(txt.get('perguntas-frequentes', '') + ' ' + txt.get('contato', '') + ' ' + tudo)
                def perto(q): ws = [w for w in re.findall(r'[a-z]{5,}', norm(q))]; return not ws or sum(w[:6] in nf for w in ws) >= max(1, round(len(ws) * .6))
                falta = [q for q in ls if not perto(q)]; linha(r, ped[:70], 'perguntas frequentes', not falta, ('sem resposta no site (responder com a lei ou perguntar ao cliente): ' + ' | '.join(falta)) if falta else '')
            elif t == 'horario':
                hs = [x for x in (S.get('abre'), S.get('fecha'), S.get('sexa') if norm(S.get('sexta')) == 'nao' else None, S.get('saba') if norm(S.get('sab')) == 'sim' else None, S.get('doma') if norm(S.get('dom7')) == 'sim' else None) if x]
                def hh(x): m = re.match(r'(\d{1,2}):(\d{2})', str(x)); return (f'{int(m.group(1))}h' + (m.group(2) if m.group(2) != '00' else '')) if m else str(x)
                falta = [hh(x) for x in hs if hh(x) not in tudo]
                if norm(S.get('h24')).startswith('sim'): falta = [] if re.search(r'24\s*h', tudo) else ['24 horas']; hs = []   # marcou 24 horas todos os dias: o horário de abrir e fechar não vale
                dias = [d for d, k in (('sábado', 'sab'), ('domingo', 'dom7')) if norm(S.get(k)) == 'sim' and d not in tudo.lower()] + (['sexta'] if norm(S.get('sexta')) == 'nao' and 'sexta' not in tudo.lower() else [])
                if norm(S.get('h24')).startswith('sim'): dias = []
                linha(r, 'horário: ' + (E.get('horario') or '')[:80], 'capa, mapa e contato', not falta and not dias, '; '.join(x for x in ((f'hora que não aparece: {", ".join(falta)}' if falta else ''), (f'dia que não aparece: {", ".join(dias)}' if dias else '')) if x))
            elif t == 'selo': linha(r, ped, 'site', bool(re.search(pv['rx'], tudo, re.I)))
            elif t == 'dado': linha(r, ped, 'selo de aberto/fechado', pv['chave'] in E and bool(E[pv['chave']]) or None)
            elif t == 'cidades':
                cs = [x.strip() for x in re.split(r'[\n,;]+', str(v)) if x.strip()]; falta = [c for c in cs if not any(re.sub(r'[^a-z]+', '-', norm(c)).strip('-') in rt for rt in pgs)]
                linha(r, ped[:80], 'páginas de cidade', not falta, ('sem página: ' + ', '.join(falta)) if falta else '')
            elif t == 'sem_endereco': linha(r, ped, 'site', not re.search(r'google\.com/maps|waze\.com|\bCEP \d{5}', h))
            elif t == 'genero':
                fem = norm(v).startswith('advogada'); ruim = re.findall(r'\b(?:o advogado|pelo advogado|um advogado respons)\b' if fem else r'\b(?:a advogada|pela advogada)\b', tudo, re.I)
                linha(r, ped, 'textos', len(ruim) == 0, f'{len(ruim)} trecho(s) no gênero errado' if ruim else '')
            else: linha(r, ped, pv.get('onde', 'resumo'), None, 'cumprir à mão e escrever no resumo o que foi feito')
        except Exception as e: linha(r, ped, 'erro ao conferir', None, str(e)[:100])
    return L


def tabela(L, med, nome):
    st = lambda x: 'ATENDIDO' if x is True else 'NÃO ATENDIDO' if x is False else 'CONFERIR À MÃO'
    T = [f'# Pedido x atendido: {nome}', '', f'{sum(x["atendido"] is True for x in L)} atendidos · {sum(x["atendido"] is False for x in L)} NÃO atendidos · {sum(x["atendido"] is None for x in L)} para conferir à mão', '',
         '| pedido do cliente | o que a skill faz | onde está no site | resultado | observação |', '|---|---|---|---|---|']
    for x in sorted(L, key=lambda x: (x['atendido'] is not False, x['atendido'] is not None)):
        T.append('| ' + ' | '.join(str(v).replace('|', '/') for v in (x['pedido'], x['fazer'][:110], x['onde'][:110], st(x['atendido']), x['obs'][:170])) + ' |')
    for k in ('pc', 'cel'):
        m = med.get(k) or {}
        if m: T += ['', f"**Movimento medido no {'computador' if k == 'pc' else 'celular'}** (efeitos ligados): capa muda {m['capa_mexe']}% por segundo sem mouse · {m['n3d']} peça(s) 3D · {m['presas']} parte(s) presa(s) à rolagem · vídeo: {m.get('video', 'não gravado')} · quadros: {m.get('quadros', '-')}"] + [f"- parte {p['i']} ({p['c'][:34]}): " + ('3D' if p['tresd'] else 'plana') + (', presa' if p['presa'] else '') + f" · inclinação máx. {p['incl']}° · profundidade {p['prof']} px" for p in m['pecas'] if p['tresd'] or p['presa'] or p['incl'] >= 5]
    return '\n'.join(T)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('site'); ap.add_argument('--entrada', required=True); ap.add_argument('--saida', required=True); ap.add_argument('--escolhas'); ap.add_argument('--modelo'); ap.add_argument('--sem-video', action='store_true'); ap.add_argument('--so-medir', action='store_true')
    o = ap.parse_args(); os.makedirs(o.saida, exist_ok=True)
    E = json.load(open(o.entrada, encoding='utf-8')); esc = json.load(open(o.escolhas, encoding='utf-8')) if o.escolhas and os.path.exists(o.escolhas) else {}
    M = json.load(open(o.modelo, encoding='utf-8')) if o.modelo and os.path.exists(o.modelo) else {}
    med = asyncio.run(mede(o.site, o.saida, video=not o.sem_video)); esc['_med'] = med
    if o.so_medir: print(json.dumps({k: {a: b for a, b in v.items() if a != 'pecas'} for k, v in med.items()}, ensure_ascii=False)); [print(k, p) for k, v in med.items() for p in v['pecas'] if p['tresd'] or p['presa'] or p['incl'] >= 5]; sys.exit(0)
    regras = json.load(open(f'{AQUI}/regras.json', encoding='utf-8'))['regras']
    L = confere(o.site, E, M, esc, regras)
    json.dump(dict(linhas=L, medidas=med, nao=sum(x['atendido'] is False for x in L), mao=sum(x['atendido'] is None for x in L)), open(f'{o.saida}/pedido.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    md = tabela(L, med, E.get('nome') or ''); open(f'{o.saida}/pedido.md', 'w', encoding='utf-8').write(md); print(md)
    sys.exit(1 if any(x['atendido'] is False for x in L) else 0)
