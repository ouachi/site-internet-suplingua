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
.doux{gap:36px;padding:76px 80px}.doux .marque{width:400px;height:auto;flex:none;margin-bottom:14px}.post.doux h1{font-size:76px;line-height:1.08;color:#2a5585}.doux p,.c{text-wrap:balance}.doux p{color:#3d4f66}
.pied{margin-top:auto;background:#fff3ed;border-radius:20px;padding:28px 36px;font-size:40px;font-weight:700;color:#2a5585;text-align:center}
.c{display:flex;align-items:center;gap:32px;background:#fff;border:3px solid #dfe8f2;border-radius:24px;padding:30px 36px;font-size:42px;font-weight:600;line-height:1.25;color:#3d4f66}
.c b{font-size:72px;font-weight:800;color:#2a5585;width:122px;flex:none;line-height:1}.c b.n{width:62px}.c strong{display:block;color:#2a5585;font-weight:700}.c s{display:block;color:#66758a;font-size:36px;text-decoration-color:#ff834f;text-decoration-thickness:4px;margin-bottom:6px}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:24px}.duo div{border:3px solid #dfe8f2;border-radius:24px;padding:44px 30px;font-size:40px;font-weight:600;line-height:1.25;color:#3d4f66}.duo b{display:block;font-size:116px;font-weight:800;letter-spacing:-.03em;line-height:1.1;color:#2a5585;white-space:nowrap}
.post .phrase{font-size:52px;font-weight:700;color:#2a5585}
.pile{display:grid;gap:22px}
.chiffres{display:flex;gap:50px;margin-top:28px;padding-top:24px;border-top:5px solid #ff834f;font-size:28px;font-weight:600;line-height:1.2}.chiffres b{display:block;font-size:60px;font-weight:800;color:#17457a;line-height:1.1;white-space:nowrap}
.bulle{position:absolute;padding:16px 24px;border-radius:24px;font-size:38px;font-weight:800;line-height:1.1}
.note{font-size:30px!important}`;
const post = (html, pied) => [1080, 1350, `<div class="v post doux">${logo}${html}<div class="pied">${pied}</div></div>`];
// Taux de 100 % confirmés par le centre le 29/12/2026 : garder les preuves et mettre à jour si les résultats changent.
const CHIFFRES = [['100 %', 'de réussite<br>aux examens'], ['100 %', 'de satisfaction']];
const V = {
  'photo-de-profil': [1080, 1080, `<div class="v" style="width:1080px;height:1080px;align-items:center;justify-content:center">${signe.replace('<svg', '<svg style="width:560px"')}</div>`],
  // 16:9 : visible en entier sur téléphone ; sur ordinateur, Facebook garde la bande centrale (y 158-765).
  'couverture-facebook': [1640, 924, `<div class="v" style="width:1640px;height:924px;background:#fff"><div style="position:absolute;left:870px;top:0;width:770px;height:171px;background:url(${photo('accueil-centre')}) 0 0/770px 40000px"></div><img src="${photo('accueil-centre')}" style="position:absolute;left:870px;top:170px;width:770px;height:754px"><div style="position:absolute;left:270px;top:180px;width:530px;height:490px;display:flex;flex-direction:column;justify-content:center"><h1 style="font-size:76px">Anticipez<br>votre réussite</h1><p style="font-size:35px;margin-top:20px;font-weight:600">Cours de français et d'anglais</p><div class="chiffres">${CHIFFRES.map(([n, t]) => `<div><b>${n}</b>${t}</div>`).join('')}</div></div><span class="bulle" style="left:921px;top:262px;background:#ff834f;border-bottom-right-radius:0">Bonjour</span><span class="bulle" style="left:1297px;top:397px;background:#17457a;color:#fff;border-top-left-radius:0">Hello</span></div>`],
  // Posts : fond blanc, logo en haut, couleurs douces.
  'post-1-niveaux': post(`<h1>Quel niveau de français pour vos papiers ?</h1><div class="pile"><div class="c"><b>A2</b>Carte de séjour pluriannuelle</div><div class="c"><b>B1</b>Carte de résident</div><div class="c"><b>B2</b>Nationalité française</div></div><p class="note">Niveau minimum pour une première carte ou une demande de nationalité, sauf dispense. Source : Service-Public.gouv.fr, décembre 2026.</p>`, 'Écrivez « BILAN » : c’est gratuit'),
  'post-2-bilan': post(`<img src="${photo('en-france')}" style="width:920px;height:440px;object-fit:cover;object-position:50% 18%;border-radius:28px"><h1>Avez-vous le bon niveau de français ?</h1><p>Faites le point en 15 minutes, gratuitement, par téléphone ou en visio.</p>`, 'Écrivez « BILAN » pour réserver'),
  'post-3-tests': post(`<h1>TCF ou TEF : trois choses à savoir</h1><div class="pile"><div class="c"><b class="n">1</b>Les deux tests sont reconnus</div><div class="c"><b class="n">2</b>L’attestation doit dater de moins de 2&nbsp;ans</div><div class="c"><b class="n">3</b>Quatre épreuves : écouter, parler, lire, écrire</div></div><p>Réservez votre date assez tôt.</p>`, 'Enregistrez ce post'),
  'post-4-resultats': post(`<h1>Anticipez votre réussite</h1><div class="duo"><div><b>100 %</b>de réussite aux examens</div><div><b>100 %</b>de satisfaction</div></div><p>Un bilan de départ, des cours adaptés à votre niveau et un entraînement aux épreuves.</p><p class="note">Résultats de nos élèves à ce jour.</p>`, 'Écrivez « BILAN » pour commencer'),
  'post-5-horaires': post(`<h1>Des cours quand vous êtes libre</h1><div class="pile"><div class="c"><span><strong>Samedi et dimanche</strong>en journée</span></div><div class="c"><span><strong>Du lundi au vendredi</strong>le soir, à partir de 19 h</span></div></div><p>Pour votre bilan gratuit comme pour vos cours. Un autre horaire ? Demandez-nous.</p>`, 'Écrivez-nous à tout moment'),
  'post-6-quiz': post(`<h1>Quiz : quelle est la bonne réponse ?</h1><p class="phrase">Si j’avais le temps, je … plus souvent.</p><div class="pile"><div class="c"><b class="n">A</b>viens</div><div class="c"><b class="n">B</b>viendrai</div><div class="c"><b class="n">C</b>viendrais</div></div>`, 'Votre réponse en commentaire'),
  'post-7-guichet': post(`<h1>Au guichet, dites plutôt…</h1><div class="pile"><div class="c"><span><s>Je veux un rendez-vous.</s><strong>Je voudrais prendre rendez-vous,<br>s’il vous plaît.</strong></span></div><div class="c"><span><s>Quoi ?</s><strong>Pardon, pouvez-vous répéter ?</strong></span></div><div class="c"><span><s>J’ai pas compris.</s><strong>Pouvez-vous m’expliquer, s’il vous plaît ?</strong></span></div></div>`, 'Envoyez-le à un proche'),
  'post-8-anglais': post(`<h1>Anglais : attention au faux ami</h1><div class="pile"><div class="c"><span><strong>Actually</strong>en fait, en réalité</span></div><div class="c"><span><strong>Currently</strong>actuellement, en ce moment</span></div></div><p class="phrase">I’m currently learning English.</p><p>J’apprends l’anglais en ce moment.</p>`, 'Nous donnons aussi des cours d’anglais'),
  'story-bilan': [1080, 1920, `<div class="v post doux" style="height:1920px;padding:290px 80px 380px">${logo}<img src="${photo('en-france')}" style="width:920px;height:520px;object-fit:cover;object-position:50% 18%;border-radius:28px"><h1>Avez-vous le bon niveau de français ?</h1><p>Bilan gratuit de 15 minutes,<br>le soir ou le week-end.</p><div class="pied">Répondez « BILAN » à cette story</div></div>`],
};
(async () => {
  fs.mkdirSync(OUT, {recursive: true});
  const b = await chromium.launch();
  await Promise.all(Object.entries(V).map(async ([n, [w, h, html]]) => {
    const p = await b.newPage({viewport: {width: w, height: h}});
    await p.setContent(`<meta charset="utf-8"><style>${css}</style>${html}`);
    await p.evaluate(() => document.fonts.ready);
    const trop = await p.evaluate(() => [...document.querySelectorAll('.v,.c,.duo div')].filter(e => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1).length);
    if (trop) console.log('DÉBORDE', n);
    await p.screenshot({path: `${OUT}/${n}.png`});
  }));
  await b.close();
})();
