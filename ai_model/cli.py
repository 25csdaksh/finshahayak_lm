"""Standalone CLI for FinSahayakEngine: python -m ai_model.cli --health."""
from __future__ import annotations

import argparse
import json

from ai_model.engine import FinSahayakEngine


def main() -> None:
    parser = argparse.ArgumentParser(description="FinSahayakLM V2 Standalone AI Model CLI")
    parser.add_argument("--health", action="store_true", help="Print model readiness status")
    parser.add_argument("--prompt", type=str, default="", help="Prompt for generation")
    args = parser.parse_args()

    engine = FinSahayakEngine.from_pretrained()
    if args.health or not args.prompt:
        print(json.dumps(engine.health(), indent=2))
    else:
        print(json.dumps(engine.generate(args.prompt), indent=2))


if __name__ == "__main__":
    main()
