"""Assemble les pages : `python3 build.py`. Sources dans src/, site final dans site/."""
import re, shutil, pathlib
R = pathlib.Path(__file__).parent; S = R/'src'; O = R/'site'; A = R/'apercu'
for d in (O, A): d.mkdir(exist_ok=True)
P = {  # page: (fichier, titre, description)
 'accueil': ('index.html', 'Suplingua | Formation en français et en anglais', "Centre de formation en langues : cours de français et d'anglais, du niveau débutant à la maîtrise."),
 'offres': ('offres.html', 'Nos offres | Suplingua', "Français et anglais : langue générale, professionnelle, préparation aux examens, cours particuliers et entreprises."),
 'inscription': ('inscription.html', 'Inscription | Suplingua', "Estimez votre niveau en six questions et envoyez votre demande d'inscription."),
 'contact': ('contact.html', 'Contact | Suplingua', "Contactez Suplingua pour toute question sur nos formations en français et en anglais."),
 'paiement': ('paiement.html', 'Paiement | Suplingua', "Réglez votre formation Suplingua en ligne, sur la page sécurisée de Stripe."),
 'merci': ('merci.html', 'Merci | Suplingua', "Suite de votre paiement."),
}
PRIVE = ('paiement', 'merci')  # pages non proposées aux moteurs de recherche
F, E = 'Français', 'Anglais'
EX = 'Préparation à un examen'
OFF = [ # filtre, titre, langue, formation, niveaux, pour qui, contenu
 ('fr','Français général',F,'Langue générale','A1 à C2','Vous vivez, étudiez ou souhaitez vous installer dans un pays francophone.',['Conversation et compréhension','Grammaire et vocabulaire en contexte','Écrits du quotidien']),
 ('fr','Français professionnel',F,'Langue professionnelle','A2 à C1','Vous travaillez ou cherchez un emploi en français.',['Emails, comptes rendus, présentations','Réunions et téléphone','CV et entretien']),
 ('fr','DELF, DALF et TCF',F,EX,'A1 à C2','Vous devez prouver votre niveau de français pour un dossier ou un diplôme.',["Format et consignes des épreuves",'Entraînements chronométrés','Oral blanc commenté']),
 ('en','Anglais général',E,'Langue générale','A1 à C2',"Vous voulez voyager, échanger et suivre des contenus en anglais.",['Conversation et prononciation','Écoute d’accents variés','Grammaire et vocabulaire en contexte']),
 ('en','Anglais professionnel',E,'Langue professionnelle','A2 à C1','Vous évoluez dans un environnement international.',['Emails, appels et réunions','Présenter et négocier','CV et entretien']),
 ('en','IELTS, TOEFL et TOEIC',E,EX,'B1 à C1','Vous visez un score pour une université ou un employeur.',["Stratégie par épreuve",'Entraînements chronométrés','Corrections détaillées']),
 ('fr en','Cours particuliers','','Cours particuliers','A1 à C2','Vous voulez avancer vite ou travailler un point précis.',['Un formateur pour vous seul','Programme entièrement personnalisé','Rythme choisi ensemble']),
 ('fr en','Formation en entreprise','','Formation en entreprise','A1 à C1','Vous souhaitez former une équipe ou un collaborateur.',['Analyse des besoins','Contenus liés à vos métiers','Bilan de progression']),
]
def offre(o):
    k,t,l,f,n,q,c = o
    return f'''<article data-l="{k}"><div><h2>{t}</h2><p class="niv">{'Français ou anglais, ' if not l else ''}{n}</p></div><p>{q}</p><ul>{''.join(f'<li>{x}</li>' for x in c)}</ul><a class="btn plein" href="inscription.html" data-langue="{l}" data-formation="{f}" aria-label="Demander : {t}">Demander</a></article>'''
offres = f'''<section class="band or tete"><div class="duo"><h1>Des formations pour chaque objectif</h1><p>Choisissez une langue, un but et un format. Chaque proposition est chiffrée selon votre niveau et le nombre d'heures.</p></div></section>
<section class="band"><div class="choix" id="filtre" role="group" aria-label="Filtrer par langue"><button type="button" data-v="" aria-pressed="true">Toutes</button><button type="button" data-v="fr" aria-pressed="false">Français</button><button type="button" data-v="en" aria-pressed="false">Anglais</button></div>
<div class="offres">{''.join(map(offre,OFF))}</div></section>
<section class="band peche"><h2>Choisissez votre format</h2><div class="trois"><div><h3>En groupe</h3><p>Pour pratiquer avec d'autres apprenants de même niveau et garder un rythme régulier.</p></div><div><h3>En individuel</h3><p>Pour un contenu sur mesure et des horaires convenus avec votre formateur.</p></div><div><h3>À distance</h3><p>Pour suivre vos séances en visioconférence, où que vous soyez.</p></div></div></section>
<section class="band nuit fin"><h2>Vous hésitez entre deux formations ?</h2><p>Expliquez-nous votre projet, nous vous orientons vers la plus adaptée.</p><p><a class="btn blanc" href="contact.html">Nous écrire</a></p></section>'''
body = {k: offres if k=='offres' else (S/f'{k}.html').read_text() for k in P}
body = {k: re.sub(r' ([:?!;»])', '\u00a0\\1', v).replace('« ', '«\u00a0') for k,v in body.items()}
LOGO = '<svg viewBox="0 0 40 40" aria-hidden="true"><path fill="#fff" d="M2 3h15c0 17 21 17 21 34H23C23 20 2 20 2 3z"/><path fill="#321a2e" d="M23 3h15c0 17-21 17-21 34H2C2 20 23 20 23 3z"/></svg>'
NAV = [('accueil','Accueil'),('offres','Nos offres'),('contact','Contact')]
def head(cur):
    a = ''.join(f'<a href="{P[k][0]}"{" aria-current=page" if k==cur else ""}>{t}</a>' for k,t in NAV)
    c = ' aria-current=page' if cur=='inscription' else ''
    return f'<a class="saut" href="#contenu">Aller au contenu</a><header><a class="logo" href="index.html">{LOGO}<span>suplingua</span></a><nav aria-label="Navigation principale">{a}<a class="btn nuit" href="inscription.html"{c}>Inscription</a></nav></header>'
FOOT = f'<footer class="nuit"><div><a class="logo" href="index.html">{LOGO.replace("#321a2e","#ff7d1f")}<span>suplingua</span></a><p>Centre de formation en français et en anglais</p></div><nav aria-label="Pied de page"><a href="offres.html">Nos offres</a><a href="inscription.html">Inscription</a><a href="contact.html">Contact</a><a href="paiement.html">Paiement</a></nav><p><a href="mailto:contact@suplingua.com">contact@suplingua.com</a></p></footer>'
def doc(title, meta, inner, extra=''):
    return f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>{title}</title>
{meta}
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ff7d1f">
<link rel="icon" href="logo.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css"></head><body>
{inner}
<script src="site.js"></script>{extra}</body></html>'''
for k,(f,t,d) in P.items():
    url = 'https://suplingua.com/' + ('' if k=='accueil' else f)
    m = f'<meta name="description" content="{d}"><link rel="canonical" href="{url}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="fr_FR">'
    if k in PRIVE: m += '<meta name="robots" content="noindex">'
    (O/f).write_text(doc(t, m, f'{head(k)}<main id="contenu">{body[k]}</main>{FOOT}'))
(O/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f"<url><loc>https://suplingua.com/{'' if k=='accueil' else v[0]}</loc></url>" for k,v in P.items() if k not in PRIVE)+'</urlset>')
(O/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://suplingua.com/sitemap.xml\n')
(O/'logo.svg').write_text(LOGO.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" ').replace('#fff','#ff7d1f'))
for f in ('style.css','site.js'): shutil.copy(S/f, O/f)
# Aperçu : les quatre pages réunies dans un seul document
inner = head('accueil')+'<main id="contenu">'+''.join(f'<div data-page="{k}"{"" if k=="accueil" else " hidden"}>{v}</div>' for k,v in body.items())+'</main>'+FOOT
for k,v in P.items(): inner = inner.replace(f'href="{v[0]}"', f'href="#{k}"')
m = '<meta name="claude:search" content="Site web de Suplingua, centre de formation en français et en anglais. Pages : accueil, offres, inscription avec test de niveau, contact, paiement par Stripe. Design orange et prune, avec une phrase française et anglaise reliée mot à mot. School website, landing page.">'
hot = (S/'hot.html').read_text() if (S/'hot.html').exists() else ''
(A/'index.html').write_text(doc('Site Suplingua', m, inner, hot))
for f in ('style.css','site.js','logo.svg'): shutil.copy(O/f, A/f)
for d in (O, A): shutil.copytree(S/'fonts', d/'fonts', dirs_exist_ok=True)
