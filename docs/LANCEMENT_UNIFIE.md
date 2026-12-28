# Lancement local unifié — Ékole Québec

Choisir le profil : le même moteur et le même pack sont utilisés dans tous les cas. Aucune publication pédagogique ou distante n'est déclenchée par ces commandes.

## Windows / PowerShell 7

Depuis ce dépôt, avec Python 3.10+ :

```powershell
pwsh -File ./LANCER_EKOLE.ps1 -Profil Preparation
pwsh -File ./LANCER_EKOLE.ps1 -Profil Enseignant
pwsh -File ./LANCER_EKOLE.ps1 -Profil Eleve
pwsh -File ./LANCER_EKOLE.ps1 -Profil Simple
```

| Profil | Effet |
|---|---|
| Préparation | Construit seulement si nécessaire et vérifie le catalogue; ne démarre aucun serveur. |
| Enseignant | Vérifie/réutilise le catalogue ou le reconstruit si nécessaire. Active explicitement l'édition locale et ouvre les deux espaces. |
| Élève | Réutilise un catalogue valide et à jour; ouvre l'espace élève seul, sans éditeur. Si absent ou obsolète, refuse et demande Préparation. Les tentatives peuvent être enregistrées localement : « lecture seule » concerne l'édition du contenu. |
| Simple | Compatibilité historique : portail avec le pack seul, sans catalogue cumulatif. Édition uniquement si `-Edition` explicitement fourni. |

Options :

- `-Rebuild` : construction explicite du catalogue (même s'il est déjà à jour), sans effacer la base de revue/tentatives. Disponible aussi avec Élève, comme décision explicite de l'opérateur.
- `-VerifierSeulement` : vérifie un catalogue existant sans construire ni ouvrir de serveur, ou vérifie le manifeste en profil Simple. Incompatible avec `-Rebuild`.
- `-SansOuvrir` : serveur sans ouverture automatique du navigateur.
- `-Port 21150 -PortEditeur 21151` : ports par défaut du Québec, distincts de Pastorale.

Les fichiers historiques `LANCER_EKOLE_QUEBEC.bat` et `LANCER.bat` choisissent désormais Élève; `LANCER_ATELIER.bat` et `LANCER_EKOLE_CUMULATIF.cmd` choisissent Enseignant. Pour l'ancien lancement sans catalogue, utiliser `LANCER_EKOLE_QUEBEC.bat --profil simple` (ajouter `--edition` uniquement si voulu).

## Python (portable)

```sh
python3 outils/lancer_ecole.py --profil preparation
python3 outils/lancer_ecole.py --profil enseignant --sans-ouvrir
python3 outils/lancer_ecole.py --profil eleve
python3 outils/lancer_ecole.py --profil simple --edition
python3 outils/lancer_ecole.py --profil preparation --rebuild
python3 outils/lancer_ecole.py --profil eleve --verifier-seulement
```

Sous Windows, remplacer `python3` par `py -3` si nécessaire. Le lanceur Shell `lancer-ekole-quebec.sh` choisit Élève; `lancer-ekole-cumulatif.sh` choisit Enseignant et accepte les options Python.

## Dépendances locales et cache

Le lanceur retrouve les dépôts frères existants (`ekole`/ `Ekole`, `Kontexte`, `Inkuisite`, `Spek`). Les chemins explicites `EKOLE_MOTEUR`, `EKOLE_KONTEXTE`, `EKOLE_INKUISITE`, `EKOLE_SPEK` priment. Pour une carte Konstellation-Light, pointer `EKOLE_KONSTELLATION_LIGHT` vers un checkout compatible et disposer de Node. L'absence facultative de Light n'empêche pas les autres projections.

Le constructeur propriétaire `outils/construire_ecole.py` produit une version sous `dist/ecole-locale/versions/`, après validation du moteur. Le lanceur vérifie les empreintes du catalogue et des fichiers compilés, les entrées de construction (les sources pertinentes du pack et des dépendances) et réexécute le vérificateur propriétaire. Si une vérification échoue, il ne réutilise pas silencieusement l'ancienne projection. L'index `cache-sources.json` est local, remplaçable uniquement après compilation/vérification réussie; les versions antérieures et `tentatives.sqlite3` restent intactes. Un changement de source durant la construction oblige à relancer.

La compilation ne publie ni leçons candidates, ni corrigés, ni univers ouverts. Dans l'atelier enseignant, sélectionner les univers, relire les leçons structurées et les banques, et autoriser la diffusion voulue. Les médias approuvés et les décisions de revue sont lus par les circuits existants; ce cache de build ne les révoque ni ne les approuve.

Cette procédure ne constitue pas une qualification de release ni une homologation pédagogique.
