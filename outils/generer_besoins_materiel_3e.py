"""Projette le matériel des sources de 3e sans modifier leur contenu."""

import argparse
import json
from pathlib import Path
import re
from unicodedata import normalize

from parcours_annuel_3e import WINDOWS, activity_id, load_sessions


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/demo-3e'
CATALOGUE = ROOT.parent.parent / (
    'kOA_Mediatheque/mediatheque-materiel-ekole/catalogue/catalogue-materiel-3e.json'
)
MISSIONS = ROOT.parent / 'Kontexte/data'

NUMBER_WORDS = dict(zip(
    ('une', 'un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'dix', 'douze',
     'two', 'three'),
    (1, 1, 2, 3, 4, 5, 6, 10, 12, 2, 3),
))
LEADING_NUMBER = re.compile(r'^([1-9]\d*|' + '|'.join(NUMBER_WORDS) + r')\s+')

# Tables d'alias et de substitutions éditables. "|" signifie OU et "+"
# signifie ET. "@n" conserve une quantité explicitement annoncée.
CHOICES = {
    "6 jetons verts et 2 bleus de même taille": "jeton-vert@6+jeton-bleu@2",
    "Aides : lecture à deux, images, étiquettes ou répertoire": "lecture-en-pair|fiche-activite|carte-activite|repertoire-mots",
    "Ardoise ou papier": "ardoise|papier",
    "Assise stable si nécessaire": "assise-stable",
    "balance de cuisine ou relevés écrits": "balance-cuisine|releve-fourni",
    "Balle souple légère ou boule de papier": "balle-souple@1|papier@1",
    "Bande de papier et règle": "papier+regle",
    "Carnet ou traitement de texte": "cahier-carnet|appareil-numerique+traitement-texte",
    "carte simplifiée fournie ou dessin": "carte-geographique|papier+crayon",
    "Carton vert et carton rouge": "carton-vert@1+carton-rouge@1",
    "Carton ondulé nettoyé et préparé par l’adulte": "carton-ondule+adulte",
    "Crayon, sac, carte et pot ou dessins équivalents": "crayon+sac+carte-activite+pot|schema-dessin",
    "Crayons ou cartes de classement": "crayon|carte-activite",
    "Crayons ou feutres non toxiques": "crayon|feutre",
    "Deux textes et carnet de la séance d’appréciation": "texte-activite@2+cahier-carnet",
    "Deux cibles larges en ruban": "ruban-adhesif",
    "Deux espaces de mouvement choisis avec un adulte": "espace-degage@2+adulte",
    "deux pots préparés par l’adulte": "pot@2+adulte",
    "deux pots identiques avec pousses de haricot ou relevés fournis": "pot@2+pousse-haricot|releve-fourni",
    "deux verres d’eau préparés par l’adulte": "verre@2+eau+adulte",
    "deux verres avec l’adulte": "verre@2+adulte",
    "Dictionnaire ou répertoire": "dictionnaire|repertoire-mots",
    "Étiquettes et alphabet de référence": "carte-activite+fiche-activite",
    "Étiquettes S, P et C": "carte-activite",
    "eau froide et glaçons": "eau+glacon",
    "Feuille ou carte": "papier|carte-activite",
    "Feuille ou carton": "papier|carton",
    "Fiche et croquis à dessiner": "fiche-activite+papier+crayon",
    "jetons rouges et verts": "jeton-rouge+jeton-vert",
    "Lecteur adulte ou partenaire": "adulte|lecture-en-pair",
    "Lecteur adulte ou partenaire pour la mise en voix": "adulte|lecture-en-pair",
    "matériel de base dix ou dessins": "materiel-base-dix|schema-dessin",
    "micro-monde division ou dessin": "appareil-numerique+micro-monde-ekole|papier+crayon",
    "Objets de table ou pictogrammes": "objet-activite|pictogrammes",
    "Objets fictifs ou de classe": "schema-dessin|objet-activite",
    "Paper and pencils": "papier+crayon",
    "Paper or word processor": "papier+crayon|appareil-numerique+traitement-texte",
    "Papier de deux tons": "papier-couleur@2",
    "Papier et crayon": "papier+crayon",
    "Pencil or highlighter": "crayon|surligneur",
    "Repères en papier ou cônes souples": "papier|cone",
    "Répertoire personnel ou dictionnaire": "repertoire-mots|dictionnaire",
    "Scène fictive à lire par l’adulte": "texte-activite+adulte",
    "simulateur Ékole ou papier": "appareil-numerique+micro-monde-ekole|papier+crayon",
    "Sol ou table stable": "espace-degage|table-stable",
    "Table ou petites percussions à volume doux": "table-stable|instrument-doux",
    "Texte à l’écran ou sur papier": "texte-activite+appareil-numerique|texte-activite+papier",
    "Textes à l’écran ou imprimés": "texte-activite+appareil-numerique|texte-activite+papier",
    "Trois cartes ou trois bandelettes de papier": "carte-activite@3|papier",
    "Trois jetons ou figurines": "jeton@3|figurine@3",
    "Two original texts from this session": "texte-activite@2",
    "verre gradué ou dessins": "verre-gradue|schema-dessin",
}

STOCK = {
    'adulte': ['adulte'],
    'aluminium': ['aluminium'],
    'assise-stable': ['assise stable', 'chaise stable', 'chaise stable facultative'],
    'aimant-encapsule': ['gros aimant scolaire encapsulé'],
    'balle': ['balle avec un repère'],
    'bloc-bois': ['bloc léger en bois'],
    'boite-carton': ['boîte en carton propre', 'petite boîte de carton vide'],
    'cahier-carnet': ['carnet', 'carnet de lecture', 'carnet de mots', 'carnet de notes',
                     'carnet de rédaction', 'petit carnet', 'reading journal'],
    'carton': ['carton', 'carton plat', 'formes de carton souple préparées',
               'petits cartons pour isoler deux croquis', 'pièces de couleur en carton'],
    'carton-ondule': ['carton ondulé nettoyé et préparé par l’adulte'],
    'chronometre': ['chronomètre facultatif', 'minuteur'],
    'colle': ['colle en bâton'],
    'coupelle': ['coupelles'],
    'crayon': ['crayon', 'crayon facultatif', 'crayons', 'crayons solides manipulés doucement'],
    'crayon-cire': ['crayons de cire non toxiques'],
    'crayon-couleur': ['crayons de couleur'],
    'cube': ['cubes de même taille'],
    'cuillere': ['cuillères'],
    'dictionnaire': ['petit dictionnaire si disponible'],
    'eau': ['eau accessible', 'eau disponible'],
    'ecran-blanc': ['écran blanc'],
    'espace-calme': ['espace calme'],
    'espace-degage': ['espace de jeu dégagé', 'espace dégagé et délimité',
                      'espace libre marqué au sol', 'espace personnel', 'espace sécuritaire',
                      'sol plat et dégagé', 'zone de jeu sans obstacle', 'couloirs distincts'],
    'ficelle': ['ficelle'],
    'gravier': ['gravier propre'],
    'instrument-doux': ['instrument sonore discret facultatif'],
    'feuille-transparente': ['feuille transparente'],
    'jeton': ['jetons', 'jetons légers'],
    'jeton-bicolore': ['jetons de deux couleurs'],
    'lampe-froide': ['lampe froide à piles'],
    'lampe-piles-fermee': ['lampe de poche fermée', 'lampe à piles fermée'],
    'materiel-base-dix': ['blocs de base dix', 'matériel de base dix'],
    'objet-activite': ['objets légers', 'objets : livre, boîte, feuille'],
    'papier': ['accessoires en papier', 'bandelettes', 'bandelettes de papier', 'bandes de papier identiques',
               'bandes égales', 'coin d’une feuille', 'feuille', 'feuille a4', 'feuille de papier',
               'feuilles', 'formes papier', 'moulinet en papier', 'papier', 'papier froissé', 'papier à dessin'],
    'papier-calque': ['papier calque', 'papier calque facultatif'],
    'papier-quadrille': ['feuille quadrillée', 'papier quadrillé'],
    'paravent': ['paravent'],
    'pot': ['pots préparés par l’adulte'],
    'recipient': ['récipients'],
    'regle': ['règle', 'règle graduée'],
    'regle-bois': ['règle en bois'],
    'regle-souple': ['règle en plastique souple à bout rond'],
    'repertoire-mots': ['répertoire de mots', 'mini-banque de mots de la séance'],
    'repere-sol': ['cibles larges en ruban', 'repères de place'],
    'ruban-adhesif': ['ruban adhésif'],
    'ruban-metrique': ['ruban métrique'],
    'sable': ['sable propre'],
    'sac-opaque': ['sac opaque'],
    'source-sonore': ['sources sonores de classe validées'],
    'sucre': ['sucre'],
    'table-stable': ['coin de table', 'supports stables de même hauteur', 'table'],
    'tableau': ['tableau'],
    'tapis-plat': ['tapis plat si l’adulte le juge utile'],
    'thermometre': ['thermomètre d’ambiance'],
    'tissu': ['tissu'],
    'trombone': ['trombone d’acier'],
    'trousse-circuit': ['trousse scolaire à piles, lampe et interrupteur prévus pour la trousse'],
    'tuile': ['tuiles de même taille'],
}

SUPPORTS = (
    ('carte-activite', r'^cartes?\b|^cartons? (choix|partager|début)\b|^cue cards'),
    ('grille-activite', r'^grilles?\b|^quadrillage\b|^cases quadrillées|^tableau[ x]|^colonnes\b|^mini-grille|^petite grille|^two-column chart'),
    ('droite-numerique', r'^droite\b|^bande numérique'),
    ('schema-dessin', r'^croquis\b|^sch[ée]mas?\b|^dessins\b|^flèches dessinées|^plan\b|^three-part story map'),
    ('releve-fourni', r'^relevés?\b|^trace d’observation'),
    ('fiche-activite', r'^fiches?\b|^notice\b|^notices\b|^inventaire\b|^liste du jour|^légende de croquis'),
    ('texte-activite', r'^textes?\b|^original texts|^story\b|^phrases?\b|^annonce\b|^avis\b|^brouillon\b|^œuvres originales'
                      r'|^scénarios écrits|^messages fictifs|^encadrés de texte'),
    ('aide-memoire', r'^aide-mémoire|^affiche d’amorces|^amorces\b|^mots de reformulation|^mini-banque'),
    ('fiche-activite', r'^frise\b|^horloge en papier|^scène miniature|^référence de classe|^mini-tableau|^cadres de dix cases'),
    ('papier', r'^feuilles?\b|^papier pour\b'),
    ('carte-activite', r'^étiquettes\b'),
)

SHARED = {'tableau', 'table-stable', 'espace-degage', 'espace-calme', 'projecteur',
          'imprimante', 'cuisine', 'jardin', 'systeme-son'}
PERSONAL = {'papier', 'papier-quadrille', 'crayon', 'crayon-couleur', 'efface',
            'papier-calque', 'cahier-carnet', 'colle', 'regle', 'ciseaux'}

# Adaptations d'équipement pour des tâches explicitement décrites.
# Une carte, fiche ou grille demeure un support à rendre disponible, même
# lorsque tous les crayons du lieu sont confirmés.
STEP_REQUIREMENTS = {
    ('fete-sorciere', 'origami'): ('Papier pour réaliser le pliage.', 'papier', 'requis'),
    ('fete-sorciere', 'invitation'): ('Support pour rédiger l’invitation.', 'papier+crayon|appareil-numerique+traitement-texte', 'requis'),
    ('fete-sorciere', 'bilingue'): ('Support pour produire le texte anglais.', 'papier+crayon|appareil-numerique+traitement-texte', 'requis'),
    ('fete-sorciere', 'discours'): ('Support pour écrire les quatre phrases.', 'papier+crayon|appareil-numerique+traitement-texte', 'requis'),
    ('fete-sorciere', 'lecture'): ('Le texte du discours transmis par l’équipe.', 'texte-activite', 'requis'),
    ('fete-sorciere', 'scene'): ('Plan approuvé, chaises et décor. Confirmer les consignes du lieu.', '', 'a_preciser'),
    ('fete-sorciere', 'galerie'): ('Support de documentation à confirmer selon le consentement.', '', 'a_preciser'),
    ('grand-menage-chez-mamie', 'inventaire'): ('Plan fictif et tableau de classement.', 'carte-geographique+grille-activite', 'requis'),
    ('mystere-de-la-bibliotheque', 'observer-couvertures'): ('Trois couvertures fictives à observer.', 'fiche-activite@3', 'requis'),
    ('mystere-de-la-bibliotheque', 'inventaire-livres'): ('Plan fictif des étagères et tableau de repérage.', 'carte-geographique+grille-activite', 'requis'),
    ('mystere-de-la-bibliotheque', 'mots-cles'): ('Les histoires de la mission pour citer des indices.', 'texte-activite', 'requis'),
    ('mystere-de-la-bibliotheque', 'index'): ('Support pour la fiche de classement.', 'papier+crayon|appareil-numerique+traitement-texte', 'requis'),
    ('mystere-de-la-bibliotheque', 'catalogue-images'): ('Dessins sur papier ou images autorisées des couvertures.', 'papier+crayon|fiche-activite', 'requis'),
    ('pique-nique-des-saisons', 'observer-saison'): ('Indices météorologiques fictifs préparés pour la mission.', 'fiche-activite', 'requis'),
    ('pique-nique-des-saisons', 'choisir-lieu'): ('Carte des deux lieux fictifs.', 'carte-geographique', 'requis'),
    ('pique-nique-des-saisons', 'station-plantes'): ('Fiches des plantes. La tâche utilise les fiches.', 'fiche-activite', 'requis'),
    ('rallye-des-metiers', 'carte-village'): ('Carte du village fictif.', 'carte-geographique', 'requis'),
    ('rallye-des-metiers', 'station-atelier'): ('Maquette pour distinguer roue, axe et frein.', 'maquette', 'requis'),
    ('rallye-des-metiers', 'station-labo'): ('Présentation sur papier ou par un dessin.', 'papier|schema-dessin', 'requis'),
    ('randonnee-a-velo', 'lire-pneu'): ('Pneu ou image fournie à confirmer avec l’enseignant.', '', 'a_preciser'),
    ('randonnee-a-velo', 'abc-dv'): ('Vérification accompagnée par un adulte. Matériel à confirmer.', 'adulte', 'requis'),
    ('randonnee-a-velo', 'itineraire'): ('Plan des trajets à comparer.', 'carte-geographique', 'requis'),
    ('randonnee-a-velo', 'station-nature'): ('Fiches illustrées de l’animal et de la fleur.', 'fiche-activite', 'requis'),
    ('randonnee-a-velo', 'rencontre'): ('Le récit fictif de la rencontre.', 'texte-activite', 'requis'),
    ('randonnee-a-velo', 'reportage'): ('Croquis ou photos d’objets autorisées. Valider le support utilisé.', '', 'a_preciser'),
    ('spectacle-des-histoires', 'mots-cles'): ('Prévoir un support d’affichage partagé par équipe. Les mots-clés doivent rester lisibles et consultables par l’équipe.',
                                             'carton-couleur@1+feutre@1|tableau@1|appareil-numerique@1+logiciel-dessin@1', 'requis'),
    ('spectacle-des-histoires', 'petit-livre'): ('Support pour le récit et sa couverture.', 'papier+crayon|appareil-numerique+traitement-texte', 'requis'),
    ('spectacle-des-histoires', 'lecture-voix'): ('Texte à lire et soutien prévu par l’enseignant.', 'texte-activite', 'requis'),
    ('spectacle-des-histoires', 'scene'): ('Espace libre et accessoires à vérifier avec l’enseignant.', 'espace-degage', 'requis'),
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def normalized(text):
    return normalize('NFC', text).casefold().replace("'", '’').strip()


def parse_options(expression):
    return [[{'article': identifier, 'quantite': int(count) if count else None}
             for token in option.split('+')
             for identifier, _, count in [token.partition('@')]]
            for option in expression.split('|')] if expression else []


def need(text, expression='', level='requis', scope='a_preciser'):
    return {'texte': text, 'niveau': level, 'portee': scope,
            'options': parse_options(expression)}


def normalize_material(text, choices, stock):
    item = normalized(text)
    level = 'optionnel' if re.search(r'^aides :|facultati|si disponible|si nécessaire|si l’adulte le juge utile', item) else 'requis'
    if item in choices:
        return need(text, choices[item], level)

    quantity = None
    count = LEADING_NUMBER.match(item)
    if count:
        word = count.group(1)
        quantity = int(word) if word.isdecimal() else NUMBER_WORDS[word]
        item = item[count.end():]
    if ' ou ' in item:
        # Ne pas transformer des alternatives ou une liste composée en
        # article générique. Les cas explicites reconnus ci-dessus sont conservés.
        return need(text, level='optionnel' if level == 'optionnel' else 'a_preciser')

    identifier = stock.get(item)
    if identifier is None:
        identifier = next((key for key, pattern in SUPPORTS if re.search(pattern, item)), None)
    if identifier is None:
        return need(text, level='optionnel' if level == 'optionnel' else 'a_preciser')
    scope = 'classe' if identifier in SHARED else 'eleve' if identifier in PERSONAL else 'a_preciser'
    return need(text, f'{identifier}@{quantity}' if quantity is not None else identifier, level, scope)


def session_material():
    courses = {cid: read(ROOT / 'cours' / f'{cid}.json') for cid in WINDOWS}
    year = load_sessions(DATA, courses, read, ROOT)
    choices = {normalized(text): expression for text, expression in CHOICES.items()}
    stock = {normalized(alias): identifier for identifier, aliases in STOCK.items() for alias in aliases}
    return {activity_id(cid, session): {'cours': cid, 'seance': session['id'],
                                      'besoins': [normalize_material(text, choices, stock)
                                                  for text in session['materiel']]}
            for cid, sessions in sorted(year.items()) for session in sessions}


def mission_material():
    elastic = read(MISSIONS / 'elastic-catalog.json')['missions']
    canonical = read(ROOT / 'activites/invitations-mila/canon/domain/activity.json')
    result = {}
    for path in sorted((MISSIONS / 'missions').glob('*.json')):
        mission = read(path)
        if mission.get('year_suggestion') != 3:
            continue
        mid = mission['id']
        role_names = {role: read(MISSIONS / 'roles' / f'{role}.json')['name']['fr-CA']
                      for role in mission['roles']}
        plans = {'etapes': {}, 'version_source': mission['version']}
        extension = elastic.get(mid, {})
        complementary_activities = extension.get('activities', []) if extension.get('source_version') == mission['version'] else []
        for step in mission['steps']:
            struct = []
            sid = step['id']
            if (mid, sid) == (canonical['scenario']['id'], canonical['scenario']['step']):
                invitations = canonical['tasks']['pratique']['invitations']
                struct.append(need(canonical['realizations']['fr-CA']['group'],
                                   f'papier@1+crayon@1|jeton@{invitations}|appareil-numerique@1+micro-monde-ekole@1',
                                   'requis', 'role'))
            elif (mid, sid) in STEP_REQUIREMENTS:
                text, expression, level = STEP_REQUIREMENTS[(mid, sid)]
                struct.append(need(text, expression, level, 'role'))
            for activity in complementary_activities:
                if activity['step_id'] == sid and activity.get('tool') in {
                    'kolor', 'karacter', 'khorus', 'konstellation',
                }:
                    text = f"{activity['instruction']} {activity['fallback']}"
                    struct.append(need(text, 'appareil-numerique+' + activity['tool'], 'optionnel', 'role'))
            viewers = sorted({role_names[other['role']] for other in mission['steps']
                              if sid in other.get('depends_on', ()) and other['role'] != step['role']})
            transmission = f"Contribution attendue par les rôles suivants · {', '.join(viewers)}." if viewers else None
            documented = any(item['niveau'] == 'requis' and item['options'] for item in struct)
            plans['etapes'][sid] = {'role': step['role'], 'besoins': struct,
                                      'statut': 'documente' if documented else 'a_verifier',
                                      'contribution': step['instruction']['fr-CA'],
                                      'transmission': transmission}
        result[mid] = plans
    return result


def build(catalogue):
    if catalogue['format'] != 'ekole.catalogue-materiel/1':
        raise ValueError('Catalogue de matériel Ékole attendu.')
    seances, missions = session_material(), mission_material()
    entries = [item for row in seances.values() for item in row['besoins']]
    entries.extend(item for mission in missions.values() for step in mission['etapes'].values()
                   for item in step['besoins'])
    used = {resource['article'] for item in entries for option in item['options'] for resource in option}
    unknown = used - catalogue['articles'].keys()
    if unknown:
        raise ValueError(f'Articles absents du catalogue : {", ".join(sorted(unknown))}.')
    return {'format': 'ekole.besoins-materiel/1', 'catalogue_version': catalogue['version'],
            'seances': seances, 'missions': missions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalogue', type=Path, default=CATALOGUE)
    parser.add_argument('--sortie', type=Path, default=DATA / 'besoins-materiel-3e.json')
    args = parser.parse_args()
    data = build(read(args.catalogue))
    args.sortie.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
