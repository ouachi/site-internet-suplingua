'use strict';
{
// ---- Réglages -------------------------------------------------------------
const EMAIL = 'support@suplingua.com';
const WHATSAPP = '33768535446';   // indicatif et numéro, sans + ni espace
// Programme qui envoie les formulaires par email, placé à côté de ce fichier.
// On peut le remplacer par l'adresse d'un service (Formspree…).
const ENVOI = new URL('envoi.php', document.currentScript.src).href;
const DONNEES = new URL('donnees.php', document.currentScript.src).href;   // avis validés et dates d'examen
// Liens de paiement Stripe (https://buy.stripe.com/...). Ce sont des liens publics.
// Ne mettez jamais ici une clé secrète (sk_...).
const STRIPE = {acompte: '', total: ''};

// ---- Textes affichés par le script, par langue ----------------------------
const TEXTES = {
  fr: {
    notes: ["En anglais, l'adjectif se place avant le nom.", "En anglais, « always » se place avant le verbe.", "En anglais, le pronom complément suit le verbe."],
    filtre: n => `${n} formations affichées`,
    langues: {Français: 'Français', Anglais: 'Anglais'}, en: {Français: 'français', Anglais: 'anglais'},
    debutUn: 'Des questions de plus en plus difficiles, sans limite de temps.', commencer: 'Commencer le test', tradOui: 'Masquer la traduction', tradNon: 'Afficher la traduction',
    debut: 'Six questions de difficulté croissante. Quelle langue voulez-vous tester ?', question: i => `Question ${i} sur 6`, trou: 'mot manquant',
    resultat: l => `Votre niveau estimé en ${l}`, score: n => `${n} bonne${n > 1 ? 's' : ''} réponse${n > 1 ? 's' : ''} sur 6. Cette estimation est indicative : nous la confirmerons avec vous.`,
    papiers: 'Niveaux demandés : A2 pour une carte de séjour pluriannuelle, B1 pour une carte de résident, B2 pour la nationalité.',
    suite: 'Continuer avec ce niveau', refaire: 'Refaire le test',
    copie: 'Copié', echec: 'Copie impossible, sélectionnez le texte',
    vide: 'Remplissez ce champ.', choix: 'Choisissez une réponse.', case: 'Cochez cette case pour continuer.', email: 'Saisissez une adresse email complète, par exemple nom@exemple.fr.', motif: 'Utilisez uniquement des lettres, des chiffres et des tirets.', erreur: 'Erreur : ',
    envoi: 'Envoi en cours…', merci: 'Merci, votre demande est bien envoyée. Nous allons vous recontacter.', rate: "L'envoi n'a pas abouti.", secours: `Votre message n'est pas perdu. Réessayez, envoyez-le par WhatsApp, ou copiez-le et écrivez à ${EMAIL}.`,
    copier: 'Copier le message', wa: 'Envoyer par WhatsApp', fen: '(nouvelle fenêtre)',
    test: 'Mode test Stripe : aucun paiement réel ne sera effectué.', ferme: `Le paiement en ligne n'est pas encore ouvert. Écrivez-nous à ${EMAIL} pour régler votre formation.`
  },
  en: {
    notes: ['In English, the adjective comes before the noun.', 'In English, “always” comes before the verb.', 'In English, the object pronoun follows the verb.'],
    filtre: n => `${n} courses shown`,
    langues: {Français: 'French', Anglais: 'English'}, en: {Français: 'French', Anglais: 'English'},
    debutUn: 'The questions get harder, and there is no time limit.', commencer: 'Start the test', tradOui: 'Hide the translation', tradNon: 'Show the translation',
    debut: 'Six questions of increasing difficulty. Which language would you like to test?', question: i => `Question ${i} of 6`, trou: 'missing word',
    resultat: l => `Your estimated level in ${l}`, score: n => `${n} correct answer${n === 1 ? '' : 's'} out of 6. This is only an estimate: we will confirm it with you.`,
    papiers: 'Levels required: A2 for a multi-year residence permit, B1 for a resident card, B2 for citizenship.',
    suite: 'Continue with this level', refaire: 'Take the test again',
    copie: 'Copied', echec: 'Could not copy, please select the text',
    vide: 'Please fill in this field.', choix: 'Please choose an answer.', case: 'Please tick this box to continue.', email: 'Please enter a complete email address, for example name@example.com.', motif: 'Use only letters, numbers and hyphens.', erreur: 'Error: ',
    envoi: 'Sending…', merci: 'Thank you, your request has been sent. We will contact you soon.', rate: 'Your message could not be sent.', secours: `Your message is not lost. Try again, send it by WhatsApp, or copy it and write to ${EMAIL}.`,
    copier: 'Copy the message', wa: 'Send by WhatsApp', fen: '(new window)',
    test: 'Stripe test mode: no real payment will be made.', ferme: `Online payment is not open yet. Write to us at ${EMAIL} to pay for your course.`
  }
};

const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

// Offre choisie, transmise de la page des offres au formulaire
let memo = null;
const garde = o => { memo = o; try { sessionStorage.setItem('offre', JSON.stringify(o)); } catch {} };
const reprend = () => { let o = memo; try { o = JSON.parse(sessionStorage.getItem('offre')) || o; sessionStorage.removeItem('offre'); } catch {} memo = null; return o; };

// en: [mot, position du mot français correspondant]
const PHRASES = [
  {fr: ["J'ai", 'une', 'idée', 'brillante'], en: [['I have', 0], ['a', 1], ['brilliant', 3], ['idea', 2]]},
  {fr: ['Elle', 'parle', 'toujours', 'anglais'], en: [['She', 0], ['always', 2], ['speaks', 1], ['English', 3]]},
  {fr: ['Je', 'vous', 'comprends'], en: [['I', 0], ['understand', 2], ['you', 1]]}
];

// Test de niveau : [phrase, réponses, position de la bonne]
const TEST = {
  Français: [
    ['Nous ___ étudiants.', ['êtes', 'sommes', 'sont'], 1],
    ['Hier, elle ___ au marché.', ['est allée', 'a allé', 'va'], 0],
    ['Il faut que tu ___ à l’heure.', ['es', 'seras', 'sois'], 2],
    ['Si j’avais le temps, je ___ plus.', ['voyagerai', 'voyagerais', 'voyageais'], 1],
    ['Les lettres que j’ai ___ sont arrivées.', ['écrites', 'écrit', 'écrits'], 0],
    ['Quoi qu’il ___, elle restera calme.', ['advient', 'adviendra', 'advienne'], 2]],
  Anglais: [
    ['She ___ a teacher.', ['are', 'is', 'am'], 1],
    ['Yesterday we ___ to the cinema.', ['went', 'go', 'gone'], 0],
    ['I have lived here ___ 2015.', ['for', 'from', 'since'], 2],
    ['If I had known, I ___ you.', ['would call', 'would have called', 'had called'], 1],
    ['She suggested ___ the meeting.', ['postponing', 'to postpone', 'postponed'], 0],
    ['Hardly ___ the door when the phone rang.', ['I had opened', 'I opened', 'had I opened'], 2]]
};
const NIVEAUX = ['A1', 'A1', 'A2', 'B1', 'B1', 'B2', 'C1'];

let arrete;   // écoute du défilement, retirée quand l'aperçu change de page
const demarre = () => {
  const T = TEXTES[document.documentElement.lang] || TEXTES.fr;

  if (location.search) $$('a[hreflang]').forEach(l => l.search = location.search);   // garde la provenance
  $('.saut').onclick = e => { e.preventDefault(); $('#contenu').focus(); };

  // ---- Phrases reliées mot à mot (accueil) --------------------------------
  if ($('#pont')) {
    let n = 0;
    const fr = $('#ph-fr'), en = $('#ph-en'), svg = $('#liens');
    const texte = p => [p.fr.join(' '), p.en.map(e => e[0]).join(' ')];
    const trace = () => {
      const w = svg.clientWidth, h = svg.clientHeight, x0 = svg.getBoundingClientRect().left;
      if (!w) return;
      svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
      svg.innerHTML = PHRASES[n].en.map(([, i], j) => {
        const a = fr.children[i].getBoundingClientRect(), b = en.children[j].getBoundingClientRect(), m = h / 2;
        const [l, r, L, R] = [a.left, a.right, b.left, b.right].map(v => v - x0);
        return `<path fill="${getComputedStyle(fr.children[i]).backgroundColor}" d="M${l} 0H${r}C${r} ${m} ${R} ${m} ${R} ${h}H${L}C${L} ${m} ${l} ${m} ${l} 0z"/>`;
      }).join('');
    };
    const montre = () => {
      const p = PHRASES[n];
      fr.innerHTML = p.fr.map((t, i) => `<span class="k${i}">${t}</span>`).join(' ');
      en.innerHTML = p.en.map(([t, i]) => `<span class="k${i}">${t}</span>`).join(' ');
      $('#ph-note').textContent = T.notes[n];
      trace();
    };
    montre();
    const ro = new ResizeObserver(trace); ro.observe(svg);
    document.fonts?.ready.then(trace);
    $('#ph-suiv').onclick = () => {
      n = (n + 1) % PHRASES.length; montre();
      const [a, b] = texte(PHRASES[n]);
      $('#ph-dit').innerHTML = `<span lang="fr">${a}.</span> <span lang="en">${b}.</span> ${T.notes[n]}`;
    };
  }

  // ---- Filtre des offres --------------------------------------------------
  $$('#filtre button').forEach(b => b.onclick = () => {
    $$('#filtre button').forEach(x => x.setAttribute('aria-pressed', x === b));
    $$('.offres article').forEach(a => a.hidden = !a.dataset.l.includes(b.dataset.v));
    $('#filtre-dit').textContent = T.filtre($$('.offres article:not([hidden])').length);
  });
  $$('[data-formation]').forEach(a => a.addEventListener('click', () => garde({langue: a.dataset.langue, formation: a.dataset.formation})));
  $$('[data-choix]').forEach(a => a.addEventListener('click', () => garde({sujet: a.dataset.choix})));
  if ($('#f-cont')) { const o = reprend(); if (o?.sujet) $('#c-suj').value = o.sujet; }
  if ($('#f-insc')) {
    const o = reprend();
    if (o?.langue !== undefined) { $$('[name=Langue]').forEach(r => r.checked = r.value === o.langue); $('#i-form').value = o.formation; if (o.niveau) $('#i-niv').value = o.niveau; }
  }

  // ---- Test de niveau -----------------------------------------------------
  if ($('#quiz')) {
    const c = $('#quiz-corps');
    let lg, i, ok;
    const seul = $('#quiz').dataset.test;   // page d'une seule langue
    const debut = () => {
      if (seul) {
        c.innerHTML = `<p tabindex="-1" class="deb">${T.debutUn}</p><div class="acts"><button type="button" class="btn plein">${T.commencer}</button></div>`;
        c.querySelector('button').onclick = () => { lg = seul; i = ok = 0; question(); };
        return;
      }
      c.innerHTML = `<p tabindex="-1" class="deb">${T.debut}</p><div class="acts">${Object.keys(TEST).map(l => `<button type="button" class="btn plein" data-l="${l}">${T.langues[l]}</button>`).join('')}</div>`;
      c.querySelectorAll('button').forEach(b => b.onclick = () => { lg = b.dataset.l; i = ok = 0; question(); });
    };
    const question = () => {
      const [q, r, bon] = TEST[lg][i], l = lg === 'Anglais' ? 'en' : 'fr';
      const trou = `<span aria-hidden="true">…</span><span class="vh" lang="${document.documentElement.lang}">(${T.trou})</span>`;
      c.innerHTML = `<div class="jauge" aria-hidden="true"><i style="width:${(i + 1) / 6 * 100}%"></i></div><div class="q" id="q-txt" tabindex="-1"><span class="qn">${T.question(i + 1)}</span> <span lang="${l}">${q.replace('___', trou)}</span></div><div class="reps" lang="${l}" role="group" aria-labelledby="q-txt">${r.map(t => `<button type="button">${t}</button>`).join('')}</div>`;
      c.querySelector('.q').focus({preventScroll: true});
      c.querySelectorAll('.reps button').forEach((b, k) => b.onclick = () => { ok += k === bon; ++i < 6 ? question() : fin(); });
    };
    const fin = () => {
      const nv = NIVEAUX[ok];
      c.innerHTML = `<div class="q" tabindex="-1">${T.resultat(T.en[lg])}<span class="res">${nv}</span></div><p>${T.score(ok)}</p>${lg === 'Français' ? `<p>${T.papiers}</p>` : ''}<div class="acts"><button type="button" class="btn plein" id="q-suite">${T.suite}</button><button type="button" class="btn trait" id="q-re">${T.refaire}</button></div>`;
      c.querySelector('.q').focus({preventScroll: true});
      $('#q-re').onclick = () => { debut(); c.querySelector('.deb').focus({preventScroll: true}); };
      $('#q-suite').onclick = () => {
        if (seul) { garde({langue: lg, formation: '', niveau: nv}); $('#vers-insc').click(); return; }
        $('#i-niv').value = nv;
        $$('[name=Langue]').forEach(r => r.checked = r.value === lg);
        $('#f-insc').scrollIntoView();
        $('#i-form').focus({preventScroll: true});
      };
    };
    debut();
  }

  // ---- Dialogues ------------------------------------------------------------
  if ($('.scenes')) {
    const b = $$('.scenes .choix button');
    b.forEach((x, i) => x.onclick = () => {
      b.forEach(y => y.setAttribute('aria-pressed', y === x));
      $$('.scene').forEach((s, k) => s.hidden = k !== i);
    });
    $('#trad').onclick = e => {
      const oui = e.target.getAttribute('aria-pressed') !== 'true';
      e.target.setAttribute('aria-pressed', oui);
      e.target.textContent = oui ? T.tradOui : T.tradNon;
      $$('.trad').forEach(x => x.hidden = !oui);
    };
  }

  // ---- Téléphone : il pivote avec le défilement -----------------------------
  arrete?.abort(); arrete = new AbortController();
  const zoneTel = $('.mobile');
  if (zoneTel) {
    const tel = $('.tel'), cadre = $('.scene-tel'), calme = matchMedia('(prefers-reduced-motion:reduce)');
    let prevu = 0;
    const tourne = () => {
      prevu = 0;
      const r = zoneTel.getBoundingClientRect(), course = r.height - innerHeight;
      if (r.bottom < -200 || r.top > innerHeight + 200) return;
      const brut = calme.matches ? 1 : course > 200 ? -r.top / course : (innerHeight - r.top) / (innerHeight + r.height);
      const x = Math.min(1, Math.max(0, (brut - .22) / .5)), p = x * x * (3 - 2 * x);
      tel.style.setProperty('--p', p.toFixed(4));
      tel.style.setProperty('--s', (1 + p * (Math.min(1.1, cadre.clientWidth * .93 / tel.offsetHeight) - 1)).toFixed(4));
      zoneTel.classList.toggle('pano', p > .5);
    };
    const demande = () => { prevu ||= requestAnimationFrame(tourne); };
    addEventListener('scroll', demande, {passive: true, signal: arrete.signal});
    addEventListener('resize', demande, {signal: arrete.signal});
    tourne();
  }

  // ---- Copier -------------------------------------------------------------
  const copie = async (b, t) => {
    const avant = b.dataset.avant ??= b.textContent;
    try { await navigator.clipboard.writeText(t); b.textContent = T.copie; }
    catch { b.textContent = T.echec; }
    b.setAttribute('aria-live', 'polite');
    setTimeout(() => b.textContent = avant, 2500);
  };
  $$('[data-copie]').forEach(b => b.onclick = () => copie(b, b.dataset.copie));

  // ---- Contrôle des formulaires : l'erreur est écrite sous le champ --------
  const zone = c => c.closest('fieldset, .champ');
  const oublie = c => {
    const z = zone(c), e = z?.querySelector('.err');
    if (!e) return;
    z.querySelectorAll('[aria-invalid]').forEach(x => {
      x.removeAttribute('aria-invalid');
      const d = (x.getAttribute('aria-describedby') || '').split(' ').filter(y => y && y !== e.id).join(' ');
      d ? x.setAttribute('aria-describedby', d) : x.removeAttribute('aria-describedby');
    });
    e.remove();
  };
  const verifie = f => {
    const vus = new Set(); let premier;
    for (const c of f.elements) {
      if (!c.willValidate || c.type === 'submit') continue;
      const z = zone(c);
      if (vus.has(z)) continue;
      oublie(c);
      const v = c.validity, blanc = c.required && !/checkbox|radio|select/.test(c.type) && !c.value.trim();
      if (v.valid && !blanc) continue;
      vus.add(z); premier ??= c;
      const e = document.createElement('p');
      e.className = 'err'; e.id = c.id + '-err';
      e.textContent = T.erreur + (c.type === 'checkbox' ? T.case : c.type === 'radio' || c.tagName === 'SELECT' ? T.choix : v.valueMissing || blanc ? T.vide : c.type === 'email' ? T.email : c.dataset.motif || T.motif);
      z.append(e);
      (c.type === 'radio' ? z.querySelectorAll('input') : [c]).forEach(x => {
        x.setAttribute('aria-invalid', 'true');
        x.setAttribute('aria-describedby', [x.getAttribute('aria-describedby'), e.id].filter(Boolean).join(' '));
      });
    }
    premier?.focus();
    return !premier;
  };
  $$('form').forEach(f => { f.noValidate = true; f.addEventListener('input', e => oublie(e.target)); });

  // ---- Menu Informations ---------------------------------------------------
  const ouvre = $('.sous .ouvre');
  if (ouvre) {
    const liste = $('#sous-infos'), li = ouvre.parentElement;
    const met = o => { ouvre.setAttribute('aria-expanded', o); liste.hidden = !o; };
    ouvre.hidden = false;
    ouvre.onclick = () => met(liste.hidden);
    li.addEventListener('keydown', e => { if (e.key === 'Escape' && !liste.hidden) { met(false); ouvre.focus(); } });
    li.addEventListener('focusout', e => { if (e.relatedTarget && !li.contains(e.relatedTarget)) met(false); });
    li.closest('header').parentElement.addEventListener('click', e => { if (!li.contains(e.target)) met(false); });
  }

  // ---- Dates d'examen et avis : tableau Google, lu par donnees.php ---------
  const lang = document.documentElement.lang, fr = lang === 'fr';
  const el = (nom, texte, props) => Object.assign(document.createElement(nom), texte == null ? {} : {textContent: texte}, props);
  const jourLu = (iso, o) => new Date(iso + 'T12:00:00Z').toLocaleDateString(fr ? 'fr-FR' : 'en-GB', {timeZone: 'UTC', ...o});
  const vrai = iso => /^\d{4}-\d\d-\d\d$/.test(iso) && !isNaN(new Date(iso + 'T12:00:00Z'));
  const table = $('#dates'), zones = $$('.avis');
  const auj = new Date().toLocaleDateString('sv-SE', {timeZone: 'Europe/Paris'});   // aaaa-mm-jj
  const trie = () => {
    table.querySelectorAll('tbody tr').forEach(l => { if (l.dataset.jour < auj) l.remove(); });
    const vide = !table.querySelector('tbody tr');
    $('#s-dates').hidden = vide;
  };
  if (table) trie();
  $$('[data-fin]').forEach(z => z.hidden = z.dataset.fin < auj);
  const montreDates = l => {
    l = l.filter(d => vrai(d.jour) && d.jour >= auj && d.examen && d.centre).sort((a, b) => a.jour < b.jour ? -1 : 1);
    if (!l.length) return;   // tableau pas encore rempli : on garde les dates de la page
    table.tBodies[0].replaceChildren(...l.map(d => {
      const tr = el('tr'), th = el('th', null, {scope: 'row'}), cel = t => { const c = el('td'); c.dataset.t = t; return c; };
      tr.dataset.jour = d.jour;
      th.append(el('time', jourLu(d.jour, {weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'}).replace(',', ''), {dateTime: d.jour}), d.heure ? ', ' + d.heure : '');
      const ex = cel(fr ? 'Examen' : 'Exam'), ce = cel('Centre'), px = cel(fr ? 'Prix' : 'Price'), nom = [d.centre, d.ville].filter(Boolean).join(', ');
      ex.append(el('b', d.examen));
      if (/^https:\/\//.test(d.lien)) { const a = el('a', nom, {href: d.lien, target: '_blank', rel: 'noopener'}); a.append(el('span', ' ' + T.fen, {className: 'vh'})); ce.append(a); } else ce.append(nom);
      px.append(d.prix || (fr ? 'Voir le centre' : 'Ask the centre'));
      tr.append(th, ex, ce, px);
      return tr;
    }));
    trie();
  };
  const montreAvis = l => {
    l = l.filter(a => a.texte && a.prenom && vrai(a.publie)).sort((a, b) => a.publie < b.publie ? 1 : -1);
    if (!l.length) return;
    zones.forEach(z => {
      const ul = z.querySelector('ul'), b = z.querySelector('button');
      ul.replaceChildren(...l.map((a, i) => {
        const li = el('li', null, {className: 'carte claire', hidden: i > 2}), n = Number(a.note);
        const mois = /^\d{4}-\d\d/.test(a.experience) ? jourLu(a.experience.slice(0, 7) + '-01', {month: 'long', year: 'numeric'}) : '';
        if (n >= 1 && n <= 5) li.append(el('p', fr ? `Note : ${n} sur 5` : `Rating: ${n} out of 5`, {className: 'val'}));
        const q = el('blockquote', a.texte); if (/^(fr|en)$/.test(a.langue)) q.lang = a.langue;
        li.append(q, el('p', [a.prenom, a.formation].filter(Boolean).join(', '), {className: 'qui'}),
          el('p', (mois ? (fr ? `Formation suivie en ${mois}. ` : `Course taken in ${mois}. `) : '') + (fr ? 'Avis publié le ' : 'Review published on ') + jourLu(a.publie, {day: 'numeric', month: 'long', year: 'numeric'}) + '.', {className: 'quand'}));
        return li;
      }));
      b.hidden = l.length < 4;
      b.onclick = () => { const li = [...ul.children]; li.forEach(x => x.hidden = false); b.hidden = true; li[3].tabIndex = -1; li[3].focus(); };
      z.hidden = false;
    });
  };
  if (table || zones.length) fetch(DONNEES).then(r => r.ok ? r.json() : Promise.reject()).then(d => { if (table) montreDates(d.dates || []); montreAvis(d.avis || []); }).catch(() => {});

  // ---- TCF IRN : objectif choisi par un bouton ou par le lien (?niveau=B1) ---
  if ($('#f-tcf')) {
    const vise = n => { const r = $$('#f-tcf [data-n]').find(x => x.dataset.n === n); if (r) { r.checked = true; oublie(r); } };
    vise((new URLSearchParams(location.search).get('niveau') || '').toUpperCase());
    $$('[data-niveau]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); vise(a.dataset.niveau); $('#bilan').scrollIntoView(); $('#t-nom').focus({preventScroll: true}); }));
  }

  // ---- Envoi --------------------------------------------------------------
  $$('form[data-sujet]').forEach(f => f.addEventListener('submit', async e => {
    e.preventDefault();
    if (!verifie(f)) return;
    const d = new FormData(f), out = f.querySelector('.retour'), btn = f.querySelector('button.plein');
    // Provenance indiquée dans le lien partagé : ?source=instagram
    const source = new URLSearchParams(location.search).get('source');
    if (source) d.append('Source', source.replace(/[^\w-]/g, '').slice(0, 40));
    d.append('Langue du site', document.documentElement.lang);
    const texte = [...d].filter(([, v]) => v).map(([k, v]) => `${k} : ${v}`).join('\n');
    btn.disabled = true;
    out.textContent = T.envoi;
    try {
      const r = await fetch(ENVOI, {method: 'POST', headers: {Accept: 'application/json'}, body: d});
      const rep = await r.json();   // un serveur sans PHP ne renvoie pas de JSON
      if (!r.ok || rep.ok === false) throw 0;
      f.reset();
      out.textContent = T.merci;
    } catch {
      out.innerHTML = `<b>${T.rate}</b><p>${T.secours}</p><pre lang="fr"></pre><div class="acts"><a class="btn nuit" target="_blank" rel="noopener" href="https://wa.me/${WHATSAPP}?text=${encodeURIComponent(`${f.dataset.sujet}\n${texte}`)}">${T.wa}<span class="vh"> ${T.fen}</span></a><button type="button" class="btn trait">${T.copier}</button></div>`;
      out.querySelector('pre').textContent = texte;
      out.querySelector('button').onclick = ev => copie(ev.target, texte);
    }
    btn.disabled = false;
    out.focus();
  }));

  // ---- Paiement : redirection vers Stripe ---------------------------------
  if ($('#f-pay')) {
    const f = $('#f-pay'), info = $('#p-info');
    const etat = () => {
      const u = STRIPE[f.elements.type.value], pret = u.startsWith('https://');
      $('#p-go').disabled = !pret;
      info.textContent = !pret ? T.ferme : u.includes('/test_') ? T.test : '';
    };
    f.addEventListener('change', etat); etat();
    f.addEventListener('submit', e => {
      e.preventDefault();
      if (!verifie(f)) return;
      const u = new URL(STRIPE[f.elements.type.value]);
      u.searchParams.set('client_reference_id', f.elements.ref.value.trim());
      u.searchParams.set('prefilled_email', f.elements.email.value.trim());
      location.href = u;
    });
  }
};

// ---- Aperçu en un seul document : une page par #nom ; sinon, page normale --
if ($('#app')) {
  const monte = focus => {
    const [h, cible] = location.hash.slice(1).split('/');
    if (h === 'contenu') return;
    const m = $$('template[data-page]').find(t => t.dataset.page === h) || $('template[data-page]');
    document.documentElement.lang = m.dataset.lang;
    document.title = m.dataset.titre;
    $('#app').replaceChildren(m.content.cloneNode(true));
    demarre();
    if (focus) { scrollTo(0, 0); $('#contenu').focus({preventScroll: true}); }
    if (cible) document.getElementById(cible)?.scrollIntoView();
  };
  addEventListener('hashchange', () => monte(true));
  // Une mise à jour de l'aperçu ne doit pas effacer ce qui a été saisi
  const hot = window.claude?.hot, champs = () => $$('#app input, #app select, #app textarea').filter(c => c.id);
  const lance = d => {
    monte(false);
    if (d?.page === location.hash) champs().forEach(c => { if (c.id in d.v) /checkbox|radio/.test(c.type) ? c.checked = d.v[c.id] : c.value = d.v[c.id]; });
  };
  hot?.snapshot?.(() => ({page: location.hash, v: Object.fromEntries(champs().map(c => [c.id, /checkbox|radio/.test(c.type) ? c.checked : c.value]))}));
  hot?.ready ? hot.ready(lance) : lance(hot?.data);
} else demarre();
}
