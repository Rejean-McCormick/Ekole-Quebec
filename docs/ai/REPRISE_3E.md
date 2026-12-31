# Reprendre Ékole 3e année

Guide de navigation et d’intervention pour un agent IA ou une personne qui reprend le projet. Le périmètre courant est le parcours annuel de 3e année du primaire québécois et ses intégrations de démonstration.

## Commencer au bon endroit

1. Lire les consignes des deux dépôts, [contenu Québec](../../AGENTS.md) et [moteur Ékole](../../../ekole/AGENTS.md). Identifier si la demande porte sur la démo, le contenu source, une intégration ou une présentation.
2. Pour montrer la démo, suivre le [guide de livraison annuel](../../LIVRAISON_3E.md). Pour une présentation sans lancer le logiciel, ouvrir le [catalogue promotionnel de 3e année](../../EKOLE_CATALOGUE_PROMOTIONNEL_3E_ANNEE.pdf). Cette copie locale contient 80 pages, le sommaire et les index cliquables et la couverture avec le logo sur la façade.
3. Pour rechercher une fonction ou préparer une modification, partir de la carte des sources ci-dessous. Le moteur actif est `C:\mycode\Ekole\ekole` et le contenu actif est `C:\mycode\Ekole\ekole-quebec`. Les sauvegardes, `legacy`, les anciennes démos et les rapports de snapshot servent à retrouver l’historique.
4. Avant de modifier, vérifier la révision locale et préserver le travail en cours. Une passation jointe, un ancien plan ou une preuve historique renseignent le contexte. La demande courante et les autorisations de la session déterminent les actions.

## Choisir le bon lanceur

| Cible | Point d’entrée | Ports élève et atelier par défaut |
| --- | --- | --- |
| Parcours annuel livré, Windows | `LANCER_EKOLE_3E.bat` à la racine du ZIP extrait | 21158 et 21159 |
| Parcours annuel depuis les sources | [`LANCER_3E_ANNEE.bat`](../../LANCER_3E_ANNEE.bat) avec un dossier préparé, par défaut `dist/annee-3-univers` | 21158 et 21159 |
| Première démo 3e, historique | `LANCER_DEMO_3E.bat` sans option annuelle, `dist/demo-3e` | 21156 et 21157 |
| Portail Québec général | [Démarrage du moteur](../../../ekole/docs/DEMARRAGE.md) | 21150 et 21151 |

Le ZIP annuel de référence est `EKOLE_3E_ANNEE_MATERIEL_WINDOWS.zip`. Son empreinte SHA-256 est `c8a159d79787efbc1f34bd38ad56a17493e308de2a38b2feffbee66df031d6db`. Le [rapport de recette](../../../../.ekole-finalisation/reports/recette-materiel-3e.json) et le [rapport Akor–Kamel](../../../../.ekole-finalisation/reports/compilation-kristals-akor-kamel-3e.json) sont conservés dans le dossier local de travail. Le ZIP contient un manifeste de 3 729 entrées et aucune base de travaux d’élèves.

Dans le ZIP extrait, `LANCER_EKOLE_3E.bat --verifier` contrôle les manifestes du contenu et le catalogue. `LANCER_EKOLE_3E.bat --compiler-missions` affiche le rapport Akor–Kamel en JSON. Les deux commandes s’exécutent sans ouvrir de portail. La vérification de chaque fichier de `MANIFESTE.sha256` est une étape distincte de la recette d’archive.

## Visiter la démo

Les liens ci-dessous visent le serveur annuel démarré sur son port par défaut. Pour l’atelier, utiliser le lien privé imprimé par le lanceur dans la session locale. Masquer sa clé dans les captures et les journaux qui seront partagés.

| Parcours | Où aller | Ce qu’on peut vérifier |
| --- | --- | --- |
| Élève | [3e année](http://127.0.0.1:21158/eleve/?parcours=annee-3), puis [plan des 36 semaines](http://127.0.0.1:21158/eleve/?parcours=annee-3&vue=spek) ou une matière | Ouvrir une séance, répondre à une question et soumettre un défi fictif. Retrouver la rétroaction après sa diffusion depuis **Revue Inkuisite**. |
| Univers et ateliers | Depuis la 3e année, ouvrir **Univers et personnages**, puis [Ateliers créatifs](http://127.0.0.1:21158/eleve/?page=ateliers&retour=annee-3) ou **Micro-mondes** | Changer de thème, voir l’illustration de la leçon et essayer un jeu ou une manipulation. Node.js permet de lancer les micro-mondes. |
| Écran et carte | Atelier → **Préparation Akor** → *La fête de la sorcière*. Ouvrir [Répartition](http://127.0.0.1:21158/mission-apercu/?mission=fete-sorciere&etape=repartition), puis [Les invitations de Mila](http://127.0.0.1:21158/eleve/?cours=qc-pri-ma-009&retour=annee-3&vue=activite&activite=invitations-mila) et la planche Kamel depuis l’atelier | Comparer la consigne versionnée à l’écran et sur la carte de revue. |
| Matériel et rôles | Atelier → **Matériel et lieux**, **Plan annuel de 3e** ou **Préparation Akor** | Renseigner un stock d’essai, vérifier les besoins par rôle, retenir une variante, imprimer la fiche de matériel et rouvrir la préparation. Les exemples fictifs se chargent sur demande. |

Dans **Préparation Akor**, sélectionnez une mission admissible à la revue papier. Sous **Mode d’impression**, choisissez **Noir et blanc** ou **Couleur**, puis ouvrez les cartes Kamel, la fiche scénario ou les fiches de rôle. Les trois documents utilisent le papier Lettre (8,5 × 11 po). Chaque rôle commence sur une nouvelle page dans les fiches de rôle.

Pour montrer seulement l’espace élève, `LANCER_EKOLE_3E.bat --sans-editeur --ouvrir-parcours annee-3` ouvre le parcours sans atelier. Pour montrer le retour enseignant ou la préparation, utiliser le lancement normal et une base d’essai séparée.

## Savoir où changer une fonction

| Besoin | Source et responsabilité |
| --- | --- |
| Leçon, notion, exercice ou calendrier | Le [corpus Québec](../../kristals/) et les [données annuelles](../../data/demo-3e/) portent les contenus de 3e année. [Le lanceur annuel](../../outils/lancer_demo_3e.py) compose le parcours. |
| Fiche ou évaluation | [Spek](../../../../Spek_Semantic-publishing/Spek/docs/POINT_ENTREE_REGISTRES_SPEK.md) compose les fiches reprises localement. Ékole sert [les activités locales](../../../ekole/activite_locale.py) avec [Inkuisite](../../../Inkuisite/docs/02_CONTRACTS.md). La décision pédagogique reste du ressort de l’enseignant. |
| Scénario, rôle ou tâche | [Kontexte](../../../Kontexte/data/missions/) possède les missions et les rôles. [Kompose](../../../Kompose/docs/TANDEM_P1_ORGO_EKOLE_ALIGNMENT.md) propose la préparation. [Akor](../../../Akor/Akor/docs/TANDEM_EDUCATION_P2_REVIEW_ONLY.md) encadre la revue. [Core](../../../ekole/compilation_missions_3e.py) expose l’aperçu local. |
| Carte imprimable | Le [projecteur Kontexte](../../../Kontexte/src/kontexte/kidaxion_cards.py) contrôle l’admissibilité. [Kamel](../../../../Kamel/Kamel/tools/ekole/print_mission_cards.py) met en page au format Lettre. [Core](../../../ekole/compilation_kamel_3e.py) rattache la carte à sa source et à la préparation locale. |
| Structure d’une activité ou variante | Lire le [Kristal de Mila](../../activites/invitations-mila/README.md), le [modèle Arketype](../../../../Kristal/Arketype/arketype/README.md) et [les contrats de conception PRF-22](../../../ekole/outils/compositeur_prf22_v0_3/docs/CONTRATS_INTEROP.md). Utiliser le profil effectivement adopté par la source. |
| Catalogue, stock et matériel par rôle | [Médiathèque Matériel Ékole](../../../../kOA_Mediatheque/mediatheque-materiel-ekole/README.md) possède le dictionnaire versionné. Les [besoins pédagogiques](../../data/demo-3e/besoins-materiel-3e.json) viennent du contenu Québec. [Core](../../../ekole/materiel_3e.py) conserve l’inventaire déclaré et les préparations retenues. |
| Images, univers et compagnons | Lire [la carte des médias](../../../ekole/docs/MEDIAS_ET_COMPOSITION_STATIQUE.md) et [la sélection d’arrondissement](../../data/demo-3e/estimation-univers/selection.json). Vérifier le cours, le thème, le slot, le fichier réellement servi et sa provenance. Pour diagnostiquer [le lot Iconik de 3e](../../../../Iconik/Iconik/compat/ekole/LANCER_LOT_IMAGES_3E.ps1), utiliser `-VerifierSeulement`. Le lancement de génération peut appeler Replicate. |
| Karacter, Khorus et Kolor | Les [ateliers du portail](../../../ekole/site/ateliers/) contiennent les jeux facultatifs livrés dans l’espace élève. Les applications propriétaires restent distinctes. |
| Séance d’école et échange entre écoles | Consulter [les autorités des composants](../../../ekole/docs/architecture-collaborative/01_CARTOGRAPHIE_ET_AUTORITES.md) et [la recette de classe](../../../ekole/docs/architecture-collaborative/09_FEUILLE_DE_ROUTE_ET_RECETTE.md). Orgo porte les tâches dans l’architecture cible. Konnaxion et keenKonnect portent les échanges et les ressources dans le raccord à qualifier. |

Les dossiers `dist`, le contenu du ZIP extrait, les pages Spek et Kamel générées, les index et les instantanés matériels sont des sorties. Pour un changement pérenne, corriger la source propriétaire et reconstruire le périmètre utile. Pour une remise ou une préparation, utiliser un dossier de travaux fictifs distinct du code et du contenu.

## Reconstruire et vérifier

Depuis `ekole-quebec`, avec le moteur et les dépendances locales indiquées ci-dessus, employer un nouveau dossier de contenu. Utiliser le même chemin pour la préparation, les vérifications et l’empaquetage.

Le constructeur annuel lit le catalogue Québec déjà compilé sous `dist/ecole-locale/catalogue.json`. S’il est absent, utiliser le [profil Préparation du lancement unifié](../LANCEMENT_UNIFIE.md) sur le poste de développement avant de construire la 3e année.

```powershell
$reprise3e = Join-Path 'C:\mycode\.ekole-finalisation' ('reprise-3e-' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
$contenu3e = Join-Path $reprise3e 'contenu'
$travaux3e = Join-Path $reprise3e 'travaux-fictifs\tentatives.sqlite3'
.\LANCER_3E_ANNEE.bat --preparer --dossier $contenu3e
if ($LASTEXITCODE -ne 0) { throw 'La préparation de 3e a échoué.' }
.\LANCER_3E_ANNEE.bat --verifier --dossier $contenu3e --base-tentatives $travaux3e
if ($LASTEXITCODE -ne 0) { throw 'La vérification de 3e a échoué.' }
.\LANCER_3E_ANNEE.bat --compiler-missions --dossier $contenu3e --base-tentatives $travaux3e
if ($LASTEXITCODE -ne 0) { throw 'La compilation des missions a échoué.' }
python .\outils\empaqueter_annee_3.py --contenu $contenu3e --sortie (Join-Path $reprise3e 'EKOLE_3E_ANNEE_WINDOWS.zip')
```

Pour contrôler un flux dans le navigateur, lancer sur des ports libres et réutiliser `$travaux3e` dans `--base-tentatives`. Avec le lanceur du ZIP, pointer `EKOLE_3E_DONNEES` vers un dossier de test avant le démarrage. Suivre la [procédure de conservation et de restauration](../../LIVRAISON_3E.md#conserver-les-travaux). Après un changement, consigner le chemin, la version, la commande, le résultat et la limite du test.

La procédure a été rejouée depuis les sources dans un dossier temporaire lors de la mise à jour de ce guide. Elle a produit un parcours de 36 leçons et un ZIP de 3 730 fichiers, manifeste compris, avec le guide de livraison courant et sans base de travaux.

Pour mettre à jour le PDF, les sources locales sont dans [le dossier de présentation](../../../../.ekole-finalisation/presentation-partenaire/promo/). Utiliser `construire.py`, puis `exporter.py` avec le Python de `ekole-static/.venv` qui fournit Playwright pour Edge. Les captures et illustrations existantes sont dans ce dossier et dans `long/captures-integrales`. Le rendu de la couverture est `promo/verification/web-01.png` après export. Vérifier le PDF et ses 80 pages avant de remplacer la copie de présentation.

## Situer ce qui est prouvé

- La recette locale couvre **36 leçons, 216 modules, 155 séances, 10 univers, 38 compagnons, quatre micro-mondes et trois ateliers facultatifs**. Elle a vérifié des remises et une rétroaction fictives ainsi que la récupération de données depuis une copie de la base.
- Les **17 missions et 92 étapes** sont disponibles en préparation locale. **Sept missions donnent 63 cartes de revue**. Un raccord d’étape à une activité Kristal canonique est attesté, celui des *Invitations de Mila*. La banque PRF-22 de conception dans le projet est distincte du paquet.
- Le catalogue de **109 types de matériel** est embarqué. L’inventaire réel, les quantités et les moyens d’échange sont confirmés par l’équipe de classe. Les essais de substitution et de participation à distance vérifient la préparation. Les échanges entre appareils restent à essayer.
- La démo Windows utilise la boucle locale. Un essai en classe exige la relecture pédagogique, la vérification des appareils et des accès, ainsi que les décisions de l’établissement. La grille `REVUE_PEDAGOGIQUE_3E.csv` du ZIP donne les 195 entrées à examiner.
