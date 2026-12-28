"""Cache source/artefact et profils; fixtures privées, aucun vrai serveur ni publication."""
from __future__ import annotations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'outils'))
import lancer_ecole as cli


class UnifiedTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.work = self.root / 'dist/ecole-locale'
        self.work.mkdir(parents=True)
        self.db = self.work / 'tentatives.sqlite3'
        self.db.write_bytes(b'fixture-preserve')
        self.source = self.root / 'pack.json'
        self.source.write_text('{}', encoding='utf-8')
        self.builds = 0
        self.verifies = 0
        self.failed = False
        self.paths = {'moteur': self.root}
        self.env = {}
        self.addCleanup(patch.stopall)
        patch.object(cli, 'run_command', side_effect=self.command).start()
        patch.object(cli, 'verify_engine', side_effect=self.verify).start()
        patch.object(cli, 'source_signature', side_effect=lambda *_: cli.hash_files(self.root, [self.source])).start()

    def command(self, args, env):
        self.builds += 1
        if self.failed:
            raise subprocess.CalledProcessError(2, args)
        version = f'{self.builds:032x}'
        bundle = self.work / 'versions' / version / 'private.json'
        bundle.parent.mkdir(parents=True)
        bundle.write_text('{"test":true}', encoding='utf-8')
        (self.work / 'catalogue.json').write_text(json.dumps({
            'format': 'ekole.local-activity-catalogue/1',
            'entries': [{'bundle': bundle.relative_to(self.work).as_posix()}],
        }), encoding='utf-8')

    def verify(self, *args):
        self.verifies += 1

    def prepare(self, allow_build=True, force=False):
        cli.prepare(self.root, self.paths, self.env, self.work, allow_build=allow_build, force=force)

    def test_reuse_and_force_preserve_database_and_previous_version(self):
        self.prepare()
        self.assertEqual(self.builds, 1)
        self.prepare()
        self.assertEqual(self.builds, 1)
        self.prepare(allow_build=False)
        self.assertEqual(self.builds, 1)
        self.prepare(force=True)
        self.assertEqual(self.builds, 2)
        self.assertTrue((self.work / 'versions' / ('0' * 31 + '1')).is_dir())
        self.assertEqual(self.db.read_bytes(), b'fixture-preserve')
        self.assertGreater(self.verifies, 2)

    def test_stale_source_and_corrupt_artifact_refused_without_implicit_build(self):
        self.prepare()
        self.source.write_text('{"changed":true}', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.prepare(allow_build=False)
        self.assertEqual(self.builds, 1)
        self.prepare()
        self.assertEqual(self.builds, 2)
        bundle = self.work / 'versions' / ('0' * 31 + '2') / 'private.json'
        bundle.write_text('{"tampered":true}', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.prepare(allow_build=False)
        self.assertEqual(self.builds, 2)

    def test_failed_build_does_not_refresh_stamp(self):
        self.prepare()
        stamp = self.work / 'cache-sources.json'
        first = stamp.read_bytes()
        self.source.write_text('{"modified":true}', encoding='utf-8')
        self.failed = True
        with self.assertRaises(subprocess.CalledProcessError):
            self.prepare()
        self.assertEqual(stamp.read_bytes(), first)
        self.assertEqual(self.db.read_bytes(), b'fixture-preserve')

    def test_profile_routes_do_not_enable_editor_in_pupil_mode(self):
        with patch.object(cli, 'ROOT', self.root), patch.object(cli, 'dependencies', return_value=(self.paths, {})), \
                patch.object(cli, 'prepare') as prep, patch.object(cli, 'run_command') as run:
            self.assertEqual(cli.main(['--profil', 'Élève', '--sans-ouvrir']), 0)
            args = run.call_args.args[0]
            self.assertIn('--sans-editeur', args)
            self.assertNotIn('--edition', args)
            self.assertFalse(prep.call_args.kwargs['allow_build'])
            self.assertEqual(cli.main(['--profil', 'enseignant', '--sans-ouvrir']), 0)
            self.assertIn('--edition', run.call_args.args[0])
            self.assertTrue(prep.call_args.kwargs['allow_build'])
            run.reset_mock()
            self.assertEqual(cli.main(['--profil', 'préparation']), 0)
            run.assert_not_called()  # main delegates build/verify, never opens a server


if __name__ == '__main__':
    unittest.main()
