# FinSahayakLM V2 — Phase 24 Authoring Workflow
1. Select topic & language (`en`/`hi`/`gu`).
2. Author original educational content (`AI_ASSISTED_DRAFT` vs `human_authored` clearly labeled).
3. Record provenance & declare rights.
4. Perform factual verification.
5. Submit through `import_submission_payload()` (`data/intake.py`).
6. Run `screen_pii()` (`data/corpus_ops.py`).
7. Perform content & compliance review (`data/review_workflow.py`).
8. Apply `evaluate_content_rubric()` (`data/quality_rubric.py`).
9. Evaluate `evaluate_submission_acceptance()` (`data/acceptance_gate.py`).
10. Recompute dataset readiness (`evaluate_corpus_acceptance_gate()`).
