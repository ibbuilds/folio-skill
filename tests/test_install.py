"""Offline package tests; they do not evaluate model behavior or visual quality."""
import importlib.util
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("folio_skill_install", ROOT / "scripts/install.py")
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        # Normalize Windows 8.3 aliases before comparing planned write paths.
        root = Path(self.temp.name).resolve()
        self.source, self.target = root / "kit", root / "project"
        self.source.mkdir()
        self.target.mkdir()
        # Small deterministic fixtures exercise the real installer, not any LLM.
        for relative in installer.PACKAGE:
            path = self.source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("fixture for " + relative + "\n", encoding="utf-8")
        self.dest = self.target / ".agents/skills/folio-skill"

    def test_install_copies_complete_bundle_and_adds_pointer(self):
        installer.install(self.source, self.target)
        for relative in installer.PACKAGE:
            self.assertEqual((self.source / relative).read_bytes(), (self.dest / relative).read_bytes())
        self.assertIn(".agents/skills/folio-skill/SKILL.md", (self.target / "AGENTS.md").read_text())

    def seed_retired_file(self, edited=False):
        installer.install(self.source, self.target)
        retired = self.dest / installer.RETIRED[0]
        original = b"previous managed icon catalog\n"
        retired.write_bytes(original)
        manifest = self.dest / installer.MANIFEST
        data = json.loads(manifest.read_text())
        data["files"][installer.RETIRED[0]] = installer.digest(original)
        manifest.write_text(json.dumps(data))
        if edited:
            retired.write_bytes(b"user edited icon catalog\n")
        return retired

    def test_retirement_preview_is_read_only_and_update_is_idempotent(self):
        retired = self.seed_retired_file()
        before = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        planned = installer.install(self.source, self.target, check=True)
        self.assertIn((retired, None), planned)
        self.assertEqual(before, {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()})
        installer.install(self.source, self.target)
        self.assertFalse(retired.exists())
        self.assertNotIn(installer.RETIRED[0], json.loads((self.dest / installer.MANIFEST).read_text())["files"])
        self.assertEqual([], installer.install(self.source, self.target))

    def test_edited_retired_file_blocks_all_mutations(self):
        self.seed_retired_file(edited=True)
        (self.source / "SKILL.md").write_text("incoming change")
        before = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        with self.assertRaisesRegex(ValueError, "refusing removal"):
            installer.install(self.source, self.target)
        self.assertEqual(before, {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()})

    def test_failed_update_restores_retired_file(self):
        self.seed_retired_file()
        before = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        real_write = installer.atomic_write
        def fail_manifest(path, payload):
            if path.name == installer.MANIFEST:
                raise OSError("simulated manifest failure")
            real_write(path, payload)
        with patch.object(installer, "atomic_write", side_effect=fail_manifest):
            with self.assertRaises(OSError):
                installer.install(self.source, self.target)
        self.assertEqual(before, {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()})

    def test_runtime_migration_removes_all_unchanged_managed_legacy_resources(self):
        for relative in installer.RETIRED:
            path = self.source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"legacy managed resource\n")
        with patch.object(installer, "PACKAGE", installer.PACKAGE + installer.RETIRED):
            installer.install(self.source, self.target)
        local_note = self.dest / "local-note.txt"
        local_note.write_bytes(b"preserve human notes\n")
        planned = installer.install(self.source, self.target, check=True)
        self.assertEqual({self.dest / p for p in installer.RETIRED},
                         {path for path, payload in planned if payload is None})
        self.assertTrue(all((self.dest / p).is_file() for p in installer.RETIRED))
        installer.install(self.source, self.target)
        self.assertTrue(all(not (self.dest / p).exists() for p in installer.RETIRED))
        self.assertTrue(all((self.source / p).is_file() for p in installer.RETIRED))
        self.assertEqual(b"preserve human notes\n", local_note.read_bytes())
        self.assertEqual([], installer.install(self.source, self.target, check=True))

    def test_repeat_install_is_no_op(self):
        installer.install(self.source, self.target)
        self.assertEqual([], installer.install(self.source, self.target))

    def test_user_scope_installs_at_each_native_location_without_global_instructions(self):
        for host, relative in installer.USER_HOSTS.items():
            with self.subTest(host=host), tempfile.TemporaryDirectory() as folder:
                home = Path(folder).resolve()
                preserved = {name: ("# Existing " + name + "\n").encode()
                             for name in ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "GEMINI.md")}
                for name, content in preserved.items():
                    (home / name).write_bytes(content)
                planned = installer.install(self.source, scope="user", host=host, user_home=home)
                bundle = home / relative
                self.assertTrue(planned)
                self.assertTrue(all(path.is_relative_to(bundle) for path, _ in planned))
                for resource in installer.PACKAGE:
                    self.assertEqual((self.source / resource).read_bytes(), (bundle / resource).read_bytes())
                for name, content in preserved.items():
                    self.assertEqual(content, (home / name).read_bytes())
                self.assertFalse((home / ".design").exists())
                self.assertEqual([], installer.install(self.source, scope="user", host=host, user_home=home))

    def test_user_scope_check_and_updates_preserve_local_edits(self):
        self.assertTrue(installer.install(self.source, scope="user", user_home=self.target, check=True))
        self.assertEqual([], list(self.target.iterdir()))
        installer.install(self.source, scope="user", user_home=self.target)
        (self.source / "TASTE.md").write_text("Improved guidance\n")
        installer.install(self.source, scope="user", user_home=self.target)
        self.assertEqual("Improved guidance\n", (self.dest / "TASTE.md").read_text())
        (self.dest / "TASTE.md").write_text("Human customization\n")
        (self.source / "TASTE.md").write_text("Another update\n")
        with self.assertRaisesRegex(ValueError, "refusing overwrite"):
            installer.install(self.source, scope="user", user_home=self.target)
        self.assertEqual("Human customization\n", (self.dest / "TASTE.md").read_text())

    def test_user_scope_rejects_ambiguous_target_and_project_only_flags(self):
        for arguments in ({"scope": "user", "target": self.target},
                          {"scope": "project", "target": self.target, "user_home": self.target},
                          {"scope": "user", "user_home": self.target, "with_software": True},
                          {"scope": "unknown", "target": self.target}):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                installer.install(self.source, **arguments)
        self.assertEqual([], list(self.target.iterdir()))

    def test_user_scope_cli_uses_explicit_profile_and_check_is_read_only(self):
        command = [sys.executable, str(ROOT / "scripts/install.py"), "--scope", "user",
                   "--user-home", str(self.target), "--host", "claude-code"]
        checked = subprocess.run(command + ["--check"], capture_output=True, text=True, timeout=15)
        self.assertEqual(1, checked.returncode, checked.stdout + checked.stderr)
        self.assertEqual([], list(self.target.iterdir()))
        installed = subprocess.run(command, capture_output=True, text=True, timeout=15)
        self.assertEqual(0, installed.returncode, installed.stdout + installed.stderr)
        self.assertTrue((self.target / installer.USER_HOSTS["claude-code"] / "SKILL.md").is_file())
        self.assertFalse((self.target / "CLAUDE.md").exists())

    def test_default_user_home_and_shared_openai_google_bundle(self):
        with patch.object(installer.Path, "home", return_value=self.target):
            installer.install(self.source, scope="user", host="codex")
            self.assertEqual([], installer.install(self.source, scope="user", host="gemini-cli"))
        self.assertFalse((self.target / "AGENTS.md").exists())
        self.assertFalse((self.target / "GEMINI.md").exists())

    def test_platform_adapters_preserve_their_project_instructions(self):
        for host, instruction in (("claude-code", "CLAUDE.md"), ("gemini-cli", "GEMINI.md"), ("antigravity", "GEMINI.md")):
            with self.subTest(host=host), tempfile.TemporaryDirectory() as folder:
                target = Path(folder).resolve()
                path = target / instruction
                original = b"# Human instructions\r\nPreserve my system.\r\n"
                path.write_bytes(original)
                installer.install(self.source, target, with_software=True, host=host)
                bundle = installer.HOSTS[host][0]
                self.assertTrue(path.read_bytes().startswith(original))
                self.assertIn(bundle + "/SKILL.md", path.read_text())
                self.assertIn(bundle + "/SOFTWARE.md", path.read_text())
                self.assertTrue((target / bundle / "scripts/setup_mcp.py").is_file())
                self.assertFalse((target / "AGENTS.md").exists())
                self.assertEqual([], installer.install(self.source, target, host=host))

    def test_openai_google_adapters_share_one_managed_bundle(self):
        installer.install(self.source, self.target, host="codex")
        original = (self.target / "AGENTS.md").read_bytes()
        changes = installer.install(self.source, self.target, host="gemini-cli")
        self.assertEqual([self.target / "GEMINI.md"], [p for p, _ in changes])
        self.assertEqual(original, (self.target / "AGENTS.md").read_bytes())
        self.assertEqual([], installer.install(self.source, self.target, host="antigravity"))
        self.assertEqual([], installer.install(self.source, self.target, host="codex"))

    def test_unsupported_host_cannot_create_a_bundle(self):
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            installer.install(self.source, self.target, host="cursor")
        self.assertEqual([], list(self.target.iterdir()))

    def test_software_is_opt_in_on_new_install(self):
        installer.install(self.source, self.target)
        self.assertNotIn(installer.SOFTWARE_RULE, (self.target / "AGENTS.md").read_text())

    def test_software_install_survives_ordinary_updates(self):
        installer.install(self.source, self.target, with_software=True)
        original = (self.target / "AGENTS.md").read_bytes()
        self.assertIn(installer.SOFTWARE_RULE.encode(), original)
        (self.source / "SOFTWARE.md").write_text("Updated engineering workflow")
        installer.install(self.source, self.target)
        self.assertEqual(original, (self.target / "AGENTS.md").read_bytes())
        self.assertEqual("Updated engineering workflow", (self.dest / "SOFTWARE.md").read_text())
        self.assertEqual([], installer.install(self.source, self.target))

    def test_software_pointer_can_be_enabled_and_disabled_without_losing_rules(self):
        before, after = "# Project\nPreserve contracts.\n", "\nKeep tests.\n"
        (self.target / "AGENTS.md").write_text(before)
        installer.install(self.source, self.target)
        agents = self.target / "AGENTS.md"
        agents.write_text(agents.read_text() + after)
        installer.install(self.source, self.target, with_software=True)
        self.assertIn(installer.SOFTWARE_RULE, agents.read_text())
        installer.install(self.source, self.target, with_software=False)
        self.assertEqual(before + installer.POINTER + after, agents.read_text())
        self.assertEqual([], installer.install(self.source, self.target, with_software=False))

    def test_check_software_route_does_not_write(self):
        installer.install(self.source, self.target)
        agents = self.target / "AGENTS.md"
        before = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        planned = installer.install(self.source, self.target, check=True, with_software=True)
        self.assertEqual({agents, self.dest / installer.MANIFEST}, {path for path, _ in planned})
        self.assertEqual(before, {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()})

    def test_project_prose_cannot_silently_enable_software_route(self):
        text = "Reference only: .agents/skills/folio-skill/SOFTWARE.md\n"
        (self.target / "AGENTS.md").write_text(text)
        installer.install(self.source, self.target)
        self.assertEqual(text + installer.POINTER, (self.target / "AGENTS.md").read_text())
        self.assertEqual([], installer.install(self.source, self.target))

    def test_update_from_previous_bundle_adds_new_resources(self):
        added = {
            "APPROACHES.md", "IMAGE_WORKFLOW.md", "COMPONENT_LIBRARY.md", "FOUNDATION.md",
            "REFERENCE_ROUTER.md", "SOFTWARE.md", "PRODUCT_DELIVERY.md",
            "scripts/reference_scope.py", "tests/test_reference_scope.py", "CANVAS.md",
            "HOSTS.md", "PROVIDERS.md", "scripts/setup_mcp.py", "tests/test_setup_mcp.py",
        }
        old_package = tuple(path for path in installer.PACKAGE if path not in added)
        with patch.object(installer, "PACKAGE", old_package):
            installer.install(self.source, self.target)
        manifest = self.dest / installer.MANIFEST
        previous = json.loads(manifest.read_text())
        previous.pop("software")
        manifest.write_text(json.dumps(previous))
        self.assertFalse((self.dest / "SOFTWARE.md").exists())
        installer.install(self.source, self.target, with_software=True)
        for relative in added:
            self.assertEqual((self.source / relative).read_bytes(), (self.dest / relative).read_bytes())
        self.assertIn(installer.SOFTWARE_RULE, (self.target / "AGENTS.md").read_text())
        self.assertEqual([], installer.install(self.source, self.target))

    def test_check_does_not_write(self):
        self.assertTrue(installer.install(self.source, self.target, check=True))
        self.assertEqual([], list(self.target.iterdir()))

    def test_target_instructions_and_legacy_brief_survive(self):
        original = b"# Project\r\nKeep my instructions.\r\n"
        (self.target / "AGENTS.md").write_bytes(original)
        legacy = self.target / ".design-kit/BRIEF.md"
        legacy.parent.mkdir()
        legacy.write_text("Actual product facts")
        installer.install(self.source, self.target)
        self.assertTrue((self.target / "AGENTS.md").read_bytes().startswith(original))
        self.assertEqual("Actual product facts", legacy.read_text())

    def test_utf8_project_instructions_and_resources_survive_update(self):
        original = "# Project\nApproved typography and navigation — café.\n".encode("utf-8")
        (self.target / "AGENTS.md").write_bytes(original)
        (self.source / "SOFTWARE.md").write_text("Frontend: success and recovery — résumé.\n", encoding="utf-8")
        installer.install(self.source, self.target, with_software=True)
        self.assertTrue((self.target / "AGENTS.md").read_bytes().startswith(original))
        self.assertEqual((self.source / "SOFTWARE.md").read_bytes(), (self.dest / "SOFTWARE.md").read_bytes())
        self.assertEqual([], installer.install(self.source, self.target))

    def test_exact_legacy_pointer_is_replaced(self):
        old = "# App\n" + installer.LEGACY + "\nOther rules.\n"
        (self.target / "AGENTS.md").write_text(old)
        installer.install(self.source, self.target)
        text = (self.target / "AGENTS.md").read_text()
        self.assertNotIn(installer.LEGACY, text)
        self.assertIn("Other rules.", text)
        self.assertEqual(1, text.count(installer.START))

    def test_local_edit_prevents_all_updates(self):
        installer.install(self.source, self.target)
        (self.dest / "REFERENCES.md").write_text("Local references")
        (self.source / "SKILL.md").write_text("New upstream skill")
        old_skill = (self.dest / "SKILL.md").read_bytes()
        with self.assertRaisesRegex(ValueError, "refusing overwrite"):
            installer.install(self.source, self.target)
        self.assertEqual(old_skill, (self.dest / "SKILL.md").read_bytes())
        self.assertEqual("Local references", (self.dest / "REFERENCES.md").read_text())

    def test_upstream_update_preserves_unmanaged_extra_files(self):
        installer.install(self.source, self.target)
        (self.dest / "local-note.txt").write_text("Keep")
        (self.source / "SKILL.md").write_text("Updated")
        installer.install(self.source, self.target)
        self.assertEqual("Updated", (self.dest / "SKILL.md").read_text())
        self.assertEqual("Keep", (self.dest / "local-note.txt").read_text())

    def test_missing_source_is_rejected_before_writes(self):
        (self.source / "REFERENCES.md").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            installer.install(self.source, self.target)
        self.assertEqual([], list(self.target.iterdir()))

    def test_unmanaged_existing_skill_is_not_overwritten(self):
        self.dest.mkdir(parents=True)
        (self.dest / "SKILL.md").write_text("Handwritten")
        with self.assertRaisesRegex(ValueError, "not managed"):
            installer.install(self.source, self.target)

    def test_invalid_manifest_is_rejected(self):
        self.dest.mkdir(parents=True)
        (self.dest / installer.MANIFEST).write_text(json.dumps({"format": 1, "name": "folio-skill", "files": {"../escape": "0" * 64}}))
        with self.assertRaisesRegex(ValueError, "Invalid"):
            installer.install(self.source, self.target)

    def test_invalid_manifest_routing_is_rejected_before_writes(self):
        installer.install(self.source, self.target)
        manifest = self.dest / installer.MANIFEST
        data = json.loads(manifest.read_text())
        data["software"] = "true"
        manifest.write_text(json.dumps(data))
        before = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        with self.assertRaisesRegex(ValueError, "Invalid software"):
            installer.install(self.source, self.target, with_software=True)
        self.assertEqual(before, {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()})

    def test_malformed_pointer_rejects_install_before_writes(self):
        (self.target / "AGENTS.md").write_text(installer.START)
        with self.assertRaisesRegex(ValueError, "Malformed"):
            installer.install(self.source, self.target)
        self.assertFalse(self.dest.exists())

    def test_kit_is_not_a_target(self):
        with self.assertRaisesRegex(ValueError, "not the kit"):
            installer.install(self.source, self.source)

    def test_nonexistent_target_is_not_created(self):
        target = self.target / "missing"
        with self.assertRaisesRegex(ValueError, "existing project"):
            installer.install(self.source, target)
        self.assertFalse(target.exists())

    def test_symlinked_destination_is_refused(self):
        other = self.source / "outside"
        other.mkdir()
        try:
            (self.target / ".agents").symlink_to(other, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks unavailable")
        with self.assertRaisesRegex(ValueError, "symlink"):
            installer.install(self.source, self.target)
        self.assertEqual([], list(other.iterdir()))

    def test_source_library_survives_byte_for_byte(self):
        before = {p: (self.source / p).read_bytes() for p in installer.PACKAGE}
        installer.install(self.source, self.target)
        self.assertEqual(before, {p: (self.source / p).read_bytes() for p in installer.PACKAGE})

    def test_partial_write_error_rolls_back_completed_files(self):
        real_write = installer.atomic_write
        calls = 0
        def fail_second(path, content):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated disk failure")
            real_write(path, content)
        with patch.object(installer, "atomic_write", side_effect=fail_second):
            with self.assertRaises(OSError):
                installer.install(self.source, self.target)
        self.assertFalse((self.dest / "SKILL.md").exists())
        self.assertFalse((self.target / "AGENTS.md").exists())


    def test_active_override_gets_pointer_not_inactive_agents(self):
        ordinary = self.target / "AGENTS.md"
        ordinary.write_bytes(b"# Ordinary instructions\n")
        override = self.target / "AGENTS.override.md"
        original = b"# Active instructions\r\nKeep this.\r\n"
        override.write_bytes(original)
        installer.install(self.source, self.target)
        self.assertEqual(b"# Ordinary instructions\n", ordinary.read_bytes())
        self.assertTrue(override.read_bytes().startswith(original))
        self.assertIn(installer.START.encode(), override.read_bytes())
        self.assertEqual([], installer.install(self.source, self.target))

    def test_software_route_uses_active_override_and_preserves_opt_in(self):
        ordinary = self.target / "AGENTS.md"
        ordinary.write_text("# Inactive instructions\n")
        override = self.target / "AGENTS.override.md"
        override.write_text("# Active project\n")
        installer.install(self.source, self.target, with_software=True)
        self.assertIn(installer.SOFTWARE_RULE, override.read_text())
        self.assertEqual("# Inactive instructions\n", ordinary.read_text())
        self.assertEqual([], installer.install(self.source, self.target))

    def test_software_opt_in_survives_new_override_and_return_to_fallback(self):
        installer.install(self.source, self.target, with_software=True)
        override = self.target / "AGENTS.override.md"
        override.write_text("# New active instructions\n")
        ordinary = self.target / "AGENTS.md"
        before = ordinary.read_bytes()
        planned = installer.install(self.source, self.target, check=True)
        self.assertIn(override, [p for p, _ in planned])
        installer.install(self.source, self.target)
        self.assertIn(installer.SOFTWARE_RULE, override.read_text())
        self.assertEqual(before, ordinary.read_bytes())
        self.assertEqual([], installer.install(self.source, self.target))
        override.write_text(" \n")
        self.assertEqual([], installer.install(self.source, self.target))

    def test_saved_opt_in_survives_replacement_of_root_instruction_file(self):
        installer.install(self.source, self.target, with_software=True)
        agents = self.target / "AGENTS.md"
        agents.write_text("# Replacement project instructions\n")
        installer.install(self.source, self.target)
        self.assertTrue(agents.read_text().startswith("# Replacement project instructions\n"))
        self.assertIn(installer.SOFTWARE_RULE, agents.read_text())
        self.assertEqual([], installer.install(self.source, self.target))

    def test_disabled_software_route_does_not_return_with_stale_fallback(self):
        installer.install(self.source, self.target, with_software=True)
        override = self.target / "AGENTS.override.md"
        override.write_text("# Override\n")
        installer.install(self.source, self.target, with_software=False)
        self.assertNotIn(installer.SOFTWARE_RULE, override.read_text())
        override.write_text(" \n")
        installer.install(self.source, self.target)
        self.assertNotIn(installer.SOFTWARE_RULE, (self.target / "AGENTS.md").read_text())
        self.assertEqual([], installer.install(self.source, self.target))

    def test_locally_edited_new_resource_blocks_update_before_pointer_change(self):
        installer.install(self.source, self.target)
        (self.dest / "SOFTWARE.md").write_text("My engineering rules")
        (self.source / "SKILL.md").write_text("New skill")
        before = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        with self.assertRaisesRegex(ValueError, "refusing overwrite"):
            installer.install(self.source, self.target, with_software=True)
        self.assertEqual(before, {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()})

    def test_empty_override_leaves_fallback_active(self):
        override = self.target / "AGENTS.override.md"
        override.write_bytes(b" \r\n")
        installer.install(self.source, self.target)
        self.assertEqual(b" \r\n", override.read_bytes())
        self.assertIn(installer.START, (self.target / "AGENTS.md").read_text())

    def test_new_override_is_detected_by_check_without_writes(self):
        installer.install(self.source, self.target)
        override = self.target / "AGENTS.override.md"
        override.write_bytes(b"# Added later\n")
        planned = installer.install(self.source, self.target, check=True)
        self.assertEqual([override], [path for path, _ in planned])
        self.assertEqual(b"# Added later\n", override.read_bytes())

    def test_malformed_override_is_rejected_before_writes(self):
        (self.target / "AGENTS.override.md").write_text(installer.START)
        with self.assertRaisesRegex(ValueError, "Malformed"):
            installer.install(self.source, self.target)
        self.assertFalse(self.dest.exists())

    def test_symlinked_override_is_not_modified(self):
        outside = self.source / "other-instructions.md"
        outside.write_text("Preserve")
        try:
            (self.target / "AGENTS.override.md").symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks unavailable")
        with self.assertRaisesRegex(ValueError, "symlink"):
            installer.install(self.source, self.target)
        self.assertEqual("Preserve", outside.read_text())
        self.assertFalse(self.dest.exists())

    def test_symlinked_source_parent_is_rejected_before_writes(self):
        original = self.source / "agents"
        other = self.source / "external-agents"
        original.rename(other)
        try:
            original.symlink_to(other, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks unavailable")
        with self.assertRaisesRegex(ValueError, "symlink"):
            installer.install(self.source, self.target)
        self.assertEqual([], list(self.target.iterdir()))

    @unittest.skipUnless(os.name == "posix", "POSIX permission semantics")
    def test_replacing_instructions_preserves_permissions(self):
        path = self.target / "AGENTS.md"
        path.write_text("# Shared instructions\n")
        path.chmod(0o640)
        installer.install(self.source, self.target)
        self.assertEqual(0o640, stat.S_IMODE(path.stat().st_mode))

    def test_failed_update_restores_existing_files(self):
        installer.install(self.source, self.target)
        (self.source / "SKILL.md").write_text("Updated skill")
        (self.source / "TASTE.md").write_text("Updated taste")
        before = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        real_write = installer.atomic_write
        calls = 0
        def fail_second(path, content):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated update failure")
            real_write(path, content)
        with patch.object(installer, "atomic_write", side_effect=fail_second):
            with self.assertRaises(OSError):
                installer.install(self.source, self.target)
        after = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        self.assertEqual(before, after)


class SkillContractTests(unittest.TestCase):
    def test_exported_mcp_helper_runs_from_target_and_stays_read_only(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder).resolve()
            installer.install(ROOT, target, host="claude-code")
            bundle = target / ".claude/skills/folio-skill"
            result = subprocess.run([sys.executable, str(bundle / "scripts/setup_mcp.py"), str(target),
                                     "--host", "claude-code"], cwd=target, capture_output=True,
                                    text=True, timeout=15)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("PLAN ONLY", result.stdout)
            self.assertFalse((target / ".mcp.json").exists())

    def test_installed_reference_regressions_run_against_exported_catalog_and_helper(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder).resolve()
            installer.install(ROOT, target)
            bundle = target / ".agents/skills/folio-skill"
            result = subprocess.run(
                [sys.executable, str(bundle / "tests/test_reference_scope.py"), "-v"],
                cwd=target, capture_output=True, text=True, timeout=30)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_real_installed_bundle_has_resolvable_local_document_links(self):
        # Validate the actual exported package in a clean project. A valid link
        # in the checkout can still be broken if its resource is not packaged.
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder).resolve()
            installer.install(ROOT, target, with_software=True)
            bundle = target / ".agents/skills/folio-skill"
            links_checked = 0
            for document in bundle.rglob("*.md"):
                text = document.read_text(encoding="utf-8")
                for href in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", text):
                    url = urlsplit(href)
                    if url.scheme or url.netloc or not url.path:
                        continue
                    resource = (document.parent / unquote(url.path)).resolve()
                    self.assertTrue(resource.is_relative_to(bundle.resolve()), (document, href))
                    self.assertTrue(resource.is_file(), (document, href))
                    links_checked += 1
            self.assertGreater(links_checked, 0)
            self.assertEqual([], installer.install(ROOT, target, check=True))

    def test_frontmatter_and_native_invocation(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: folio-skill\n"))
        self.assertIn("description:", text.split("---", 2)[1])
        meta = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: true", meta)
        self.assertIn("$folio-skill", meta)
        self.assertIn('value: "onepagelove"', meta)
        self.assertIn('url: "https://api.onepagelove.com/mcp"', meta)
        self.assertIn('value: "awwwards"', meta)

    def test_metadata_strings_are_unambiguous_without_yaml_dependency(self):
        # Our authored metadata uses JSON-quoted strings, a valid YAML subset.
        # Unlike a substring check, this rejects an unquoted colon in description.
        lines = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1].splitlines()
        raw = next(line.partition(": ")[2] for line in lines if line.startswith("description: "))
        description = json.loads(raw)
        self.assertIsInstance(description, str)
        self.assertTrue(0 < len(description) <= 1024)
        ui = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8").splitlines()
        for key in ("display_name", "short_description", "default_prompt"):
            raw = next(line.partition(": ")[2] for line in ui if line.startswith("  " + key + ": "))
            self.assertIsInstance(json.loads(raw), str)
        self.assertIn("policy:", ui)
        self.assertIn("  allow_implicit_invocation: true", ui)

    def test_reference_library_is_packaged_not_replaced(self):
        self.assertIn("REFERENCES.md", installer.PACKAGE)
        self.assertIn("[REFERENCES.md](REFERENCES.md)", (ROOT / "SKILL.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
