"""Phase 40 CLI for FinSahayakLM V2 model/tokenizer info, status, and inference."""

import argparse
import json
import sys
from pathlib import Path

from model.config import ModelConfig, calculate_exact_params


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FinSahayakLM V2 Inference & Status CLI")
    parser.add_argument(
        "command",
        choices=["info", "status"],
        help="CLI command to execute",
    )
    args = parser.parse_args(argv)

    cfg = ModelConfig()
    if args.command == "info":
        params = calculate_exact_params(cfg)
        print(json.dumps({"architecture": "FinSahayakTransformer", **params}, indent=2))
        return 0

    if args.command == "status":
        print(json.dumps({
            "approved_corpus_records": 0,
            "trained_production_checkpoint": False,
            "tokenizer_ready": False,
            "pretraining_ready": False,
        }, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
