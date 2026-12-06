"""Phase 45: Finance Instruction Tuning (SFT) & Conversational Capability."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence


@dataclass(frozen=True)
class InstructionRecord:
    """Schema for a single finance instruction-tuning example."""

    record_id: str
    instruction: str
    response: str
    language: str = "en"
    source_id: str = ""
    rights_cleared: bool = False
    label: str = "NON_PRODUCTION"


def format_sft_prompt(record: InstructionRecord) -> str:
    """Format an InstructionRecord into a deterministic prompt prefix."""
    return (
        f"### Language: {record.language}\n"
        f"### Instruction:\n{record.instruction.strip()}\n"
        f"### Response:\n"
    )


def tokenize_with_loss_mask(
    record: InstructionRecord,
    encode_fn: Callable[[str], List[int]],
    eos_token_id: int = 2,
    max_length: int = 512,
) -> Dict[str, List[int]]:
    """Tokenize prompt+response and mask prompt tokens with -100 for loss."""
    prompt_text = format_sft_prompt(record)
    prompt_ids = list(encode_fn(prompt_text))
    response_ids = list(encode_fn(record.response.strip())) + [eos_token_id]

    input_ids = (prompt_ids + response_ids)[:max_length]
    prompt_len = min(len(prompt_ids), len(input_ids))
    labels = ([-100] * prompt_len) + input_ids[prompt_len:]
    attention_mask = [1] * len(input_ids)

    return {
        "input_ids": input_ids,
        "labels": labels,
        "attention_mask": attention_mask,
    }


def evaluate_sft_readiness(
    approved_corpus_count: int,
    base_checkpoint_ready: bool,
    sft_records: Sequence[InstructionRecord],
) -> Dict[str, object]:
    """Gate SFT execution on base model readiness and cleared SFT records."""
    cleared = [r for r in sft_records if r.rights_cleared]
    blockers: List[str] = []
    if approved_corpus_count <= 0:
        blockers.append("PRETRAINING_NOT_READY: 0 approved corpus records")
    if not base_checkpoint_ready:
        blockers.append("BASE_CHECKPOINT_NOT_READY")
    if len(cleared) == 0:
        blockers.append("NO_RIGHTS_CLEARED_SFT_RECORDS")

    return {
        "status": "READY" if not blockers else "SFT_NOT_READY",
        "approved_corpus_count": approved_corpus_count,
        "base_checkpoint_ready": base_checkpoint_ready,
        "total_sft_records": len(sft_records),
        "cleared_sft_records": len(cleared),
        "blockers": blockers,
    }
