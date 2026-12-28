#!/usr/bin/env python3
"""Point d'entrée des profils locaux Québec. Réutilise le constructeur et le moteur propriétaires."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
STAMP_FORMAT = 'ekole.qc.local-build-cache/1'
VERSION = re.compile(r'[0-9a-f]{32}')
IGNORE = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', '.pytest_cache', '.mypy_cache'}


def profile_name(value):
    return ''.join(ch for ch in unicodedata.normalize('NFKD', value.casefold())
                   if not unicodedata.combining(ch))


def choose_root(env, candidates, marker):
    configured = os.environ.get(env)
    roots = [Path(configured).expanduser()] if configured else candidates
    for candidate in roots:
        candidate = candidate.resolve()
        if (candidate / marker).is_file():
            return candidate
    raise ValueError(f'{env} : dépôt introuvable ({marker}). Définir le chemin propriétaire.')


def dependencies(root, simple=False):
    parent = root.parent
    engine = choose_root('EKOLE_MOTEUR', [parent / 'ekole', parent / 'Ekole'], 'launcher.py')
    env = {**os.environ, 'EKOLE_MOTEUR': str(engine), 'PYTHONDONTWRITEBYTECODE': '1'}
    paths = {'moteur': engine}
    if simple:
        return paths, env
    paths['kontexte'] = choose_root('EKOLE_KONTEXTE', [parent / 'Kontexte'], 'data/trames/catalogue-neutral-v0.2.json')
    paths['inkuisite'] = choose_root('EKOLE_INKUISITE', [parent / 'Inkuisite'], 'inkui/adapters/ekole.py')
    paths['spek'] = choose_root('EKOLE_SPEK', [parent.parent / 'Spek_Semantic-publishing/Spek',
                                                parent / 'Spek', parent / 'Spek_Semantic-publishing/Spek'],
                               'spek/__init__.py')
    env.update(EKOLE_KONTEXTE=str(paths['kontexte']), EKOLE_INKUISITE=str(paths['inkuisite']),
               EKOLE_SPEK=str(paths['spek']))
    light = os.environ.get('EKOLE_KONSTELLATION_LIGHT')
    candidates = [Path(light).expanduser()] if light else [
        parent.parent / 'Konstellation/Konstellation-Light',
        parent / 'Konstellation-Light', parent / 'Konstellation/Konstellation-Light',
    ]
    for candidate in candidates:
        candidate = candidate.resolve()
        if all((candidate / 'scripts' / name).is_file()
               for name in ('project-ekole-catalogue.mjs', 'build-semantic-preview.mjs')):
            if shutil.which('node'):
                paths['light'] = candidate
                env['EKOLE_KONSTELLATION_LIGHT'] = str(candidate)
                break
            if light:
                raise ValueError('Node est requis pour EKOLE_KONSTELLATION_LIGHT.')
    if light and 'light' not in paths:
        raise ValueError('EKOLE_KONSTELLATION_LIGHT désigne un dépôt incomplet.')
    return paths, env


def valid_file(path, root):
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'Fichier de cache/source invalide ou symbolique : {path}')


def iter_tree(directory):
    if not directory.exists() and not directory.is_symlink():
        return
    if directory.is_symlink():
        raise ValueError(f'Dossier symbolique interdit : {directory}')
    for current, dirs, files in os.walk(directory, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE)
        for d in dirs:
            if (Path(current) / d).is_symlink():
                raise ValueError(f'Dossier symbolique interdit : {Path(current) / d}')
        for name in sorted(files):
            if name.endswith(('.pyc', '.pyo', '.tmp', '.log')) or '.backup-' in name or '.tmp-' in name:
                continue
            yield Path(current) / name


def hash_files(root, paths):
    digest = hashlib.sha256()
    unique = sorted(set(paths), key=lambda p: p.relative_to(root).as_posix())
    for path in unique:
        valid_file(path, root)
        key = path.relative_to(root).as_posix().encode('utf-8')
        digest.update(len(key).to_bytes(4, 'big') + key)
        item = hashlib.sha256()
        with path.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                item.update(chunk)
        digest.update(item.digest())
    return {'sha256': digest.hexdigest(), 'files': len(unique)}


def glob_all(root, patterns):
    return [p for pattern in patterns for p in root.glob(pattern) if p.is_file() or p.is_symlink()]


def source_signature(root, paths):
    # Only inputs of the existing build; never hash SQLite, published pupil lessons or
    # general visual-production banks: those are consumed independently by the runtime.
    pack_inputs = glob_all(root, [
        'pack.json', 'cours/*.json', 'site/data/cours/*.json', 'activites/*/canon/domain/activity.json',
        'data/*.json', 'organisation/pages/*.json', 'integrations/graphe.json', 'outils/*.py',
        'kristals/*/authoring/CONTRAT_PEDAGOGIQUE.json', 'kristals/*/evaluation/BANQUE_ITEMS.json',
        'kristals/*/experience/ATELIERS_V12.json', 'kristals/*/experience/REVUE_IMAGES_V12.json',
        'ressources_pilotes_originaux/kristals/*/authoring/CONTRAT_PEDAGOGIQUE.json',
    ])
    for folder in ['outils/b2_pipeline', 'outils/spek-layouts']:
        pack_inputs.extend(iter_tree(root / folder))
    # A micro-world compiler may import an approved image's digest/alt. Include
    # its referenced image, if present, rather than thousands of unrelated rasters.
    for manifest in root.glob('kristals/*/experience/ATELIERS_V12.json'):
        valid_file(manifest, root)
        for world in json.loads(manifest.read_bytes()).get('micro_mondes', []):
            rel = Path(world['image_path'])
            if rel.is_absolute() or '..' in rel.parts:
                raise ValueError(f'Chemin de micro-monde invalide : {manifest}')
            item = manifest.parents[1] / rel
            if item.is_file() or item.is_symlink():
                pack_inputs.append(item)

    signatures = {'quebec': hash_files(root, pack_inputs)}
    groups = {
        'moteur': (['*.py', 'legacy/tools/compiler_mondes_v12.py'], []),
        'kontexte': ([], ['data', 'integrations/ekole/missions']),
        'inkuisite': (['pyproject.toml'], ['inkui', 'schemas']),
        'spek': (['pyproject.toml', 'requirements.txt'], ['spek', 'layouts', 'template_library']),
        'light': (['*.mjs', '*.js', '*.json'], ['scripts', 'src', 'public', 'assets', 'data']),
    }
    for label, location in paths.items():
        patterns, folders = groups[label]
        files = glob_all(location, patterns)
        for folder in folders:
            files.extend(iter_tree(location / folder))
        signatures[label] = hash_files(location, files)
    try:
        pillow = importlib.metadata.version('Pillow')
    except importlib.metadata.PackageNotFoundError:
        pillow = None
    signatures['runtime'] = {'python': list(sys.version_info[:3]), 'pillow': pillow}
    if 'light' in paths:
        signatures['runtime']['node'] = subprocess.check_output(['node', '--version'], text=True).strip()
    return signatures


def artifact_signature(work):
    catalogue = work / 'catalogue.json'
    valid_file(catalogue, work)
    raw = catalogue.read_bytes()
    data = json.loads(raw)
    if (not isinstance(data, dict) or data.get('format') != 'ekole.local-activity-catalogue/1'
            or not isinstance(data.get('entries'), list) or not data['entries']):
        raise ValueError('Catalogue local incomplet.')
    versions = set()
    for entry in data['entries']:
        parts = Path(entry['bundle']).parts
        if len(parts) < 3 or parts[0] != 'versions' or not VERSION.fullmatch(parts[1]) or '..' in parts:
            raise ValueError('Référence de version locale invalide.')
        versions.add(parts[1])
    if len(versions) != 1:
        raise ValueError('Le catalogue mélange plusieurs versions.')
    version = versions.pop()
    folder = work / 'versions' / version
    if folder.is_symlink() or not folder.is_dir() or not folder.resolve().is_relative_to(work.resolve()):
        raise ValueError('Version de catalogue indisponible.')
    return {'catalogue_sha256': hashlib.sha256(raw).hexdigest(), 'version': version,
            'artifacts': hash_files(work, iter_tree(folder))}


def run_command(args, env, quiet=False):
    # Inherit the operator's output on an actual build/start. On a stale cache
    # verification report the reason, but never accept an unsuccessful verifier.
    if quiet:
        result = subprocess.run(args, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding='utf-8', errors='replace')
        if result.returncode:
            raise ValueError(f'Vérificateur moteur : {result.stdout.strip()[-1600:]}')
    else:
        subprocess.run(args, env=env, check=True)


def verify_engine(root, paths, env, work=None):
    args = [sys.executable, str(paths['moteur'] / 'launcher.py'), '--contenu', str(root), '--verifier']
    if work is not None:
        args += ['--activites-locales', str(work / 'catalogue.json')]
    run_command(args, env, quiet=True)


def atomic_stamp(path, value):
    if path.is_symlink():
        raise ValueError(f'Marqueur symbolique interdit : {path}')
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                         prefix='.cache-', suffix='.tmp', delete=False) as handle:
            name = Path(handle.name)
            json.dump(value, handle, sort_keys=True, ensure_ascii=False, indent=2)
            handle.write('\n')
        os.replace(name, path)
    finally:
        if name is not None:
            name.unlink(missing_ok=True)


def check_cache(root, paths, env, work, before):
    try:
        stamp_path = work / 'cache-sources.json'
        valid_file(stamp_path, work)
        stamp = json.loads(stamp_path.read_bytes())
        if not isinstance(stamp, dict) or stamp.get('format') != STAMP_FORMAT or stamp.get('sources') != before:
            return False, 'Sources ou dépendances modifiées (ou ancien format du marqueur).'
        artifact = artifact_signature(work)
        if stamp.get('sorties') != artifact:
            return False, 'Catalogue ou sorties compilées modifiés.'
        verify_engine(root, paths, env, work)
        if artifact_signature(work) != artifact or source_signature(root, paths) != before:
            return False, 'Modification concurrente détectée pendant la vérification.'
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return False, str(exc)
    return True, 'Catalogue vérifié, sources et sorties identiques.'


@contextmanager
def build_lock(work):
    if work.is_symlink():
        raise ValueError('Catalogue local symbolique interdit.')
    work.mkdir(exist_ok=True, parents=True)
    file = work / '.preparation.lock'
    if file.is_symlink():
        raise ValueError('Verrou symbolique interdit.')
    with file.open('a+b') as handle:
        try:
            if os.name == 'nt':
                import msvcrt
                if not handle.tell():
                    handle.write(b'0')
                    handle.flush()
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise ValueError('Une autre préparation est en cours; terminer puis relancer.') from exc
        try:
            yield
        finally:
            if os.name == 'nt':
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def prepare(root, paths, env, work, *, allow_build, force=False):
    if not work.resolve().is_relative_to(root.resolve()):
        raise ValueError('Catalogue local hors du pack.')
    if work.is_symlink() or work.parent.is_symlink():
        raise ValueError('Chemin de sortie symbolique interdit.')
    if not allow_build and not work.is_dir():
        raise ValueError('Catalogue non préparé. Lancer le profil Préparation.')
    with build_lock(work):
        before = source_signature(root, paths)
        valid, reason = check_cache(root, paths, env, work, before) if not force else (False, 'Rebuild explicite.')
        if valid:
            print('[QUÉBEC] Réutilisation : ' + reason, flush=True)
            return
        print('[QUÉBEC] Cache à préparer : ' + reason, flush=True)
        if not allow_build:
            raise ValueError('Catalogue absent, obsolète ou invalide. Lancer Préparation.')
        cmd = [sys.executable, str(root / 'outils/construire_ecole.py'), '--out', str(work)]
        if 'light' in paths:
            cmd += ['--konstellation-light', str(paths['light'])]
        run_command(cmd, env)
        # Re-check inputs after compilation. Do not label a concurrently changed
        # build fresh, or replace a valid stamp on a failed build.
        if source_signature(root, paths) != before:
            raise ValueError('Sources modifiées pendant la construction. Relancer Préparation.')
        verify_engine(root, paths, env, work)
        artifact = artifact_signature(work)
        if source_signature(root, paths) != before:
            raise ValueError('Sources modifiées pendant la vérification. Relancer Préparation.')
        atomic_stamp(work / 'cache-sources.json', {'format': STAMP_FORMAT, 'sources': before,
                                                   'sorties': artifact})
        print('[QUÉBEC] Catalogue compilé et vérifié. Base locale conservée.', flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profil', type=profile_name, choices=['preparation', 'enseignant', 'eleve', 'simple'],
                        default='eleve')
    parser.add_argument('--rebuild', action='store_true', help='Reconstruction explicite (aucune suppression du stockage local)')
    parser.add_argument('--sans-ouvrir', action='store_true')
    parser.add_argument('--ouvrir', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--verifier-seulement', '--verifier', action='store_true',
                        help='Vérification sans construction ni serveur.')
    parser.add_argument('--port', type=int, default=21150)
    parser.add_argument('--port-editeur', type=int, default=21151)
    parser.add_argument('--edition', action='store_true', help='Compatibilité historique : profil simple uniquement.')
    parser.add_argument('--sans-editeur', action='store_true', help='Compatibilité historique : profil simple uniquement.')
    args = parser.parse_args(argv)
    if args.rebuild and (args.verifier_seulement or args.profil == 'simple'):
        parser.error('--rebuild exige un profil cumulatif et exclut --verifier-seulement.')
    if args.profil != 'simple' and (args.edition or args.sans_editeur):
        parser.error('Les droits sont déterminés par --profil; --edition et --sans-editeur sont réservés à simple.')
    if not 1 <= args.port <= 65535 or not 1 <= args.port_editeur <= 65535 or args.port == args.port_editeur:
        parser.error('Ports incorrects ou identiques.')
    root = ROOT
    work = root / 'dist/ecole-locale'
    try:
        paths, env = dependencies(root, simple=args.profil == 'simple')
        if args.profil != 'simple':
            allow = not args.verifier_seulement and (args.profil in ('preparation', 'enseignant') or args.rebuild)
            prepare(root, paths, env, work, allow_build=allow, force=args.rebuild)
        elif args.verifier_seulement:
            verify_engine(root, paths, env)
            print('[QUÉBEC] Pack simple vérifié.')
        if args.profil == 'preparation' or args.verifier_seulement:
            return 0
        cmd = [sys.executable, str(paths['moteur'] / 'launcher.py'), '--contenu', str(root),
               '--port', str(args.port), '--port-editeur', str(args.port_editeur)]
        if args.profil != 'simple':
            cmd += ['--activites-locales', str(work / 'catalogue.json')]
        if args.profil == 'enseignant' or (args.profil == 'simple' and args.edition):
            cmd += ['--edition']
        if args.profil == 'eleve' or (args.profil == 'simple' and args.sans_editeur):
            cmd += ['--sans-editeur']
        if not args.sans_ouvrir:
            cmd += ['--ouvrir']
        run_command(cmd, env)
        return 0
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError, subprocess.CalledProcessError, TypeError, KeyError) as exc:
        print('[QUÉBEC] ' + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
