# FinSahayakLM V2 — Phase 0.1 Remediation Report

## 1. Summary of Remediations
1. **Configuration Validation (`scripts/config_validator.py`)**:
   - Replaced substring-based YAML validation with `yaml.safe_load()` and strict schema/type validation (`validate_project_config()`).
   - Enforces `project.scratch_only == True`, `allow_pretrained_weights == False`, `allow_external_llm_apis == False`, integer `seed` (rejecting `bool`), `deterministic_algorithms == True`, `hash_algorithm == "sha256"`, and required `en`/`hi`/`gu` language entries.
2. **Artifact Integrity (`scripts/artifact_hash.py`)**:
   - Implemented `verify_sha256_manifest()`, returning a structured dictionary with `valid`, `status`, `expected_sha256`, `actual_sha256`, and `error`.
   - Explicitly fails on `missing_artifact`, `missing_manifest`, `malformed_manifest`, and `hash_mismatch`.
3. **GPU Environment Audit (`scripts/env_audit.py`)**:
   - Upgraded `get_nvidia_smi_info()` and `parse_nvidia_smi_csv()` to enumerate **all** GPUs (`gpu_count`, `gpus[]`) rather than assuming a single GPU.
   - Gracefully handles missing `nvidia-smi` (`FileNotFoundError`).
4. **Feasibility Verification (`scripts/vram_smoke_test.py`)**:
   - **Theoretical 50M Parameter Breakdown (FP16 + AdamW)**:
     - Parameters (FP16): ~100 MB
     - Gradients (FP16): ~100 MB
     - AdamW States (FP32 master + momentum + variance): ~600 MB
     - Activations & buffers (batch=4, seq=1024, with grad ckpt): ~1,800–3,100 MB (estimated)
     - Mixed precision & CUDA context: ~600 MB (estimated)
     - Windows WDDM display overhead: ~500–800 MB (estimated)
   - **Measured Values**: **None yet.** PyTorch with CUDA is not installed, so we do **not** claim the model fits 6GB VRAM until [vram_smoke_test.py](file:///c:/soni/finshahayak_lm/scripts/vram_smoke_test.py) is executed on the GPU in Phase 1.

## 2. Tests Executed
- Command: `python -m unittest discover -s tests -v`
- Result: **12/12 tests passed** in `0.711s` (`OK`).
- Details: [phase-00.1-tests.json](file:///c:/soni/finshahayak_lm/reports/phase-00.1-tests.json).

## 3. Final Verdict
**PASS WITH LIMITATIONS**

*(All Phase 0.1 code remediations and 12 unit tests pass. `PyYAML` and CUDA-enabled `PyTorch` are not yet installed, so `yaml.safe_load` integration was tested with a mock and the 50M VRAM smoke test remains unmeasured until dependencies are approved and installed in Phase 1.)*
