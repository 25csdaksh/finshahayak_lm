"""Dataset readiness gate, causal LM shifting, and deterministic batching."""

import hashlib
import json
import random
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import torch

from data.schema import DatasetRecord
from tokenizer.framework import TokenizerTrainingBlockedError, check_corpus_gate


class TrainingReadinessError(RuntimeError):
    """Raised when training is blocked due to missing/unapproved corpus or tokenizer."""


def check_training_readiness(
    records: List[DatasetRecord],
    tokenizer_artifact_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Enforce corpus and tokenizer readiness gates before training.
    Returns structured status; raises TrainingReadinessError if blocked.
    """
    try:
        check_corpus_gate(records)
    except TokenizerTrainingBlockedError as exc:
        raise TrainingReadinessError("TRAINING_BLOCKED_NO_APPROVED_CORPUS") from exc

    if tokenizer_artifact_path is None or not tokenizer_artifact_path.is_file():
        raise TrainingReadinessError("TRAINING_BLOCKED_MISSING_TOKENIZER")

    return {"ready": True, "status": "READY", "approved_records": len(records)}


def compute_dataset_fingerprint(token_sequences: List[List[int]]) -> str:
    """Compute deterministic SHA-256 fingerprint of tokenized sequences."""
    payload = json.dumps(token_sequences, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def prepare_causal_batches(
    sequences: List[List[int]],
    batch_size: int,
    seq_length: int,
    pad_token_id: int = 0,
    seed: Optional[int] = 42,
) -> List[Tuple[torch.Tensor, torch.Tensor, torch.Tensor]]:
    """
    Prepare (input_ids, labels, attention_mask) batches with exact next-token shifting
    and -100 loss masking on padding tokens.
    """
    if seed is not None:
        seqs = list(sequences)
        random.Random(seed).shuffle(seqs)
    else:
        seqs = list(sequences)

    batches: List[Tuple[torch.Tensor, torch.Tensor, torch.Tensor]] = []
    for i in range(0, len(seqs), batch_size):
        chunk = seqs[i : i + batch_size]
        b_inputs, b_labels, b_masks = [], [], []
        for s in chunk:
            # Need seq_length + 1 tokens to form (input, shifted_target) of length seq_length
            trimmed = s[: seq_length + 1]
            if len(trimmed) < 2:
                continue
            inp = trimmed[:-1]
            tgt = trimmed[1:]
            pad_len = seq_length - len(inp)
            mask = [1] * len(inp) + [0] * pad_len
            inp = inp + [pad_token_id] * pad_len
            tgt = tgt + [-100] * pad_len
            b_inputs.append(inp)
            b_labels.append(tgt)
            b_masks.append(mask)
        if b_inputs:
            batches.append(
                (
                    torch.tensor(b_inputs, dtype=torch.long),
                    torch.tensor(b_labels, dtype=torch.long),
                    torch.tensor(b_masks, dtype=torch.long),
                )
            )
    return batches
