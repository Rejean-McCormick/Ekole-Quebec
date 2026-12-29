"""Archive le parcours 3e compilé et ses services locaux, sans travaux d’élèves."""

import argparse
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent

BILAN_CRITERIA = {
    9: ('Annonce et observation du signal',
        'L’annonce contient un fait vérifiable et un signal clair. La distance estimée est plausible '
        'et l’élève explique dans quel cas une mesure exacte est nécessaire.'),
    18: ('Dessin des sachets et observation de l’échange',
         'Les sachets sont identiques et la décision sur le reste tient compte de la situation. '
         'L’élève adresse une demande à son partenaire et réagit à sa réponse.'),
    27: ('Tableau ou diagramme annoté et note de présentation',
         'L’élève distingue la prédiction, deux observations et la conclusion. La lecture du tableau '
         'ou du diagramme est exacte et la conclusion s’appuie sur les données.'),
    36: ('Trois productions annotées et note de présentation',
         'Pour chacune des trois productions, l’élève nomme un apprentissage précis et explique '
         'quel élément de la production permet de le vérifier.'),
}

LAUNCHER = r"""@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH="
set "PYTHONHOME="
set "EKOLE_INKUISITE=%~dp0Inkuisite"
set "EKOLE_KONTEXTE=%~dp0Kontexte"
if not defined EKOLE_3E_DONNEES set "EKOLE_3E_DONNEES=%LOCALAPPDATA%\Ekole\3e-annee"
if not defined EKOLE_3E_PORT set "EKOLE_3E_PORT=21158"
if not defined EKOLE_3E_PORT_ATELIER set "EKOLE_3E_PORT_ATELIER=21159"
python -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 goto python
py -3 -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 goto py
echo Installez Python 3.10 ou une version plus recente.
exit /b 1
:python
set "EKOLE_PY=python"
goto launch
:py
set "EKOLE_PY=py -3"
:launch
if "%~1"=="" (
  %EKOLE_PY% "%~dp0ekole\launcher.py" --contenu "%~dp0contenu" --activites-locales "%~dp0contenu\catalogue.json" --base-tentatives "%EKOLE_3E_DONNEES%\tentatives.sqlite3" --edition --port %EKOLE_3E_PORT% --port-editeur %EKOLE_3E_PORT_ATELIER% --ouvrir-parcours annee-3
) else (
  %EKOLE_PY% "%~dp0ekole\launcher.py" --contenu "%~dp0contenu" --activites-locales "%~dp0contenu\catalogue.json" --base-tentatives "%EKOLE_3E_DONNEES%\tentatives.sqlite3" --edition --port %EKOLE_3E_PORT% --port-editeur %EKOLE_3E_PORT_ATELIER% %*
)
exit /b %errorlevel%
"""


def files_under(root):
    for path in sorted(root.rglob('*')):
        if path.is_file() and not path.is_symlink() and '__pycache__' not in path.parts:
            yield path


def pedagogical_review(pack, guide):
    courses = {course['id']: course for course in pack['cours']}
    if courses.keys() != guide['seances'].keys():
        raise ValueError('Les leçons du paquet et les séances du plan annuel doivent correspondre.')
    buffer = StringIO(newline='')
    writer = csv.writer(buffer, delimiter=';')
    writer.writerow(['Type', 'Matière', 'Référence Ékole', 'Titre', 'Semaine', 'Objectif',
                     'Repère à vérifier', 'Trace attendue', 'Critère à vérifier', 'État',
                     'Référence confirmée', 'Observations ou ajustements', 'Décision', 'Responsable', 'Date'])
    pending = ['À relire', '', '', '', '', '']
    for cid, course in sorted(courses.items(), key=lambda item: (item[1]['discipline'], item[0])):
        discipline = course['discipline']
        writer.writerow(['Leçon', discipline, cid, course['titre'], '', course['objectif'], '',
                         course['preuve'], 'Vérifier le lien entre notion, exemples, exercices et preuve.', *pending])
        for session in sorted(guide['seances'][cid], key=lambda item: item['semaine']):
            writer.writerow(['Séance', discipline, session['activite'], session['titre'], session['semaine'],
                             session['objectif'], session['repere'], session['transfert'], session['critere'], *pending])
    for number, (trace, criterion) in BILAN_CRITERIA.items():
        week = guide['semaines'][number - 1]
        related = [courses[ref['id']] for ref in week['correspondances']]
        writer.writerow(['Bilan', ' / '.join(dict.fromkeys(course['discipline'] for course in related)),
                         week['id'], week['titre'], number, ' '.join(week['objectif']),
                         ' / '.join(course['id'] for course in related),
                         trace + '. ' + ' '.join(week['etapes']), criterion, *pending])
    return buffer.getvalue().encode('utf-8-sig')


def package(out, content):
    pack = json.loads((content / 'pack.json').read_bytes())
    guide_file = content / 'integrations/seances-enseignant.json'
    if (len(pack['cours']) != 36 or [p['id'] for p in pack['parcours']] != ['annee-3']
            or not guide_file.is_file()):
        raise ValueError('Dossier du parcours annuel de 3e année attendu.')
    generated = {
        'LANCER_EKOLE_3E.bat': LAUNCHER.replace('\n', '\r\n').encode('ascii'),
        'REVUE_PEDAGOGIQUE_3E.csv': pedagogical_review(pack, json.loads(guide_file.read_bytes())),
    }
    engine = WORKSPACE / 'ekole'
    missions_root = WORKSPACE / 'Kontexte' / 'data'
    files = {'contenu/' + path.relative_to(content).as_posix(): path for path in files_under(content)
             if not (path.name.endswith(('.sqlite3', '.sqlite3-wal', '.sqlite3-shm', '.sqlite3-journal'))
                     or 'sauvegardes' in path.relative_to(content).parts)}
    for path in sorted(engine.glob('*.py')):
        files[f'ekole/{path.name}'] = path
    for prefix in ('ekole/site', 'ekole/enseignant-app', 'ekole/tandem', 'ekole/legacy/site/eleve/mondes-v12',
                   'Inkuisite/inkui', 'Kontexte/src/kontexte', 'Kompose/src/kompose'):
        source = WORKSPACE / prefix
        if not source.is_dir():
            raise ValueError(f'Dépendance locale absente : {prefix}')
        files.update({path.relative_to(WORKSPACE).as_posix(): path for path in files_under(source)
                      if '-backup.' not in path.name and 'fixtures' not in path.parts})
    session_roles = {role for paths in json.loads((content / 'data/parcours-roles.json').read_bytes())['themes'].values()
                     for role in paths}
    mission_ids = set()
    for path in sorted((missions_root / 'missions').glob('*.json')):
        mission = json.loads(path.read_text(encoding='utf-8-sig'))
        if mission.get('year_suggestion') == 3:
            files[path.relative_to(WORKSPACE).as_posix()] = path
            session_roles.update(mission['roles'])
            mission_ids.add(mission['id'])
    if pack.get('revue_akor') is True:
        akor_source = WORKSPACE / 'Akor/Akor/src/akor'
        for name in ('__init__.py', 'preflight.py', 'education_review.py'):
            files[f'Akor/src/akor/{name}'] = akor_source / name
        elastic = json.loads((missions_root / 'elastic-catalog.json').read_bytes())
        elastic['missions'] = {mid: elastic['missions'][mid] for mid in sorted(mission_ids)}
        generated['Kontexte/data/elastic-catalog.json'] = (
            json.dumps(elastic, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    if pack.get('compilation_akor_kamel') is True:
        validator_folder = 'ekole/outils/compositeur_prf22_v0_3/app'
        for name in ('prf22_validator.py', 'prf22_schema_portable.py', 'situation-orchestrable.design.v0.3.schema.json'):
            path = f'{validator_folder}/{name}'
            files[path] = WORKSPACE / path
        renderer = 'tools/ekole/print_mission_cards.py'
        kamel_roots = (WORKSPACE / 'Kamel', WORKSPACE / 'Kamel/Kamel', WORKSPACE.parent / 'Kamel/Kamel')
        renderer_path = next((root / renderer for root in kamel_roots if (root / renderer).is_file()), None)
        if renderer_path is None:
            raise ValueError('Le moteur local de planches Kamel est introuvable.')
        files['Kamel/' + renderer] = renderer_path
    for role in sorted(session_roles):
        source = missions_root / 'roles' / f'{role}.json'
        files[source.relative_to(WORKSPACE).as_posix()] = source
    exercise_file = missions_root / 'locales/qc/fr-CA/grade3/exercices-deterministes.json'
    files[exercise_file.relative_to(WORKSPACE).as_posix()] = exercise_file
    for path in (WORKSPACE / 'Inkuisite/NOTICE.md', WORKSPACE / 'Kontexte/LICENSE-POLICY.md'):
        if path.is_file():
            files[path.relative_to(WORKSPACE).as_posix()] = path
    files['LISEZ-MOI.md'] = ROOT / 'LIVRAISON_3E.md'

    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise FileExistsError(out)
    with TemporaryDirectory(prefix='.archive-3e-', dir=out.parent) as directory:
        staged = Path(directory) / out.name
        checksums = []
        with ZipFile(staged, 'w', compression=ZIP_DEFLATED) as archive:
            for name, path in sorted(files.items()):
                data = path.read_bytes()
                archive.writestr(name, data)
                checksums.append(f'{hashlib.sha256(data).hexdigest()}  {name}')
            for name, data in generated.items():
                archive.writestr(name, data)
                checksums.append(f'{hashlib.sha256(data).hexdigest()}  {name}')
            archive.writestr('MANIFESTE.sha256', '\n'.join(checksums) + '\n')
        staged.rename(out)
    return len(checksums)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contenu', type=Path, default=ROOT / 'dist/annee-3-univers')
    parser.add_argument('--sortie', type=Path, required=True)
    args = parser.parse_args()
    count = package(args.sortie.resolve(), args.contenu.resolve())
    print(f'{args.sortie} · {count} fichiers avec empreinte SHA-256.')


if __name__ == '__main__':
    main()
