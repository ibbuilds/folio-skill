"""Installation rename regressions; no host settings or network access."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('rename_installer', ROOT / 'scripts/install.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class RenameTests(unittest.TestCase):
    def seed(self, target, scope='project', host='codex'):
        bundle = installer.USER_HOSTS[host] if scope == 'user' else installer.HOSTS[host][0]
        old = target / bundle.replace('/folio-skill', '/design-kit')
        hashes = {}
        for relative in installer.PACKAGE:
            relative = 'PENPOT.md' if relative == 'CANVAS.md' else relative
            path = old / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            payload = ('previous managed resource: ' + relative).encode()
            path.write_bytes(payload)
            hashes[relative] = installer.digest(payload)
        (old / installer.LEGACY_MANIFEST).write_text(json.dumps(
            {'format': 1, 'name': 'design-kit', 'files': hashes, 'software': True}))
        (old / 'my-notes.txt').write_bytes(b'Keep my notes')
        if scope == 'project':
            instruction = target / installer.HOSTS[host][1]
            instruction.write_text('# Human instructions\n<!-- design-kit:begin -->\n'
                                   + bundle.replace('/folio-skill', '/design-kit')
                                   + '/SOFTWARE.md\n<!-- design-kit:end -->\nMore human instructions.\n')
        return old, target / bundle

    def snapshot(self, target):
        return {p.relative_to(target): p.read_bytes() for p in target.rglob('*') if p.is_file()}

    def test_project_and_user_migrations_preserve_notes_routing_and_read_only_check(self):
        for scope in ('project', 'user'):
            for host in installer.HOSTS:
                with self.subTest(scope=scope, host=host), tempfile.TemporaryDirectory() as folder:
                    target = Path(folder).resolve()
                    old, new = self.seed(target, scope, host)
                    args = {'target': target} if scope == 'project' else {'user_home': target}
                    before = self.snapshot(target)
                    self.assertTrue(installer.install(ROOT, scope=scope, host=host, check=True, **args))
                    self.assertEqual(before, self.snapshot(target))
                    installer.install(ROOT, scope=scope, host=host, **args)
                    self.assertFalse((old / 'SKILL.md').exists())
                    self.assertFalse((old / 'PENPOT.md').exists())
                    self.assertFalse((old / installer.LEGACY_MANIFEST).exists())
                    self.assertEqual(b'Keep my notes', (old / 'my-notes.txt').read_bytes())
                    self.assertEqual((ROOT / 'CANVAS.md').read_bytes(), (new / 'CANVAS.md').read_bytes())
                    manifest = json.loads((new / installer.MANIFEST).read_text())
                    self.assertEqual('folio-skill', manifest['name'])
                    self.assertTrue(manifest['software'])
                    if scope == 'project':
                        text = (target / installer.HOSTS[host][1]).read_text()
                        self.assertIn('# Human instructions', text)
                        self.assertIn('More human instructions.', text)
                        self.assertIn(new.relative_to(target).as_posix() + '/SOFTWARE.md', text)
                        self.assertNotIn('design-kit', text)
                    self.assertEqual([], installer.install(ROOT, scope=scope, host=host, **args))

    def test_customized_legacy_resource_blocks_every_mutation(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder).resolve()
            old, new = self.seed(target)
            (old / 'REFERENCES.md').write_bytes(b'My customized catalog')
            before = self.snapshot(target)
            with self.assertRaisesRegex(ValueError, 'Locally edited legacy'):
                installer.install(ROOT, target)
            self.assertEqual(before, self.snapshot(target))
            self.assertFalse(new.exists())

    def test_two_installed_names_are_not_silently_reconciled(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder).resolve()
            old, new = self.seed(target)
            new.mkdir()
            (new / 'SKILL.md').write_bytes(b'My separate skill')
            before = self.snapshot(target)
            with self.assertRaises(ValueError):
                installer.install(ROOT, target)
            self.assertEqual(before, self.snapshot(target))

    def test_failure_during_retirement_restores_both_sides_and_instructions(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder).resolve()
            old, new = self.seed(target)
            before = self.snapshot(target)
            unlink = Path.unlink
            def fail_manifest(path, *args, **kwargs):
                if path == old / installer.LEGACY_MANIFEST:
                    raise OSError('simulated retirement failure')
                return unlink(path, *args, **kwargs)
            with patch.object(Path, 'unlink', fail_manifest), self.assertRaises(OSError):
                installer.install(ROOT, target)
            self.assertEqual(before, self.snapshot(target))

    def test_unmanaged_legacy_entrypoint_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder).resolve()
            old, new = self.seed(target)
            path = old / installer.LEGACY_MANIFEST
            data = json.loads(path.read_text())
            data['files'].pop('SKILL.md')
            path.write_text(json.dumps(data))
            before = self.snapshot(target)
            with self.assertRaisesRegex(ValueError, 'Unmanaged legacy entrypoint'):
                installer.install(ROOT, target)
            self.assertEqual(before, self.snapshot(target))

    def test_both_canvas_routes_are_in_the_exported_package(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder).resolve()
            installer.install(ROOT, target)
            bundle = target / installer.HOSTS['codex'][0]
            self.assertEqual((ROOT / 'CANVAS.md').read_bytes(), (bundle / 'CANVAS.md').read_bytes())
            self.assertFalse((bundle / 'PENPOT.md').exists())


if __name__ == '__main__':
    unittest.main()
