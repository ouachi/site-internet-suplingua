/**
 * SupLingua : questionnaire de satisfaction, avis publiés sur le site et dates d'examen.
 * À ajouter dans le même projet Apps Script que relances.gs (bouton + > Script), puis lancer « installerAvis » une seule fois.
 * Mode d'emploi : MODE-EMPLOI-AVIS.txt
 */
const AVIS_CENTRE = 'support@suplingua.com';
const F_AVIS = 'Avis', F_DATES = "Dates d'examen";
const COL_AVIS = ['Reçu le', 'Prénom', 'Email (jamais publié)', 'Formation', 'Mois de fin', 'Note', 'À améliorer (jamais publié)', 'Avis', "Accord de l'élève", 'Élève trouvé dans Suivi', 'Publier ?', 'Publié le', 'Motif du refus'];
const COL_DATES = ['Date', 'Heure', 'Examen', 'Ville', 'Centre', 'Prix', 'Lien', 'Vérifié le'];
const Q = {
  prenom: 'Votre prénom', email: 'Votre email', formation: 'Votre formation', fin: 'Votre dernière séance',
  note: 'Votre note', mieux: "Que pouvons-nous améliorer ?", avis: 'Votre avis pour notre site', accord: 'Acceptez-vous la publication de votre avis ?'
};
const OUI = 'Oui, avec mon prénom, ma note et ma formation';
const CENTRES = [
  ["LiL'Langues", 'https://lillangues.com/centre-dexamen/test-devaluation-de-francais-tef/'],
  ['NOFI Dunkerque', 'https://www.nofiformation.fr/examen-tef-irn-dunkerque'],
  ['NOFI Lille et Roubaix', 'https://www.nofiformation.fr/examen-tef-irn-lille-roubaix'],
  ['E2LF (TCF IRN)', 'https://e2lf.fr/tcf-irn-integration-residence-et-nationalite/']
];

/** À lancer une seule fois : crée les deux onglets, le questionnaire et les rappels. */
function installerAvis() {
  const ss = SpreadsheetApp.getActive(), p = PropertiesService.getScriptProperties();
  p.setProperty('tableau', ss.getId());
  const onglet = (nom, col) => {
    const f = ss.getSheetByName(nom) || ss.insertSheet(nom);
    if (f.getLastRow() === 0) { f.getRange(1, 1, 1, col.length).setValues([col]).setFontWeight('bold').setWrap(true); f.setFrozenRows(1); }
    return f;
  };
  const a = onglet(F_AVIS, COL_AVIS);
  a.getRange(2, 11, 500, 1).setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(['Oui', 'Non'], true).build());
  const d = onglet(F_DATES, COL_DATES);
  d.getRange(2, 1, 500, 1).setNumberFormat('dd/mm/yyyy');
  d.getRange(2, 2, 500, 1).setNumberFormat('@');
  if (d.getLastRow() < 2) {
    const j = (m, n) => new Date(2027, m - 1, n, 12), vu = new Date(2026, 11, 31, 12);
    d.getRange(2, 1, 4, COL_DATES.length).setValues([
      [j(1, 16), '14:30', 'TEF IRN', 'Dunkerque', 'NOFI', '185 €', CENTRES[1][1], vu],
      [j(1, 25), '', 'TEF IRN', 'Lille', "LiL'Langues", '185 €', CENTRES[0][1], vu],
      [j(2, 8), '', 'TEF IRN', 'Lille', "LiL'Langues", '185 €', CENTRES[0][1], vu],
      [j(2, 18), '13:30', 'TEF IRN', 'Dunkerque', 'NOFI', '185 €', CENTRES[1][1], vu]]);
  }
  let form;
  if (p.getProperty('formulaire')) form = FormApp.openById(p.getProperty('formulaire'));
  else {
    form = FormApp.create('SupLingua : votre avis sur votre formation');
    form.setDescription("Deux minutes suffisent. Vos réponses servent à améliorer nos cours. Votre avis n'est publié sur suplingua.com que si vous l'acceptez, et vous pouvez demander son retrait à tout moment à " + AVIS_CENTRE + '.')
      .setConfirmationMessage('Merci, votre réponse est bien reçue.');
    form.addTextItem().setTitle(Q.prenom).setRequired(true);
    form.addTextItem().setTitle(Q.email).setHelpText("Pour vérifier que vous avez suivi une formation. Il n'est jamais publié.").setRequired(true)
      .setValidation(FormApp.createTextValidation().requireTextIsEmail().build());
    form.addListItem().setTitle(Q.formation).setChoiceValues(['Français : TCF IRN, séjour et nationalité', 'Français général ou professionnel', 'Anglais']).setRequired(true);
    form.addDateItem().setTitle(Q.fin).setRequired(true);
    form.addScaleItem().setTitle(Q.note).setBounds(1, 5).setLabels('Pas satisfait', 'Très satisfait').setRequired(true);
    form.addParagraphTextItem().setTitle(Q.mieux).setHelpText('Cette réponse reste entre nous.');
    form.addParagraphTextItem().setTitle(Q.avis).setHelpText("Ce que vous diriez à une personne qui hésite. N'indiquez pas d'information privée. Facultatif.");
    form.addMultipleChoiceItem().setTitle(Q.accord).setChoiceValues([OUI, 'Non, gardez-le pour vous']).setRequired(true);
    p.setProperty('formulaire', form.getId());
  }
  ScriptApp.getProjectTriggers().filter(t => ['avisRecu', 'rappelDates'].includes(t.getHandlerFunction())).forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('avisRecu').forForm(form).onFormSubmit().create();
  ScriptApp.newTrigger('rappelDates').timeBased().onMonthDay(1).atHour(9).create();
  MailApp.sendEmail(AVIS_CENTRE, 'Votre questionnaire SupLingua est prêt', 'Lien à envoyer à vos élèves :\n' + form.getPublishedUrl() + '\n\nÀ copier aussi dans « lienEnquete », en haut de relances.gs.\n\nPour modifier les questions (gardez les titres) :\n' + form.getEditUrl());
}

/** Lancée à chaque réponse : ajoute une ligne et prévient le centre. */
function avisRecu(e) {
  const r = {};
  e.response.getItemResponses().forEach(i => r[i.getItem().getTitle()] = i.getResponse());
  const ss = SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('tableau'));
  const suivi = ss.getSheetByName('Suivi'), email = String(r[Q.email] || '').trim().toLowerCase();
  const connu = suivi && suivi.getLastRow() > 1 && suivi.getRange(2, 2, suivi.getLastRow() - 1, 1).getValues().some(l => String(l[0]).trim().toLowerCase() === email);
  // Un texte qui commence par = + - @ ne doit pas devenir une formule
  const sur = x => /^[=+\-@]/.test(String(x || '')) ? "'" + x : (x || '');
  const accord = r[Q.accord] === OUI, f = ss.getSheetByName(F_AVIS);
  const ligne = prochaine(f);
  f.getRange(ligne, 5).setNumberFormat('@');
  f.getRange(ligne, 1, 1, 10).setValues([[new Date(), sur(r[Q.prenom]), sur(email), r[Q.formation], String(r[Q.fin] || '').slice(0, 7), Number(r[Q.note]), sur(r[Q.mieux]), sur(r[Q.avis]), accord ? 'Oui' : 'Non', connu ? 'Oui' : 'Non']]);
  const publiable = accord && r[Q.avis];
  MailApp.sendEmail(AVIS_CENTRE, 'Nouvelle réponse au questionnaire : ' + r[Q.note] + ' sur 5',
    `${r[Q.prenom]} a répondu.\n\nAvis : ${r[Q.avis] || '(vide)'}\nÀ améliorer : ${r[Q.mieux] || '(vide)'}\n\n` +
    (publiable ? `Pour le publier, choisissez « Oui » dans la colonne « Publier ? » :\n${ss.getUrl()}` : 'Rien à publier : pas de texte, ou pas d\'accord de l\'élève.') +
    (connu ? '' : "\n\nAttention : cet email n'est pas dans l'onglet Suivi. Vérifiez que la personne est bien votre élève."));
}

/** Première ligne libre : les listes déroulantes déjà posées ne comptent pas. */
function prochaine(f) {
  const v = f.getRange(1, 1, f.getMaxRows(), 1).getValues();
  let n = v.length; while (n > 0 && v[n - 1][0] === '') n--;
  if (n === f.getMaxRows()) f.insertRowsAfter(n, 50);
  return n + 1;
}

/** Le 1er du mois : liste des centres à vérifier. */
function rappelDates() {
  const n = lireDates(SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('tableau'))).length;
  MailApp.sendEmail(AVIS_CENTRE, `Dates d'examen : ${n} date(s) à venir sur le site`, "Ouvrez ces pages et ajoutez les nouvelles dates dans l'onglet « " + F_DATES + " ». Les dates passées partent toutes seules.\n\n" + CENTRES.map(c => c.join(' : ')).join('\n'));
}

function lireDates(ss) {
  const tz = ss.getSpreadsheetTimeZone(), auj = Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd');
  return ss.getSheetByName(F_DATES).getDataRange().getDisplayValues().slice(1).map((t, i) => ({t, i})).map(({t, i}) => {
    const d = ss.getSheetByName(F_DATES).getRange(i + 2, 1).getValue();
    return {jour: d instanceof Date && !isNaN(d) ? Utilities.formatDate(d, tz, 'yyyy-MM-dd') : '', heure: t[1], examen: t[2], ville: t[3], centre: t[4], prix: t[5], lien: t[6]};
  }).filter(d => d.jour >= auj);
}

function lireAvis(ss) {
  const f = ss.getSheetByName(F_AVIS), tz = ss.getSpreadsheetTimeZone(), iso = d => Utilities.formatDate(d, tz, 'yyyy-MM-dd');
  return f.getDataRange().getValues().slice(1).map((v, i) => {
    // Trois conditions : votre « Oui », l'accord de l'élève et un texte
    if (v[10] !== 'Oui' || v[8] !== 'Oui' || !v[7]) return null;
    let publie = v[11];
    if (!(publie instanceof Date)) { publie = new Date(); f.getRange(i + 2, 12).setValue(publie).setNumberFormat('dd/mm/yyyy'); }
    return {prenom: String(v[1]), note: Number(v[5]), texte: String(v[7]), formation: String(v[3]), langue: '', publie: iso(publie), experience: v[4] instanceof Date ? iso(v[4]).slice(0, 7) : String(v[4])};
  }).filter(Boolean);
}

/** Lue par le site. Ne sort jamais les emails, les réponses privées ni les avis non validés. */
function doGet() {
  const ss = SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('tableau'));
  return ContentService.createTextOutput(JSON.stringify({avis: lireAvis(ss), dates: lireDates(ss)})).setMimeType(ContentService.MimeType.JSON);
}
