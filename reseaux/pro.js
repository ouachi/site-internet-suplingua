// Visuels des pages professionnelles : node reseaux/pro.js (résultat dans reseaux/pro/)
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const R = path.join(__dirname, '..'), OUT = path.join(__dirname, 'pro');
const logo = fs.readFileSync(R + '/src/logo.svg', 'utf8');
const signe = logo.slice(0, logo.indexOf('<path fill="#4d4d4d"')).replace('0 0 401 118.5', '0 18 80 72') + '</svg>';
const police = fs.readFileSync(R + '/src/fonts/schibsted-grotesk-latin-wght-normal.woff2').toString('base64');
const photo = n => 'data:image/webp;base64,' + fs.readFileSync(`${R}/src/images/${n}.webp`).toString('base64');
const css = `@font-face{font-family:S;src:url(data:font/woff2;base64,${police});font-weight:400 900}
*{box-sizing:border-box;margin:0}body{font-family:S;color:#0f2747;background:#fff}
.v{position:relative;overflow:hidden;display:flex;flex-direction:column}
h1{font-weight:800;letter-spacing:-.025em;line-height:1.05;color:#17457a;text-wrap:balance}
.post{width:1080px;height:1350px;padding:80px;gap:44px}.post h1{font-size:88px}.post p{font-size:42px;line-height:1.35}
.bas{margin-top:auto;display:flex;justify-content:space-between;align-items:center}.bas .marque{width:330px;height:auto}
.cta{background:#ff834f;border-radius:16px;padding:22px 34px;font-size:40px;font-weight:800}
.l{display:flex;align-items:center;gap:36px;background:#eaf1f9;border-radius:24px;padding:34px 40px;font-size:44px;font-weight:700;line-height:1.15}
.l b{font-size:84px;font-weight:800;color:#17457a;width:140px;flex:none;line-height:1}.pile{display:grid;gap:22px}
.note{font-size:30px!important}`;
const bas = t => `<div class="bas">${logo}<span class="cta">${t}</span></div>`;
const V = {
  'photo-de-profil': [1080, 1080, `<div class="v" style="width:1080px;height:1080px;align-items:center;justify-content:center">${signe.replace('<svg', '<svg style="width:560px"')}</div>`],
  'couverture-facebook': [1640, 720, `<div class="v" style="width:1640px;height:720px;background:#eaf1f9;flex-direction:row;align-items:center;justify-content:center;gap:60px;padding:0 200px"><div style="flex:1"><h1 style="font-size:70px">Le français pour votre carte de résident ou votre nationalité</h1><p style="font-size:34px;margin-top:28px;font-weight:600">Bilan de niveau gratuit, 15 minutes</p></div><img src="${photo('cours-francais')}" style="width:480px;height:480px;object-fit:cover;object-position:32% 50%;border-radius:28px"></div>`],
  'post-1-niveaux': [1080, 1350, `<div class="v post"><h1>Quel niveau de français pour vos papiers ?</h1><div class="pile"><div class="l"><b>A2</b>Carte de séjour pluriannuelle</div><div class="l"><b>B1</b>Carte de résident</div><div class="l"><b>B2</b>Nationalité française</div></div><p class="note">Niveau minimum pour une première carte ou une demande de nationalité, sauf dispense. Source : Service-Public.gouv.fr, décembre 2026.</p>${bas('Écrivez « B1 »')}</div>`],
  'post-2-bilan': [1080, 1350, `<div class="v post" style="padding:0;gap:0"><img src="${photo('en-france')}" style="width:1080px;height:600px;object-fit:cover;object-position:50% 20%"><div style="padding:60px 80px 80px;display:flex;flex-direction:column;gap:32px;flex:1"><h1>Avez-vous le niveau B1 ?</h1><p>Bilan gratuit de 15 minutes, par téléphone ou en visio. Vous saurez ce qu'il vous reste à travailler.</p>${bas('Écrivez « B1 »')}</div></div>`],
  'post-3-tests': [1080, 1350, `<div class="v post" style="background:#17457a;color:#fff"><h1 style="color:#fff">TCF ou TEF : trois choses à savoir</h1><div class="pile" style="color:#0f2747"><div class="l"><b style="width:70px">1</b>Les deux tests sont reconnus</div><div class="l"><b style="width:70px">2</b>L'attestation doit dater de moins de 2 ans</div><div class="l"><b style="width:70px">3</b>Quatre épreuves : écouter, parler, lire, écrire</div></div><p>Vous passez le test dans un centre d’examen. Réservez assez tôt : attendre la dernière semaine est risqué.</p>${bas('Enregistrez ce post').replaceAll('#4d4d4d', '#fff').replace('class="cta"', 'class="cta" style="color:#0f2747"')}</div>`],
};
(async () => {
  fs.mkdirSync(OUT, {recursive: true});
  const b = await chromium.launch();
  await Promise.all(Object.entries(V).map(async ([n, [w, h, html]]) => {
    const p = await b.newPage({viewport: {width: w, height: h}});
    await p.setContent(`<meta charset="utf-8"><style>${css}</style>${html}`);
    await p.evaluate(() => document.fonts.ready);
    const trop = await p.evaluate(() => [...document.querySelectorAll('.v,.l')].filter(e => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1).length);
    if (trop) console.log('DÉBORDE', n);
    await p.screenshot({path: `${OUT}/${n}.png`});
  }));
  await b.close();
})();
