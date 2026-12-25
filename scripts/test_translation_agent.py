import importlib.util
import json
import tempfile
import unittest
from unittest.mock import patch
import zlib
from pathlib import Path
from page_refs import canonical_page_ref,page_filename

SCRIPT = Path(__file__).with_name("translation_agent.py")
SPEC = importlib.util.spec_from_file_location("translation_agent", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class TranslationAgentDryRunTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for directory in ["content/it/issues/1/pages", "content/it/issues/2/pages", "content/it/issues/3/pages", "issues/3/assets", "assets/data"]:
            (self.root / directory).mkdir(parents=True, exist_ok=True)
        (self.root / "AGENTS.md").write_text("RL-08 RL-09 RL-10 RL-12 RL-13", encoding="utf-8")
        (self.root / "ROADMAP.md").write_text("""RD-14 RD-03 RD-05 RD-07 ordine numerico senza salti
### RD-03 · Metodo

**Stato:** IN CORSO
### RD-05 · Issues 4–10

**Stato:** DA FARE
### RD-07 · Issues 11–172

**Stato:** DA FARE
## Registro permanente
| RD-03 | ATTIVO |
| RD-05 | ATTIVO |
| RD-07 | ATTIVO |
""", encoding="utf-8")
        intro = (
            "# CHANGELOG — Registro operativo per agenti\n\n"
            "Questo documento conserva il contesto tecnico necessario agli agenti che proseguono il progetto: "
            "decisioni rilevanti, modifiche introdotte e motivazioni. Non è un resoconto per l'utente né una seconda roadmap. "
            "Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive."
        )
        (self.root / "CHANGELOG.md").write_text(intro, encoding="utf-8")
        self.add_page(1, issue=1)
        self.add_page(1, issue=2)
        self.add_page(4)
        issues = {
            str(number): {"status": "not_started", "verified": False, "translated_pages": []}
            for number in range(1, 173)
        }
        issues["1"] = {"status": "completed", "verified": True, "translation_complete": True, "editorial_review_complete": True, "translated_pages": ["1"]}
        issues["2"] = {"status": "completed", "verified": True, "translation_complete": True, "editorial_review_complete": True, "translated_pages": ["1"]}
        issues["3"] = {"status": "in_progress", "verified": False, "translation_complete": False, "translated_pages": ["4"]}
        manifest = {"total_issues": 172, "issues": issues}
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

    def add_page(self, page, issue=3):
        directory = self.root / "content/it/issues" / str(issue) / "pages"
        directory.mkdir(parents=True, exist_ok=True)
        record = {"issue": issue, "page": str(page), "translation": "existing"}
        page_ref=canonical_page_ref(page)
        (directory / f"{page_filename(page_ref)}.json").write_text(
            json.dumps({"issue":issue,"page":page_ref,"translation":"existing"}),encoding="utf-8"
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

    def test_ocr_orphan_in_retro_review_blocks_without_reading_content(self):
        manifest=json.loads((self.root/"content/it/manifest.json").read_text(encoding="utf-8"))
        manifest["issues"]["1"]["editorial_review_complete"]=False
        (self.root/"content/it/manifest.json").write_text(json.dumps(manifest),encoding="utf-8")
        orphan_dir=self.root/"content/it/issues/1/pages"
        (orphan_dir/"001.json").write_text(json.dumps({"issue":1,"page":"1","translation":"Existing"}),encoding="utf-8")
        (orphan_dir/"005.json").write_text("OCR-derived record body must not be read",encoding="utf-8")
        self.assertEqual(MODULE.page_record_ids(self.root,1),["1","5"])
        with patch.object(MODULE,"select_next_issue",return_value=1), patch.object(MODULE,"validate_roadmap_phase",return_value="RETRO-REVIEW"):
            report=MODULE.audit(self.root)
        self.assertEqual(report["candidate_issue"],1)
        self.assertTrue(report["blocked_from_translation"])
        self.assertTrue(report["source_coverage_blocked"])
        self.assertEqual(report["source_review_blockers"][0]["orphaned_page_ids"],["5"])
        self.assertFalse(report["model_invoked"])
        self.assertFalse(report["writes_performed"])

    def test_retroactive_review_waits_until_issues_3_to_172_are_complete(self):
        manifest=json.loads((self.root/"content/it/manifest.json").read_text(encoding="utf-8"))
        manifest["issues"]["1"]["editorial_review_complete"]=False
        self.assertEqual(MODULE.select_next_issue(manifest),3)
        for number in range(3,173):
            manifest["issues"][str(number)]["translation_complete"]=True
        self.assertEqual(MODULE.select_next_issue(manifest),1)
        manifest["issues"]["1"]["editorial_review_complete"]=True
        manifest["issues"]["2"]["editorial_review_complete"]=False
        self.assertEqual(MODULE.select_next_issue(manifest),2)

    def test_retro_review_source_warning_does_not_block_issue_three(self):
        manifest=json.loads((self.root/"content/it/manifest.json").read_text(encoding="utf-8"))
        manifest["issues"]["1"]["editorial_review_complete"]=False
        (self.root/"content/it/manifest.json").write_text(json.dumps(manifest),encoding="utf-8")
        orphan_dir=self.root/"content/it/issues/1/pages"
        (orphan_dir/"001.json").write_text(json.dumps({"issue":1,"page":"1","translation":"Existing"}),encoding="utf-8")
        (orphan_dir/"005.json").write_text("Unauthorized legacy record body must not be read",encoding="utf-8")
        self.assertEqual(MODULE.page_record_ids(self.root,1),["1","5"])
        report=MODULE.audit(self.root)
        self.assertEqual(report["candidate_issue"],3)
        self.assertFalse(report["source_coverage_blocked"])
        self.assertEqual(report["retro_review_blockers"][0]["issue"],1)
        self.assertFalse(report["model_invoked"])
        self.assertFalse(report["writes_performed"])

    def test_selector_advances_after_translation_without_reader_verification(self):
        manifest = json.loads((self.root / "content/it/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(MODULE.select_next_issue(manifest), 3)
        manifest["issues"]["3"]["translation_complete"] = True
        self.assertFalse(manifest["issues"]["3"]["verified"])
        self.assertEqual(manifest["issues"]["3"]["status"], "in_progress")
        self.assertEqual(MODULE.select_next_issue(manifest), 4)

    def test_later_translation_complete_issue_cannot_be_skipped_to(self):
        manifest = json.loads((self.root / "content/it/manifest.json").read_text(encoding="utf-8"))
        manifest["issues"]["11"]["translation_complete"] = True
        with self.assertRaisesRegex(ValueError, "ahead of unfinished issue 3"):
            MODULE.select_next_issue(manifest)

    def test_later_partial_work_is_preserved_but_does_not_change_candidate(self):
        manifest = json.loads((self.root / "content/it/manifest.json").read_text(encoding="utf-8"))
        manifest["issues"]["11"]["status"] = "in_progress"
        manifest["issues"]["11"]["translated_pages"] = ["5"]
        self.add_page(5, issue=11)
        (self.root / "content/it/manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        report = MODULE.audit(self.root)
        self.assertEqual(report["candidate_issue"], 3)
        self.assertEqual(report["checkpoint_issues_audited"], 172)
        self.assertTrue(report["later_partial_work_is_not_skipped"])

    def test_accepts_dotted_reader_page_references(self):
        manifest=json.loads((self.root/"content/it/manifest.json").read_text(encoding="utf-8"))
        self.add_page("17.1")
        manifest["issues"]["3"]["translated_pages"]=["4","17.1"]
        (self.root/"content/it/manifest.json").write_text(json.dumps(manifest),encoding="utf-8")
        report=MODULE.audit(self.root)
        self.assertEqual(report["existing_pages"],["4","17.1"])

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
