"""Offline checks for portable source admission; runnable without web/model dependencies."""

import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import knowledge


class ReviewedSourceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.documents = self.root / "documents"
        shutil.copytree(knowledge.DOCUMENTS_DIR, self.documents)
        self.seed = self.root / "sources.seed.json"
        shutil.copyfile(knowledge.SEED_MANIFEST_PATH, self.seed)
        self.manifest = self.root / "sources.json"
        self.entries = json.loads(self.seed.read_text())["documents"]
        self.reviewed = [e for e in self.entries if e.get("provenance") == "reviewed-source-summary"]
        patcher = patch.multiple(knowledge, DOCUMENTS_DIR=self.documents,
                                 SEED_MANIFEST_PATH=self.seed, MANIFEST_PATH=self.manifest)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(knowledge.reset_cache)
        knowledge.reset_cache()

    def write_seed(self, entries):
        self.seed.write_text(json.dumps({"documents": entries}), encoding="utf-8")
        knowledge.reset_cache()

    def test_fresh_checkout_has_reviewed_sources_without_download(self):
        self.assertFalse(self.manifest.exists())
        info = knowledge.list_sources()
        self.assertFalse(info["usingDemo"])
        self.assertEqual(info["errors"], [])
        self.assertEqual(len(self.reviewed), 11)
        self.assertEqual(len(info["sources"]), 15)
        self.assertEqual({s["documentId"] for s in info["sources"]}, {e["id"] for e in self.entries})
        for e in self.reviewed:
            with self.subTest(document=e["id"]):
                raw = (self.documents / e["file"]).read_bytes().replace(b"\r\n", b"\n")
                digest = hashlib.sha256(raw).hexdigest()
                self.assertEqual(digest, e["sha256"])
                self.assertIn("project summary", e["title"])
                self.assertFalse(e["review"]["clinicalApproval"])

    def test_source_specific_queries_retrieve_the_new_material(self):
        queries = {
            "who-amr-fact-sheet": "microorganisms vaccines sanitation",
            "who-public-awareness-survey-2015": "2015 WHO survey 9772",
            "ncdc-nap-amr-2-0": "NAP AMR 2025 2029 One Health",
            "ncdc-nap-amr-2017": "2017 2021 historical policy",
            "nhsrc-asha-induction-module": "ASHA disability equitable home visits",
            "nhsrc-asha-trainer-notes-induction": "ASHA listening distractions demonstrations",
            "study-delhi-kap-2025": "Delhi self-medication 24.6",
            "study-tn-caregivers-onehealth-2026": "Tirunelveli backyard caregivers",
            "study-haryana-social-determinants-2017": "Haryana 20 pharmacies barriers",
            "ncdc-posters-general-public": "just-in-case substitute microbiome posters",
            "ncdc-posters-hand-hygiene": "hand hygiene posters germ free",
        }
        for catalog_id, query in queries.items():
            with self.subTest(source=catalog_id):
                found = [c for c in knowledge.search(query, limit=5)
                         if c["documentId"] == "reviewed-" + catalog_id]
                self.assertTrue(found, query)
                self.assertTrue(all(c["provenance"] == "reviewed-source-summary" for c in found))
                self.assertTrue(all(c["location"].startswith("project summary of ") for c in found))
                self.assertTrue(all(c["url"].startswith("https://") for c in found))

    def test_modified_summary_is_excluded_and_its_old_chunk_disappears(self):
        entry = self.reviewed[0]
        old = next(c for c in knowledge.search("microorganisms", limit=100)
                   if c["documentId"] == entry["id"])
        path = self.documents / entry["file"]
        path.write_text(path.read_text() + "\nAn unreviewed addition.\n", encoding="utf-8")
        info = knowledge.list_sources()  # refresh from the changed file, without reset_cache
        self.assertNotIn(entry["id"], {s["documentId"] for s in info["sources"]})
        self.assertTrue(any("changed since approval" in e for e in info["errors"]))
        self.assertIsNone(knowledge.get_chunk(old["chunkId"]))
        self.assertFalse(info["usingDemo"])

    def test_windows_line_endings_keep_the_approval(self):
        # Git for Windows checks text out with CRLF by default; the approved text is unchanged.
        for e in self.reviewed:
            path = self.documents / e["file"]
            path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        knowledge.reset_cache()
        info = knowledge.list_sources()
        self.assertEqual(info["errors"], [])
        self.assertEqual({s["documentId"] for s in info["sources"]}, {e["id"] for e in self.entries})

    def test_summary_requires_hash_and_locator(self):
        for field in ("sha256", "sourceLocation"):
            with self.subTest(field=field):
                entry = dict(self.reviewed[0])
                entry.pop(field)
                self.write_seed([entry])
                info = knowledge.list_sources()
                self.assertEqual(info["sources"], [])
                self.assertTrue(info["errors"])
                self.assertFalse(info["usingDemo"])

    def test_local_opt_out_works_without_disabling_other_sources(self):
        entry = self.reviewed[0]
        self.manifest.write_text(json.dumps({"documents": [{"id": entry["id"], "approved": False}]}))
        sources = knowledge.list_sources()["sources"]
        self.assertEqual(len(sources), 14)
        self.assertNotIn(entry["id"], {s["documentId"] for s in sources})

    def test_pending_download_cannot_replace_reviewed_summary(self):
        entry = self.reviewed[0]
        self.manifest.write_text(json.dumps({"documents": [{
            "id": entry["review"]["catalogId"], "approved": False, "file": "missing.pdf"
        }]}))
        info = knowledge.list_sources()
        self.assertEqual(info["errors"], [])
        self.assertIn(entry["id"], {s["documentId"] for s in info["sources"]})
        self.assertNotIn(entry["review"]["catalogId"], {s["documentId"] for s in info["sources"]})

    def test_excluded_sources_and_full_documents_are_not_admitted(self):
        catalogue = json.loads((Path(__file__).resolve().parents[1] / "knowledge/catalog.json").read_text())
        catalog_ids = {e["id"] for e in catalogue["sources"]}
        admitted_catalog_ids = {e["review"]["catalogId"] for e in self.reviewed}
        self.assertEqual(catalog_ids - admitted_catalog_ids, {
            # decided 2026-12-09 (knowledge/REVIEW.md): licence, clinical content, or nothing new
            "study-mysuru-asha-gamified-amr-2025", "nhsrc-asha-module-6", "nhsrc-asha-module-7",
            "who-waaw18-poster-misuse-asia",
        })
        source_ids = {s["documentId"] for s in knowledge.list_sources()["sources"]}
        self.assertFalse(source_ids & catalog_ids)


if __name__ == "__main__":
    unittest.main()
