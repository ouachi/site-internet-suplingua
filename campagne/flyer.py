"""Flyer A5 et planche A4 (2 flyers) : python3 flyer.py puis node flyer.js"""
import segno,io,re,pathlib
R=pathlib.Path(__file__).resolve().parent.parent
b=io.BytesIO();segno.make('https://suplingua.com/tcf-irn/?source=flyer',error='q',micro=False).save(b,kind='svg',border=4,dark='#0f2747',light='#fff',xmldecl=False,svgns=True,omitsize=True)
qr=b.getvalue().decode();logo=(R/'src/logo.svg').read_text()
f=f'''<div class="f"><div class="logo">{logo}</div>
<h1>TCF IRN&nbsp;:<br>où en êtes&#8209;vous&nbsp;?</h1><p class="s">Préparez le test en ligne, avec un professeur.</p>
<ul><li><b>A2</b>Carte de séjour pluriannuelle</li><li><b>B1</b>Carte de résident</li><li><b>B2</b>Naturalisation</li></ul>
<div class="o"><div class="qr">{qr}</div><div><h2>Bilan gratuit</h2><p class="q">15 minutes, par téléphone ou en visio. Sans engagement.</p><p><b>Scannez le code</b> ou écrivez «&nbsp;BILAN&nbsp;» sur WhatsApp</p><p class="t">+33&nbsp;7&nbsp;68&nbsp;53&nbsp;54&nbsp;46</p></div></div>
<p class="h">Cours à l’heure qui vous convient.<br>Tarif et planning annoncés avant de commencer.</p>
<p class="m"><b>suplingua.com/tcf-irn</b><br>SupLingua prépare au test. L’examen se passe dans un centre agréé et se règle à part. Seule l’administration accorde un titre ou la nationalité. Ne pas jeter sur la voie publique.</p></div>'''
css='''@font-face{font-family:S;src:url(../../src/fonts/schibsted-grotesk-latin-wght-normal.woff2);font-weight:400 900}*{box-sizing:border-box;margin:0;padding:0}body{font-family:S,Arial;color:#0f2747;-webkit-print-color-adjust:exact}
.f{width:148mm;height:209.5mm;padding:9mm 11mm 8mm;display:flex;flex-direction:column;overflow:hidden}.logo svg{height:15mm;width:auto;display:block}h1{font-size:33pt;line-height:1.02;letter-spacing:-.025em;font-weight:800;color:#17457a;margin:6mm 0 2.5mm}.s{font-size:13.5pt;line-height:1.35}
ul{list-style:none;margin:4.5mm 0}li{display:flex;align-items:center;gap:5mm;font-size:14.5pt;font-weight:600;padding:1.6mm 0;border-top:.3mm solid #cfdcea}li b{font-size:23pt;line-height:1;font-weight:800;color:#17457a;width:15mm}
.o{background:#ff834f;border-radius:4mm;padding:4mm 5mm;display:grid;grid-template-columns:47mm 1fr;gap:5mm;align-items:center}.qr{background:#fff;border-radius:2mm;overflow:hidden}.qr svg{display:block;width:47mm;height:47mm}h2{font-size:23pt;line-height:1;font-weight:800;letter-spacing:-.02em;margin-bottom:2.5mm}.o p{font-size:11.5pt;line-height:1.35;margin-bottom:2mm}.o .t{font-size:16pt;font-weight:800;margin:0;white-space:nowrap}
.h{font-size:12pt;font-weight:600;line-height:1.35;margin:4mm 0 3mm}.m{margin-top:auto;font-size:8pt;line-height:1.35}.m b{font-size:13pt;color:#17457a}'''
d=lambda c,s:f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>SupLingua, flyer TCF IRN</title><style>{css}{s}</style></head><body>{c}</body></html>'
p=R/'campagne/flyer'
(p/'a5.html').write_text(d(f,'@page{size:148mm 210mm;margin:0}'))
(p/'a4.html').write_text(d(f'<div class="p">{f}{f}</div>','@page{size:297mm 210mm;margin:0}.p{display:flex;width:297mm}.f+.f{border-left:.2mm dashed #9db3cb;width:149mm;padding-left:12mm}'))
