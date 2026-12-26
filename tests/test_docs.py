"""The documents: every file they name exists, and both READMEs say the same thing."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = sorted(p for p in ROOT.rglob("*.md") if not {".git", "journal"} & set(p.relative_to(ROOT).parts) and p.name != "PROJECTS.md")
YOURS = {"PROJECTS.md", "journal", "night/address"}     # what the owner's own folder adds


class Docs(unittest.TestCase):
    def test_paths(self):
        for doc in DOCS:
            text = doc.read_text(encoding="utf-8")
            named = {m.rstrip("/.") for m in re.findall(r"~/va-ronfler/([\w./-]+)", text)}
            named |= {m.split("#")[0] for m in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)", text)} if doc.parent == ROOT else set()
            named |= set(re.findall(r'src="(?!https?:)([^"]+)"', text))
            for path in named - YOURS - {""}:
                with self.subTest(doc=doc.name, path=path):
                    self.assertTrue((ROOT / path).exists())

    def test_nothing_left_to_fill(self):
        for doc in DOCS:
            self.assertNotIn("{{", doc.read_text(encoding="utf-8"), doc)

    def test_the_two_readmes_match(self):
        one, two = ((ROOT / n).read_text(encoding="utf-8") for n in ("README.md", "README.fr.md"))
        self.assertEqual(len(re.findall(r"^## ", one, re.M)), len(re.findall(r"^## ", two, re.M)))
        self.assertEqual(re.findall(r"^```sh\n(.*?)^```", one, re.M | re.S), re.findall(r"^```sh\n(.*?)^```", two, re.M | re.S))

    def test_every_bot_has_a_soul_and_a_role(self):
        bots = [p for p in (ROOT / "crew").iterdir() if p.is_dir()]
        self.assertEqual({b.name for b in bots}, {"alt", "blackwall", "johnny", "skippy"})
        for bot in bots:
            self.assertTrue((bot / "SOUL.md").exists() and (bot / "ROLE.md").exists(), bot)


if __name__ == "__main__":
    unittest.main()
