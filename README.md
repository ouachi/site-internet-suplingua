# site-internet-suplingua

Site de Suplingua, centre de formation en français et en anglais.

| Dossier | Contenu |
| --- | --- |
| `src/`, `build.py` | Pages, styles et script du site ; offres et navigation dans `build.py` |
| `automatisation/` | Script Google Sheets des emails de fin de formation et des relances |
| `reseaux/` | Textes et visuels des posts de lancement |

## Générer le site

```
python3 build.py
```

Le site à héberger est créé dans `site/`, l'aperçu en une page dans `apercu/`. Ces dossiers ne sont pas enregistrés dans Git.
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
| Orange | `#ff7d1f` | Boutons d'action et repères |
| Bleu nuit | `#0f2747` | Textes, y compris sur fond orange |
| Bleu très clair | `#eaf1f9` | Fonds de section |

La palette se règle sur la ligne `:root` de `src/style.css` : tout le site et le logo suivent.
N'écrivez pas en blanc sur l'orange : le contraste est insuffisant.

## WhatsApp

Le numéro figure à deux endroits : `WHATSAPP` dans `build.py` (boutons) et dans `src/site.js` (envoi des formulaires).
