# FinSahayakLM V2 — Rights Clearance & Approval Workflow

## 1. Approval State Machine
Every candidate source in [acquisition_tracker.yaml](file:///c:/soni/finshahayak_lm/configs/acquisition_tracker.yaml) must progress through explicit states:
1. `DISCOVERED` → Candidate identified; not yet audited.
2. `PERMISSION_REQUESTED` → Formal request sent using [permission-request-template.md](file:///c:/soni/finshahayak_lm/docs/templates/permission-request-template.md). **Unanswered requests remain blocked.**
3. `LEGAL_REVIEW_REQUIRED` → Ambiguous license or pending publisher response.
4. `APPROVED_WITH_ATTRIBUTION` / `APPROVED_FOR_TRAINING` → Written permission or verified open content license confirmed.
5. `RESTRICTED` / `REJECTED` → Excluded from ingestion with documented reason.

## 2. Mandatory Tracking Fields
- Rights-holder identity & provenance manifest
- Commercial vs. non-commercial permission
- Attribution & Share-Alike obligations
- SHA-256 integrity hash of raw acquired artifacts
