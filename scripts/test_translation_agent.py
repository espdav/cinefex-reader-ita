import importlib.util
import json
import tempfile
import unittest
import zlib
from pathlib import Path

SCRIPT = Path(__file__).with_name("translation_agent.py")
SPEC = importlib.util.spec_from_file_location("translation_agent", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class TranslationAgentDryRunTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for directory in ["content/it/issues/3/pages", "issues/3/assets", "assets/data"]:
            (self.root / directory).mkdir(parents=True, exist_ok=True)
        (self.root / "AGENTS.md").write_text("RL-08 RL-09 RL-10 RL-12 RL-13", encoding="utf-8")
        (self.root / "ROADMAP.md").write_text("RD-14 RD-03 RD-05 RD-07", encoding="utf-8")
        intro = (
            "# CHANGELOG — Registro operativo per agenti\n\n"
            "Questo documento conserva il contesto tecnico necessario agli agenti che proseguono il progetto: "
            "decisioni rilevanti, modifiche introdotte e motivazioni. Non è un resoconto per l'utente né una seconda roadmap. "
            "Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive."
        )
        (self.root / "CHANGELOG.md").write_text(intro, encoding="utf-8")
        self.add_page(4)
        manifest = {
            "total_issues": 172,
            "issues": {"3": {"status": "in_progress", "verified": False, "translated_pages": ["4"]}},
        }
        (self.root / "content/it/manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        source = b"<html>authorized source</html>"
        (self.root / "issues/3/assets/1.ReadingView.html").write_bytes(source)
        reading = {
            "issue": 3,
            "articles": [{
                "id": "1",
                "source": "https://archive.org/example/1.ReadingView.html",
                "sourceBytes": len(source),
                "sourceCrc": zlib.crc32(source) & 0xFFFFFFFF,
            }],
        }
        (self.root / "issues/3/reading.js").write_text(
            "window.CINEFEX_READING=" + json.dumps(reading) + ";", encoding="utf-8"
        )
        (self.root / "assets/data/catalog.js").write_text(
            'window.CATALOG=[{"issue":3,"stories":["Story"]}];', encoding="utf-8"
        )

    def tearDown(self):
        self.temp.cleanup()

    def add_page(self, page):
        record = {"issue": 3, "page": str(page), "translation": "existing"}
        (self.root / "content/it/issues/3/pages" / f"{page:03}.json").write_text(
            json.dumps(record), encoding="utf-8"
        )

    def test_dry_run_reports_existing_records_without_writing(self):
        before = sorted(str(path.relative_to(self.root)) for path in self.root.rglob("*") if path.is_file())
        report = MODULE.audit(self.root)
        after = sorted(str(path.relative_to(self.root)) for path in self.root.rglob("*") if path.is_file())
        self.assertEqual(report["candidate_issue"], 3)
        self.assertEqual(report["existing_page_count"], 1)
        self.assertFalse(report["writes_performed"])
        self.assertFalse(report["model_invoked"])
        self.assertEqual(before, after)

    def test_rejects_manifest_checkpoint_mismatch(self):
        path = self.root / "content/it/manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["issues"]["3"]["translated_pages"] = []
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaises(ValueError):
            MODULE.audit(self.root)

    def test_rejects_native_source_integrity_mismatch(self):
        (self.root / "issues/3/assets/1.ReadingView.html").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            MODULE.audit(self.root)

    def test_rejects_completed_issue_without_human_gate(self):
        path = self.root / "content/it/manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["issues"]["3"]["status"] = "completed"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaises(ValueError):
            MODULE.audit(self.root)


if __name__ == "__main__":
    unittest.main()
