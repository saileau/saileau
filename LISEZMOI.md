# Site Saileau : mode d'emploi

Site vitrine en HTML pur : pas de JavaScript, pas de compte, pas de panier, pas de base de données, pas de cookie. Rien ne se modifie depuis le site. À chaque changement on régénère toutes les pages et on remplace tout.

En ligne : https://saileau.github.io/saileau/ (GitHub Pages, branche `main`, racine).

## Le style

C'est le style d'origine du site, voulu par Philémon. Ne pas le changer sans qu'il le demande.

* Fond bleu marine (`#07111F`, `#0E1E30`, `#152840`), bleu lagon `#3DBDCC`, laiton pour l'accastillage, texte crème `#EDE9E0`.
* Titres en Cormorant Garamond avec un mot en italique bleu lagon (écrit `*mot*` dans les titres), texte en Outfit. Les polices sont servies par le site (`polices.py` les prépare).
* Cartes arrondies avec la photo sur fond clair, boutons en pilule, petits titres en capitales espacées.
* Tout est dans `assets/style.css`.

## Les deux branches

* `main` : le site publié, et rien d'autre. C'est la copie exacte du dossier `public` produit par `build.py`. On n'y touche jamais à la main.
* `source` : ce dossier. Textes, données, photos et générateur.

## Mettre à jour le site

1. Récupérer la branche `source` dans un dossier nommé `src`.
2. Modifier les données ou les textes (voir plus bas).
3. Lancer `python3 build.py`. Le site complet est écrit dans `../public`. Le script s'arrête tout seul si un lien est cassé, si une image manque, ou si un texte contient un tiret long ou un mot interdit.
4. Regarder les pages changées en 1440 px et en 390 px de large.
5. Publier : remplacer tout le contenu de `main` par celui de `public`, puis enregistrer `source`.

       git clone -b main https://github.com/saileau/saileau.git ../main
       cd ../main && git rm -rq . && cp -a ../public/. . && git add -A && git commit -m "Ce qui change" && git push origin main
       cd ../src && git add -A && git commit -m "Ce qui change" && git push origin source

6. Vérifier en ligne après une ou deux minutes : les fichiers servis doivent être identiques à ceux de `public`.
7. Si les conditions de vente ou la rétractation ont changé, lancer `python3 pdf_conditions.py`. Le PDF obtenu est à joindre à chaque confirmation de commande.

Outils : Python 3, Pillow, fontTools. Pour retoucher les photos : opencv-python, numpy, onnxruntime et le modèle ISNet (adresse dans `photos.py`). Pour le PDF : playwright et Chrome.

## Ajouter ou modifier un produit

Tout est dans `data/produits.json`. L'ordre du fichier est l'ordre d'affichage.

* `slug` : fin de l'adresse de la page, avec les mots que les gens cherchent. Ne plus jamais le changer après publication, sinon les liens déjà envoyés sont perdus. S'il faut le changer, ajouter une redirection (liste `renvoi` à la fin de `build.py`).
* `ref` : référence du produit, à reporter sur l'étiquette ou l'emballage.
* `groupe` : `catamaran`, `wing-foil`, `accessoires` ou `accastillage`.
* `origine` : `saileau` si la pièce est conçue et produite à Toulon, `import` si elle est achetée pour être revendue. Pour un import, ajouter `fabricant` (nom, adresse postale, e-mail).
* `nom` (titre de la fiche), `tuile` (nom court), `titre` (titre Google, 60 caractères au plus), `meta` (description Google, 155 caractères au plus).
* `prix` (nombre), `unite` (l'unité, la paire, le lot de 4).
* `accroche` (une phrase), `court` (version courte pour la carte, si l'accroche dépasse trois lignes), `texte` (paragraphes), `specs` (caractéristiques), `choix` (ce que le client doit préciser), `securite` (consignes de montage).
* `photos` : liste de `[nom de la vue, description de l'image]`.
* `guide` : nom d'un conseil lié, ou `null`.
* `video` : `null`, ou `{"id":"identifiant YouTube","titre":"Monter la cale"}`. L'image vient de la première photo. Le clic ouvre YouTube, rien n'est chargé avant.

Informations à demander pour un nouveau produit : nom, à quoi il sert, compatibilité, matière, dimensions, vendu à l'unité ou par lot, prix, origine, consignes de montage, photos.

## Photos

* `photos/` : originaux.
* `pieces/<slug>.webp` : la pièce détourée, posée sur le fond clair des cartes et des fiches. Réglages par pièce dans `photos.py` (rotation, zone à garder, ombre).
* `vues/<nom>.webp` : photos de la fiche, redressées et recadrées. Réglages dans `cadrages.py`.
* `TAILLE` dans `build.py` règle la taille apparente de chaque pièce.
* Toujours vérifier l'orientation : plusieurs photos de téléphone étaient couchées à 90°.
* Photos de voile : sources `photos/voile-*.jpg`, utilisées sur l'accueil (bandeau « Sur l'eau »), les pages catamaran et wing foil, à propos et le conseil sur le rake.
* Réalisations : sources `photos/realisation-*.jpg`, tirées des publications Instagram de Saileau, dessins et textes retirés. Liste dans `realisations()` de `build.py`.
* Uniquement des photos prises par Philémon, ou avec un accord écrit. Pour les photos de voile signées, Philémon a indiqué le 27/12/2026 avoir l'accord des photographes, sans obligation de citer leur nom. Ne jamais effacer ni couper une signature.

## Ce qui se remplit dans data/site.json

Un champ vide n'apparaît pas sur le site. Dès qu'il est rempli, il s'affiche partout où il faut.

* `vente` : `false` tant que Saileau ne vend pas. Les boutons sont alors « Me contacter » et « Plus d'infos », et la page `contact/` explique comment poser une question (`pages/contact.html`). Passer à `true` le jour de l'ouverture des ventes : les boutons redeviennent « Commander », avec le message de commande et les étapes (`pages/commander.html`). Avant de passer à `true`, il faut le médiateur et le numéro emballages.
* `mediateur` : nom, adresse et site du médiateur de la consommation (mentions légales et CGV). Obligatoire pour vendre à des particuliers.
* `idu_emballages` : numéro délivré par l'éco organisme des emballages (mentions légales).
* `youtube`, `facebook`, `linkedin`, `tiktok` : liens en bas de page et sur la page `contact/`.
* `url` et `base` : à changer si le site passe sur un nom de domaine (`https://www.saileau.fr` et `/`).
* `hebergeur` : à changer si on quitte GitHub.

Si un texte légal change, mettre à jour `maj_legale` (date AAAA-MM-JJ) dans `data/site.json`.

## Textes

* `pages/*.html` : pages fixes. `conseils/*.html` : articles, déclarés dans `GUIDES` dans `build.py`.
* Écrire « produire » ou « fabriquer », jamais le mot interdit par le contrôle. Pas de tiret long. Phrases courtes, raisons techniques, pas de promesse impossible à prouver.
* Ne pas dire qu'une pièce importée est faite à Toulon. Ne pas donner de charge de travail sans l'avoir mesurée.
* Une marque citée sert seulement à indiquer une compatibilité ou une réalisation.

## Règles légales à garder

* Prix, unité, matière, compatibilité et référence sur chaque fiche.
* Fabricant avec adresse postale et e-mail sur chaque fiche (règlement UE 2023/988 sur la sécurité des produits).
* Notice européenne de garantie légale non modifiée, page `garantie-legale/` (règlement d'exécution UE 2025/1960).
* Bouton « Renoncer au contrat ici » et modèle de formulaire, page `retractation/`.
* Encadré de l'article D.211-2 du Code de la consommation recopié mot pour mot dans les CGV.
* Aucun outil de mesure, cookie, police ou vidéo chargés depuis un autre site : sinon il faut un bandeau de consentement et mettre à jour la page données personnelles.
