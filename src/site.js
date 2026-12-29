'use strict';
{
// ---- Réglages -------------------------------------------------------------
const EMAIL = 'contact@suplingua.com';
// Adresse d'un service de formulaires (Formspree, script de votre hébergeur…).
// Vide : le site prépare un email dans la messagerie du visiteur.
const ENVOI = '';
// Liens de paiement Stripe (https://buy.stripe.com/...). Ce sont des liens publics.
// Ne mettez jamais ici une clé secrète (sk_...).
const STRIPE = {acompte: '', total: ''};

const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

// ---- Phrases reliées mot à mot (accueil) ----------------------------------
// en: [mot, position du mot français correspondant]
const PHRASES = [
  {fr:["J'ai",'une','idée','brillante'], en:[['I have',0],['a',1],['brilliant',3],['idea',2]], note:"En anglais, l'adjectif se place avant le nom."},
  {fr:['Elle','parle','toujours','anglais'], en:[['She',0],['always',2],['speaks',1],['English',3]], note:"En anglais, « always » se place avant le verbe."},
  {fr:['Je','vous','comprends'], en:[['I',0],['understand',2],['you',1]], note:"En anglais, le pronom complément suit le verbe."}
];
const TONS = ['#fff','#ffe3cc','#321a2e','#b32d00'];
if ($('#pont')) {
  let n = 0;
  const fr = $('#ph-fr'), en = $('#ph-en'), svg = $('#liens');
  const trace = () => {
    const w = svg.clientWidth, h = svg.clientHeight, x0 = svg.getBoundingClientRect().left;
    if (!w) return;
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
    svg.innerHTML = PHRASES[n].en.map(([, i], j) => {
      const a = fr.children[i].getBoundingClientRect(), b = en.children[j].getBoundingClientRect(), m = h / 2;
      const [l, r, L, R] = [a.left, a.right, b.left, b.right].map(v => v - x0);
      return `<path fill="${TONS[i]}" d="M${l} 0H${r}C${r} ${m} ${R} ${m} ${R} ${h}H${L}C${L} ${m} ${l} ${m} ${l} 0z"/>`;
    }).join('');
  };
  const montre = () => {
    const p = PHRASES[n];
    fr.innerHTML = p.fr.map((t, i) => `<span class="k${i}">${t}</span>`).join(' ');
    en.innerHTML = p.en.map(([t, i]) => `<span class="k${i}">${t}</span>`).join(' ');
    $('#ph-note').textContent = p.note;
    trace();
  };
  montre();
  const ro = new ResizeObserver(trace); ro.observe(svg);
  document.fonts?.ready.then(trace);
  $('#ph-suiv').onclick = () => { n = (n + 1) % PHRASES.length; montre(); };
  if ('speechSynthesis' in window) {
    $('#ph-son').hidden = false;
    $('#ph-son').onclick = () => {
      speechSynthesis.cancel();
      const p = PHRASES[n];
      for (const [t, l] of [[p.fr.join(' '), 'fr-FR'], [p.en.map(e => e[0]).join(' '), 'en-GB']]) {
        const u = new SpeechSynthesisUtterance(t); u.lang = l; u.rate = .9; speechSynthesis.speak(u);
      }
    };
  }
}

// ---- Filtre des offres ----------------------------------------------------
$$('#filtre button').forEach(b => b.onclick = () => {
  $$('#filtre button').forEach(x => x.setAttribute('aria-pressed', x === b));
  $$('.offres article').forEach(a => a.hidden = !a.dataset.l.includes(b.dataset.v));
});

// ---- Formation choisie, reportée dans le formulaire -----------------------
const prefill = o => {
  if (!$('#f-insc') || !o) return;
  $$('[name=Langue]').forEach(r => r.checked = r.value === o.langue);
  $('#i-form').value = o.formation;
};
$$('[data-formation]').forEach(a => a.addEventListener('click', () => {
  const o = {langue: a.dataset.langue, formation: a.dataset.formation};
  prefill(o);
  try { sessionStorage.setItem('offre', JSON.stringify(o)); } catch {}
}));
if (!$('[data-page]')) try { prefill(JSON.parse(sessionStorage.getItem('offre'))); sessionStorage.removeItem('offre'); } catch {}

// ---- Test de niveau : [phrase, réponses, position de la bonne] ------------
const TEST = {
  Anglais: [
    ['She ___ a teacher.', ['are','is','am'], 1],
    ['Yesterday we ___ to the cinema.', ['went','go','gone'], 0],
    ['I have lived here ___ 2015.', ['for','from','since'], 2],
    ['If I had known, I ___ you.', ['would call','would have called','had called'], 1],
    ['She suggested ___ the meeting.', ['postponing','to postpone','postponed'], 0],
    ['Hardly ___ the door when the phone rang.', ['I had opened','I opened','had I opened'], 2]],
  Français: [
    ['Nous ___ étudiants.', ['êtes','sommes','sont'], 1],
    ['Hier, elle ___ au marché.', ['est allée','a allé','va'], 0],
    ['Il faut que tu ___ à l’heure.', ['es','seras','sois'], 2],
    ['Si j’avais le temps, je ___ plus.', ['voyagerai','voyagerais','voyageais'], 1],
    ['Les lettres que j’ai ___ sont arrivées.', ['écrites','écrit','écrits'], 0],
    ['Quoi qu’il ___, elle restera calme.', ['advient','adviendra','advienne'], 2]]
};
const NIVEAUX = ['A1','A1','A2','B1','B1','B2','C1'];
if ($('#quiz')) {
  const c = $('#quiz-corps');
  let lg, i, ok;
  const debut = () => {
    c.innerHTML = `<p>Six questions de difficulté croissante. Quelle langue voulez-vous tester ?</p><div class="acts">${Object.keys(TEST).map(l => `<button type="button" class="btn plein" data-l="${l}">${l}</button>`).join('')}</div>`;
    c.querySelectorAll('button').forEach(b => b.onclick = () => { lg = b.dataset.l; i = ok = 0; question(); });
  };
  const question = () => {
    const [q, r, bon] = TEST[lg][i], l = lg === 'Anglais' ? 'en' : 'fr';
    c.innerHTML = `<div class="jauge"><i style="width:${(i + 1) / 6 * 100}%"></i></div><p>Question ${i + 1} sur 6</p><p class="q" tabindex="-1" lang="${l}">${q.replace('___', '…')}</p><div class="reps" lang="${l}">${r.map(t => `<button type="button">${t}</button>`).join('')}</div>`;
    c.querySelector('.q').focus({preventScroll: true});
    c.querySelectorAll('.reps button').forEach((b, k) => b.onclick = () => { ok += k === bon; ++i < 6 ? question() : fin(); });
  };
  const fin = () => {
    const nv = NIVEAUX[ok];
    c.innerHTML = `<p class="q" tabindex="-1">Votre niveau estimé en ${lg.toLowerCase()}</p><p class="res">${nv}</p><p>${ok} bonne${ok > 1 ? 's' : ''} réponse${ok > 1 ? 's' : ''} sur 6. Cette estimation est indicative : nous la confirmerons avec vous.</p><div class="acts"><button type="button" class="btn plein" id="q-suite">Continuer avec ce niveau</button><button type="button" class="btn trait" id="q-re">Refaire le test</button></div>`;
    c.querySelector('.q').focus({preventScroll: true});
    $('#q-re').onclick = debut;
    $('#q-suite').onclick = () => {
      $('#i-niv').value = nv;
      $$('[name=Langue]').forEach(r => r.checked = r.value === lg);
      $('#f-insc').scrollIntoView();
      $('#i-form').focus({preventScroll: true});
    };
  };
  debut();
}

// ---- Copier ---------------------------------------------------------------
const copie = async (b, t) => {
  const avant = b.textContent;
  try { await navigator.clipboard.writeText(t); b.textContent = 'Copié'; }
  catch { b.textContent = 'Copie impossible, sélectionnez le texte'; }
  setTimeout(() => b.textContent = avant, 2500);
};
$$('[data-copie]').forEach(b => b.onclick = () => copie(b, b.dataset.copie));

// ---- Formulaires ----------------------------------------------------------
$$('form[data-sujet]').forEach(f => f.addEventListener('submit', async e => {
  e.preventDefault();
  const d = new FormData(f), out = f.querySelector('.retour'), btn = f.querySelector('button.plein');
  const sujet = `${f.dataset.sujet} - ${d.get('Nom')}`;
  const texte = [...d].filter(([, v]) => v).map(([k, v]) => `${k} : ${v}`).join('\n');
  out.hidden = false;
  if (ENVOI) {
    btn.disabled = true;
    out.textContent = 'Envoi en cours…';
    try {
      const r = await fetch(ENVOI, {method: 'POST', headers: {Accept: 'application/json'}, body: d});
      if (!r.ok) throw 0;
      out.textContent = 'Merci, votre demande est bien envoyée. Nous vous répondrons par email.';
      f.reset();
    } catch { out.textContent = `L'envoi n'a pas abouti. Réessayez ou écrivez à ${EMAIL}.`; }
    btn.disabled = false;
    return;
  }
  out.innerHTML = `<b>Votre message est prêt, il reste à l'envoyer.</b><p>Validez l'envoi dans votre messagerie. Si elle ne s'est pas ouverte, copiez ce texte et adressez-le à ${EMAIL}.</p><pre></pre><button type="button" class="btn nuit">Copier le message</button>`;
  out.querySelector('pre').textContent = texte;
  out.querySelector('button').onclick = ev => copie(ev.target, texte);
  location.href = `mailto:${EMAIL}?subject=${encodeURIComponent(sujet)}&body=${encodeURIComponent(texte.replace(/\n/g, '\r\n'))}`;
}));

// ---- Paiement : redirection vers Stripe -----------------------------------
if ($('#f-pay')) {
  const f = $('#f-pay'), info = $('#p-info');
  const etat = () => {
    const u = STRIPE[f.elements.type.value], pret = u.startsWith('https://');
    $('#p-go').disabled = !pret;
    info.hidden = pret && !u.includes('/test_');
    info.textContent = pret ? 'Mode test Stripe : aucun paiement réel ne sera effectué.'
      : `Le paiement en ligne n'est pas encore ouvert. Écrivez-nous à ${EMAIL} pour régler votre formation.`;
  };
  f.addEventListener('change', etat); etat();
  f.addEventListener('submit', e => {
    e.preventDefault();
    const u = new URL(STRIPE[f.elements.type.value]);
    u.searchParams.set('client_reference_id', f.elements.ref.value.trim());
    u.searchParams.set('prefilled_email', f.elements.email.value.trim());
    location.href = u;
  });
}

// ---- Aperçu en un seul document : une vue par #nom ------------------------
if ($('[data-page]')) {
  const va = () => {
    const h = location.hash.slice(1), v = $$('[data-page]').some(p => p.dataset.page === h) ? h : 'accueil';
    if (h === 'contenu') return;
    $$('[data-page]').forEach(p => p.hidden = p.dataset.page !== v);
    $$('header nav a').forEach(a => a.getAttribute('href') === '#' + v ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
    scrollTo(0, 0);
  };
  addEventListener('hashchange', va); va();
}
}
