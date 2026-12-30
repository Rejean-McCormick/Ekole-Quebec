# Ékole · Parcours annuel de 3e année

## Ouvrir le parcours

Dans le dossier extrait de l’archive Windows, ouvrir `LANCER_EKOLE_3E.bat`. Python 3.10 ou plus récent doit être installé. Node.js permet d’utiliser les micro-mondes. La bibliothèque, les fiches Spek et les exercices Inkuisite utilisent le serveur Python local. Les ports par défaut sont 21158 pour l’élève et 21159 pour l’atelier enseignant.

- [Espace apprenant](http://127.0.0.1:21158/eleve/?parcours=annee-3) · Ouvrir **Plan des 36 semaines** ou choisir une matière et ouvrir l’onglet **Séances**.
- **Univers et personnages** · Depuis le bandeau de 3e année, ouvrir cette section pour changer de thème ou choisir un compagnon. Les dix univers ont des fiches Spek et un défi de partage. Jardinage, Jazz, Cuisine et Grenier disposent aussi de missions par rôle. Le choix de l’élève s’applique dans son onglet.
- **Illustrations des cours** · Les visuels déjà publiés dans l’univers choisi s’affichent en priorité. Si une illustration manque, Ékole reprend un visuel publié du même cours.
- **Ateliers créatifs** · Depuis la navigation de l’espace apprenant, ouvrir Karacter pour inventer un personnage, Khorus pour jouer avec les pauses et le rythme, ou Kolor pour composer une palette. Ces trois jeux facultatifs fonctionnent sur le serveur local. Les choix restent dans la page.
- **Atelier enseignant** · Utiliser le lien d’ouverture fourni par le lanceur. L’onglet **Plan annuel de 3e** donne le matériel, les scripts à lire, les questions et les corrigés. **Revue Inkuisite** permet de donner un retour sur un défi remis par l’élève. Dans **Préparation Akor**, choisir une mission Kontexte et éventuellement un cours de 3e. Kompose prépare les étapes et Akor fournit les points à relire pour adapter la mission au groupe.
- **Missions démo** et **Micro-mondes** · Les activités locales sont accessibles depuis le menu. Une séance Orgo institutionnelle dépend d’une instance Orgo configurée par l’établissement.

Ce parcours contient 36 leçons, 155 séances sur 36 semaines et leur matériel. L’enseignant peut adapter le calendrier et les reprises à sa classe. Les ressources de français se fondent sur le programme québécois 2026–2027. Pour la rentrée 2027–2028, mettre à jour la correspondance avec le programme de français actualisé. Une revue pédagogique reste à consigner pour les leçons et les activités qui seront diffusées en classe.

## Préparer une mission à l’écran ou sur papier

Dans **Préparation Akor**, le rapport Akor–Kamel couvre 17 missions et 92 étapes. Sept missions ont une planche imprimable, soit 63 cartes à relire. Dix missions restent sans planche. Le raccord à l’activité Kristal canonique est attesté pour l’étape de répartition de Mila. Le dossier PRF-22 de l’exemple sert à la revue de conception. Chaque plan de mission garde la référence et la version de ses sources.

- **Aperçu Akor** présente les étapes de la mission dans le navigateur. L’étape *Répartition* de *La fête de la sorcière* ouvre **Les invitations de Mila**, qui utilise la pratique Inkuisite déjà livrée. L’aperçu de mission reste une simulation locale.
- **Cartes Kamel** ouvre la planche imprimable de revue au format Lettre lorsqu’une mission remplit les conditions du projecteur Kontexte. La planche peut être imprimée ou enregistrée en PDF depuis le navigateur. Son manifeste associé relie les numéros de carte aux étapes et à la révision de l’activité utilisée.
- `LANCER_EKOLE_3E.bat --compiler-missions` émet le même rapport en JSON, sans démarrer de serveur. Pour rouvrir le rapport après une modification des sources locales, relancer le compilateur ou le serveur.

Valider la mission et les consignes avant de distribuer une planche. Les deux serveurs de la démo Windows écoutent sur `127.0.0.1`, accessible depuis le poste qui lance Ékole. L’essai sur plusieurs appareils requiert une configuration réseau distincte, validée avec l’établissement.

## Préparer le matériel de 3e année

Dans l’atelier enseignant, **Matériel et lieux** ouvre l’inventaire de démonstration pour la classe, le domicile et l’hôpital. Confirmer les quantités réellement disponibles pour le lieu et le créneau, puis indiquer les moyens d’échange utilisables. Les valeurs de départ servent à la démonstration.

- Pour une séance, choisir le lieu et le groupe. Dans **Préparation Akor**, choisir un lieu pour chaque rôle de la mission. Le plan montre les besoins, les équivalences disponibles, les articles à préparer et les quantités à confirmer.
- Après avoir relu, retenir la préparation pour l’espace élève. Imprimer la fiche de matériel depuis l’atelier. Pour les missions admissibles à l’impression Kamel, la planche de revue reprend aussi le matériel par rôle et les indications de passage à un partenaire.
- Préparer la transmission d’une contribution avec les moyens déclarés. Si un échange requis reste sans moyen confirmé, le plan le signale pour que l’enseignant puisse l’organiser ou garder le critère de collaboration à observer plus tard.

Le paquet embarque un instantané des 109 types de matériel du catalogue de l’instance **Médiathèque Matériel Ékole**. Les fiches utilisent cet instantané sur le poste qui lance Ékole. L’inventaire et les choix retenus sont conservés dans la base de travaux locale. Pour utiliser la préparation dans une école, la personne responsable confirme l’inventaire, les conditions d’accès et le créneau.

## Revue pédagogique et essai en établissement

- Ouvrir `REVUE_PEDAGOGIQUE_3E.csv` dans Excel ou un tableur. La grille réunit les 36 leçons, les 155 séances et les quatre bilans. Vérifier les repères indiqués à l’aide des documents du programme et préciser la référence applicable à la 3e année ou au groupe visé.
- Relire les activités et les corrigés dans l’atelier. Vérifier que les indications permettent de passer de la pratique guidée à l’autonomie et que le temps prévu convient au groupe. Pour les bilans, l’oral, les arts et l’éducation physique, recueillir une production ou une observation selon le critère proposé. Consigner les ajustements, la décision, le nom de la personne responsable et la date dans la grille.
- Sur un poste de l’établissement, utiliser un compte enseignant ordinaire pour extraire et lancer le paquet. Faire une remise fictive en espace apprenant, publier un retour depuis l’atelier, puis vérifier qu’il revient à l’élève après une sauvegarde et une restauration. Si les micro-mondes sont prévus, en ouvrir un depuis le menu avec Node.js installé.

Remettre l’archive à la personne qui présente ou enseigne. Elle contient les corrigés nécessaires à l’atelier. Pour une démonstration en classe, afficher l’espace apprenant.

## Conserver les travaux

Le paquet Windows conserve les tentatives et les décisions locales dans `%LOCALAPPDATA%\Ekole\3e-annee`. Arrêter le serveur avant de copier ce dossier en sauvegarde. Pour tester la restauration, copier la sauvegarde dans un dossier distinct du moteur et du contenu. Définir `$env:EKOLE_3E_DONNEES` vers cette copie dans PowerShell avant de relancer. La recette a relu une tentative, son retour et une préparation à partir d’une copie de la base. La reprise d’une tentative depuis un autre navigateur exige de retrouver son identifiant.

Pour mettre à jour, arrêter le serveur, extraire la nouvelle version dans un autre dossier et conserver le dossier de données. Les variables `EKOLE_3E_PORT` et `EKOLE_3E_PORT_ATELIER` règlent les ports locaux.

`LANCER_EKOLE_3E.bat --verifier` contrôle le corpus et le catalogue sans ouvrir de serveur. L’archive contient un manifeste SHA-256 et démarre sans catalogue Québec général ni dépôts de développement voisins.

## Reconstruction depuis le dépôt source

Dans le dépôt de développement `ekole-quebec`, le guide `docs/ai/REPRISE_3E.md` donne la marche à suivre pour compiler puis vérifier et empaqueter un nouveau dossier isolé. Les outils de construction se trouvent dans le dépôt de développement.
