import json, html, re
nb = lambda s: re.sub(r' ([:?!;»…])', '\u00a0\\1', s).replace('« ', '«\u00a0')
P = json.load(open('textes.json'))
GROUPE = "Bonjour à tous,\n\nJe m'occupe de Suplingua, un centre de formation en français et en anglais. Les inscriptions viennent d'ouvrir.\n\nPour les membres du groupe qui veulent se situer, je propose une première estimation de niveau, gratuite et sans engagement. Écrivez-moi en message privé avec la langue et votre objectif.\n\nMerci à l'équipe du groupe d'avoir accepté cette publication."
REP = [("NIVEAU", "Bonjour [Prénom], merci pour votre message ! Pour vous orienter : quelle langue souhaitez-vous travailler, pour quel objectif et pour quelle date ?"),
 ("Après sa réponse", "Merci [Prénom]. Je vous propose un échange de 15 minutes pour évaluer votre niveau et vous présenter la formation adaptée. Préférez-vous [jour et heure] ou [jour et heure] ?"),
 ("Sans réponse après 2 jours", "Bonjour [Prénom], souhaitez-vous toujours faire le point sur votre niveau ? Sinon, aucun souci, je ne vous relancerai pas."),]
bloc = lambda i, t: f'<pre id="{i}">{html.escape(nb(t))}</pre><button type="button" data-c="{i}">Copier le texte</button>'
def carte(i, p):
    t = p['texte']
    s = f'<article><img src="images/{p["img"]}.png" alt="Visuel : {html.escape(p["titre"])}" loading="lazy"><div><h2>{html.escape(p["titre"])}</h2><p class="j">{p["jour"]}</p>{bloc(f"t{i}", t)}'
    if p['tags']: s += f'<p class="n">Hashtags, pour Instagram seulement</p>{bloc(f"h{i}", p["tags"])}'
    if p.get('reponse'): s += f'<p class="n">{p["plus"]}</p>{bloc(f"r{i}", p["reponse"])}'
    return s + '</div></article>'
page = f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Posts de lancement Suplingua</title>
<meta name="claude:search" content="Kit de lancement Instagram et Facebook de Suplingua : six posts, deux stories, un message pour les groupes et des réponses en message privé. On enregistre les visuels et on copie les textes. Design orange et prune. Social media kit, content calendar.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
@font-face{{font-family:S;src:url(police.woff2) format("woff2");font-weight:400 900}}
:root{{color-scheme:light}}*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:#fff;color:#321a2e;font:400 17px/1.55 S,Arial,sans-serif}}
header,main,footer{{padding:clamp(28px,5vw,60px) max(16px,5vw,calc((100vw - 1100px)/2))}}header{{background:#ff7d1f}}footer{{background:#ffe3cc}}
h1,h2,p{{margin:0}}h1{{font-size:clamp(34px,5vw,52px);line-height:1.05;font-weight:800;letter-spacing:-.025em}}h2{{font-size:28px;line-height:1.1;font-weight:800}}header p{{margin-top:14px;max-width:60ch}}
article{{display:grid;grid-template-columns:minmax(0,340px) minmax(0,1fr);gap:24px 44px;padding:36px 0;border-bottom:2px solid #321a2e}}article:first-child{{padding-top:0}}article:last-child{{border:0;padding-bottom:0}}
img{{width:100%;height:auto;display:block;border-radius:10px}}.j{{font-weight:700;color:#b32d00;margin:6px 0 14px}}.n{{font-weight:700;margin:26px 0 8px}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;margin:0 0 14px;max-width:64ch}}
button{{min-height:46px;padding:8px 20px;border:0;border-radius:8px;background:#ff7d1f;color:#321a2e;font:700 16px S,Arial,sans-serif;cursor:pointer}}button:hover{{background:#ff9a4f}}:focus-visible{{outline:3px solid #321a2e;outline-offset:3px}}
@media(max-width:640px){{article{{grid-template-columns:minmax(0,1fr)}}}}</style></head><body>
<header><h1>Posts de lancement Suplingua</h1><p>Six posts et deux stories sur douze jours. Enregistrez l'image (appui long sur téléphone), copiez le texte, publiez.</p></header>
<main>{''.join(carte(i,p) for i,p in enumerate(P))}</main>
<footer><h2>Message pour les groupes Facebook</h2><p class="n">Demandez d'abord l'accord de l'administrateur du groupe.</p>{bloc('g',GROUPE)}
<h2 style="margin-top:48px">Réponses en message privé</h2>{''.join(f'<p class="n">{k}</p>{bloc(f"m{i}",t)}' for i,(k,t) in enumerate(REP))}</footer>
<script>document.querySelectorAll('[data-c]').forEach(b=>b.onclick=async()=>{{const e=document.getElementById(b.dataset.c);try{{await navigator.clipboard.writeText(e.textContent);b.textContent='Copié'}}catch{{getSelection().selectAllChildren(e);b.textContent='Texte sélectionné, copiez-le'}}setTimeout(()=>b.textContent='Copier le texte',2500)}})</script></body></html>'''
open('index.html', 'w').write(page)
txt = '\n\n'.join(f"=== {p['jour']} : {p['titre']} ({p['img']}.png) ===\n\n{nb(p['texte'])}" + (f"\n\n{p['tags']}" if p['tags'] else '') + (f"\n\n[{p['plus']}]\n{nb(p['reponse'])}" if p.get('reponse') else '') for p in P)
txt += '\n\n=== Groupes Facebook ===\n\n' + nb(GROUPE) + '\n\n=== Réponses en message privé ===\n\n' + '\n\n'.join(f'[{k}]\n{nb(t)}' for k,t in REP)
open('textes.txt', 'w').write(txt)
import zipfile, glob
with zipfile.ZipFile('posts-lancement-suplingua.zip', 'w') as z:
    for f in sorted(glob.glob('images/*.png')) + ['textes.txt']: z.write(f)
