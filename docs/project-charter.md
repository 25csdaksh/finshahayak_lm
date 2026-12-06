# FinSahayakLM V2 — Project Charter & Governance

## 1. Mission & Scope
FinSahayakLM V2 is a domain-specific Small Language Model (SLM) trained **completely from scratch** (randomly initialized weights) for Indian financial education and assistance in **English, Hindi, and Gujarati**.

- **Strict Scratch-Only Rule**: No pretrained LLM weights, no pretrained checkpoints, and no external LLM APIs may be used for training or inference.
- **Non-Advisory Boundary**: The model is an educational assistant, **not** a regulated financial advisor (SEBI/RBI). It must not provide personalized investment, tax, or legal advice.

## 2. Governance Policies

### 2.1 Dataset Provenance Policy
- Every dataset ingested into `data/` must have a recorded manifest (`source_url` or origin, acquisition date, license, language(s), and SHA-256 checksum).
- Unverified or anonymous web scrapes without provenance metadata are prohibited.

### 2.2 Copyright & License Policy
- Only datasets with permissive or explicitly authorized licenses (e.g., CC-BY, CC0, MIT, Apache-2.0, or public-domain Indian government/RBI/SEBI/NPCI educational publications) may be used.
- Proprietary, copyrighted, or paywalled financial content is strictly prohibited.

### 2.3 PII Handling Policy
- All ingested text must pass through automated PII detection and redaction (e.g., PAN, Aadhaar, bank account numbers, IFSC codes, phone numbers, email addresses) before tokenization.
- Raw unredacted user data must never enter the training corpus.

### 2.4 Immutable Experiment Artifact Policy
- Each training or evaluation run in `experiments/<run_id>/` is immutable once completed.
- Configs, git commit hash, dataset version, and metrics must be logged alongside the run.

### 2.5 Checkpoint SHA-256 Verification
- Every saved model checkpoint in `checkpoints/` must have an accompanying `.sha256` manifest.
- Inference and evaluation scripts must verify the SHA-256 hash before loading weights.

### 2.6 Deterministic Seed Policy
- All training, data shuffling, and evaluation runs must set explicit deterministic seeds (`seed: 42` default in `configs/project.yaml`) across Python `random`, NumPy, and PyTorch (`torch.manual_seed`, `torch.cuda.manual_seed_all`).

### 2.7 Dataset Versioning
- Processed and tokenized datasets must be versioned (e.g., `v1.0.0`) with a content-addressed SHA-256 manifest so any model checkpoint can be traced back to the exact training corpus.

### 2.8 Test Requirements
- All foundational utilities, configuration schemas, calculators, safety filters, and data pipelines must have automated unit tests in `tests/`.
- No phase may be marked complete without passing its test suite.

### 2.9 Model Safety Limitations
- The model must support safe uncertainty and abstention when a query is outside its knowledge, requires real-time market data, or asks for regulated financial advice.
- Deterministic financial calculators (`calculators/`) and safety guardrails (`safety/`) remain strictly separate from the neural language model.
