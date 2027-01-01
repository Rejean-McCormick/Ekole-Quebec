"""Prépare et lance une édition locale des 36 leçons québécoises de 3e année."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

from compiler_activite import INKUI, KONTEXTE, ROOT, bytes_digest, project_source, write_json
from construire_ecole import ENGINE, build_pages, page_refs
from b2_pipeline import core as b2
from parcours_annuel_3e import activity_id, annual_plan, load_sessions

sys.path.insert(0, str(ENGINE))
from activite_locale import Catalogue, safe_file
from launcher import load_pack
from publications import allowed
import personnages
import visuals
import visuels_themes


DATA = ROOT / 'data/demo-3e'
BASE = ROOT / 'dist/ecole-locale'
GRADE = 'annee-3'
PACK_ID = 'ekole-quebec-demo-3e'
THEME = 'jardinage'
VISUAL_FALLBACKS = (THEME, 'jazz', 'camping')
THEME_COMPANIONS = {
    'jardinage': 'fermier', 'jazz': 'musicien', 'camping': 'explorateur',
    'velo': 'mecanicien', 'cuisine': 'cuisinier', 'grenier': 'mystique',
    'riviere': 'pecheur', 'espace': 'astronaute', 'marche': 'photographe', 'neige': 'scientifique',
}
LANGUAGES = ('fr', 'en')
EXERCISE_VERSION = 'pratique-3e'
OPTIONS = ('a', 'b', 'c')
LABELS = {
    'fr-CA': {
        'pratique': 'Exercice', 'bilan': 'Défi à expliquer', 'submit': 'Remettre ma réponse',
        'refresh': 'Vérifier le retour', 'restart': 'Recommencer', 'pending': 'Réponse remise. Retour à venir.',
        'score': 'Résultat', 'review': 'Retour', 'subtitle': 'Une question suivie d’un défi',
        'heading': 'Pratiquer', 'objective': 'Utilise ce que tu viens d’apprendre dans une nouvelle situation.',
        'prerequisite': 'Relis la leçon si tu hésites.', 'context': 'Lis la question et choisis une réponse.',
        'group': 'Remets ta réponse et lis le retour.', 'compare': 'Essaie ensuite le défi à expliquer.',
        'reflection': 'Quel indice ou quelle démarche peux-tu réutiliser ?',
        'limits': 'Activité de démonstration à relire avant un usage en classe.',
        'correct': 'Lis le retour.', 'incorrect': 'Revois ta démarche.',
        'next': 'Compare ta démarche avec l’explication.', 'transfer': 'Explique ta démarche avec tes mots.',
    },
    'en': {
        'pratique': 'Practice', 'bilan': 'Explain your thinking', 'submit': 'Submit my answer',
        'refresh': 'Check for feedback', 'restart': 'Try again', 'pending': 'Answer submitted. Feedback to come.',
        'score': 'Result', 'review': 'Feedback', 'subtitle': 'One question and a follow-up challenge',
        'heading': 'Practise', 'objective': 'Use what you just learned in a new situation.',
        'prerequisite': 'Look back at the lesson if you get stuck.', 'context': 'Read the question and choose an answer.',
        'group': 'Submit your answer and read the feedback.', 'compare': 'Then try the follow-up challenge.',
        'reflection': 'Which clue or strategy could you use again?',
        'limits': 'Demonstration activity for review before classroom use.',
        'correct': 'Read the feedback.', 'incorrect': 'Look back at your strategy.',
        'next': 'Compare your thinking with the explanation.', 'transfer': 'Explain your thinking in your own words.',
    },
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def copy_file(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def grade_manifest(annual=False):
    pack = load_pack(ROOT)
    path, = (row for row in pack['parcours'] if row['id'] == GRADE)
    ids = set(path['cours_ids'])
    if len(path['cours_ids']) != 36 or len(ids) != 36 or not allowed(pack):
        raise ValueError('Le parcours source doit contenir 36 leçons distinctes autorisées.')
    courses = [{**row, 'prerequis': [cid for cid in row.get('prerequis', []) if cid in ids]}
               for row in pack['cours'] if row['id'] in ids]
    name = 'Ékole · Parcours annuel de 3e année' if annual else 'Ékole · Démo 3e année'
    description = ('Les 36 leçons, les séquences et les bilans du parcours annuel.'
                   if annual else 'Les 36 leçons de troisième année du primaire et leurs exercices.')
    result = {'format': pack['format'], 'id': PACK_ID, 'nom': name, 'description': description,
            'langue': pack['langue'], 'statut': 'pilote_non_valide',
            'politique_publication': 'vues_separees', 'cours': courses, 'parcours': [path],
            'parcours_mis_en_avant': GRADE,
            'cours_a_decouvrir': [cid for cid in pack.get('cours_a_decouvrir', []) if cid in ids]}
    if annual:
        result.update(personnages=pack['personnages'], personnages_compagnons_actifs=True,
                      repli_visuels_themes=list(VISUAL_FALLBACKS),
                      ateliers_creatifs=True, revue_akor=True, compilation_akor_kamel=True, materiel_3e=True)
    return result


def copy_characters(target, pack):
    relative = Path(pack['personnages'])
    source, data = personnages.load(ROOT, pack)
    copy_file(ROOT / relative, target / relative)
    for asset in [*data['assets'], *data.get('illustrations_libres', [])]:
        if media := personnages.png(source, asset):
            copy_file(media, target / relative.parent / asset['fichier'])


def copy_compilation_sources(target, courses):
    destination = target / 'sources-compilation'
    mission_ids = {mission['id'] for path in (KONTEXTE / 'data/missions').glob('*.json')
                   if (mission := read(path)).get('year_suggestion') == 3}
    activities = ROOT / 'activites'
    linked_courses = set()
    for path in sorted(activities.glob('*/canon/domain/activity.json')):
        activity = read(path)
        cid = activity.get('course', {}).get('id')
        if (activity.get('format') != 'ekole.activity/1' or cid not in courses
                or activity.get('scenario', {}).get('id') not in mission_ids):
            continue
        copy_file(path, destination / path.relative_to(activities))
        index = path.parents[1] / 'state.index.json'
        if index.is_file():
            copy_file(index, destination / index.relative_to(activities))
        linked_courses.add(cid)
    for cid in sorted(linked_courses):
        contract = ROOT / 'kristals' / cid / 'authoring/CONTRAT_PEDAGOGIQUE.json'
        if contract.is_file():
            copy_file(contract, destination / 'cours' / cid / contract.name)

    design_sources = ENGINE / 'outils/compositeur_prf22_v0_3/examples'
    mission_refs = {f'mission:{mid}' for mid in mission_ids}
    for path in sorted(design_sources.glob('*.design.json')):
        source = read(path).get('context', {}).get('source_situation', {})
        if source.get('owner') == 'Kontexte' and source.get('resource_id') in mission_refs:
            copy_file(path, destination / 'prf22' / path.name)


def copy_materiel_sources(target):
    instance = ROOT.parents[1] / 'kOA_Mediatheque/mediatheque-materiel-ekole'
    exported = Path(os.environ.get('EKOLE_CATALOGUE_MATERIEL',
                                  str(instance / 'catalogue/catalogue-materiel-3e.json')))
    copy_file(exported, target / 'materiel/catalogue.json')
    copy_file(DATA / 'besoins-materiel-3e.json', target / 'materiel/besoins.json')


def check_source_releases(ids):
    # Un retrait explicite du corpus source continue de s’appliquer à la démo.
    source_db = BASE / 'tentatives.sqlite3'
    if not source_db.is_file():
        return
    marks = ','.join('?' for _ in ids)
    with closing(sqlite3.connect(source_db.as_uri() + '?mode=ro', uri=True)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='ekole_lesson_events'").fetchone():
            return
        for cid, event in db.execute(f'''
            SELECT course, event FROM ekole_lesson_events AS current
            WHERE course IN ({marks}) AND seq = (
              SELECT MAX(seq) FROM ekole_lesson_events WHERE course = current.course
              AND event IN ('published_local', 'withdrawn'))''', ids):
            if event == 'withdrawn':
                raise ValueError(f'Leçon retirée dans le corpus source : {cid}')


def add_visuals(target, cid, annual=False):
    relative = Path('kristals') / cid / 'experience/RESSOURCES_VISUELLES.json'
    if cid == 'qc-pri-ma-005':
        concept = {'slot': 'concept', 'placement': 'explorer',
                   'texte_alternatif': 'Sur une droite graduée, 1 347 est un peu avant 1 350, le milieu entre 1 300 et 1 400.'}
        visual_root = target / 'publications/visuels-themes'
        media = DATA / 'estimation-jardinage.webp'
        visuals.image_info(media.read_bytes())
        copy_file(media, visual_root / THEME / cid / 'concept.webp')
        if annual:
            selection = read(DATA / 'estimation-univers' / 'selection.json')
            if set(selection) != set(THEME_COMPANIONS) - {THEME}:
                raise ValueError('La sélection de visuels d’estimation doit couvrir les neuf autres univers.')
            alternatives = {}
            for theme, entry in selection.items():
                media = DATA / 'estimation-univers' / f'{theme}.webp'
                raw = media.read_bytes()
                if bytes_digest(raw) != entry['sha256'] or visuals.image_info(raw) != ('webp', 1024, 768):
                    raise ValueError(f'Visuel de 3e année différent de la sélection : {theme}')
                alternatives[theme] = entry['alt']
                copy_file(media, visual_root / theme / cid / 'concept.webp')
            concept['textes_alternatifs_themes'] = alternatives
        write_json(target / relative, {
            'format': 'ekole.kristal-visual-layer/1.0', 'kristal_id': cid,
            'visuels': [concept],
        })
        return
    if visuals.manifest(ROOT, cid):
        copy_file(ROOT / relative, target / relative)
    for theme in THEME_COMPANIONS if annual else (THEME,):
        for slot in visuals.entries(ROOT, cid):
            if media := visuels_themes.image(ROOT, cid, slot, theme):
                visuals.image_info(media.read_bytes())
                copy_file(media, target / media.relative_to(ROOT))


def add_lessons(target, pack, annual=False):
    seeds = read(ROOT / 'data/lecons-candidates.json')['courses']
    supplements = read(DATA / 'complements-lecons.json')
    instructions = read(DATA / 'consignes-lecons.json')
    ids = [course['id'] for course in pack['cours']]
    check_source_releases(ids)
    if not (supplements.keys() | instructions.keys()) <= set(ids):
        raise ValueError('Un complément ou une consigne se trouve hors de la 3e année.')
    result, contracts = {}, {}
    for course in pack['cours']:
        cid = course['id']
        source = b2.source_info(ROOT, cid)
        existing = ROOT / 'publications/eleve' / f'{cid}.json'
        if (not allowed(course) or not allowed(source['course'])
                or (existing.is_file() and not allowed(read(existing)))):
            raise ValueError(f'Diffusion non autorisée dans le corpus source : {cid}')
        for ref in source['hashes'].values():
            copy_file(ROOT / ref['path'], target / ref['path'])
        # L’atelier peut ouvrir les notes de référence depuis le brouillon privé.
        notes = Path('kristals') / cid / 'contenu/01_NOTIONS_ET_EXEMPLES.md'
        if (ROOT / notes).is_file():
            copy_file(ROOT / notes, target / notes)
        contracts[cid] = source['contract']
        draft = b2.source_scaffold(source, cid)
        extra = supplements.get(cid, {})
        revised = instructions.get(cid, {})
        if len(seeds[cid]) != 6 or not (extra.keys() | revised.keys()) <= set('123456'):
            raise ValueError(f'Étapes de leçon incompatibles : {cid}')
        enriched = []
        for step, (module, seed) in enumerate(zip(draft['modules'], seeds[cid]), 1):
            blocks = list(seed['blocks'])
            if str(step) in revised:
                blocks[0] = {**blocks[0], 'text': revised[str(step)]}
            row = {'titre': seed['titre'], 'blocks': [*blocks, *extra.get(str(step), [])]}
            enriched.append(row)
            module.update(row)
        publication = b2.student_publication(draft, source)
        publication['notice'] = ('Parcours annuel de 3e année. Leçon candidate à relire avant un usage en classe.'
                                 if annual else 'Démonstration locale de 3e année. Leçon candidate à relire avant un usage en classe.')
        write_json(target / 'publications/eleve' / f'{cid}.json', publication)
        result[cid] = enriched
        add_visuals(target, cid, annual)
    for path in (ROOT / 'outils/b2_pipeline').glob('*.py'):
        copy_file(path, target / path.relative_to(ROOT))
    return result, contracts


def exercise_source(course, contract, case):
    cid = course['id']
    answer = case['reponse']
    if type(answer) is not int or not 0 <= answer < len(OPTIONS):
        raise ValueError(f'Choix de réponse invalide : {cid}')
    texts = {}
    for locale, labels in LABELS.items():
        words = case[locale]
        if len(set(words['choix'])) != len(OPTIONS) or any(not choice.strip() for choice in words['choix']):
            raise ValueError(f'Choix manquants ou dupliqués : {cid}, {locale}')
        texts[locale] = {**labels, 'title': f'{labels["pratique"]} · {course["titre"]}', 'questions': {
            'pratique': {'question': {'prompt': words['question'], 'options': dict(zip(OPTIONS, words['choix'])),
                                      'feedback': {'correct': words['explication'], 'incorrect': words['explication'],
                                                   'next_step': labels['next']}}},
            'bilan': {'explication': {'prompt': words['transfert'], 'criteria': {'preuve': words['critere']}}},
        }}
    return {'id': 'pratique-3e-' + cid.removeprefix('qc-pri-'), 'revision': 1, 'model': 'questions',
            'course': {'id': cid, 'objective': contract['objectif_id']}, 'realizations': texts,
            'tasks': {'pratique': {'items': [{'id': 'question', 'kind': 'single_choice',
                                              'options': list(OPTIONS), 'correct_ids': [OPTIONS[answer]]}]},
                      'bilan': {'items': [{'id': 'explication', 'kind': 'rubric', 'criteria': {'preuve': 1}}]}}}


def compile_activity(target, source):
    version = target / 'versions' / EXERCISE_VERSION
    fingerprint = bytes_digest(json.dumps(source, sort_keys=True, ensure_ascii=False).encode('utf-8'))
    runtime, projection = project_source(source, fingerprint)
    relative = Path(source['id'])
    bundle = version / relative / 'activite-privee.json'
    write_json(bundle, runtime)
    build_pages(version / relative, projection, LANGUAGES)
    return {'bundle': bundle.relative_to(target).as_posix(),
            'pages': page_refs(version, EXERCISE_VERSION, relative, LANGUAGES)}


def add_exercises(target, courses, contracts):
    cases = {}
    for path in sorted(DATA.glob('pratique-*.json')):
        rows = read(path)
        if cases.keys() & rows.keys():
            raise ValueError(f'Exercice défini plus d’une fois : {path.name}')
        cases.update(rows)
    if set(cases) != set(contracts):
        raise ValueError('Chaque leçon de 3e année doit avoir une pratique et un défi.')
    return [compile_activity(target, exercise_source(course, contracts[course['id']], cases[course['id']]))
            for course in courses]


def add_session_exercises(target, courses, contracts, sessions):
    def compile_session(pair):
        cid, lesson = pair
        question = lesson['question']
        words = {'question': question['enonce'], 'choix': question['choix'],
                 'explication': question['explication'], 'transfert': lesson['transfert'], 'critere': lesson['critere']}
        source = exercise_source(courses[cid], contracts[cid],
                                 {'reponse': question['reponse'], **{locale: words for locale in LABELS}})
        source['id'] = activity_id(cid, lesson)
        for view in source['realizations'].values():
            view.update({'title': lesson['titre'], 'objective': lesson['objectif']})
        entry = compile_activity(target, source)
        return {**entry, 'seance': lesson['id'], 'locale': 'en' if cid.startswith('qc-pri-ale-') else 'fr-CA'}

    jobs = [(cid, lesson) for cid, items in sessions.items() for lesson in items]
    with ThreadPoolExecutor(max_workers=4) as workers:
        return list(workers.map(compile_session, jobs))


def write_resource(target, name, value):
    path = target / 'versions' / EXERCISE_VERSION / name
    write_json(path, value)
    return {'path': path.relative_to(target).as_posix(), 'sha256': bytes_digest(path.read_bytes())}


def copy_resource(target, ref):
    source = safe_file(BASE, ref['path'])
    if bytes_digest(source.read_bytes()) != ref['sha256']:
        raise ValueError(f'Ressource source modifiée : {ref["path"]}')
    copy_file(source, target / ref['path'])
    return ref


def copy_pages(target, pages):
    return {lang: {name: copy_resource(target, ref) for name, ref in files.items()} for lang, files in pages.items()}


def add_existing_resources(target, catalogue, ids, annual=False):
    base = read(BASE / 'catalogue.json')
    themes = tuple(THEME_COMPANIONS) if annual else (THEME,)
    for entry in base['entries']:
        bundle = safe_file(BASE, entry['bundle'])
        if read(bundle)['course'] in ids and entry.get('theme') in (None, *themes):
            copy_file(bundle, target / entry['bundle'])
            catalogue['entries'].append({**entry, 'pages': copy_pages(target, entry['pages'])})
    catalogue['notions'] = {cid: copy_pages(target, base['notions'][cid]) for cid in sorted(ids)}
    catalogue['univers_pages'] = {theme: {
        cid: {name: copy_resource(target, ref) for name, ref in base['univers_pages'][theme][cid].items()}
        for cid in sorted(ids)
    } for theme in themes}
    catalogue['banks'] = {cid: copy_resource(target, base['banks'][cid]) for cid in sorted(ids)}
    for name in ('univers', 'worlds'):
        ref = base[name]
        path = safe_file(BASE, ref['path'])
        if bytes_digest(path.read_bytes()) != ref['sha256']:
            raise ValueError(f'Ressource source modifiée : {ref["path"]}')
        data = read(path)
        if name == 'univers':
            data['themes'] = [theme for theme in data['themes'] if theme['id'] in themes]
            if annual:
                for theme in data['themes']:
                    theme['companion'] = THEME_COMPANIONS[theme['id']]
                data['profil_initial'] = {'choices': list(themes), 'default': THEME, 'style': 'ekole'}
        else:
            data['items'] = [world for world in data['items'] if world['kristal_id'] in ids]
            for world in data['items']:
                rel = Path('kristals') / world['kristal_id'] / world['image_path']
                if (ROOT / rel).is_file():
                    copy_file(ROOT / rel, target / rel)
        catalogue[name] = write_resource(target, path.name, data)
    catalogue['scenarios'] = base['scenarios']

    graph = read(ROOT / 'integrations/graphe.json')
    graph['noeuds'] = {cid: node for cid, node in graph['noeuds'].items() if cid in ids}
    graph['relations'] = [edge for edge in graph['relations'] if {edge['from'], edge['to']} <= ids]
    if annual:
        known = {edge['id'] for edge in graph['relations']}
        for source, target_id, purpose in read(DATA / 'liens-annuels.json'):
            if not {source, target_id} <= ids or source == target_id:
                raise ValueError(f'Lien annuel en dehors du parcours : {source}/{target_id}')
            edge_id = f'{source}/reinforces/{target_id}'
            if edge_id not in known:
                graph['relations'].append({'id': edge_id, 'type': 'reinforces', 'from': source, 'to': target_id,
                                           'justification': purpose, 'statut_validation': 'candidat_a_relire'})
                known.add(edge_id)
    write_json(target / 'integrations/graphe.json', graph)
    activities = read(ROOT / 'integrations/activites.json')
    activities['activites'] = [row for row in activities['activites'] if row['cours_id'] in ids]
    write_json(target / 'integrations/activites.json', activities)
    roles = read(ROOT / 'data/parcours-roles.json')
    role_paths = {}
    for theme in themes:
        selected = {role: row for role, row in roles['themes'].get(theme, {}).items() if row['course'] in ids}
        if selected:
            role_paths[theme] = selected
    roles['themes'] = role_paths
    write_json(target / 'data/parcours-roles.json', roles)


def add_weekly_path(target, courses, sessions=None):
    plan = read(DATA / 'plan-36-semaines.json')
    teaching = [cid for week in plan for cid in week.get('cours', [])]
    if len(plan) != 36 or len(teaching) != len(courses) or set(teaching) != set(courses):
        raise ValueError('Le plan doit réunir les 36 leçons sur 36 semaines.')
    preview = {'format': 'ekole.spek-preview/1', 'titre': 'Les 36 semaines de la démo',
               'statut': 'pilote_non_valide', 'avertissement': 'Proposition de plan de travail pour la démo.',
               'semaines': []}
    for number, week in enumerate(plan, 1):
        ids = week.get('cours', week.get('rappels'))
        preview['semaines'].append({
            'id': f'semaine-{number:02d}', 'titre': f'Semaine {number} · {week["titre"]}', 'type': 'learning-path',
            'objectif': [courses[cid]['objectif'] for cid in ids], 'etapes': [week['tache']],
            'correspondances': [{'id': cid, 'notion': courses[cid]['titre'], 'dans_parcours_3e': True} for cid in ids],
        })
    if sessions is not None:
        guide = annual_plan(preview, sessions, courses, read(DATA / 'routines-lecture-ecriture.json'))
        write_json(target / 'integrations/seances-enseignant.json', guide)
    write_json(target / 'integrations/spek-eleve.json', preview)


def prepare(target, annual=False):
    if not (BASE / 'catalogue.json').is_file():
        raise ValueError('Préparez le catalogue du pack Québec avec LANCER_EKOLE.ps1 -Profil Preparation.')
    pack = grade_manifest(annual)
    courses = {course['id']: course for course in pack['cours']}
    sessions = load_sessions(DATA, courses, read, ROOT) if annual else None
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.demo-3e-', dir=target.parent) as temporary:
        stage = Path(temporary) / 'demo'
        write_json(stage / 'pack.json', pack)
        if annual:
            copy_characters(stage, pack)
            copy_compilation_sources(stage, courses)
            copy_materiel_sources(stage)
            copy_file(DATA / 'passerelles-missions.json', stage / 'integrations/passerelles-missions.json')
        seeds, contracts = add_lessons(stage, pack, annual)
        add_weekly_path(stage, courses, sessions)
        catalogue = {'format': 'ekole.local-activity-catalogue/1',
                     'lessons': write_resource(stage, 'lecons-candidates.json', seeds),
                     'entries': []}
        add_existing_resources(stage, catalogue, set(seeds), annual)
        catalogue['entries'][:0] = add_exercises(stage, pack['cours'], contracts)
        if sessions is not None:
            catalogue['entries'].extend(add_session_exercises(stage, courses, contracts, sessions))
        index = stage / 'catalogue.json'
        write_json(index, catalogue)
        checked = load_pack(stage)
        app = Catalogue(index, courses, INKUI, content=stage, pack=checked)
        if not annual:
            app.univers.publish({'choices': [THEME], 'default': THEME, 'style': 'ekole'})
        stage.rename(target)
    print(f'[Ékole] 3e année préparée : {target}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--annuel', action='store_true', help='Préparer et ouvrir le parcours annuel de 3e année')
    parser.add_argument('--dossier', type=Path, help='Dossier de la 3e année préparée')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--preparer', action='store_true', help='Préparer la démo et quitter')
    modes.add_argument('--verifier', action='store_true', help='Vérifier la démo préparée avec le moteur')
    modes.add_argument('--compiler-missions', action='store_true', help='Afficher le rapport Akor–Kamel de 3e en JSON')
    parser.add_argument('--sans-ouvrir', action='store_true', help='Démarrer sans ouvrir le navigateur')
    parser.add_argument('--port', type=int)
    parser.add_argument('--port-editeur', type=int)
    parser.add_argument('--base-tentatives', type=Path, help='Réutiliser une base de travaux située hors du paquet')
    args = parser.parse_args()
    target = (args.dossier or ROOT / ('dist/annee-3-univers' if args.annuel else 'dist/demo-3e')).resolve()
    port = args.port if args.port is not None else (21158 if args.annuel else 21156)
    port_editor = args.port_editeur if args.port_editeur is not None else (21159 if args.annuel else 21157)
    os.environ.setdefault('EKOLE_KONTEXTE', str(KONTEXTE))
    try:
        if not (args.verifier or args.compiler_missions) and not target.exists():
            prepare(target, args.annuel)
        pack = load_pack(target)
        if (pack['id'] != PACK_ID or [row['id'] for row in pack['parcours']] != [GRADE]
                or set(pack['parcours'][0]['cours_ids']) != {row['id'] for row in pack['cours']}
                or len(pack['cours']) != 36):
            raise ValueError('Le dossier doit contenir la démo de 3e année uniquement.')
        if args.annuel and not (target / 'integrations/seances-enseignant.json').is_file():
            raise ValueError('Ce dossier contient la démo initiale. Utilisez un dossier du parcours annuel.')
        if args.preparer:
            return 0
        command = [sys.executable, str(ENGINE / 'launcher.py'), '--contenu', str(target),
                   '--activites-locales', str(target / 'catalogue.json'), '--edition',
                   '--port', str(port), '--port-editeur', str(port_editor)]
        if args.base_tentatives:
            command.extend(('--base-tentatives', str(args.base_tentatives.resolve())))
        if args.verifier:
            command.append('--verifier')
        elif args.compiler_missions:
            command.append('--compiler-missions')
        elif not args.sans_ouvrir:
            command.extend(('--ouvrir-parcours', GRADE))
        return subprocess.call(command)
    except (OSError, ValueError, KeyError, sqlite3.Error, subprocess.CalledProcessError) as error:
        parser.exit(1, f'[Ékole] {error}\n')


if __name__ == '__main__':
    raise SystemExit(main())
