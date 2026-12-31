"""Assemble les pages : `python3 build.py`. Sources dans src/, site final dans site/.

Chaque texte existe dans toutes les langues au même endroit : [[français||english]].
Ajouter une langue : l'ajouter à LANGUES, puis compléter chaque [[...]] avec un || de plus.
"""
import os, re, json, shutil, pathlib, hashlib, datetime
from PIL import Image
from urllib.parse import quote
from html import escape
R = pathlib.Path(__file__).parent; S = R/'src'; O = R/'site'; A = R/'apercu'
for d in (O, A): d.mkdir(exist_ok=True)
SITE = 'https://suplingua.com/'
WHATSAPP = '+33 7 68 53 54 46'  # à changer aussi au début de src/site.js
LANGUES = [('fr', 'Français', ''), ('en', 'English', 'en/')]  # code, nom affiché, dossier
P = {  # page: (fichiers, titre, description)
 'accueil': ('index.html||index.html', "Cours de langues en ligne : français et anglais | SupLingua||Online language courses: French and English | SupLingua", "Cours de langues en ligne avec SupLingua : français et anglais, de débutant à avancé. Test de niveau gratuit, séances en visio et programme adapté.||Online language courses with SupLingua: French and English, from beginner to advanced. Free level test, video sessions and a programme built for you."),
 'francais': ('cours-francais-en-ligne.html||french-courses-online.html', "Cours de français en ligne : TCF, TEF, DELF | SupLingua||Online French courses: TCF, TEF, DELF | SupLingua", "Cours de français en ligne pour vos papiers, votre travail ou vos études. Préparation au TCF, au TEF et au DELF. Testez votre français gratuitement.||Online French courses for your papers, job or studies. Prepare for the TCF, TEF or DELF. Test your French for free."),
 'anglais': ('cours-anglais-en-ligne.html||english-courses-online.html', "Cours d'anglais en ligne : IELTS, TOEFL, TOEIC | SupLingua||Online English courses: IELTS, TOEFL, TOEIC | SupLingua", "Cours d'anglais en ligne pour parler au travail et en voyage, ou préparer l'IELTS, le TOEFL et le TOEIC. Testez votre anglais gratuitement.||Online English courses for work and travel, or to prepare for IELTS, TOEFL and TOEIC. Test your English for free."),
 'demarches': ('francais-carte-resident-nationalite.html||french-resident-card-citizenship.html', 'Niveau de français : carte de résident et nationalité | SupLingua||French level for a resident card or citizenship | SupLingua', "A2, B1 ou B2 : le niveau de français demandé pour la carte de séjour pluriannuelle, la carte de résident et la nationalité, et comment le prouver.||A2, B1 or B2: the level of French required for a multi-year permit, a resident card and citizenship, and how to prove it."),
 'guide': ('guide-titre-sejour-nationalite.html||guide-residence-permit-citizenship.html', "Informations : séjour, nationalité, TCF IRN | SupLingua||Information: residence, citizenship, TCF IRN | SupLingua", "Titres de séjour, nationalité française, TCF IRN, TEF IRN et examen civique : des pages courtes et claires, avec les liens vers les sites officiels.||Residence permits, French citizenship, TCF IRN, TEF IRN and the civic exam: short, clear pages with links to the official websites."),
 'sejour': ('titres-de-sejour.html||residence-permits.html', "Titre de séjour : conditions et niveau de français | SupLingua||Residence permits: conditions and French level | SupLingua", "Carte de séjour pluriannuelle et carte de résident : conditions principales, niveau de français A2 ou B1 et examen civique, avec les sources officielles.||Multi-year permit and resident card: main conditions, French level A2 or B1 and civic exam, with official sources."),
 'nationalite': ('nationalite-francaise.html||french-citizenship.html', "Nationalité française : conditions et dossier | SupLingua||French citizenship: conditions and documents | SupLingua", "Naturalisation ou mariage : conditions, niveau B2, examen civique, pièces du dossier, timbre fiscal et délai de réponse, expliqués simplement.||Naturalisation or marriage: conditions, level B2, civic exam, documents, tax stamp and reply times, explained simply."),
 'tests': ('tcf-irn-ou-tef-irn.html||tcf-irn-or-tef-irn.html', "TCF IRN ou TEF IRN : les différences | SupLingua||TCF IRN or TEF IRN: the differences | SupLingua", "Comparez le TCF IRN et le TEF IRN : épreuves, nombre de questions, durée et validité de l'attestation pour un titre de séjour ou la nationalité.||Compare the TCF IRN and TEF IRN: papers, number of questions, length and certificate validity for a residence permit or citizenship."),
 'civique': ('examen-civique.html||civic-exam.html', "Examen civique : questions, durée, préparation | SupLingua||French civic exam: questions, length, preparation | SupLingua", "Examen civique : 40 questions, 32 bonnes réponses, 45 minutes. Qui doit le passer et comment le préparer gratuitement avec les documents officiels.||French civic exam: 40 questions, 32 correct answers, 45 minutes. Who has to take it and how to prepare for free with official documents."),
 'prepa_civique': ('preparation-examen-civique.html||civic-exam-preparation.html', "Préparation examen civique en ligne | SupLingua||French civic exam preparation online | SupLingua", "Préparez l'examen civique en ligne en quatre séances : méthode visuelle, mises en situation et examen blanc. Bilan gratuit de 15 minutes.||Prepare for the French civic exam online in four sessions: visual method, real-life situations and mock exam. Free 15-minute assessment."),
 'dates_tcf': ('dates-tcf-irn-tef-irn-lille.html||tcf-irn-tef-irn-dates-lille.html', "Centres TCF IRN, TEF IRN et examen civique | SupLingua||TCF IRN, TEF IRN and civic exam centres | SupLingua", "Trouvez un centre de TCF IRN, de TEF IRN ou d'examen civique près de Lille ou ailleurs avec les cartes officielles, et réservez au bon moment.||Find a TCF IRN, TEF IRN or civic exam centre near Lille or elsewhere with the official maps, and book at the right time."),
 'offres': ('offres.html||courses.html', "Formations en français et en anglais, A1 à C2 | SupLingua||French and English courses, A1 to C2 | SupLingua", "Langue générale, professionnelle, préparation aux examens, cours particuliers et entreprises : comparez nos formations en français et en anglais.||General and professional language, exam preparation, private lessons and company training: compare our French and English courses."),
 'inscription': ('inscription.html||enrol.html', "Inscription et bilan de niveau gratuit | SupLingua||Enrolment and free level assessment | SupLingua", "Cours de français ou d'anglais : demandez votre bilan gratuit de 15 minutes, en visio ou par téléphone, pour définir votre niveau. Sans engagement.||French or English courses: request your free 15-minute assessment, by video call or phone, to find out your level. No obligation."),
 'contact': ('contact.html||contact.html', "Contact : cours de français et d'anglais | SupLingua||Contact us: French and English courses | SupLingua", "Une question sur un cours de français ou d'anglais, un tarif ou un examen ? Écrivez à SupLingua par WhatsApp, par email ou avec le formulaire.||A question about a French or English course, a price or an exam? Contact SupLingua by WhatsApp, email or the form."),
 'accessibilite': ('accessibilite.html||accessibility.html', 'Accessibilité | SupLingua||Accessibility | SupLingua', "L'accessibilité du site SupLingua et les moyens de demander de l'aide.||The accessibility of the SupLingua website and how to ask for help."),
 'paiement': ('paiement.html||payment.html', 'Paiement | SupLingua||Payment | SupLingua', "Réglez votre formation SupLingua en ligne, sur la page sécurisée de Stripe.||Pay for your SupLingua course online, on Stripe's secure page."),
 'carte_resident': ('carte-resident/index.html||resident-card/index.html', 'Carte de résident : bilan de français gratuit | SupLingua||Resident card: free French level check | SupLingua', "Faites le point en 15 minutes sur votre niveau de français pour la carte de résident.||Check your level of French for the resident card in 15 minutes."),
 'tcf_irn': ('tcf-irn/index.html||tcf-irn/index.html', "Préparation TCF IRN en ligne : A2, B1, B2 | SupLingua||TCF IRN preparation online: A2, B1, B2 | SupLingua", "Préparez le TCF IRN en ligne : A2 pour la carte pluriannuelle, B1 pour la carte de résident, B2 pour la naturalisation. Bilan gratuit de 15 minutes.||Prepare for the TCF IRN online: A2 for a multi-year permit, B1 for a resident card, B2 for citizenship. Free 15-minute assessment."),
 'merci': ('merci.html||thank-you.html', 'Merci | SupLingua||Thank you | SupLingua', "Suite de votre paiement.||After your payment."),
}
# Dates d'examen écrites dans la page. Le tableau Google les remplace dès qu'il est relié (src/donnees.php).
# jour, heure, examen, ville, centre, prix, lien
DATES = []
MOIS = ('janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(), 'January February March April May June July August September October November December'.split())
JOURS = ('lundi mardi mercredi jeudi vendredi samedi dimanche'.split(), 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split())
def date_ligne(d):
    jour, h, ex, ville, centre, prix, lien = d
    j = datetime.date.fromisoformat(jour)
    txt = '||'.join(f'{JOURS[i][j.weekday()]} {j.day} {MOIS[i][j.month-1]} {j.year}' for i in (0,1))
    return f'<tr data-jour="{jour}"><th scope="row"><time datetime="{jour}">[[{txt}]]</time>{", " + h if h else ""}</th><td data-t="[[Examen||Exam]]"><b>{ex}</b></td><td data-t="[[Centre||Centre]]"><a href="{lien}" target="_blank" rel="noopener">{centre}, {ville}<span class="vh"> [[(nouvelle fenêtre)||(new window)]]</span></a></td><td data-t="[[Prix||Price]]">{prix}</td></tr>'
# Avis des élèves : la partie reste cachée tant qu'aucun avis n'est validé dans le tableau Google
AVIS = '''<section class="band avis" hidden><h2>[[Ce que disent nos élèves||What our students say]]</h2><ul class="trois" role="list"></ul><p class="acts"><button type="button" class="btn trait" hidden>[[Voir tous les avis||See all reviews]]</button></p><details><summary>[[D'où viennent ces avis ?||Where do these reviews come from?]]</summary><p>[[Ils viennent du questionnaire envoyé à nos élèves en fin de formation. Avant de publier, nous vérifions que la personne a bien suivi une formation chez nous et qu'elle est d'accord. Nous publions les avis favorables et défavorables, du plus récent au plus ancien, sans modifier le texte et sans contrepartie. Un avis refusé, par exemple parce qu'il contient une insulte, est signalé à son auteur avec le motif. Pour faire retirer votre avis, écrivez à support@suplingua.com.||They come from the questionnaire sent to our students at the end of their course. Before publishing, we check that the person really took a course with us and agrees to publication. We publish favourable and unfavourable reviews, newest first, without changing the text and without offering anything in return. If a review is refused, for example because it contains an insult, its author is told why. To have your review removed, write to support@suplingua.com.]]</p></details></section>'''
# Rubriques du menu « Informations » : page, nom, phrase d'explication
INFOS = [('sejour','Titres de séjour||Residence permits','Carte pluriannuelle et carte de résident||Multi-year permit and resident card'),
 ('nationalite','Nationalité française||French citizenship','Naturalisation, mariage et dossier||Naturalisation, marriage and documents'),
 ('demarches','Niveau de français demandé||Required level of French','A2, B1 ou B2 selon le document||A2, B1 or B2 depending on the document'),
 ('tests','TCF IRN ou TEF IRN||TCF IRN or TEF IRN','Les épreuves et les durées||Papers and timings'),
 ('civique','Examen civique||Civic exam','Qui le passe et comment le préparer||Who takes it and how to prepare'),
 ('dates_tcf',"Dates et centres d'examen||Exam dates and centres",'Trouver un centre et réserver||Find a centre and book'),
 ('prepa_civique',"Se préparer à l'examen civique||Prepare for the civic exam",'Notre préparation courte, en ligne||Our short online course')]
RESEAUX = {  # nom : (adresse, dessin de l'icône). Retirer une ligne pour enlever le lien
 'Instagram': ('https://www.instagram.com/suplingua/', '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.2 6.8h.01"/>'),
 'Facebook': ('https://www.facebook.com/share/1AZXbQfy3K/', '<path fill="currentColor" stroke="none" d="M14 21v-7h3l.6-3.5H14V8.3c0-1.1.5-1.8 1.9-1.8h1.8V3.3S16.5 3 15.2 3C12.4 3 10.5 4.7 10.5 7.7v2.8H7.4V14h3.1v7z"/>')}
LANDING = ('carte_resident', 'tcf_irn')  # pages pour les réseaux sociaux : hors menu, avec un en-tête réduit
PRIVE = ('paiement', 'merci', 'carte_resident')  # pages non proposées aux moteurs de recherche
F, E, EX = 'Français', 'Anglais', 'Préparation à un examen'
OFF = [ # filtre, titre, langue, formation, niveaux, pour qui, contenu
 ('fr','Séjour et nationalité||Residence and citizenship',F,'','A1 à B2||A1 to B2','Vous préparez une carte de séjour, une carte de résident ou la nationalité.||You are applying for a residence permit, a resident card or citizenship.',['Entraînement aux épreuves du TCF ou du TEF||Practice for the TCF or TEF papers','Français des démarches et du quotidien||French for paperwork and everyday life','Point régulier sur le niveau visé||Regular review against your target level']),
 ('fr','Préparation à l’examen civique||Civic exam preparation',F,"Préparation à l'examen civique",'','Vous demandez une première carte pluriannuelle, une carte de résident ou la naturalisation.||You are applying for a first multi-year permit, a resident card or naturalisation.',['Les cinq thèmes, expliqués simplement||The five topics, explained simply','Mises en situation de la vie courante||Everyday real-life situations','Examen blanc de 40 questions||40-question mock exam'],'prepa_civique'),
 ('fr','Français général||General French',F,'Langue générale','A1 à C2||A1 to C2','Vous vivez, étudiez ou souhaitez vous installer dans un pays francophone.||You live, study or plan to settle in a French-speaking country.',['Conversation et compréhension||Conversation and comprehension','Grammaire et vocabulaire en contexte||Grammar and vocabulary in context','Écrits du quotidien||Everyday writing']),
 ('fr','Français professionnel||Professional French',F,'Langue professionnelle','A2 à C1||A2 to C1','Vous travaillez ou cherchez un emploi en français.||You work or are looking for a job in French.',['Emails, comptes rendus, présentations||Emails, reports, presentations','Réunions et téléphone||Meetings and phone calls','CV et entretien||CV and interview']),
 ('fr','DELF, DALF et TCF||DELF, DALF and TCF',F,EX,'A1 à C2||A1 to C2','Vous devez prouver votre niveau de français pour un dossier ou un diplôme.||You need to prove your level of French for an application or a diploma.',['Format et consignes des épreuves||Exam format and instructions','Entraînements chronométrés||Timed practice','Oral blanc commenté||Mock oral with feedback']),
 ('en','Anglais général||General English',E,'Langue générale','A1 à C2||A1 to C2','Vous voulez voyager, échanger et suivre des contenus en anglais.||You want to travel, communicate and follow content in English.',['Conversation et prononciation||Conversation and pronunciation','Écoute d’accents variés||Listening to a range of accents','Grammaire et vocabulaire en contexte||Grammar and vocabulary in context']),
 ('en','Anglais professionnel||Professional English',E,'Langue professionnelle','A2 à C1||A2 to C1','Vous évoluez dans un environnement international.||You work in an international environment.',['Emails, appels et réunions||Emails, calls and meetings','Présenter et négocier||Presenting and negotiating','CV et entretien||CV and interview']),
 ('en','IELTS, TOEFL et TOEIC||IELTS, TOEFL and TOEIC',E,EX,'B1 à C1||B1 to C1','Vous visez un score pour une université ou un employeur.||You need a score for a university or an employer.',['Stratégie par épreuve||Strategy for each paper','Entraînements chronométrés||Timed practice','Corrections détaillées||Detailed corrections']),
 ('fr en','Cours particuliers||Private lessons','','Cours particuliers','Français ou anglais, A1 à C2||French or English, A1 to C2','Vous voulez avancer vite ou travailler un point précis.||You want to progress quickly or work on a specific point.',['Un formateur pour vous seul||A trainer all to yourself','Programme entièrement personnalisé||Fully personalised programme','Rythme choisi ensemble||A pace we choose together']),
 ('fr en','Formation en entreprise||Company training','','Formation en entreprise','Français ou anglais, A1 à C1||French or English, A1 to C1','Vous souhaitez former une équipe ou un collaborateur.||You want to train a team or an employee.',['Analyse des besoins||Needs analysis','Contenus liés à vos métiers||Content linked to your business','Bilan de progression||Progress review']),
]
t = lambda x: f'[[{x}]]'
def offre(o):
    k,ti,l,f,n,q,c = o[:7]
    plus = f'<a class="fleche" href="@{o[7]}">[[Voir le programme||See the programme]]<span class="vh"> : {t(ti)}</span></a>' if len(o) > 7 else ''
    fr,en = ti.split('||')
    return f'''<article data-l="{k}"><div><h2>{t(ti)}</h2>{f'<p class="niv">{t(n)}</p>' if n else ''}</div><p>{t(q)}</p><ul>{''.join(f'<li>{t(x)}</li>' for x in c)}</ul>{plus}<a class="btn plein" href="@inscription" data-langue="{l}" data-formation="{f}">[[Demander||Request]]<span class="vh"> : {t(ti)}</span></a></article>'''

# ---- Photos : {{photo:nom|texte alternatif|1 si en haut de page|classe}} -----
TAILLES = {}
def prepare_images():
    """Une version de 640 px pour les téléphones, à côté de l'original."""
    for d in (O, A):
        for f in ('fonts','images'): shutil.copytree(S/f, d/f, dirs_exist_ok=True)
    for f in (S/'images').glob('*.webp'):
        im = Image.open(f); TAILLES[f.stem] = im.size
        if im.width > 640:
            petit = im.resize((640, round(im.height * 640 / im.width)), Image.LANCZOS)
            for d in (O, A): petit.save(d/'images'/f'{f.stem}-640.webp', quality=78, method=6)
def photo(m):
    nom, alt, haut, cl = m[1], m[2] or '', m[3], m[4]
    w, h = TAILLES[nom]
    lot = f' srcset="{{{{images}}}}{nom}-640.webp 640w, {{{{images}}}}{nom}.webp {w}w" sizes="(max-width:1000px) 92vw, 600px"' if w > 640 else ''
    classe = '' if cl == 'nu' else f' class="photo{" " + cl if cl else ""}"'
    return f'<img{classe} src="{{{{images}}}}{nom}.webp"{lot} width="{w}" height="{h}" alt="{alt}" {"fetchpriority=high" if haut else "loading=lazy decoding=async"}>'

# ---- Dialogues : {{scenes:fr}} -----------------------------------------------
# situation, ce que l'on travaille, répliques (qui, phrase, traduction). « moi » = l'élève
SCENES = {
 'fr': [
  ('À la préfecture||At the prefecture', 'A2 : comprendre une demande simple et répondre poliment||A2: understand a simple request and answer politely', [('Agent','Bonjour. Vous avez votre convocation ?','Good morning. Do you have your appointment letter?'),('moi','Oui, la voici. J’ai aussi apporté mes justificatifs.','Yes, here it is. I have also brought my supporting documents.'),('Agent','Il manque la copie de votre bail.','The copy of your lease is missing.'),('moi','Est-ce que je peux vous l’envoyer par email ?','Can I send it to you by email?')]),
  ('Chez le médecin||At the doctor’s', 'A2 et B1 : décrire et situer dans le temps||A2 and B1: describe and say when', [('Médecin','Qu’est-ce qui vous amène ?','What brings you here?'),('moi','J’ai mal au dos depuis lundi.','My back has been hurting since Monday.'),('Médecin','Vous avez porté quelque chose de lourd ?','Did you carry something heavy?'),('moi','Oui, j’ai déménagé ce week-end.','Yes, I moved house this weekend.')]),
  ('En entretien||At a job interview', 'B1 : raconter une expérience||B1: talk about your experience', [('Recruteur','Parlez-moi de votre dernier emploi.','Tell me about your last job.'),('moi','J’ai travaillé trois ans dans un restaurant.','I worked in a restaurant for three years.'),('Recruteur','Qu’est-ce que vous y avez appris ?','What did you learn there?'),('moi','À garder mon calme, même quand il y a du monde.','To stay calm, even when it is busy.')]),
 ],
 'en': [
  ('En réunion||In a meeting', 'B1 et B2 : donner son avis et nuancer||B1 and B2: give and qualify an opinion', [('Emma','So, what do you think of the new schedule?','Alors, que pensez-vous du nouveau planning ?'),('moi','I like it, but I’m worried about the deadline.','Il me plaît, mais la date limite m’inquiète.'),('Emma','Could you say a bit more about that?','Pouvez-vous m’en dire un peu plus ?'),('moi','Sure. We’ll need at least one more week.','Bien sûr. Il nous faudra au moins une semaine de plus.')]),
  ('À l’hôtel||At a hotel', 'A2 : signaler un problème poliment||A2: report a problem politely', [('Réception||Reception','Good evening. How can I help you?','Bonsoir. Comment puis-je vous aider ?'),('moi','The heating isn’t working in my room.','Le chauffage ne marche pas dans ma chambre.'),('Réception||Reception','I’m so sorry. Would you like to change rooms?','Je suis désolée. Souhaitez-vous changer de chambre ?'),('moi','Yes, please. That would be great.','Oui, s’il vous plaît. Ce serait parfait.')]),
  ('En entretien||At a job interview', 'B1 et B2 : parler de son parcours||B1 and B2: talk about your background', [('Recruteur||Interviewer','Tell me about a challenge you’ve faced.','Parlez-moi d’une difficulté que vous avez rencontrée.'),('moi','Last year, I had to train a new team.','L’année dernière, j’ai dû former une nouvelle équipe.'),('Recruteur||Interviewer','How did it go?','Comment cela s’est-il passé ?'),('moi','It was hard at first, but we met our goals.','C’était difficile au début, mais nous avons atteint nos objectifs.')]),
 ]}
def scenes(m):
    l = m[1]; tr = 'en' if l == 'fr' else 'fr'
    titre, intro = {'fr': ('Entrez dans la conversation||Step into the conversation', 'Choisissez un moment de la vie en France. Lisez votre réplique à voix haute avant d’afficher la traduction.||Choose a moment from life in France. Read your line aloud before you show the translation.'),
     'en': ('Entrez dans la conversation||Step into the conversation', 'Choisissez une situation. Lisez votre réplique à voix haute avant d’afficher la traduction.||Choose a situation. Read your line aloud before you show the translation.')}[l]
    b = ''.join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}">{t(s[0])}</button>' for i,s in enumerate(SCENES[l]))
    p = ''
    for i,(nom,but,rep) in enumerate(SCENES[l]):
        lignes = ''.join(f'<li{" class=moi" if q == "moi" else ""}><span class="qui">{t("Vous||You") if q == "moi" else t(q) if "||" in q else q}</span><span lang="{l}">{x}</span><span class="trad" lang="{tr}" hidden>{y}</span></li>' for q,x,y in rep)
        p += f'<div class="scene"{" hidden" if i else ""}><h3>{t(nom)}</h3><p>{t(but)}</p><ol role="list">{lignes}</ol></div>'
    return f'<section class="band nuit scenes"><h2>{t(titre)}</h2><div class="plateau"><div><p>{t(intro)}</p><div class="choix" role="group" aria-label="[[Situation||Situation]]">{b}</div><button type="button" class="btn blanc" id="trad" aria-pressed="false">{t("Afficher la traduction||Show the translation")}</button></div><div aria-live="polite">{p}</div></div></section>'

# ---- Téléphone qui pivote au défilement : {{tel:page}} -----------------------
TEL = { # titre, texte, 2 étapes, écran vertical, photo, phrase du cours, langue, sous-titre
 'accueil': ('Votre cours vous suit partout||Your course goes where you go', 'Dans le train, à la maison ou pendant une pause : un téléphone suffit.||On the train, at home or on a break: a phone is all you need.', 'cours-francais'),
 'francais': ('Le français, entre deux rendez-vous||French, between two appointments', 'Commencez debout dans le métro, continuez assis chez vous.||Start standing on the metro, carry on sitting at home.', 'cours-francais'),
 'anglais': ('L’anglais dans votre poche||English in your pocket', 'Un quart d’heure de libre ? C’est assez pour pratiquer.||Fifteen minutes free? That is enough to practise.', 'en-france'),
}
def tel(m):
    k = m[1]; ti, tx, ph = TEL[k]
    qcm = lambda lg, ti, q, r, bon: f'<b>{ti}</b><small>[[Question 1 sur 6||Question 1 of 6]]</small><i class="j"></i><strong lang="{lg}">{q}</strong>' + ''.join(f'<span class="r{" bon" if i == bon else ""}" lang="{lg}">{x}</span>' for i,x in enumerate(r))
    v = {'accueil': '<b>[[Quelle langue aujourd’hui ?||Which language today?]]</b><span class="t1"><strong lang="fr">Bonjour !</strong>[[Français||French]]</span><span class="t2"><strong lang="en">Hello!</strong>[[Anglais||English]]</span><span class="go">[[Faire le test||Take the test]]</span>',
         'francais': qcm('fr', '[[Test de français||French test]]', 'Vous … français ?', ['parle','parlez','parles'], 1),
         'anglais': qcm('en', '[[Test d’anglais||English test]]', 'They … in Paris.', ['lives','live','living'], 1)}[k]
    s = {'accueil': ('fr','J’ai une idée brillante.','en','I have a brilliant idea.'), 'francais': ('fr','Pouvez-vous répéter, s’il vous plaît ?','en','Could you repeat that, please?'), 'anglais': ('en','Could you say that again, please?','fr','Pouvez-vous répéter, s’il vous plaît ?')}[k]
    marque = '<svg viewBox="0 0 401 118.5"><use href="#logo"/></svg>'
    return f'<section class="mobile"><div class="colle"><div><h2>{t(ti)}</h2><p>{t(tx)}</p><ul role="list"><li class="e1"><b>[[À la verticale||Upright]]</b> [[le test et vos messages||the test and your messages]]</li><li class="e2"><b>[[En panoramique||Sideways]]</b> [[votre séance en visio||your video session]]</li></ul></div><div class="scene-tel"><div class="tel" role="img" aria-label="[[Exemple : un téléphone affiche le test de SupLingua, puis pivote pour montrer une séance en visio sous-titrée||Example: a phone shows the SupLingua test, then turns sideways to show a video session with subtitles]]"><div class="ecran" aria-hidden="true"><div class="v">{marque}{v}</div><div class="h"><img src="{{{{images}}}}{ph}-640.webp" width="640" height="450" alt="" loading="lazy" decoding="async"><span class="m">{marque}</span><p><strong lang="{s[0]}">{s[1]}</strong><span lang="{s[2]}">{s[3]}</span></p></div></div></div></div></div></section>'
prepare_images()
def macros(x):
    x = re.sub(r'\{\{photo:([\w-]+)\|(\[\[.*?\]\])?\|(\w*)\|?(\w*)\}\}', photo, x)
    return re.sub(r'\{\{tel:(\w+)\}\}', tel, re.sub(r'\{\{scenes:(\w+)\}\}', scenes, x))
SRC = {k: macros((S/f'{k}.html').read_text().replace('{{offres}}', ''.join(map(offre, OFF))).replace('{{dates}}', ''.join(map(date_ligne, DATES))).replace('{{rubriques}}', '<ul class="rubriques" role="list">' + ''.join(f'<li><a href="@{p}"><b>{t(n)}</b><span>{t(d)}</span></a></li>' for p,n,d in INFOS if p != k) + '</ul>')) for k in P}
for k in ('accueil', 'francais', 'anglais', 'tcf_irn', 'prepa_civique'):
    assert SRC[k].count('<section class="band nuit fin">') == 1, k
    SRC[k] = SRC[k].replace('<section class="band nuit fin">', AVIS + '<section class="band nuit fin">')

def traduit(x, i):
    def un(m):
        v = m[1].split('||')
        assert len(v) == len(LANGUES), f'Traduction manquante : {m[0]}'
        return v[i]
    x = re.sub(r'\[\[(.*?)\]\]', un, x)
    if LANGUES[i][0] == 'fr': x = re.sub(r' ([:?!;»%])', '\u00a0\\1', x).replace('« ', '«\u00a0')
    return x
fichier = lambda k, i: P[k][0].split('||')[i]
ancre = lambda k, i: k if i == 0 else f'{LANGUES[i][0]}-{k}'
chemin = lambda k, i: LANGUES[i][2] + fichier(k, i)
racine = lambda k, i: '../' * chemin(k, i).count('/')
def liens(x, k, i, apercu):
    """@page et @page~en deviennent de vraies adresses."""
    codes = [l[0] for l in LANGUES]
    def un(m):
        j = codes.index(m[2]) if m[2] else i
        if apercu: return f'href="#{ancre(m[1], j)}{"/" + m[3] if m[3] else ""}"'
        return f'href="{os.path.relpath(chemin(m[1], j), os.path.dirname(chemin(k, i)) or ".").removesuffix("index.html") or "./"}{"#" + m[3] if m[3] else ""}"'
    return re.sub(r'href="@(\w+)(?:~(\w+))?(?:#(\w+))?"', un, x)

LOGO = (S/'logo.svg').read_text()  # logo officiel vectorisé
SIGNE = LOGO.replace('0 0 401 118.5', '-20 0 120 120')  # guillemets seuls, pour l'onglet du navigateur
SIGNE = SIGNE[:SIGNE.index('<path fill="#4d4d4d"')] + '</svg>'
LOGO1 = re.sub(r'(<svg[^>]*>)(.*)</svg>', r'\1<g id="logo">\2</g></svg>', LOGO.replace('#4d4d4d', 'currentColor'), flags=re.S)
LOGO2 = re.sub(r'(<svg[^>]*>).*</svg>', r'\1<use href="#logo"/></svg>', LOGO, flags=re.S)  # le tracé n'est écrit qu'une fois par page
NAV = [('accueil','Accueil||Home'),('francais',"Cours de français||French courses"),('anglais',"Cours d'anglais||English courses"),('offres','Nos offres||Courses'),('guide','Informations||Information'),('contact','Contact||Contact')]
BULLE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.7 14.9L2 22l5.200-1.300A10 10 0 1 0 12 2zM7 9h10v2H7zm0 4h7v2H7z"/></svg>'
def whatsapp(classe, texte, msg=None):
    msg = msg or 'Bonjour, je souhaite des informations sur vos formations.||Hello, I would like some information about your courses.'
    adr = '||'.join(f"https://wa.me/{re.sub(r'[^0-9]', '', WHATSAPP)}?text={quote(m)}" for m in msg.split('||'))
    return f'<a class="{classe}" href="[[{adr}]]" target="_blank" rel="noopener">{BULLE}<span>{texte}</span><span class="vh"> [[(nouvelle fenêtre)||(new window)]]</span></a>'
MOTS = {
 'prepa_civique': "CIVIQUE : bonjour, je prépare l'examen civique et je souhaite un bilan gratuit. Ma démarche et ma date : ||CIVIQUE: hello, I am preparing for the civic exam and would like a free assessment. My application and date: ",  # message WhatsApp déjà écrit, par page
 'carte_resident': 'B1 : bonjour, je souhaite un bilan gratuit pour la carte de résident.||B1: hello, I would like a free level check for the resident card.',
 'tcf_irn': 'BILAN : bonjour, je prépare le TCF IRN et je souhaite un bilan gratuit. Mon objectif : ||BILAN: hello, I am preparing for the TCF IRN and would like a free assessment. My target level: '}
def corps(k, i, apercu=False):
    ici = lambda c: ' aria-current="page"' if c == k else ''
    langues = ''.join(f'<li><a href="@{k}~{c}" lang="{c}" hreflang="{c}"{" aria-current=true" if j == i else ""}>{n}</a></li>' for j,(c,n,_) in enumerate(LANGUES))
    dans = k in [p for p,_,_ in INFOS]
    sous = '<button type="button" class="ouvre" aria-expanded="false" aria-controls="sous-infos" hidden><span class="vh">[[Rubriques d\'information||Information topics]]</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button><ul id="sous-infos" role="list" hidden>' + ''.join(f'<li><a href="@{p}"{ici(p)}>{t(n)}</a></li>' for p,n,_ in INFOS) + '</ul>'
    nav = ''.join(f'<li{" class=sous" if p == "guide" else ""}><a href="@{p}"{" aria-current=true" if p == "guide" and dans else ici(p)}>{t(x)}</a>{sous if p == "guide" else ""}</li>' for p,x in NAV)
    h = f'''<a class="saut" href="#contenu">[[Aller au contenu||Skip to content]]</a><header><div class="barre"><a href="@accessibilite"{ici('accessibilite')}>[[Accessibilité||Accessibility]]</a><nav aria-label="[[Choix de la langue||Choose a language]]"><ul role="list">{langues}</ul></nav></div>
<div class="tetiere"><a class="logo" href="@accueil">{LOGO1}<span class="vh">[[SupLingua, accueil||SupLingua, home]]</span></a><nav aria-label="[[Navigation principale||Main navigation]]"><ul role="list">{nav}<li><a class="btn plein" href="@inscription"{ici('inscription')}>[[Inscription||Enrol]]</a></li></ul></nav></div></header>'''
    if k in LANDING:
        h = f'''<a class="saut" href="#contenu">[[Aller au contenu||Skip to content]]</a><header class="tetiere reduit"><a class="logo" href="@accueil">{LOGO1}<span class="vh">[[SupLingua, accueil||SupLingua, home]]</span></a><nav aria-label="[[Choix de la langue||Choose a language]]"><ul role="list">{langues}</ul></nav></header>'''
    colonne = lambda titre, pages: f'<nav aria-label="{t(titre)}"><h2>{t(titre)}</h2><ul role="list">' + ''.join(f'<li><a href="@{p}">{t(x)}</a></li>' for p,x in pages) + '</ul></nav>'
    suivre = ''.join(f'<li><a href="{adr}" title="{nom}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true">{ic}</svg><span class="vh">SupLingua [[sur||on]] {nom} [[(nouvelle fenêtre)||(new window)]]</span></a></li>' for nom,(adr,ic) in RESEAUX.items())
    f = f'''<footer class="nuit"><div><a class="logo" href="@accueil">{LOGO2}<span class="vh">[[SupLingua, accueil||SupLingua, home]]</span></a><p>[[Cours de français et d'anglais en ligne||Online French and English courses]]</p><ul role="list" class="suivre" aria-label="[[Nos réseaux sociaux||Our social media]]">{suivre}</ul></div>
{colonne('Se former||Learn', [('francais','Cours de français||French courses'),('anglais',"Cours d'anglais||English courses"),('demarches','Séjour et nationalité||Residence and citizenship'),('prepa_civique','Examen civique||Civic exam'),('offres','Nos offres||Courses'),('inscription','Test de niveau et inscription||Level test and enrolment')])}{colonne('Informations pratiques||Practical information', [('guide','Informations||Information'),('dates_tcf',"Centres d'examen||Exam centres"),('paiement','Paiement||Payment'),('accessibilite','Accessibilité||Accessibility')])}
<div><h2>[[Nous contacter||Contact us]]</h2><p>WhatsApp[[ :||:]] {WHATSAPP.replace(' ', chr(160))}</p><p><a href="mailto:support@suplingua.com">support@suplingua.com</a></p></div>{whatsapp('wa', '<span class="vh">[[Nous écrire sur ||Message us on ]]</span>WhatsApp')}</footer>'''
    if k in LANDING:
        f = '''<footer class="nuit"><p>[[SupLingua, centre de formation||SupLingua, training centre]]</p><p><a href="mailto:support@suplingua.com">support@suplingua.com</a></p><p><a href="@accessibilite">[[Accessibilité||Accessibility]]</a></p></footer>'''
    return liens(traduit(f'{h}<main id="contenu" tabindex="-1">{SRC[k].replace('{{whatsapp}}', whatsapp('btn plein', '[[Écrire sur WhatsApp||Message us on WhatsApp]]', MOTS.get(k))).replace('{{images}}', ('' if apercu else racine(k, i)) + 'images/').replace('{{numero}}', WHATSAPP.replace(' ', chr(160)))}</main>{f}', i), k, i, apercu)
V = '?v=' + hashlib.sha256((S/'style.css').read_bytes() + (S/'site.js').read_bytes()).hexdigest()[:8]  # change à chaque modification : le navigateur recharge
def doc(lang, titre, meta, inner, base='', extra=''):
    return f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><title>{titre}</title>
{meta}
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffffff">
<link rel="icon" href="{base}logo.svg" type="image/svg+xml"><link rel="preload" href="{base}fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{base}style.css{V}"></head><body>
{inner}
<script src="{base}site.js{V}" defer></script>{extra}</body></html>'''
def url(k, i): return SITE + chemin(k, i).removesuffix('index.html')
carte = []
def donnees(k, i, ti, de):
    """Informations lues par Google (schema.org). Uniquement des faits affichés sur le site."""
    ecole = {'@type': 'EducationalOrganization', '@id': SITE + '#ecole', 'name': 'SupLingua', 'url': SITE, 'logo': SITE + 'images/logo-email.png', 'email': 'support@suplingua.com', 'telephone': WHATSAPP, 'knowsLanguage': ['fr', 'en'], 'sameAs': [a for a,_ in RESEAUX.values() if '/share/' not in a]}
    g = [ecole]
    if k == 'accueil': g.append({'@type': 'WebSite', 'name': 'SupLingua', 'url': url(k, i), 'inLanguage': LANGUES[i][0], 'publisher': {'@id': ecole['@id']}})
    if k in ('francais', 'anglais', 'tcf_irn', 'prepa_civique'): g.append({'@type': 'Course', 'name': ti.split(' | ')[0], 'description': de, 'url': url(k, i), 'inLanguage': 'en' if k == 'anglais' else 'fr', 'provider': {'@id': ecole['@id']}})
    if k != 'accueil': g.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'SupLingua', 'item': url('accueil', i)}, {'@type': 'ListItem', 'position': 2, 'name': ti.split(' | ')[0], 'item': url(k, i)}]})
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
IMG = {'francais': 'cours-francais', 'tcf_irn': 'cours-francais', 'anglais': 'accueil-centre', 'demarches': 'accueil-centre'}
for i,(c,_,dos) in enumerate(LANGUES):
    (O/dos).mkdir(exist_ok=True)
    for k,(_,ti,de) in P.items():
        ti, brut = ti.split('||')[i], de.split('||')[i]; de = escape(brut)
        m = f'<meta name="description" content="{de}"><link rel="canonical" href="{url(k,i)}">'
        m += ''.join(f'<link rel="alternate" hreflang="{l[0]}" href="{url(k,j)}">' for j,l in enumerate(LANGUES)) + f'<link rel="alternate" hreflang="x-default" href="{url(k,0)}">'
        m += f'<meta property="og:title" content="{ti}"><meta property="og:description" content="{de}"><meta property="og:url" content="{url(k,i)}"><meta property="og:type" content="website"><meta property="og:locale" content="{"fr_FR" if c == "fr" else "en_GB"}"><meta property="og:image" content="{SITE}images/{IMG.get(k, "a-distance")}.webp">'
        if k in PRIVE: m += '<meta name="robots" content="noindex">'
        else:
            m += '<meta name="robots" content="index,follow,max-image-preview:large">' + donnees(k, i, ti, brut)
            carte.append(url(k,i))
        (O/chemin(k,i)).parent.mkdir(exist_ok=True)
        (O/chemin(k,i)).write_text(doc(c, ti, m, corps(k,i), racine(k,i)))
(O/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc><lastmod>{datetime.date.today()}</lastmod></url>' for u in carte)+'</urlset>')
(O/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
(O/'logo.svg').write_text(SIGNE.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '))
# Aperçu : toutes les pages dans un seul document, montées une par une par site.js
mod = ''.join(f'<template data-page="{ancre(k,i)}" data-lang="{l[0]}" data-titre="{P[k][1].split("||")[i]}">{corps(k,i,True)}</template>' for i,l in enumerate(LANGUES) for k in P)
m = '<meta name="claude:search" content="Site web bilingue de SupLingua, centre de formation en français et en anglais : accueil, offres, inscription avec test de niveau, contact, paiement et accessibilité. On change de langue en haut de page. Design blanc, bleu et orange. Bilingual school website, landing page.">'
(A/'index.html').write_text(doc('fr', 'Site Suplingua', m, '<div id="app"></div>'+mod))
for f in ('style.css','site.js'):
    for d in (O, A): shutil.copy(S/f, d/f)
shutil.copy(S/'envoi.php', O/'envoi.php'); shutil.copy(S/'donnees.php', O/'donnees.php'); shutil.copy(S/'htaccess.txt', O/'.htaccess')
shutil.copy(O/'logo.svg', A/'logo.svg')
