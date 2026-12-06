# FinSahayakLM V2 — Phase 33 Claim Verification Schema
Implemented `ClaimEvidenceRecord` in [provenance_verification.py](file:///c:/soni/finshahayak_lm/data/provenance_verification.py).
- Fields: `claim_text`, `evidence_ref`, `locator`, `outcome` (`verified`, `unverified`, `conflicting`, `needs_more_evidence`), `source_date`, `reviewer_notes`.
- `outcome="verified"` requires non-empty `evidence_ref`.
