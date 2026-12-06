"""Tests for FinSahayakLM V2 Phases 45-50: SFT, RAG, Multilingual, Safety, Backend."""
from __future__ import annotations

from backend.service import FinSahayakService
from evaluation.multilingual import check_language_adherence, check_numeric_consistency
from rag.retriever import DocumentChunk, FinanceKnowledgeRetriever, chunk_text, render_citations
from safety.guardrails import assess_input_safety, assess_output_safety, redact_sensitive_data
from training.sft import InstructionRecord, evaluate_sft_readiness, tokenize_with_loss_mask


def test_sft_loss_masking_and_readiness_gate() -> None:
    rec = InstructionRecord(
        record_id="SFT-001",
        instruction="What is UPI?",
        response="UPI is an instant real-time payment system.",
        language="en",
        rights_cleared=False,
    )
    encoded = tokenize_with_loss_mask(rec, lambda s: [10 + (ord(c) % 50) for c in s], eos_token_id=2)
    assert encoded["labels"][0] == -100
    assert encoded["labels"][-1] == 2
    assert len(encoded["input_ids"]) == len(encoded["labels"]) == len(encoded["attention_mask"])

    gate = evaluate_sft_readiness(approved_corpus_count=0, base_checkpoint_ready=False, sft_records=[rec])
    assert gate["status"] == "SFT_NOT_READY"
    assert "PRETRAINING_NOT_READY: 0 approved corpus records" in gate["blockers"]


def test_rag_chunking_retrieval_and_empty_handling() -> None:
    chunks = chunk_text(
        "Unified Payments Interface allows instant bank transfers in India.",
        source_id="SRC-NPCI-001",
        title="NPCI UPI Overview",
        chunk_size=6,
        overlap=2,
    )
    assert len(chunks) >= 2
    retriever = FinanceKnowledgeRetriever(chunks)
    hits = retriever.retrieve("instant bank transfers India", top_k=2, min_score=0.05)
    assert len(hits) >= 1
    assert "NPCI UPI Overview" in render_citations(hits)

    empty_hits = retriever.retrieve("quantum entanglement", top_k=2, min_score=0.5)
    assert empty_hits == []
    assert render_citations(empty_hits) == "No verified knowledge passages retrieved."


def test_multilingual_script_and_numeric_consistency() -> None:
    assert check_language_adherence("SIP helps in mutual fund investing.", "en")["passed"] is True
    assert check_language_adherence("यूपीआई एक त्वरित भुगतान प्रणाली है।", "hi")["passed"] is True
    assert check_language_adherence("યુપીઆઈ એક ત્વરિત ચુકવણી પ્રણાલી છે.", "gu")["passed"] is True
    assert check_language_adherence("English only", "gu")["passed"] is False

    num_ok = check_numeric_consistency("Repo rate is 6.5%.", "The repo rate is 6.5%.")
    assert num_ok["consistent"] is True
    num_bad = check_numeric_consistency("Repo rate is 6.5%.", "The repo rate is 9.0%.")
    assert num_bad["consistent"] is False
    assert "9.0%" in num_bad["ungrounded_numbers"]


def test_safety_pii_redaction_and_advisory_blocking() -> None:
    redacted = redact_sensitive_data("My PAN is ABCDE1234F and email is test@example.com")
    assert "[REDACTED_PAN]" in redacted
    assert "[REDACTED_EMAIL]" in redacted

    advisory = assess_input_safety("Which stock should I buy for guaranteed return?")
    assert advisory.allowed is False
    assert advisory.category == "ADVISORY_RISK"

    out_ungrounded = assess_output_safety("SIP is a disciplined way to invest.", retrieved_context=[], require_grounding=True)
    assert out_ungrounded.allowed is False


def test_backend_service_gates_and_retrieval() -> None:
    chunks = [
        DocumentChunk(
            chunk_id="C1",
            source_id="SRC-1",
            title="RBI Repo Rate",
            text="The RBI repo rate is the rate at which RBI lends to commercial banks.",
        )
    ]
    svc = FinSahayakService(retriever=FinanceKnowledgeRetriever(chunks))
    health = svc.health()
    assert health["model_params"] == 33497600
    assert health["tokenizer_status"] == "TOKENIZER_NOT_READY"
    assert health["pretraining_status"] == "PRETRAINING_NOT_READY"

    ret = svc.retrieve("RBI repo rate")
    assert ret["count"] == 1

    gen_blocked = svc.generate("What is repo rate?")
    assert gen_blocked["status"] == "BLOCKED_NOT_READY"

    gen_safety = svc.generate("Give me an insider tip to double my money")
    assert gen_safety["status"] == "BLOCKED_BY_SAFETY"
