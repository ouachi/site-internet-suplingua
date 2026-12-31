"""Plan de contenu Instagram de 30 jours : python3 plan30.py"""
import datetime as D, pathlib
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
P,C,V='Portée','Confiance','Conversion'
d=lambda j,m:D.date(2027,m,j)
R='Reel, 30 s'
# date, titre, accroche, format, objectif, script, CTA, légende, visuel
X=[
(d(11,1),'Votre bilan gratuit','Vous parlez français tous les jours. Mais avez-vous le niveau demandé ?','Image',V,"Image prête : rien à filmer.\nÉpinglez ce post en haut du profil.",'Écrivez BILAN en message.',"Vous parlez français tous les jours, mais avez-vous le niveau demandé pour votre dossier : A2, B1 ou B2 ?\nEn 15 minutes, vous saurez où vous en êtes et ce qu'il vous reste à travailler. C'est gratuit et sans engagement.\nÉcrivez « BILAN » en message.\n#cartederesident #nationalitefrancaise #tcfirn",'Prêt : post-2-bilan.png'),
(d(12,1),'Deux examens, deux rôles',"Vous avez le TCF ? Ce n'est peut-être pas fini.",R,P,"Vous avez le TCF ? Ce n'est peut-être pas fini.\n[Texte : TEST DE FRANÇAIS]\nLe TCF ou le TEF vérifie votre français : écouter, lire, écrire, parler.\n[Texte : EXAMEN CIVIQUE]\nL'examen civique vérifie ce que vous savez de la France : ses valeurs, ses lois, son histoire.\nPour une première carte pluriannuelle, une première carte de résident ou une naturalisation, on peut vous demander les deux.\nCertaines personnes sont dispensées. Vérifiez sur Service-Public.",'Envoyez cette vidéo à un proche concerné.',"Test de français et examen civique : ce n'est pas la même chose.\nL'un vérifie votre français. L'autre, vos connaissances sur la France.\nVérifiez votre situation sur Service-Public.gouv.fr.\n#examencivique #tcfirn #tefirn",'À créer : couverture'),
(d(14,1),"3 phrases quand vous êtes bloqué à l'oral","Le silence à l'oral ? Dites plutôt ceci.",R,P,"Le silence à l'oral ? Dites plutôt ceci.\n[Texte : 1]\nPouvez-vous répéter, s'il vous plaît ?\n[Texte : 2]\nUn instant, je cherche mes mots.\n[Texte : 3]\nSi je comprends bien, vous me demandez…\nCes phrases vous donnent quelques secondes pour réfléchir. Et elles montrent que vous savez parler avec quelqu'un.\nRépétez-les maintenant, à voix haute.",'Enregistrez la vidéo et répétez-la trois fois ce soir.',"Bloqué à l'oral ? Gardez ces 3 phrases.\n1. Pouvez-vous répéter, s'il vous plaît ?\n2. Un instant, je cherche mes mots.\n3. Si je comprends bien, vous me demandez…\nLaquelle allez-vous utiliser ?\n#tcfirn #apprendrelefrancais #oralfrancais",'À créer : couverture'),
(d(18,1),'A, B ou C : le quiz',"Une seule phrase est correcte. Laquelle ?",'Image',P,"Image prête : rien à filmer.\nRépondez à chaque commentaire le soir même.",'Répondez A, B ou C en commentaire.',"A, B ou C ? Répondez en commentaire avant de regarder la solution.\n.\n.\n.\nRéponse : C, « Si j'avais le temps, je viendrais plus souvent. »\nAprès « si » + imparfait, on utilise le conditionnel.\n#quizfrancais #grammairefrancaise #apprendrelefrancais",'Prêt : post-6-quiz.png'),
(d(19,1),'La laïcité avec des mots simples',"La laïcité, ce n'est pas interdire de croire.",R,C,"La laïcité, ce n'est pas interdire de croire.\nC'est deux idées simples.\n[Texte : 1. L'ÉTAT EST NEUTRE]\nL'État ne choisit pas de religion. Il traite tout le monde de la même façon.\n[Texte : 2. VOUS ÊTES LIBRE]\nVous pouvez croire, ne pas croire ou changer d'avis, dans le respect de la loi.\n[Texte : 1905]\nUne date à retenir : 1905, la loi de séparation des Églises et de l'État.\nC'est un thème de l'examen civique.",'Enregistrez pour vos révisions.',"La laïcité en deux idées :\n1. L'État est neutre.\n2. Chacun est libre de croire ou de ne pas croire, dans le respect de la loi.\nDate à retenir : 1905.\nQuel mot voulez-vous comprendre ensuite ?\n#examencivique #laicite #apprendrelefrancais",'À créer : couverture'),
(d(21,1),'Ce qui se passe pendant votre bilan','15 minutes avec moi : voici exactement ce qui se passe.',R,C,"15 minutes avec moi : voici exactement ce qui se passe.\n[Texte : 5 MIN]\nVous me parlez de votre projet et de votre date.\n[Texte : 5 MIN]\nNous parlons ensemble en français. Pas de piège, pas de note.\n[Texte : 5 MIN]\nJe vous dis votre niveau estimé et quoi travailler en premier.\nAprès, vous décidez. Il n'y a aucune obligation.\nC'est tout.",'Écrivez BILAN pour choisir votre créneau.',"Un bilan, c'est simple : votre projet, une petite conversation, puis un conseil clair.\n15 minutes, gratuit et sans engagement, par téléphone ou en visio.\n#coursdefrancais #tcfirn #examencivique",'À créer : couverture'),
(d(25,1),'TCF ou TEF ?','TCF ou TEF : trois choses à savoir','Image',P,"Image prête : rien à filmer.\nPartagez-la aussi en story.",'Enregistrez ce post pour le retrouver.',"TCF ou TEF ? Les deux sont reconnus pour prouver votre niveau.\nVérifiez la date de votre attestation : elle doit avoir moins de 2 ans. Et réservez votre examen assez tôt.\nEnregistrez ce post pour le retrouver.\n#tcfirn #tefirn #cartederesident",'Prêt : post-3-tests.png'),
(d(26,1),"L'erreur : tout apprendre par cœur","Vous apprenez la liste par cœur ? Attention aux 12 autres questions.",R,P,"Vous apprenez la liste par cœur ? Attention aux 12 autres questions.\nL'examen civique compte 40 questions.\n[Texte : 28]\n28 questions de connaissance : la liste officielle vous aide.\n[Texte : 12]\nMais 12 questions sont des situations de la vie courante. Là, il faut comprendre et choisir la bonne réaction.\n[Texte : 32 SUR 40]\nEt il faut 32 bonnes réponses.\nDonc : apprenez, mais entraînez-vous aussi aux situations.","Envoyez-la à quelqu'un qui révise.","40 questions : 28 de connaissance et 12 mises en situation.\nPour réussir : 32 bonnes réponses.\nLa liste officielle est gratuite. Entraînez-vous aussi à comprendre les situations.\n#examencivique #naturalisation #cartederesident",'À créer : couverture'),
(d(28,1),'Une phrase corrigée ensemble',"« Je suis venu en France depuis deux ans. » Où est l'erreur ?",R,C,"« Je suis venu en France depuis deux ans. » Où est l'erreur ?\n[Pause de 3 secondes]\nVous êtes encore en France ? Alors on utilise le présent.\n[Texte : JE SUIS EN FRANCE DEPUIS DEUX ANS]\nOn peut aussi dire :\n[Texte : JE SUIS VENU IL Y A DEUX ANS]\nDepuis : l'action continue.\nIl y a : l'action est finie.\nC'est comme cela que nous corrigeons : l'erreur, la règle, puis un nouvel exemple.",'Écrivez votre phrase avec « depuis » en commentaire.',"Depuis = l'action continue. « Je suis en France depuis deux ans. »\nIl y a = l'action est finie. « Je suis venu il y a deux ans. »\nÉcrivez votre phrase : je la corrige.\n#grammairefrancaise #apprendrelefrancais #tcfirn",'À créer : couverture'),
(d(1,2),"Préparez l'examen civique",'Votre examen civique approche ?','Carrousel, 5 images',V,"1. Votre examen civique approche ?\n2. 40 questions, 45 minutes, 32 bonnes réponses.\n3. Notre méthode : cibler vos points faibles, comprendre avant de mémoriser, s'entraîner comme le jour J.\n4. En ligne, le soir ou le week-end.\n5. Écrivez CIVIQUE pour votre bilan gratuit.",'Écrivez CIVIQUE en message, avec votre date.',"Une préparation courte et ciblée, en ligne.\nLes cinq thèmes expliqués simplement, des mises en situation et un examen blanc.\nL'examen se passe ensuite dans un centre agréé.\nÉcrivez « CIVIQUE » avec votre date.\n#examencivique #naturalisation #cartederesident",'À créer : 5 images'),
(d(2,2),'Au guichet, dites plutôt ceci','Ne dites plus « Je veux un rendez-vous ».',R,P,"Ne dites plus « Je veux un rendez-vous ».\n[Texte : JE VOUDRAIS]\nDites : je voudrais prendre rendez-vous, s'il vous plaît.\nNe dites plus « Quoi ? »\n[Texte : PARDON ?]\nDites : pardon, pouvez-vous répéter ?\nNe dites plus « Donne le papier ».\n[Texte : POURRIEZ-VOUS]\nDites : pourriez-vous me donner le document ?\nTrois petites phrases, et la conversation change.",'Envoyez-la à un proche qui apprend le français.',"Je veux → Je voudrais\nQuoi ? → Pardon, pouvez-vous répéter ?\nDonne → Pourriez-vous me donner… ?\nLaquelle allez-vous utiliser cette semaine ?\n#viequotidienne #francaisfacile #apprendrelefrancais",'À créer : couverture'),
(d(4,2),'15 minutes par jour','Vous travaillez toute la journée ? 15 minutes suffisent pour commencer.',R,C,"Vous travaillez toute la journée ? 15 minutes suffisent pour commencer.\n[Texte : LUNDI] Écouter une courte vidéo.\n[Texte : MARDI] Parler à voix haute.\n[Texte : MERCREDI] Lire un document du quotidien.\n[Texte : JEUDI] Écrire cinq phrases.\n[Texte : WEEK-END] Un exercice en temps limité.\nLe plus important n'est pas la durée. C'est la régularité.\nCommencez ce soir.",'Enregistrez votre programme.',"Votre semaine : écouter, parler, lire, écrire, puis un entraînement.\n15 minutes par jour, tous les jours.\nQuel jour est le plus difficile pour vous ?\n#apprendrelefrancais #tcfirn #coursdusoir",'À créer : couverture'),
(d(8,2),'A2, B1 ou B2 ?','A2, B1 ou B2 : quel niveau pour votre demande ?','Image',P,"Image prête : rien à filmer.\nEn commentaire, renvoyez vers Service-Public pour les cas particuliers.",'Enregistrez et partagez en story.',"A2 : première carte de séjour pluriannuelle.\nB1 : première carte de résident.\nB2 : nationalité française.\nCertaines personnes sont dispensées : vérifiez votre situation sur Service-Public.gouv.fr.\n#cartederesident #nationalitefrancaise #apprendrelefrancais",'Prêt : post-1-niveaux.png'),
(d(9,2),'Votre examen est dans 3 mois ?','Votre examen est dans 3 mois ? Voici quoi faire cette semaine.',R,V,"Votre examen est dans 3 mois ? Voici quoi faire cette semaine.\n[Texte : 1] Vérifiez le niveau demandé.\n[Texte : 2] Faites le point sur votre français.\n[Texte : 3] Regardez les dates près de chez vous.\nPour le point numéro 2, je peux vous aider.\nJe fais un bilan gratuit de 15 minutes, le soir ou le week-end.\nVous repartez avec un conseil clair, même si vous ne prenez pas de cours.",'Écrivez BILAN en message, avec votre date.',"3 mois avant l'examen :\n1. Vérifiez le niveau demandé.\n2. Faites le point.\n3. Regardez les dates.\nBilan gratuit de 15 minutes : écrivez « BILAN ».\n#tcfirn #tefirn #examencivique",'À créer : couverture'),
]
S={d(13,1):('Sondage : quel examen ?',"« Vous préparez : le test de français / l'examen civique ? »"),d(20,1):('Quiz : examen civique','« Combien de bonnes réponses faut-il ? 25 / 32 / 40 » (réponse : 32)'),d(27,1):('Boîte à questions','« Votre question sur le TCF, le TEF ou l’examen civique ? »'),d(3,2):('Sondage : le plus difficile','« Le plus difficile : parler / écrire ? »')}
n=[sum(x[4]==k for x in X) for k in (P,C,V)]; assert n==[7,4,3],n
for x in X: assert x[0].weekday() in (0,1,3)
BL,OR,CL,NU,JA='17457A','FF834F','EAF1F9','0F2747','FFF9C4'
co={P:'D3E2F1',C:'DDF0DF',V:'FFD9C7'}
f=lambda c:PatternFill('solid',fgColor=c)
A='Arial';tr=Side(style='thin',color='CFDCEA');bo=Border(bottom=tr)
wb=Workbook()
def feuille(t,titre,sous,larg,tete,l0=4):
    w=wb.create_sheet(t);w.sheet_view.showGridLines=False
    w['A1']=titre;w['A1'].font=Font(name=A,size=16,bold=True,color=BL);w['A2']=sous;w['A2'].font=Font(name=A,size=10,color=NU)
    w.row_dimensions[1].height=26
    for i,(l,h) in enumerate(zip(larg,tete),1):
        k=w.cell(l0,i,h);k.font=Font(name=A,size=10,bold=True,color='FFFFFF');k.fill=f(BL);k.alignment=Alignment(vertical='center',wrap_text=True)
        w.column_dimensions[k.column_letter].width=l
    w.row_dimensions[l0].height=30;w.freeze_panes=w.cell(l0+1,3)
    w.page_setup.orientation='landscape';w.page_setup.paperSize=9;w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr.fitToPage=True;w.print_title_rows=f'{l0}:{l0}'
    return w
def lig(w,r,vals,h,gras=()):
    for i,v in enumerate(vals,1):
        k=w.cell(r,i,v);k.font=Font(name=A,size=10,bold=i in gras,color=NU);k.alignment=Alignment(vertical='top',wrap_text=True);k.border=bo
        if isinstance(v,D.date):k.number_format='[$-40C]ddd d mmm';k.alignment=Alignment(vertical='top',horizontal='left')
    w.row_dimensions[r].height=h
def haut(vals,larg): # lignes estimées
    m=1
    for v,l in zip(vals,larg):
        if isinstance(v,str): m=max(m,sum(-(-max(1,len(p))//max(1,int(l*1.0))) for p in v.split('\n')))
    return min(405,m*13+5)
J=['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche']
statut='"À faire,Prêt,Programmé,Publié"'
# 1. calendrier
w=feuille('30 jours','30 jours de contenu : du 11 janvier au 9 février 2027','Une seule chose par jour. Colonne jaune : à mettre à jour vous-même.',[13,12,12,20,44,14,52,14],['Jour','Date','Heure','Action','Sujet','Objectif','Ce que vous faites','Statut'])
px={x[0]:x for x in X};r=5
for i in range(30):
    j=d(11,1)+D.timedelta(i);k=j.weekday();x=px.get(j)
    if x: v=['19 h 15' if k==0 else '18 h 30','Publier : '+x[3].split(',')[0],x[1],x[4],'Publier, puis répondre à chaque message le soir même.' if k==0 else 'Programmé le samedi. Répondre aux messages après 19 h.']
    elif k==2: v=['12 h 30','Story',S[j][0],'Échange','Programmée le samedi. '+S[j][1]]
    elif k==4: v=['','Repos','Aucune publication','','Le message automatique répond à votre place.']
    elif k==5: v=['10 h à 12 h','PRÉPARATION','Contenu de la semaine suivante','Système','Suivre la feuille « Samedi », dans l’ordre.']
    else: v=['10 h à 11 h','Chiffres','Le point de la semaine','Système','Remplir la feuille « Suivi », puis prendre une seule décision.']
    vals=[J[k],j]+v+['À faire' if v[1]!='Repos' else '']
    lig(w,r,vals,haut(vals,[13,12,12,20,44,14,52,14]),(1,4))
    if v[3] in co:w.cell(r,6).fill=f(co[v[3]])
    if k==5:
        for q in range(1,8):w.cell(r,q).fill=f('FFC3A8')
    if v[1]!='Repos':w.cell(r,8).fill=f(JA)
    r+=1
dv=DataValidation(type='list',formula1=statut,allow_blank=True);w.add_data_validation(dv);dv.add('H5:H34')
w.conditional_formatting.add('H5:H34',FormulaRule(formula=['$H5="Publié"'],fill=f('CDEBD0')))
# 2. publications
L=[6,12,24,26,13,12,62,26,50,20]
w=feuille('Publications','Vos 14 publications, prêtes à filmer et à copier','Dans les scripts, le texte entre crochets s’affiche à l’écran : ne le lisez pas à voix haute.',L,['N°','Date','Titre','Accroche','Format','Objectif','Script','Appel à l’action','Légende à copier','Visuel'])
for i,x in enumerate(X,1):
    vals=[i,x[0],x[1],x[2],x[3],x[4],x[5],x[6],x[7],x[8]];lig(w,4+i,vals,haut(vals,L),(1,3,4));w.cell(4+i,6).fill=f(co[x[4]])
# 3. samedi
w=feuille('Samedi','Le samedi de préparation : 2 heures, toujours dans le même ordre','Les 9, 16, 23, 30 janvier et le 6 février, de 10 h à 12 h. Le 9 janvier sert à préparer la première semaine.',[14,30,70,22],['Durée','Étape','Comment faire','Résultat'])
for i,v in enumerate([('10 min','1. Relire','Ouvrir « Publications ». Lire à voix haute les 2 scripts de la semaine suivante et adapter les mots à votre façon de parler.','2 scripts prêts'),('45 min','2. Filmer','Face à une fenêtre, téléphone vertical, fond simple. Deux prises par Reel, pas plus. Même tenue et même endroit : ce n’est pas grave.','2 Reels filmés'),('30 min','3. Monter','Couper les silences. Ajouter les sous-titres et les textes entre crochets. Relire les sous-titres : ils se trompent souvent.','2 vidéos finies'),('15 min','4. Visuel et story','Prendre l’image du lundi. Préparer la story du mercredi.','1 image, 1 story'),('15 min','5. Programmer','Programmer le lundi, le mardi et le jeudi avec la légende copiée. Programmer la story ou poser un rappel sur le téléphone.','Semaine programmée'),('5 min','6. Contrôler','Vérifier les dates, les fautes et le mot BILAN ou CIVIQUE. Passer les statuts à « Programmé ».','Tableau à jour')],5): lig(w,i,v,48,(1,2))
rg=['Règle 1 : si vous manquez de temps, publiez moins mais gardez le lundi. Une publication simple vaut mieux qu’une semaine vide.','Règle 2 : pas envie ce jour-là ? Vous n’avez rien à décider, tout est déjà programmé.','Règle 3 : une nouvelle idée arrive ? Notez-la pour le mois suivant. Ne changez pas la semaine en cours.']
for i,t in enumerate(rg,12):
    w.cell(i,1,t).font=Font(name=A,size=10,bold=True,color=BL);w.merge_cells(start_row=i,start_column=1,end_row=i,end_column=4);w.cell(i,1).alignment=Alignment(wrap_text=True,vertical='center');w.cell(i,1).fill=f(CL);w.row_dimensions[i].height=30
# 4. suivi
L=[6,12,40,13,13,13,15,13,13]
w=feuille('Suivi','Suivi des résultats : 10 minutes chaque dimanche','Remplissez seulement les cases jaunes, avec les statistiques Instagram. Les totaux se calculent seuls.',L,['N°','Date','Titre','Objectif','Comptes touchés','Partages','Enregistrements','Messages reçus','Bilans réservés'])
lig(w,5,['Ex.','','Exemple à ne pas compter','Portée',240,6,9,2,1],18)
for q in range(1,10):w.cell(5,q).font=Font(name=A,size=10,italic=True,color='7A8AA0')
for i,x in enumerate(X,1):
    lig(w,5+i,[i,f"=Publications!B{4+i}",f"=Publications!C{4+i}",f"=Publications!F{4+i}"]+[None]*5,18);w.cell(5+i,2).number_format='[$-40C]ddd d mmm';w.cell(5+i,2).alignment=Alignment(horizontal='left',vertical='top');w.cell(5+i,4).fill=f(co[x[4]])
    for q in range(5,10):w.cell(5+i,q).fill=f(JA)
for q,h in enumerate(['','','Bilan par objectif','Publications','Comptes touchés','Partages','Enregistrements','Messages reçus','Bilans réservés'],1):
    if h:
        k=w.cell(22,q,h);k.font=Font(name=A,size=10,bold=True,color='FFFFFF');k.fill=f(BL);k.alignment=Alignment(wrap_text=True)
w.row_dimensions[22].height=30
for i,k in enumerate((P,C,V),23):
    lig(w,i,[None,None,k,f'=COUNTIF($D$6:$D$19,$C{i})']+[f'=SUMIF($D$6:$D$19,$C{i},{c}$6:{c}$19)' for c in 'EFGHI'],18,(3,))
    w.cell(i,3).fill=f(co[k])
lig(w,26,[None,None,'Total']+[f'=SUM({c}23:{c}25)' for c in 'DEFGHI'],18,(3,4,5,6,7,8,9))
for i,(a,b) in enumerate([('Si vous voyez','Votre décision'),('Peu de comptes touchés','Changez l’accroche des 3 premières secondes, pas le sujet.'),('Beaucoup de vues, peu d’enregistrements','Donnez une astuce plus concrète, à refaire chez soi.'),('Des enregistrements, mais peu de messages','Rendez l’appel plus clair : un seul mot, BILAN ou CIVIQUE.'),('Des messages, mais peu de bilans','Répondez le soir même avec deux créneaux précis.')],29):
    w.cell(i,3,a);w.cell(i,4,b);w.merge_cells(start_row=i,start_column=4,end_row=i,end_column=9)
    for q in(3,4):w.cell(i,q).font=Font(name=A,size=10,bold=i==29 or q==3,color=BL if i==29 else NU);w.cell(i,q).alignment=Alignment(vertical='center',wrap_text=True)
    w.row_dimensions[i].height=20
del wb['Sheet'];wb.save(pathlib.Path(__file__).with_name('SupLingua-plan-contenu-30-jours.xlsx'))
