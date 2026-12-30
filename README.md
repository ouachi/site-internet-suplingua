# site-internet-suplingua

Site de SupLingua, centre de formation en français et en anglais.

| Dossier | Contenu |
| --- | --- |
| `src/`, `build.py` | Pages, styles et script du site ; offres et navigation dans `build.py` |
| `automatisation/` | Script Google Sheets des emails de fin de formation et des relances |
| `reseaux/` | Posts actuels : `pro.js` et `textes-pro.txt` (le reste : ancienne version) |

## Générer le site

```
python3 build.py
```

Le site à héberger est créé dans `site/`, l'aperçu en une page dans `apercu/`. Ces dossiers ne sont pas enregistrés dans Git.
`build.py` a besoin de Pillow (`pip install pillow`) : il prépare des photos plus légères pour les téléphones.
Mise en ligne, formulaires et paiement Stripe : voir `LISEZMOI.txt`.

## Générer les visuels des posts

```
cd reseaux
mkdir -p images
node rendre.js
python3 page.py
```

`rendre.js` a besoin de Node et de Playwright.

## Clés et mots de passe

Ne mettez jamais de clé secrète (`sk_...`) ni de mot de passe dans ce dépôt. Les liens de paiement Stripe sont publics et peuvent y figurer.

## Langues et accessibilité

Le site existe en français (racine) et en anglais (`en/`). Chaque texte est écrit une seule fois dans `src/`, sous la forme `[[français||english]]`. Les textes affichés par le script sont dans `TEXTES`, au début de `src/site.js`.
Pour ajouter une langue, complétez `LANGUES` et les pages dans `build.py`, chaque `[[...]]` et `TEXTES`. La génération s'arrête si une traduction manque.

Le site vise le niveau AA des WCAG 2.2. À conserver lors des modifications : une étiquette par champ, un contraste suffisant, l'utilisation au clavier et la page `accessibilite.html` à jour.

## Couleurs

| Couleur | Code | Usage |
| --- | --- | --- |
| Blanc | `#ffffff` | Fond principal |
| Bleu profond | `#17457a` | Titres, structure, pied de page |
| Orange | `#ff834f` | Boutons d'action et repères |
| Bleu nuit | `#0f2747` | Textes, y compris sur fond orange |
| Bleu très clair | `#eaf1f9` | Fonds de section |

La palette se règle sur la ligne `:root` de `src/style.css` : tout le site et le logo suivent.
N'écrivez pas en blanc sur l'orange : le contraste est insuffisant.

## WhatsApp

Le numéro figure à deux endroits : `WHATSAPP` dans `build.py` (boutons) et dans `src/site.js` (envoi des formulaires).

## Niveaux de français et démarches

Les règles affichées (accueil, `src/francais.html`, `src/demarches.html`, contact, `src/site.js`) ont été vérifiées le 29 décembre 2026 :

- titres de séjour : https://www.service-public.gouv.fr/particuliers/vosdroits/F34501
- nationalité : https://www.service-public.gouv.fr/particuliers/vosdroits/F11926
- examen civique : https://formation-civique.interieur.gouv.fr/

Relisez ces fiches régulièrement et changez la date affichée dans `src/demarches.html` après chaque vérification.

## Référencement

- Adresse principale : `https://suplingua.com`. `src/htaccess.txt` devient `site/.htaccess` : redirections 301 (www, http, index.html), cache et compression.
- `build.py` écrit pour chaque page le titre, la description, robots, canonical, hreflang et les données schema.org, ainsi que `sitemap.xml` et `robots.txt`.
- Pages de langue : `src/francais.html` et `src/anglais.html`. Dialogues : `SCENES`. Téléphone animé : `TEL`, dans `build.py`.
- Photos : `{{photo:nom|[[texte alternatif||alt text]]|1 si en haut de page|classe}}`.

## Images

Le logo est `src/logo.svg`, les photos et pictogrammes sont dans `src/images/`.

## Pages pour les réseaux sociaux

Les pages de `LANDING` (dans `build.py`) ne figurent ni dans le menu ni dans Google. Lien à partager : `https://suplingua.com/carte-resident/?source=instagram`. La valeur de `source` est reprise dans l'email reçu.
