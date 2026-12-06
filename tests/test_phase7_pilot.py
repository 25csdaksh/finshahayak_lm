"""Phase 7 pilot readiness and stale manifest detection tests."""

import tempfile
import unittest
from pathlib import Path

from data.authoring_ops import assess_readiness
from data.corpus_ops import export_approved_corpus, is_export_manifest_stale
from tests.test_phase6_corpus_ops import _approved_fixture


class TestPhase7PilotReadiness(unittest.TestCase):
    def test_stale_manifest_detected_after_revocation(self) -> None:
        s1 = _approved_fixture("p7_keep")
        s2 = _approved_fixture("p7_revoke")
        s2.body_text = "Never share your UPI PIN or OTP with anyone."
        s2.sha256_hash = s2.compute_content_hash()
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            res = export_approved_corpus([s1, s2], set(), out, seed=42)
            self.assertTrue(res["exported"])
            export_path = Path(res["export_path"])
            self.assertFalse(is_export_manifest_stale(export_path, {"p7_keep", "p7_revoke"}))
            # After p7_revoke is revoked, existing export is stale
            self.assertTrue(is_export_manifest_stale(export_path, {"p7_keep"}))

    def test_empty_pilot_not_ready(self) -> None:
        readiness = assess_readiness([])
        self.assertEqual(readiness["approved_records"], 0)
        self.assertFalse(readiness["ready_for_tokenizer_experimentation"])
        self.assertFalse(readiness["ready_for_pretraining"])


if __name__ == "__main__":
    unittest.main()
