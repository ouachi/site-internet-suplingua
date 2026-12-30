from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
B='17457A';F=lambda **k:Font(name='Arial',size=k.pop('size',10),**k)
fill=lambda c:PatternFill('solid',fgColor=c);bord=Border(bottom=Side(style='thin',color='CFDCEA'));W=Alignment(wrap_text=True,vertical='top')
wb=Workbook()
def feuille(t,titre,sous,larg):
    w=wb.create_sheet(t);w.sheet_view.showGridLines=False
    w['A1']=titre;w['A1'].font=F(size=16,bold=True,color=B);w['A2']=sous;w['A2'].font=F()
    for i,x in enumerate(larg,1):w.column_dimensions[L(i)].width=x
    w.page_setup.orientation='landscape';w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr.fitToPage=True
    return w
def tete(w,r,H):
    for i,h in enumerate(H,1):
        c=w.cell(r,i,h);c.font=F(bold=True,color='FFFFFF');c.fill=fill(B);c.alignment=Alignment(wrap_text=True,vertical='center')
    w.row_dimensions[r].height=44
wb.remove(wb.active)
S=feuille('Synthèse','Benchmark FLE et TCF IRN : A2, B1, B2','Prix relevés le 30 décembre 2026. Le prix par heure en direct exclut l’examen quand il est inclus.',[44,16,16,16,16,52])
C=feuille('Concurrents','Offres relevées sur les sites des écoles','Bleu = donnée relevée. Noir = calcul. Une heure en direct = une heure avec un professeur, en salle ou en visio.',[27,15,38,14,13,12,12,12,12,13,14,44,52])
H=['Organisme','Ville','Offre','Format','Niveaux','Heures en direct','Heures en autonomie','Prix affiché (€)','Examen inclus (€)','Prix hors examen (€)','€ par heure en direct','À savoir','Source']
I='https://www.ispa-langues.com/en/preparation-au-tcf-irn/';A='https://www.alipfrance.com/etiquette-produit/tcfirn/';AC='https://www.alipfrance.com/se-preparer-au-tcf-irn/'
G='https://www.aflille.org/en/cours-collectifs-francais/';AI='https://www.aflille.org/en/cours-individuels-francais/'
D='https://digital-langues.fr/cours/formation-fle-intensive/';M='https://digital-langues.fr/cours/formation-fle-mixte/'
CI='https://www.ccicampus.fr/le/formations/';CT=CI+'francais-langue-etrangere-fle-preparer-le-tcf-irn-vers-a2-vers-b1-vers-b2/';CG=CI+'francais-langue-etrangeres-fle-cours-collectifs-en-petits-groupes/'
ex='Examen estimé à 160 € : écart entre deux formules du même site'
ind=[('ISPA','Lille, Amiens','20 h + TCF IRN',20,0,1050,160,'A2, B1, B2',ex+'. 100 € de frais en plus avec le CPF',I),('ISPA','Lille, Amiens','30 h + TCF IRN',30,0,1500,160,'A2, B1, B2',ex,I),
('ALIP','Paris','Préparation TCF IRN 20 h',20,0,1300,0,'A2, B1, B2','Examen vendu à part : 185 €',A),('ALIP','Paris','Préparation TCF IRN 30 h',30,0,1850,0,'A2, B1, B2','Examen vendu à part : 185 €',A),
('Alliance Française','Lille','Forfait 10 h, en ligne ou sur place',10,0,672,0,'Tous','72 € à l’unité',AI),('Alliance Française','Lille','Forfait 15 h, en ligne ou sur place',15,0,990,0,'Tous','Financement individuel',AI),
('Digital Langues','En ligne','Intensif 20 h',20,0,1600,0,'Vers B1','Offre CPF, 3 mois, créneaux en journée',D),('Digital Langues','En ligne','Intensif 30 h',30,0,2400,0,'Vers B1+','Offre CPF, 5 mois, créneaux en journée',D),('Digital Langues','En ligne','Intensif 40 h',40,0,3200,0,'Vers B2','Offre CPF, 7 mois, créneaux en journée',D)]
gr=[('Alliance Française','Lille','Cours du soir, 7 semaines',21,0,294,0,'A1 à C2','Sur place, 12 personnes au maximum, 3 h par semaine, + 40 € la première fois',G),('Alliance Française','Lille','Cours de jour, 7 semaines',52.5,0,693,0,'A2 et plus','Sur place. Plusieurs sessions pour finir un niveau. + 40 € la première fois',G),
('CCI Campus','Strasbourg, Colmar, Mulhouse','Préparer le TCF IRN',24,0,420,0,'Vers A2, B1, B2','Sur place, minimum 6 personnes, examen en plus : 155 €, CPF',CT),('CCI Campus','Colmar, Mulhouse','Petits groupes du soir',30,0,960,0,'Par niveau','Sur place, 4 à 5 personnes, 2 h par semaine, CPF',CG),
('ALIP','Paris','Préparation 4 semaines + TCF IRN',16,0,460,185,'A2 ou B1','Sur place, mercredi et vendredi 14 h à 16 h. Heures indiquées sur une page plus ancienne',AC)]
mix=[('Digital Langues','En ligne','Mixte 30 h',12,18,1250,0,'Vers B1-','Offre CPF, 5 mois, direct en individuel',M),('Digital Langues','En ligne','Mixte 50 h',16,34,1650,0,'Vers B2-','Offre CPF, 7 mois, direct en individuel',M),
('IFAP','À distance','E-learning individualisé + TCF IRN',2,20,1400,160,'Selon objectif','Seulement 2 h avec un formateur. Le panier affiche 1 500 €. Examen estimé à 160 €','https://www.ifap.net/catalogue-ifap/formation/324/preparation-en-e-learning-et-examen-du-tcf-irn-integration-residence-nationalite/'),
('IFAP','Mixte','Préparation renforcée + TCF IRN',17,20,1500,160,'Selon objectif','17 h en groupe sur place. Le panier affiche 1 800 €. Examen estimé à 160 €','https://www.ifap.net/catalogue-ifap-particuliers/formation/436/preparation-renforcee-et-passage-dexamen-du-tcf-irn-integration-residence-nationalite/')]
tete(C,4,H);r=5;P={}
for nom,bloc in(('Individuel',ind),('Collectif',gr),('Mixte',mix)):
    P[nom]=(r,r+len(bloc)-1)
    for o in bloc:
        v=[o[0],o[1],o[2],nom,o[7],o[3],o[4],o[5],o[6],f'=H{r}-I{r}',f'=J{r}/F{r}',o[8],o[9]]
        for i,x in enumerate(v,1):
            c=C.cell(r,i,x);c.font=F(color='0000FF' if 6<=i<=9 else '000000',bold=i==1);c.alignment=W;c.border=bord
            if i in(8,9,10):c.number_format='#,##0 "€";-#,##0 "€";"-"'
            if i==11:c.number_format='#,##0.0 "€"';c.font=F(bold=True,color=B)
            if i==13:c.hyperlink=x;c.font=F(color='17457A',underline='single',size=9)
        C.row_dimensions[r].height=44;r+=1
C.freeze_panes='D5';C.auto_filter.ref=f'A4:M{r-1}'
tete(S,4,['Prix d’une heure en direct','Le moins cher','Prix médian','Le plus cher','Offres','Lecture'])
lec={'Individuel':'Votre premier terrain : même format que vos cours en visio.','Collectif':'Tarif bas, mais groupes jusqu’à 12 personnes et horaires fixes.','Mixte':'Attention : beaucoup d’autonomie, donc peu d’heures avec un professeur.'}
for k,(n,(a,b)) in enumerate(P.items()):
    q=5+k;rg=f'Concurrents!K{a}:K{b}'
    for i,x in enumerate([{'Individuel':'Cours individuel','Collectif':'Cours collectif','Mixte':'Mixte : autonomie et direct'}[n],f'=MIN({rg})',f'=MEDIAN({rg})',f'=MAX({rg})',f'=COUNT({rg})',lec[n]],1):
        c=S.cell(q,i,x);c.font=F(bold=i in(1,3));c.alignment=W;c.border=bord
        if 2<=i<=4:c.number_format='#,##0 "€"'
    S.row_dimensions[q].height=32
S['A9']='Ce que le marché vous apprend';S['A9'].font=F(size=13,bold=True,color=B)
for k,x in enumerate(['Le prix par heure ne change presque jamais entre A2, B1 et B2 : c’est le nombre d’heures qui change.','Digital Langues annonce 20 à 30 h pour passer au niveau suivant. À l’Alliance Française de Lille, une session de jour fait 52,5 h et il en faut plusieurs par niveau.','ISPA est le concurrent direct : présent à Lille, cours individuel et examen dans le même prix.','Plusieurs concurrents acceptent le CPF. SupLingua ne peut pas le proposer aujourd’hui : c’est un désavantage à connaître.','Digital Langues demande des créneaux en journée. Vos cours du soir et du week-end sont un vrai argument.'],10):
    S.cell(k,1,'•  '+x).font=F();S.merge_cells(start_row=k,start_column=1,end_row=k,end_column=6);S.cell(k,1).alignment=W;S.row_dimensions[k].height=30
S['A16']='Repères moins chers, non vérifiés sur les sites officiels';S['A16'].font=F(size=13,bold=True,color=B)
tete(S,17,['Offre','Durée','Prix','€ par heure','Format','Source'])
for k,v in enumerate([('Professeurs sur Preply, français','1 h','27 € natif, 21 € non natif','21 à 27 €','Individuel','https://demarchesetrangers.fr/naturalisation/cours-francais-b2-en-ligne'),('Université Catholique de Lille, cours du soir (2025-2026)','15 h','206 €','=206/15','Collectif','https://www.flsh-lille.com/wp-content/uploads/2025/07/FLE-Cours-du-soir-2025-2026.pdf'),('Ville de Paris, cours d’été B1 ou B2','60 h','220 €','=220/60','Collectif','https://scap.paris.fr/uploads/Brochure%202026-2027.pdf'),('EDUF, préparation TCF en autonomie','6 mois','380 €','-','E-learning','https://www.eduf.fr/tcf')],18):
    for i,x in enumerate(v,1):
        c=S.cell(k,i,x);c.font=F();c.alignment=W;c.border=bord
        if i==4:c.number_format='#,##0.0 "€"';c.alignment=Alignment(horizontal='right',vertical='top')
    S.cell(k,6).hyperlink=v[5];S.cell(k,6).font=F(color=B,underline='single',size=9);S.row_dimensions[k].height=32
N=feuille('Mes prix','Simulateur de vos prix','Modifiez seulement les cases jaunes. Les prix de départ sont ma recommandation, pas une moyenne du marché.',[34,15,15,15,15,15,15,15])
tete(N,4,['Formule','Heures en visio','Heures Moodle','Prix par élève (€)','Élèves','Chiffre d’affaires (€)','€ par heure de visio','Écart avec le prix médian'])
for k,(n,a,b,p,e,typ) in enumerate([('A2 individuel',20,10,890,1,5),('B1 individuel',30,15,1290,1,5),('B2 individuel',40,20,1690,1,5),('A2 petit groupe',20,10,390,4,6),('B1 petit groupe',30,15,570,4,6),('B2 petit groupe',40,20,760,4,6)],5):
    for i,x in enumerate([n,a,b,p,e,f'=D{k}*E{k}',f'=F{k}/B{k}',f"=D{k}/B{k}/Synthèse!C{typ}-1"],1):
        c=N.cell(k,i,x);c.font=F(bold=i==1,color='0000FF' if 2<=i<=5 else '000000');c.border=bord
        if 2<=i<=5:c.fill=fill('FFFF00')
        if i in(4,6,7):c.number_format='#,##0 "€"'
        if i==8:c.number_format='+0%;-0%;0%'
N['A13']='Publicité : combien payer au maximum ?';N['A13'].font=F(size=13,bold=True,color=B)
for k,(a,v,f) in enumerate([('Part du prix pour la publicité',.2,'0%'),('Inscriptions sur 100 contacts',.12,'0%')],14):
    N.cell(k,1,a).font=F();c=N.cell(k,2,v);c.number_format=f;c.fill=fill('FFFF00');c.font=F(color='0000FF');N.cell(k,3,'Hypothèse à remplacer par vos résultats').font=F()
tete(N,17,['Formule','Maximum par inscription','Maximum par contact'])
for k in range(6):
    for i,x in enumerate([f'=A{5+k}',f'=D{5+k}*$B$14',f'=D{5+k}*$B$14*$B$15'],1):
        c=N.cell(18+k,i,x);c.font=F(bold=i==1);c.border=bord
        if i>1:c.number_format='#,##0 "€"'
for k,x in enumerate(['Les 890, 1 290 et 1 690 € sont avant cotisations, impôts, préparation des cours et publicité.','L’examen du TCF IRN n’est pas inclus : annoncez-le toujours. Prix relevés : 155 € à CCI Campus, 185 € chez ALIP.','Les heures par niveau sont une proposition : le bilan décide de la durée pour chaque personne.'],25):N.cell(k,1,x).font=F()
wb.save('SupLingua-benchmark-prix.xlsx')
