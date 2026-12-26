import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from page_refs import canonical_page_ref,page_filename

SCRIPT = Path(__file__).with_name("sync_translation_status.py")
SPEC = importlib.util.spec_from_file_location("sync_translation_status", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class TranslationStatusSyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.content = self.root / "content" / "it"
        self.content.mkdir(parents=True)

    def tearDown(self):
        self.temp.cleanup()

    def add_page(self, issue, page):
        directory = self.content / "issues" / str(issue) / "pages"
        directory.mkdir(parents=True, exist_ok=True)
        page_ref=canonical_page_ref(page)
        (directory / f"{page_filename(page_ref)}.json").write_text(
            json.dumps({"issue": issue, "page": page_ref, "translation": "Testo"}),
            encoding="utf-8",
        )

    def manifest(self):
        self.add_page(1, 1)
        return {
            "completed_issues": 1,
            "issues": {
                "1": {"status": "completed", "verified": True, "translation_complete": True, "translated_pages": ["1"]},
                "2": {"status": "not_started", "verified": False, "translation_complete": False, "translated_pages": []},
                "3": {"status": "not_started", "verified": False, "translation_complete": False, "translated_pages": []},
            },
        }

    def test_derives_coverage_and_in_progress_without_auto_completion(self):
        self.add_page(2, 9)
        self.add_page(2, 5)
        self.add_page(3, 17)
        manifest = self.manifest()

        changed = MODULE.synchronize(manifest, self.content)

        self.assertTrue(changed)
        self.assertEqual(manifest["issues"]["2"]["translated_pages"], ["5", "9"])
        self.assertEqual(manifest["issues"]["2"]["status"], "in_progress")
        self.assertEqual(manifest["issues"]["3"]["status"], "in_progress")
        self.assertEqual(manifest["issues"]["1"]["status"], "completed")
        self.assertTrue(manifest["issues"]["1"]["verified"])
        self.assertEqual(manifest["completed_issues"], 1)

    def test_preserves_translation_complete_without_reader_verification(self):
        self.add_page(2, 5)
        manifest = self.manifest()
        manifest["issues"]["2"]["translation_complete"] = True

        MODULE.synchronize(manifest, self.content)

        self.assertTrue(manifest["issues"]["2"]["translation_complete"])
        self.assertEqual(manifest["issues"]["2"]["status"], "in_progress")
        self.assertFalse(manifest["issues"]["2"]["verified"])
        self.assertEqual(manifest["completed_issues"], 1)

    def test_empty_issue_is_not_started(self):
        manifest = self.manifest()
        MODULE.synchronize(manifest, self.content)
        self.assertEqual(manifest["issues"]["2"]["status"], "not_started")
        self.assertEqual(manifest["issues"]["2"]["translated_pages"], [])

    def test_issue_the_agent_is_working_on_is_in_progress_before_its_pages_are_published(self):
        manifest = self.manifest()
        manifest["issues"]["4"] = dict(manifest["issues"]["3"])
        MODULE.synchronize(manifest, self.content)
        self.assertEqual([manifest["issues"][n]["status"] for n in "234"], ["not_started", "in_progress", "not_started"])
        self.assertEqual(manifest["issues"]["3"]["translated_pages"], [])
        self.add_page(3, 5)
        manifest["issues"]["3"]["translation_complete"] = True
        MODULE.synchronize(manifest, self.content)
        self.assertEqual([manifest["issues"][n]["status"] for n in "34"], ["in_progress", "in_progress"])

    def test_completed_without_verification_is_demoted(self):
        self.add_page(2, 5)
        manifest = self.manifest()
        manifest["issues"]["2"]["status"] = "completed"
        manifest["issues"]["2"]["verified"] = False

        MODULE.synchronize(manifest, self.content)

        self.assertEqual(manifest["issues"]["2"]["status"], "in_progress")
        self.assertFalse(manifest["issues"]["2"]["verified"])
        self.assertEqual(manifest["completed_issues"], 1)

    def test_synchronizes_dotted_reader_page_references(self):
        self.add_page(2,"17.1")
        manifest=self.manifest()
        MODULE.synchronize(manifest,self.content)
        self.assertEqual(manifest["issues"]["2"]["translated_pages"],["17.1"])

    def test_rejects_mismatched_page_identity(self):
        directory = self.content / "issues" / "2" / "pages"
        directory.mkdir(parents=True)
        (directory / "005.json").write_text(
            json.dumps({"issue": 2, "page": "6", "translation": "Testo"}),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            MODULE.synchronize(self.manifest(), self.content)


if __name__ == "__main__":
    unittest.main()
