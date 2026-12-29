"""Compile le plan annuel de 3e année et ses projections élève et enseignant."""

from collections import Counter
import re

WINDOWS = {
    'qc-pri-fr-006': (1, 19), 'qc-pri-fr-009': (4, 27), 'qc-pri-fr-014': (3, 24),
    'qc-pri-fr-016': (8, 32), 'qc-pri-fr-021': (5, 35),
    'qc-pri-ma-005': (1, 15), 'qc-pri-ma-019': (3, 23), 'qc-pri-ma-010': (2, 21),
    'qc-pri-ma-008': (8, 22), 'qc-pri-ma-009': (12, 30), 'qc-pri-ma-012': (14, 33),
    'qc-pri-ma-018': (9, 35), 'qc-pri-ma-031': (5, 32),
    'qc-pri-st-008': (2, 25), 'qc-pri-st-009': (8, 31), 'qc-pri-st-010': (16, 35),
    'qc-pri-ccq-005': (2, 19), 'qc-pri-ccq-006': (18, 35),
    'qc-pri-us-007': (3, 25), 'qc-pri-us-008': (12, 35),
    'qc-pri-eps-005': (1, 33),
    'qc-pri-ad-004': (3, 22), 'qc-pri-ad-005': (19, 35),
    'qc-pri-ap-004': (1, 20), 'qc-pri-ap-005': (17, 34),
    'qc-pri-da-004': (6, 25), 'qc-pri-da-005': (19, 35),
    'qc-pri-mu-004': (5, 20), 'qc-pri-mu-005': (16, 33),
    'qc-pri-ale-006': (1, 22), 'qc-pri-ale-007': (15, 35),
    'qc-pri-als-005': (2, 22), 'qc-pri-als-006': (16, 35),
    'qc-pri-fls-005': (3, 23), 'qc-pri-fls-006': (12, 34),
    'qc-pri-ilss-005': (1, 35),
}
SESSION_FIELDS = {'id', 'titre', 'objectif', 'duree', 'materiel', 'modelage', 'pratique',
                  'transfert', 'critere', 'correction', 'question', 'sources', 'repere'}
PRIVATE_FIELDS = {'correction', 'question', 'sources'}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def load_sessions(data, courses, read, source_root):
    sessions = {}
    for name in ('langues', 'math-sciences', 'arts-societe'):
        path = data / f'sequences-{name}.json'
        rows = read(path)
        if not isinstance(rows, dict) or sessions.keys() & rows.keys():
            raise ValueError(f'Cours en double ou fichier de séquences invalide : {path.name}')
        sessions.update(rows)
    if set(sessions) != set(courses) or set(WINDOWS) != set(courses):
        raise ValueError('Les séquences et le calendrier doivent couvrir exactement les 36 cours de 3e année.')
    for cid, items in sessions.items():
        start, end = WINDOWS[cid]
        if not isinstance(items, list) or not 3 <= len(items) <= end - start + 1:
            raise ValueError(f'Nombre de séances incompatible avec le calendrier : {cid}')
        seen = set()
        for item in items:
            if not isinstance(item, dict) or set(item) != SESSION_FIELDS:
                raise ValueError(f'Champs de séance incomplets pour {cid}')
            sid = item['id']
            if not isinstance(sid, str) or not re.fullmatch(r'[a-z][a-z0-9-]{0,52}', sid) or sid in seen:
                raise ValueError(f'Identifiant de séance invalide ou dupliqué : {cid}/{sid}')
            seen.add(sid)
            for key in ('titre', 'objectif', 'modelage', 'pratique', 'transfert', 'critere', 'correction', 'repere'):
                if not nonempty(item[key]):
                    raise ValueError(f'Champ {key} manquant : {cid}/{sid}')
            if type(item['duree']) is not int or not 10 <= item['duree'] <= 120:
                raise ValueError(f'Durée invalide : {cid}/{sid}')
            for key in ('materiel', 'sources'):
                if not isinstance(item[key], list) or not item[key] or not all(map(nonempty, item[key])):
                    raise ValueError(f'Liste {key} vide ou invalide : {cid}/{sid}')
            for reference in item['sources']:
                if (not re.fullmatch(r'qc-pri-[a-z]+-\d{3}', reference)
                        or not (source_root / 'cours' / f'{reference}.json').is_file()):
                    raise ValueError(f'Cours source inconnu : {cid}/{sid}, {reference}')
            question = item['question']
            if (not isinstance(question, dict) or set(question) != {'enonce', 'choix', 'reponse', 'explication'}
                    or not nonempty(question['enonce']) or not nonempty(question['explication'])
                    or not isinstance(question['choix'], list) or len(question['choix']) != 3
                    or not all(map(nonempty, question['choix'])) or len(set(question['choix'])) != 3
                    or type(question['reponse']) is not int or not 0 <= question['reponse'] < 3):
                raise ValueError(f'Question invalide : {cid}/{sid}')
    return sessions


def activity_id(cid, session):
    return f'seance-3e-{cid.removeprefix("qc-pri-")}-{session["id"]}'


def additive_facts():
    # Zéro, 1 et 2, doubles, compléments à dix, quasi-doubles, autres.
    def strategy(a, b):
        smaller, larger = sorted((a, b))
        if smaller <= 2:
            return smaller
        if a == b:
            return 3
        if a + b == 10:
            return 4
        if larger - smaller == 1:
            return 5
        return 6

    facts = sorted(((a, b) for a in range(11) for b in range(11)),
                   key=lambda pair: (strategy(*pair), sum(pair), pair))
    for week in range(36):
        start = week * 4
        yield [facts[(start + offset) % len(facts)] for offset in range(4)]


def session_weeks(sessions):
    schedules = {}
    for cid, items in sessions.items():
        start, end = WINDOWS[cid]
        schedules[cid] = [start + round((end - start) * offset / (len(items) - 1)) for offset in range(len(items))]
    totals = Counter(week for weeks in schedules.values() for week in weeks)
    for cid, weeks in schedules.items():
        start, end = WINDOWS[cid]
        for index, current in enumerate(weeks):
            earliest = max(start, current - 2, weeks[index - 1] + 1 if index else start)
            latest = min(end, current + 2, weeks[index + 1] - 1 if index + 1 < len(weeks) else end)
            proposed = min(range(earliest, latest + 1), key=lambda week: (totals[week], abs(week - current), week))
            if totals[current] > totals[proposed] + 1:
                totals[current] -= 1
                totals[proposed] += 1
                weeks[index] = proposed
    return schedules


def annual_plan(plan, sessions, courses, literacy_routines):
    if len(literacy_routines) != 36 or not all(map(nonempty, literacy_routines)):
        raise ValueError('Il faut une routine de français par semaine.')
    by_week = [[] for _ in plan['semaines']]
    public_sessions = {}
    teacher_sessions = {}
    schedules = session_weeks(sessions)
    for cid, items in sessions.items():
        public_sessions[cid] = []
        teacher_sessions[cid] = []
        for week, item in zip(schedules[cid], items, strict=True):
            ref = {'cours': cid, 'id': item['id'], 'titre': item['titre'], 'duree': item['duree']}
            by_week[week - 1].append(ref)
            extra = {'semaine': week, 'activite': activity_id(cid, item)}
            public_sessions[cid].append({**{key: value for key, value in item.items()
                                             if key not in PRIVATE_FIELDS}, **extra})
            teacher_sessions[cid].append({**item, **extra})

    for number, (week, scheduled, facts, literacy) in enumerate(
            zip(plan['semaines'], by_week, additive_facts(), literacy_routines, strict=True), 1):
        week['seances'] = sorted(scheduled, key=lambda ref: courses[ref['cours']]['discipline'])
        additions = '; '.join(f'{a} + {b}' for a, b in facts)
        week['routines'] = [
            {'titre': 'Lire, écrire ou parler', 'consigne': literacy},
            {'titre': 'Faits additifs', 'consigne': f'Calcule {additions}. Pour deux sommes, écris une '
             'soustraction de la même famille. Explique une stratégie et note un fait à reprendre.',
             'faits': facts},
        ]
        if number in (9, 18, 27, 36):
            week['reflexion'] = ['Conserve une production, une correction et une explication courte.',
                                 'Choisis une notion à reprendre et indique comment tu vérifieras ton progrès.']
    plan['titre'] = 'Le plan annuel de 3e année'
    plan['avertissement'] = 'Plan annuel et ressources de 3e année en version candidate. Revue pédagogique à consigner.'
    plan['seances'] = public_sessions
    return {'format': 'ekole.plan-annuel-enseignant/1', 'statut': 'pilote_a_valider',
            'semaines': plan['semaines'], 'seances': teacher_sessions}
