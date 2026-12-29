/**
 * SupLingua : emails de fin de formation et relances.
 * À coller dans Google Sheets > Extensions > Apps Script, puis lancer « installer » une seule fois.
 * Mode d'emploi : MODE-EMPLOI.txt
 */
const REGLAGES = {
  essai: true,                 // true : tous les emails vont à « centre ». Mettre false pour écrire aux élèves.
  centre: 'support@suplingua.com',
  nom: 'SupLingua',
  joursEntreRelances: 7,       // 1re relance après 7 jours sans activité, puis une par semaine
  maxRelances: 3,
  lienEnquete: '',             // lien de votre questionnaire de satisfaction (Google Forms, par exemple)
  heure: 9
};

const ONGLET = 'Suivi';
const COL = ['Prénom', 'Email', 'Formation', 'Statut', 'Dernière activité', 'Relances envoyées', 'Dernière relance', 'Email de fin envoyé le', 'Centre alerté le', 'Erreur'];
const C = {prenom: 0, email: 1, formation: 2, statut: 3, activite: 4, relances: 5, derniere: 6, fin: 7, alerte: 8, erreur: 9};
const STATUTS = ['En cours', 'Terminée', 'Abandon', 'Ne plus relancer'];

const MESSAGES = {
  relance1: ['Votre formation {formation} vous attend', "Bonjour {prenom},\n\nNous ne vous avons pas vu depuis quelques jours dans votre formation {formation}. Vous pouvez la reprendre dès maintenant.\n\nUne question ou un empêchement ? Répondez simplement à cet email."],
  relance2: ['Pouvons-nous vous aider à reprendre ?', "Bonjour {prenom},\n\nVotre formation {formation} est toujours en pause. Si le rythme, les horaires ou le niveau ne vous conviennent pas, dites-le-nous : nous chercherons une solution avec vous."],
  relance3: ['Dernier rappel pour votre formation {formation}', "Bonjour {prenom},\n\nC'est notre dernier rappel automatique au sujet de votre formation {formation}. Souhaitez-vous la reprendre, la reporter ou l'arrêter ? Répondez à cet email en quelques mots, nous nous occupons de la suite."],
  fin: ['Félicitations, vous avez terminé votre formation', "Bonjour {prenom},\n\nVous avez terminé votre formation {formation}. Bravo pour votre travail !\n\n{enquete}Pour toute question ou pour poursuivre votre apprentissage, répondez à cet email."]
};

/** À lancer une seule fois : prépare l'onglet et programme l'envoi quotidien. */
function installer() {
  const ss = SpreadsheetApp.getActive();
  const f = ss.getSheetByName(ONGLET) || ss.insertSheet(ONGLET);
  if (f.getLastRow() === 0) {
    f.getRange(1, 1, 1, COL.length).setValues([COL]).setFontWeight('bold');
    f.setFrozenRows(1);
    f.getRange(2, C.statut + 1, 500, 1).setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(STATUTS, true).build());
    [C.activite, C.derniere, C.fin, C.alerte].forEach(c => f.getRange(2, c + 1, 500, 1).setNumberFormat('dd/mm/yyyy'));
  }
  ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'verifier').forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('verifier').timeBased().everyDays(1).atHour(REGLAGES.heure).inTimezone(ss.getSpreadsheetTimeZone()).create();
}

/** Nombre de jours écoulés entre deux jours écrits aaaa-mm-jj. */
function ecart(a, b) { return Math.round((Date.parse(b) - Date.parse(a)) / 864e5); }

/** Décide quoi faire pour un élève. Dates au format aaaa-mm-jj, ou '' si vide. */
function decider(e, jour) {
  if (e.statut === 'Terminée') return {action: e.fin ? '' : 'fin'};
  if (e.statut !== 'En cours') return {action: ''};
  if (!e.activite) return {action: 'erreur', texte: 'Dernière activité absente ou invalide'};
  const revenu = e.derniere && e.activite >= e.derniere;   // l'élève est revenu : on repart de zéro
  const n = revenu ? 0 : e.relances;
  const depuis = !revenu && e.derniere ? e.derniere : e.activite;
  if (ecart(depuis, jour) < REGLAGES.joursEntreRelances) return {action: '', revenu};
  if (n < REGLAGES.maxRelances) return {action: 'relance', numero: n + 1, revenu};
  return {action: e.alerte ? '' : 'alerte'};
}

/** Lancée automatiquement chaque jour. */
function verifier() {
  const verrou = LockService.getScriptLock();
  if (!verrou.tryLock(1000)) return;
  try {
    const ss = SpreadsheetApp.getActive(), f = ss.getSheetByName(ONGLET), tz = ss.getSpreadsheetTimeZone();
    if (!f || f.getLastRow() < 2) return;
    const iso = d => d instanceof Date && !isNaN(d) ? Utilities.formatDate(d, tz, 'yyyy-MM-dd') : '';
    const maintenant = new Date(), jour = iso(maintenant);
    f.getRange(2, 1, f.getLastRow() - 1, COL.length).getValues().forEach((v, i) => {
      if (!v[C.email]) return;
      const note = (c, x) => f.getRange(i + 2, c + 1).setValue(x);
      try {
        const d = decider({statut: v[C.statut], activite: iso(v[C.activite]), relances: Number(v[C.relances]) || 0, derniere: iso(v[C.derniere]), fin: v[C.fin], alerte: v[C.alerte]}, jour);
        if (d.revenu && (v[C.relances] || v[C.alerte])) { note(C.relances, 0); note(C.alerte, ''); }
        if (d.action === 'erreur') { note(C.erreur, d.texte); return; }
        if (d.action === 'fin') { ecrire(v, 'fin'); note(C.fin, maintenant); }
        if (d.action === 'relance') { ecrire(v, 'relance' + Math.min(d.numero, 3)); note(C.relances, d.numero); note(C.derniere, maintenant); }
        if (d.action === 'alerte') {
          MailApp.sendEmail(REGLAGES.centre, 'À contacter : ' + v[C.prenom], `${v[C.prenom]} (${v[C.email]}) n'a pas repris la formation ${v[C.formation]} après ${REGLAGES.maxRelances} relances.`);
          note(C.alerte, maintenant);
        }
        if (v[C.erreur]) note(C.erreur, '');
      } catch (x) { note(C.erreur, String(x.message || x)); }
      SpreadsheetApp.flush();
    });
  } finally { verrou.releaseLock(); }
}

function ecrire(v, modele) {
  const enquete = REGLAGES.lienEnquete ? `Votre avis nous aide à progresser. Merci de répondre à ce court questionnaire :\n${REGLAGES.lienEnquete}\n\n` : '';
  const val = {prenom: v[C.prenom], formation: v[C.formation], enquete};
  const [sujet, corps] = MESSAGES[modele].map(t => t.replace(/\{(\w+)\}/g, (_, k) => val[k]));
  MailApp.sendEmail({
    to: REGLAGES.essai ? REGLAGES.centre : v[C.email],
    subject: (REGLAGES.essai ? '[ESSAI] ' : '') + sujet,
    body: `${corps}\n\nL'équipe ${REGLAGES.nom}\n${REGLAGES.centre}`,
    name: REGLAGES.nom, replyTo: REGLAGES.centre
  });
}
