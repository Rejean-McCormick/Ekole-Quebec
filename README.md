<!-- koa-multilingual-v6-20261129:begin -->
> **Référence de développement multilingue :** [Architecture multilingue du dépôt](docs/MULTILINGUE_ARCHITECTURE.md). Elle décrit le fonctionnement cible achevé et prévaut sur les anciennes orientations linguistiques. Les [adaptations et vérifications du code](docs/CODE_A_METTRE_A_JOUR_MULTILINGUE.md) sont suivies séparément. Les états de version, preuves historiques, verrous et contrats d’exécution propriétaires restent inchangés.
<!-- koa-multilingual-v6-20261129:end -->

# Ekole Québec — dépôt de contenu optimisé

Paquet indépendant pour le moteur voisin `ekole/` : **202 cours et six parcours**, avec sources Kristal, publications élève et catalogue visuel. Le corpus reste candidat à révision; aucune validation scolaire officielle n’est ajoutée par ce nettoyage.

[Explorer le catalogue en ligne d’Ekole Québec](https://ekole-quebec.uckk.org/) · 202 cours répartis en six parcours.

## Parcours annuel de 3e année

- [Guide de livraison Windows](LIVRAISON_3E.md) · Démo, matériel, sauvegarde et revue pédagogique.
- [Reprise par un agent IA](docs/ai/REPRISE_3E.md) · Navigation, intégrations, sources, vérification et reconstruction.
- [Catalogue promotionnel de 3e année](EKOLE_CATALOGUE_PROMOTIONNEL_3E_ANNEE.pdf) · Présentation de 80 pages destinée aux écoles partenaires.

## Démarrer

Placer ce dépôt à côté des versions alignées de `ekole`, `Kontexte`, `Inkuisite`, `Spek` et des autres outils utilisés par la fonction choisie. Les outils de base nécessitent Python 3.10+; le découpeur voisin utilise Pillow.

Utiliser [le lancement unifié Québec](docs/LANCEMENT_UNIFIE.md) :

```powershell
pwsh -File ./LANCER_EKOLE.ps1 -Profil Preparation
pwsh -File ./LANCER_EKOLE.ps1 -Profil Enseignant
pwsh -File ./LANCER_EKOLE.ps1 -Profil Eleve
```

Le profil Préparation compile et vérifie; Enseignant réutilise la compilation et ouvre l'atelier en édition locale; Élève utilise seulement un catalogue valide et à jour, sans éditeur. Pour l'ancien portail sans compilation, choisir explicitement le profil Simple. Aucune auto-publication des cours candidats.

## Ce qui reste versionné

- `pack.json`, `cours/`, `kristals/`, `publications/` : contenu, sources et publications existantes, conservés sans modification pédagogique.
- `personnages/catalogue.json` : catalogue de personnages au format `ekole.personnages/4`. Le parcours de 3e année présente 38 compagnons illustrés et dispose de 304 illustrations de rôles dans sa recette de livraison.
- `visuels/` et les manifestes `experience/RESSOURCES_VISUELLES.json` : système d’images de cours inchangé.
- Images originales utiles et images finales : mêmes chemins, stockage **Git LFS**.
- `historique/` : uniquement les 202 cours d’origine nécessaires au contrôle d’intégrité et les deux sources Spek encore utilisées par B2.
- `outils/vendor/kristal-local/3.2.3/` : une copie exacte de l’outil partagé et de ses modèles. Les 205 commandes locales `tools/kristal.py` restent utilisables; la variante différente du modèle d’organisation humaine reste autonome.

Le reste des archives historiques, les pilotes d’origine, les anciens rapports racine `livraison/` et les index du snapshot sont conservés dans l’archive séparée livrée avec ce dépôt. Ils ne sont pas nécessaires au démarrage actuel.

## Outils Kristal

Les commandes locales gardent leur syntaxe. Les chemins désignant un Kristal restent explicites, comme auparavant :

```sh
python kristals/qc-pri-fr-002/tools/kristal.py inspect kristals/qc-pri-fr-002 --compact
python kristals/qc-pri-fr-002/tools/kristal.py check kristals/qc-pri-fr-002
python kristals/qc-pri-fr-002/tools/kristal.py pack kristals/qc-pri-fr-002 --output ../exports/qc-pri-fr-002.zip
```

`pack` réintègre l’outil complet et les modèles : le ZIP obtenu reste autonome hors du dépôt. Copier manuellement un dossier Kristal muni d’un point d’entrée partagé exige aussi ces dépendances; utiliser `pack` pour l’export autonome. `init` et `migrate-v10` conservent le comportement de l’outil d’origine et peuvent réinstaller un outil complet dans leur cible. Le nettoyage n’a exécuté aucune migration ni aucun build canonique.

## Git et médias

Lire `docs/STOCKAGE_ET_NOUVEAU_DEPOT.md` avant le premier commit. `.gitattributes` configure LFS; `.gitignore` n’exclut pas les images finales, les contenus ni les approbations. Les contenus conservent leurs octets sous Windows pour préserver les empreintes.

```sh
python tools/verifier_optimisation.py
python tools/verifier_personnages.py
python -m unittest discover -s tests
```

Le second contrôle exige les dépôts alignés voisins. Le premier contrôle et les tests d’optimisation fonctionnent sans moteur frère.

## Historique · Compagnons-rôles visuels V2 (novembre 2026)

La V2 a organisé **38 compagnons-rôles et huit poses**. Les portraits neutres sont partagés avec les cartes de rôle. Le workflow Atelier Images prévoit la revue du portrait maître avant de générer les autres poses. Voir [la documentation du catalogue de personnages](personnages/README.md).
