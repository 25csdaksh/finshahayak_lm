"""CLI interface for FinSahayakLM V2 training pipeline."""

import argparse
import sys

from training.config import TrainingConfig
from training.data_loader import TrainingReadinessError, check_training_readiness


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FinSahayakLM V2 Training CLI")
    parser.add_argument(
        "command",
        choices=["validate-config", "check-readiness", "train", "gpu-smoke-test"],
        help="Workflow command to execute",
    )
    args = parser.parse_args(argv)

    cfg = TrainingConfig()
    if args.command == "validate-config":
        cfg.validate()
        print("TrainingConfig valid.")
        return 0

    if args.command == "gpu-smoke-test":
        from scripts.gpu_smoke_experiment import run_gpu_smoke_experiment

        print("Running TEST_ONLY gpu-smoke-test (never touches production corpus)...")
        res = run_gpu_smoke_experiment()
        return 0 if res.get("status") == "PASSED" else 1

    if args.command in {"check-readiness", "train"}:
        try:
            check_training_readiness(records=[], tokenizer_artifact_path=None)
        except TrainingReadinessError as exc:
            print(f"BLOCKED: {exc}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
