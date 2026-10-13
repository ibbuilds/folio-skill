"""Portable package integrity checks; aesthetic behavior is evaluated separately."""
import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("kit_installer", ROOT / "scripts/install.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)

class PackageContractTests(unittest.TestCase):
    def test_packaged_paths_are_unique_safe_and_present(self):
        self.assertEqual(len(installer.PACKAGE), len(set(installer.PACKAGE)))
        self.assertEqual(len(installer.RETIRED), len(set(installer.RETIRED)))
        self.assertFalse(set(installer.PACKAGE) & set(installer.RETIRED))
        for name in installer.PACKAGE:
            with self.subTest(name=name):
                self.assertFalse(Path(name).is_absolute())
                self.assertNotIn("..", Path(name).parts)
                self.assertTrue((ROOT / name).is_file())

    def test_packaged_markdown_links_survive_installation(self):
        packaged = {(ROOT / f).resolve() for f in installer.PACKAGE}
        for name in installer.PACKAGE:
            if not name.endswith(".md"):
                continue
            text = (ROOT / name).read_text(encoding="utf-8")
            for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
                if ":" in target or target.startswith("#"):
                    continue
                target = target.split("#", 1)[0]
                if not target or " " in target:
                    continue
                with self.subTest(source=name, target=target):
                    self.assertIn((ROOT / name).parent.joinpath(target).resolve(), packaged)

    def test_local_heading_fragments_resolve(self):
        for name in installer.PACKAGE:
            if not name.endswith(".md"):
                continue
            document = ROOT / name
            for href in re.findall(r"\[[^\]]*\]\(([^)]+)\)", document.read_text(encoding="utf-8")):
                if ":" in href or "#" not in href:
                    continue
                target, fragment = href.split("#", 1)
                source = document.parent / target if target else document
                headings = re.findall(r"^#{1,6} (.+)$", source.read_text(encoding="utf-8"), re.M)
                anchors = {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}
                with self.subTest(document=name, href=href):
                    self.assertIn(fragment, anchors)

    def test_skill_and_agent_metadata_are_readable(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\n"))
        meta = skill.split("---", 2)[1]
        self.assertIn("name: folio-skill", meta)
        raw = next(l.partition(": ")[2] for l in meta.splitlines() if l.startswith("description: "))
        self.assertTrue(json.loads(raw))
        metadata = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")
        raw = next(l.partition(": ")[2] for l in metadata.splitlines() if l.startswith("  default_prompt: "))
        self.assertIn("$folio-skill", json.loads(raw))

if __name__ == "__main__":
    unittest.main()
