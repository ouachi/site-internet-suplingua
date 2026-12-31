"""Analyse de terrain : python3 terrain.py zones.json (données Insee RP2023, table NAT1)"""
import json,sys,re,unicodedata,pathlib
from collections import Counter
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.formatting.rule import DataBarRule
from openpyxl.chart import BarChart,Reference
from openpyxl.chart.label import DataLabelList
R=json.load(open(sys.argv[1]));ici=pathlib.Path(__file__).parent
cle=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower().replace('st-','saint-')).encode('ascii','ignore').decode())
C=Counter()
for n in('Nord-Pas-de-Calais','Île-de-France'):
    for r in list(load_workbook(ici/'SupLingua-associations.xlsx',read_only=True)[n].iter_rows(values_only=True))[1:]:
        if r[3]:C[cle(str(r[3]).replace('1er','1e'))]+=1
def nom(x):
    m=re.match(r'Paris (\d+)er?e? Arr',x['nom']);return f'Paris {m[1]}e' if m else x['nom']
idf=('75','77','78','91','92','93','94','95')
npc=[x for x in R if x['o']=='COM' and x['g'][:2] in('59','62') and x['et']>=1500]
par=[x for x in R if x['o'] in('COM','ARM') and x['g'][:2] in idf and x['g']!='75056' and x['et']>=7500]
BL,NU,CL,JA='17457A','0F2747','EAF1F9','FFF9C4';f=lambda c:PatternFill('solid',fgColor=c);bo=Border(bottom=Side(style='thin',color='CFDCEA'))
wb=Workbook()
def F(b=False,c=NU,s=10):return Font(name='Arial',size=s,bold=b,color=c)
def entete(w,t,s,h,l,r=4):
    w.sheet_view.showGridLines=False;w['A1']=t;w['A1'].font=F(True,BL,16);w['A2']=s;w['A2'].font=F()
    for i,(a,b) in enumerate(zip(h,l),1):
        k=w.cell(r,i,a);k.font=F(True,'FFFFFF');k.fill=f(BL);k.alignment=Alignment(wrap_text=True,vertical='center');w.column_dimensions[k.column_letter].width=b
    w.row_dimensions[r].height=44;w.page_setup.orientation='landscape';w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr.fitToPage=True
def liste(t,titre,L):
    w=wb.create_sheet(t);entete(w,titre,'Classement par nombre d’habitants étrangers. Priorité calculée avec les seuils de la feuille « Méthode ».',['Rang','Département','Ville','Habitants','Habitants étrangers','Part','Étrangers hors UE, 15 ans ou plus','Associations déjà repérées','Priorité'],[7,14,30,13,14,10,20,16,11])
    for i,x in enumerate(sorted(L,key=lambda x:-x['et']),5):
        for j,v in enumerate([i-4,x['g'][:2],nom(x),x['pop'],x['et'],f'=E{i}/D{i}',x['hue'] or 'Non publié',C[cle(nom(x))],f'=IF(E{i}>=Méthode!$B$5,"A",IF(E{i}>=Méthode!$B$6,"B","C"))'],1):
            k=w.cell(i,j,v);k.font=F(j in(3,9));k.border=bo
            if j in(4,5,7,8):k.number_format='#,##0'
            if j==6:k.number_format='0.0%'
            if j in(1,2,9):k.alignment=Alignment(horizontal='center')
            if j==7:k.alignment=Alignment(horizontal='right')
    n=4+len(L);w.freeze_panes='D5';w.auto_filter.ref=f'A4:I{n}';w.conditional_formatting.add(f'E5:E{n}',DataBarRule('num',0,'max',color='FFB594'));return n
w=wb.active;w.title='Synthèse'
entete(w,'Où se trouve votre audience ?','Habitants étrangers au recensement 2023. Ce sont des candidats possibles, pas des clients garantis.',['Zone','Habitants','Habitants étrangers','Part','Étrangers hors UE, 15 ans ou plus'],[46,14,16,10,22])
z={(x['o'],x['g']):x for x in R};co=[z['COM',c] for c in('93066','93001','93027')]
S=[('Saint-Denis, Aubervilliers, La Courneuve',sum(x['pop'] for x in co),sum(x['et'] for x in co),'Non publié')]+[(n,z[k]['pop'],z[k]['et'],z[k]['hue']) for n,k in[('Métropole européenne de Lille',('EPCI','200093201')),('Seine-Saint-Denis',('DEP','93')),('Paris',('DEP','75')),('Val-de-Marne',('DEP','94')),('Hauts-de-Seine',('DEP','92')),('Val-d’Oise',('DEP','95')),('Nord',('DEP','59')),('Pas-de-Calais',('DEP','62'))]]
S.sort(key=lambda s:-s[2])
for i,(n,p,e,h) in enumerate(S,5):
    for j,v in enumerate([n,p,e,f'=C{i}/B{i}',h],1):
        k=w.cell(i,j,v);k.font=F(j==1);k.border=bo;k.number_format='0.0%' if j==4 else '#,##0';k.alignment=Alignment(horizontal='right' if j>1 else 'left')
        if n.startswith(('Saint-Denis,','Métropole')):k.fill=f('FFE3D6')
c=BarChart();c.type='bar';c.style=10;c.title='Habitants étrangers par zone';c.add_data(Reference(w,min_col=3,min_row=5,max_row=13));c.set_categories(Reference(w,min_col=1,min_row=5,max_row=13));c.legend=None;c.roundedCorners=False;c.title.overlay=False;c.x_axis.delete=False;c.y_axis.delete=True;c.y_axis.majorGridlines=None;c.x_axis.scaling.orientation='maxMin';c.gapWidth=45;c.series[0].graphicalProperties.solidFill=BL;c.dataLabels=DataLabelList();c.dataLabels.showVal=True
for a in('showSerName','showCatName','showLegendKey','showPercent'):setattr(c.dataLabels,a,False)
w.page_setup.fitToHeight=1;c.height=9.5;c.width=22;w.add_chart(c,'A16')
a=liste('Nord et Pas-de-Calais','Nord et Pas-de-Calais : les villes prioritaires',npc);b=liste('Île-de-France','Île-de-France : les villes prioritaires',par)
w=wb.create_sheet('Méthode');w.sheet_view.showGridLines=False;w.column_dimensions['A'].width=34;w.column_dimensions['B'].width=95
w['A1']='Méthode et limites';w['A1'].font=F(True,BL,16)
for i,(p,q) in enumerate([('Seuils à modifier si besoin',''),('Priorité A, à partir de',10000),('Priorité B, à partir de',4000),('Source','Insee, recensement de la population 2023, tableau NAT1, communes au 1er janvier 2026 : https://www.insee.fr/fr/statistiques/9005345'),('Étranger','Personne qui n’a pas la nationalité française. Les personnes devenues françaises ne sont pas comptées.'),('Hors UE','Pays de l’Union européenne retirés. L’Insee publie ce détail seulement pour les grandes communes.'),('Ce que le chiffre ne dit pas','Le titre de séjour déjà obtenu, le niveau de français, la date de la demande ou le budget.'),('Règles particulières','Tous les étrangers n’ont pas besoin des deux examens. Exemple : les personnes algériennes relèvent d’un accord particulier pour le séjour ; pour la naturalisation, les règles générales s’appliquent.'),('Usage','Ces données servent à choisir une zone, jamais à cibler une origine ou à deviner la situation d’une personne.'),('Associations','Nombre de structures de votre fichier SupLingua-associations.xlsx dans la même ville. Zéro veut dire « à chercher », pas « aucune ».')],4):
    for j,v in((1,p),(2,q)):
        k=w.cell(i,j,v);k.font=F(j==1);k.alignment=Alignment(wrap_text=True,vertical='top',horizontal='left');k.border=bo
    if isinstance(q,int):w.cell(i,2).fill=f(JA);w.cell(i,2).font=F(True,'0000FF');w.cell(i,2).number_format='#,##0'
    w.row_dimensions[i].height=32 if len(str(q))>95 else 18
w.page_setup.orientation='landscape';w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr.fitToPage=True
wb.save(ici/'SupLingua-analyse-terrain.xlsx');print(len(npc),len(par),S)
for L in(npc,par):print([(nom(x),x['et'],C[cle(nom(x))]) for x in sorted(L,key=lambda x:-x['et'])][:26])
