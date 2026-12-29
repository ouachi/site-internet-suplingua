"""Assemble les pages : `python3 build.py`. Sources dans src/, site final dans site/.

Chaque texte existe dans toutes les langues au même endroit : [[français||english]].
Ajouter une langue : l'ajouter à LANGUES, puis compléter chaque [[...]] avec un || de plus.
"""
import re, shutil, pathlib
from urllib.parse import quote
from html import escape
R = pathlib.Path(__file__).parent; S = R/'src'; O = R/'site'; A = R/'apercu'
for d in (O, A): d.mkdir(exist_ok=True)
SITE = 'https://suplingua.com/'
WHATSAPP = '+33 7 68 53 54 46'  # à changer aussi au début de src/site.js
LANGUES = [('fr', 'Français', ''), ('en', 'English', 'en/')]  # code, nom affiché, dossier
P = {  # page: (fichiers, titre, description)
 'accueil': ('index.html||index.html', 'Suplingua | Formation en français et en anglais||Suplingua | French and English courses', "Centre de formation en langues : cours de français et d'anglais, du niveau débutant à la maîtrise.||Language training centre: French and English courses, from beginner to proficiency."),
 'offres': ('offres.html||courses.html', 'Nos offres | Suplingua||Our courses | Suplingua', "Français et anglais : langue générale, professionnelle, préparation aux examens, cours particuliers et entreprises.||French and English: general and professional language, exam preparation, private lessons and company training."),
 'inscription': ('inscription.html||enrol.html', 'Inscription | Suplingua||Enrol | Suplingua', "Estimez votre niveau en six questions et envoyez votre demande d'inscription.||Estimate your level in six questions and send your enrolment request."),
 'contact': ('contact.html||contact.html', 'Contact | Suplingua||Contact | Suplingua', "Contactez Suplingua pour toute question sur nos formations en français et en anglais.||Contact Suplingua with any question about our French and English courses."),
 'accessibilite': ('accessibilite.html||accessibility.html', 'Accessibilité | Suplingua||Accessibility | Suplingua', "L'accessibilité du site Suplingua et les moyens de demander de l'aide.||The accessibility of the Suplingua website and how to ask for help."),
 'paiement': ('paiement.html||payment.html', 'Paiement | Suplingua||Payment | Suplingua', "Réglez votre formation Suplingua en ligne, sur la page sécurisée de Stripe.||Pay for your Suplingua course online, on Stripe's secure page."),
 'merci': ('merci.html||thank-you.html', 'Merci | Suplingua||Thank you | Suplingua', "Suite de votre paiement.||After your payment."),
}
PRIVE = ('paiement', 'merci')  # pages non proposées aux moteurs de recherche
F, E, EX = 'Français', 'Anglais', 'Préparation à un examen'
OFF = [ # filtre, titre, langue, formation, niveaux, pour qui, contenu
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
    k,ti,l,f,n,q,c = o
    fr,en = ti.split('||')
    return f'''<article data-l="{k}"><div><h2>{t(ti)}</h2><p class="niv">{t(n)}</p></div><p>{t(q)}</p><ul>{''.join(f'<li>{t(x)}</li>' for x in c)}</ul><a class="btn plein" href="@inscription" data-langue="{l}" data-formation="{f}">[[Demander||Request]]<span class="vh"> : {t(ti)}</span></a></article>'''
SRC = {k: (S/f'{k}.html').read_text().replace('{{offres}}', ''.join(map(offre, OFF))) for k in P}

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
def liens(x, i, apercu):
    """@page et @page~en deviennent de vraies adresses."""
    codes = [l[0] for l in LANGUES]
    def un(m):
        j = codes.index(m[2]) if m[2] else i
        if apercu: return f'href="#{ancre(m[1], j)}"'
        return f'href="{"" if i == j or not LANGUES[i][2] else "../"}{"" if i == j else LANGUES[j][2]}{fichier(m[1], j)}"'
    return re.sub(r'href="@(\w+)(?:~(\w+))?"', un, x)

couleur = lambda n: re.search(rf'--{n}:(#\w+)', (S/'style.css').read_text())[1]  # palette : première ligne de style.css
LOGO = '<svg viewBox="0 0 40 40" aria-hidden="true" focusable="false"><path fill="var(--or)" d="M2 3h15c0 17 21 17 21 34H23C23 20 2 20 2 3z"/><path fill="var(--base)" d="M23 3h15c0 17-21 17-21 34H2C2 20 23 20 23 3z"/></svg>'
NAV = [('accueil','Accueil||Home'),('offres','Nos offres||Courses'),('contact','Contact||Contact')]
BULLE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.7 14.9L2 22l5.200-1.300A10 10 0 1 0 12 2zM7 9h10v2H7zm0 4h7v2H7z"/></svg>'
def whatsapp(classe, texte):
    msg = 'Bonjour, je souhaite des informations sur vos formations.||Hello, I would like some information about your courses.'
    adr = '||'.join(f"https://wa.me/{re.sub(r'[^0-9]', '', WHATSAPP)}?text={quote(m)}" for m in msg.split('||'))
    return f'<a class="{classe}" href="[[{adr}]]" target="_blank" rel="noopener">{BULLE}<span>{texte}</span><span class="vh"> [[(nouvelle fenêtre)||(new window)]]</span></a>'
def corps(k, i, apercu=False):
    ici = lambda c: ' aria-current="page"' if c == k else ''
    langues = ''.join(f'<li><a href="@{k}~{c}" lang="{c}" hreflang="{c}"{" aria-current=true" if j == i else ""}>{n}</a></li>' for j,(c,n,_) in enumerate(LANGUES))
    nav = ''.join(f'<li><a href="@{p}"{ici(p)}>{t(x)}</a></li>' for p,x in NAV)
    h = f'''<a class="saut" href="#contenu">[[Aller au contenu||Skip to content]]</a><header><div class="barre"><a href="@accessibilite"{ici('accessibilite')}>[[Accessibilité||Accessibility]]</a><nav aria-label="[[Choix de la langue||Choose a language]]"><ul role="list">{langues}</ul></nav></div>
<div class="tetiere"><a class="logo" href="@accueil">{LOGO}<span>suplingua</span><span class="vh">[[, accueil||, home]]</span></a><nav aria-label="[[Navigation principale||Main navigation]]"><ul role="list">{nav}<li><a class="btn plein" href="@inscription"{ici('inscription')}>[[Inscription||Enrol]]</a></li></ul></nav></div></header>'''
    colonne = lambda titre, pages: f'<nav aria-label="{t(titre)}"><h2>{t(titre)}</h2><ul role="list">' + ''.join(f'<li><a href="@{p}">{t(x)}</a></li>' for p,x in pages) + '</ul></nav>'
    f = f'''<footer class="nuit"><div><a class="logo" href="@accueil">{LOGO.replace("var(--base)","#fff")}<span>suplingua</span><span class="vh">[[, accueil||, home]]</span></a><p>[[Centre de formation en français et en anglais||French and English training centre]]</p></div>
{colonne('Se former||Learn', [('offres','Nos offres||Courses'),('inscription','Test de niveau et inscription||Level test and enrolment')])}{colonne('Informations pratiques||Practical information', [('paiement','Paiement||Payment'),('accessibilite','Accessibilité||Accessibility')])}
<div><h2>[[Nous contacter||Contact us]]</h2><p>WhatsApp[[ :||:]] {WHATSAPP.replace(' ', chr(160))}</p><p><a href="mailto:contact@suplingua.com">contact@suplingua.com</a></p></div>{whatsapp('wa', '<span class="vh">[[Nous écrire sur ||Message us on ]]</span>WhatsApp')}</footer>'''
    return liens(traduit(f'{h}<main id="contenu" tabindex="-1">{SRC[k].replace('{{whatsapp}}', whatsapp('btn plein', f'[[Écrire sur WhatsApp||Message us on WhatsApp]]')).replace('{{numero}}', WHATSAPP.replace(' ', chr(160)))}</main>{f}', i), i, apercu)
def doc(lang, titre, meta, inner, base='', extra=''):
    return f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><title>{titre}</title>
{meta}
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffffff">
<link rel="icon" href="{base}logo.svg" type="image/svg+xml"><link rel="stylesheet" href="{base}style.css"></head><body>
{inner}
<script src="{base}site.js"></script>{extra}</body></html>'''
def url(k, i): return SITE + LANGUES[i][2] + ('' if k == 'accueil' else fichier(k, i))
carte = []
for i,(c,_,dos) in enumerate(LANGUES):
    (O/dos).mkdir(exist_ok=True)
    for k,(_,ti,de) in P.items():
        ti, de = ti.split('||')[i], escape(de.split('||')[i])
        m = f'<meta name="description" content="{de}"><link rel="canonical" href="{url(k,i)}">'
        m += ''.join(f'<link rel="alternate" hreflang="{l[0]}" href="{url(k,j)}">' for j,l in enumerate(LANGUES)) + f'<link rel="alternate" hreflang="x-default" href="{url(k,0)}">'
        m += f'<meta property="og:title" content="{ti}"><meta property="og:description" content="{de}"><meta property="og:url" content="{url(k,i)}"><meta property="og:type" content="website"><meta property="og:locale" content="{"fr_FR" if c == "fr" else "en_GB"}">'
        if k in PRIVE: m += '<meta name="robots" content="noindex">'
        else: carte.append(url(k,i))
        (O/dos/fichier(k,i)).write_text(doc(c, ti, m, corps(k,i), '../' if dos else ''))
(O/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc></url>' for u in carte)+'</urlset>')
(O/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
(O/'logo.svg').write_text(LOGO.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" ').replace('var(--or)', couleur('or')).replace('var(--base)', couleur('base')))
# Aperçu : toutes les pages dans un seul document, montées une par une par site.js
mod = ''.join(f'<template data-page="{ancre(k,i)}" data-lang="{l[0]}" data-titre="{P[k][1].split("||")[i]}">{corps(k,i,True)}</template>' for i,l in enumerate(LANGUES) for k in P)
m = '<meta name="claude:search" content="Site web bilingue de Suplingua, centre de formation en français et en anglais : accueil, offres, inscription avec test de niveau, contact, paiement et accessibilité. On change de langue en haut de page. Design blanc, bleu et orange. Bilingual school website, landing page.">'
(A/'index.html').write_text(doc('fr', 'Site Suplingua', m, '<div id="app"></div>'+mod))
for f in ('style.css','site.js'):
    for d in (O, A): shutil.copy(S/f, d/f)
shutil.copy(O/'logo.svg', A/'logo.svg')
for d in (O, A): shutil.copytree(S/'fonts', d/'fonts', dirs_exist_ok=True)
