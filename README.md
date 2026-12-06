# FinSahayakLM V2

**Domain-Specific Small Language Model for Indian Financial Education & Assistance (Trained from Scratch)**

> [!WARNING]
> **Phase 0 Status**: Repository foundation, research, and feasibility audit only. No model has been trained, no datasets have been ingested, and no application endpoints are active.

## Overview

FinSahayakLM V2 is a clean-slate, scratch-trained Small Language Model (SLM) project focused on Indian financial education and financial assistance across **English, Hindi, and Gujarati**.

### Core Principles
1. **Trained Completely from Scratch**: Randomly initialized weights only. No pretrained LLM weights, no pretrained checkpoints, and no external LLM APIs.
2. **Safety & Separation of Concerns**: The language model is strictly for educational explanations and retrieval-grounded assistance. It is **not** a regulated financial advisor. Deterministic financial calculators, safety guardrails, and RAG remain separate from the model weights.
3. **Hardware-Grounded**: Designed for training and inference on a single **NVIDIA RTX 3050 Laptop GPU (6GB VRAM)** with Python 3.11 and CUDA-enabled PyTorch.
4. **Reproducibility & Governance**: Strict dataset provenance, PII handling, deterministic seeds, SHA-256 checkpoint verification, and immutable experiment artifacts.

## Repository Structure

```
configs/        # Project, model, tokenizer, and training configurations
data/           # Raw, cleaned, and tokenized dataset pipelines (gitignored data)
tokenizer/      # Multilingual tokenizer training and evaluation (EN/HI/GU)
model/          # Decoder-only Transformer implementation
training/       # Pretraining and instruction fine-tuning loops
evaluation/     # Generation-based evaluation and benchmarks
inference/      # Local inference engine
safety/         # Guardrails, abstention, and compliance filters
calculators/    # Deterministic financial calculators (EMI, SIP, tax, etc.)
rag/            # Retrieval-augmented generation pipeline
document_ai/    # Financial document understanding
backend/        # API server
frontend/       # User interface
scripts/        # Environment, hashing, and governance utilities
tests/          # Unit and integration tests
experiments/    # Experiment logs and configs
checkpoints/    # Model checkpoints (gitignored binaries)
reports/        # Phase audit reports and JSON diagnostics
docs/           # Architecture, feasibility, and governance documentation
```

## Documentation

- [Project Charter & Governance](docs/project-charter.md)
- [Technical Feasibility & Research](docs/technical-feasibility.md)
- [System Architecture](docs/system-architecture.md)
- [Compute Budget & VRAM Scenarios](docs/compute-budget.md)
- [Phase 0 Final Report](docs/phase-00-report.md)
