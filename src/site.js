'use strict';
{
// ---- Réglages -------------------------------------------------------------
const EMAIL = 'contact@suplingua.com';
const WHATSAPP = '33768535446';   // indicatif et numéro, sans + ni espace
// Adresse d'un service de formulaires (Formspree, script de votre hébergeur…).
// Vide : le site prépare un email dans la messagerie du visiteur.
const ENVOI = '';
// Liens de paiement Stripe (https://buy.stripe.com/...). Ce sont des liens publics.
// Ne mettez jamais ici une clé secrète (sk_...).
const STRIPE = {acompte: '', total: ''};

// ---- Textes affichés par le script, par langue ----------------------------
const TEXTES = {
  fr: {
    notes: ["En anglais, l'adjectif se place avant le nom.", "En anglais, « always » se place avant le verbe.", "En anglais, le pronom complément suit le verbe."],
    filtre: n => `${n} formations affichées`,
    langues: {Français: 'Français', Anglais: 'Anglais'}, en: {Français: 'français', Anglais: 'anglais'},
    debut: 'Six questions de difficulté croissante. Quelle langue voulez-vous tester ?', question: i => `Question ${i} sur 6`, trou: 'mot manquant',
    resultat: l => `Votre niveau estimé en ${l}`, score: n => `${n} bonne${n > 1 ? 's' : ''} réponse${n > 1 ? 's' : ''} sur 6. Cette estimation est indicative : nous la confirmerons avec vous.`,
    suite: 'Continuer avec ce niveau', refaire: 'Refaire le test',
    copie: 'Copié', echec: 'Copie impossible, sélectionnez le texte',
    vide: 'Remplissez ce champ.', choix: 'Choisissez une réponse.', case: 'Cochez cette case pour continuer.', email: 'Saisissez une adresse email complète, par exemple nom@exemple.fr.', motif: 'Utilisez uniquement des lettres, des chiffres et des tirets.', erreur: 'Erreur : ',
    envoi: 'Envoi en cours…', merci: 'Merci, votre demande est bien envoyée. Nous vous répondrons par email.', rate: `L'envoi n'a pas abouti. Réessayez ou écrivez à ${EMAIL}.`,
    pret: "Votre message est prêt, il reste à l'envoyer.", consigne: `Validez l'envoi dans votre messagerie. Si elle ne s'est pas ouverte, envoyez-le par WhatsApp ou copiez ce texte et adressez-le à ${EMAIL}.`, copier: 'Copier le message', wa: 'Envoyer par WhatsApp', fen: '(nouvelle fenêtre)',
    test: 'Mode test Stripe : aucun paiement réel ne sera effectué.', ferme: `Le paiement en ligne n'est pas encore ouvert. Écrivez-nous à ${EMAIL} pour régler votre formation.`
  },
  en: {
    notes: ['In English, the adjective comes before the noun.', 'In English, “always” comes before the verb.', 'In English, the object pronoun follows the verb.'],
    filtre: n => `${n} courses shown`,
    langues: {Français: 'French', Anglais: 'English'}, en: {Français: 'French', Anglais: 'English'},
    debut: 'Six questions of increasing difficulty. Which language would you like to test?', question: i => `Question ${i} of 6`, trou: 'missing word',
    resultat: l => `Your estimated level in ${l}`, score: n => `${n} correct answer${n === 1 ? '' : 's'} out of 6. This is only an estimate: we will confirm it with you.`,
    suite: 'Continue with this level', refaire: 'Take the test again',
    copie: 'Copied', echec: 'Could not copy, please select the text',
    vide: 'Please fill in this field.', choix: 'Please choose an answer.', case: 'Please tick this box to continue.', email: 'Please enter a complete email address, for example name@example.com.', motif: 'Use only letters, numbers and hyphens.', erreur: 'Error: ',
    envoi: 'Sending…', merci: 'Thank you, your request has been sent. We will reply by email.', rate: `Your message could not be sent. Try again or write to ${EMAIL}.`,
    pret: 'Your message is ready, you just need to send it.', consigne: `Confirm sending in your email app. If it did not open, send it by WhatsApp, or copy this text and send it to ${EMAIL}.`, copier: 'Copy the message', wa: 'Send by WhatsApp', fen: '(new window)',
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

const demarre = () => {
  const T = TEXTES[document.documentElement.lang] || TEXTES.fr;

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
    if ('speechSynthesis' in window) {
      $('#ph-son').hidden = false;
      $('#ph-son').onclick = () => {
        speechSynthesis.cancel();
        texte(PHRASES[n]).forEach((t, i) => {
          const u = new SpeechSynthesisUtterance(t); u.lang = ['fr-FR', 'en-GB'][i]; u.rate = .9; speechSynthesis.speak(u);
        });
      };
    }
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
    if (o?.formation) { $$('[name=Langue]').forEach(r => r.checked = r.value === o.langue); $('#i-form').value = o.formation; }
  }

  // ---- Test de niveau -----------------------------------------------------
  if ($('#quiz')) {
    const c = $('#quiz-corps');
    let lg, i, ok;
    const debut = () => {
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
      c.innerHTML = `<div class="q" tabindex="-1">${T.resultat(T.en[lg])}<span class="res">${nv}</span></div><p>${T.score(ok)}</p><div class="acts"><button type="button" class="btn plein" id="q-suite">${T.suite}</button><button type="button" class="btn trait" id="q-re">${T.refaire}</button></div>`;
      c.querySelector('.q').focus({preventScroll: true});
      $('#q-re').onclick = () => { debut(); c.querySelector('.deb').focus({preventScroll: true}); };
      $('#q-suite').onclick = () => {
        $('#i-niv').value = nv;
        $$('[name=Langue]').forEach(r => r.checked = r.value === lg);
        $('#f-insc').scrollIntoView();
        $('#i-form').focus({preventScroll: true});
      };
    };
    debut();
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
      e.textContent = T.erreur + (c.type === 'checkbox' ? T.case : c.type === 'radio' || c.tagName === 'SELECT' ? T.choix : v.valueMissing || blanc ? T.vide : c.type === 'email' ? T.email : T.motif);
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

  // ---- Envoi --------------------------------------------------------------
  $$('form[data-sujet]').forEach(f => f.addEventListener('submit', async e => {
    e.preventDefault();
    if (!verifie(f)) return;
    const d = new FormData(f), out = f.querySelector('.retour'), btn = f.querySelector('button.plein');
    d.append('Langue du site', document.documentElement.lang);
    const sujet = `${f.dataset.sujet} - ${d.get('Nom')}`;
    const texte = [...d].filter(([, v]) => v).map(([k, v]) => `${k} : ${v}`).join('\n');
    if (ENVOI) {
      btn.disabled = true;
      out.textContent = T.envoi;
      try {
        const r = await fetch(ENVOI, {method: 'POST', headers: {Accept: 'application/json'}, body: d});
        if (!r.ok) throw 0;
        out.textContent = T.merci;
        f.reset();
      } catch { out.textContent = T.rate; }
      btn.disabled = false;
      out.focus();
      return;
    }
    out.innerHTML = `<b>${T.pret}</b><p>${T.consigne}</p><pre lang="fr"></pre><div class="acts"><a class="btn nuit" target="_blank" rel="noopener" href="https://wa.me/${WHATSAPP}?text=${encodeURIComponent(`${f.dataset.sujet}\n${texte}`)}">${T.wa}<span class="vh"> ${T.fen}</span></a><button type="button" class="btn trait">${T.copier}</button></div>`;
    out.querySelector('pre').textContent = texte;
    out.querySelector('button').onclick = ev => copie(ev.target, texte);
    out.focus();
    location.href = `mailto:${EMAIL}?subject=${encodeURIComponent(sujet)}&body=${encodeURIComponent(texte.replace(/\n/g, '\r\n'))}`;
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
    const h = location.hash.slice(1);
    if (h === 'contenu') return;
    const m = $$('template[data-page]').find(t => t.dataset.page === h) || $('template[data-page]');
    document.documentElement.lang = m.dataset.lang;
    document.title = m.dataset.titre;
    $('#app').replaceChildren(m.content.cloneNode(true));
    demarre();
    if (focus) { scrollTo(0, 0); $('#contenu').focus({preventScroll: true}); }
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
