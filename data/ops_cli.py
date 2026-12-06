"""Local CLI for FinSahayakLM V2 corpus acquisition and rights operations."""

import argparse
import json
import sys
from pathlib import Path

from data.corpus_ops import export_approved_corpus
from data.pipeline import load_source_registry


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FinSahayakLM V2 Corpus Operations CLI")
    parser.add_argument(
        "command",
        choices=["check-sources", "export-corpus"],
        help="Corpus operations command",
    )
    args = parser.parse_args(argv)

    if args.command == "check-sources":
        reg = load_source_registry(Path("configs/source_registry.yaml"))
        approved = [k for k, v in reg.items() if v.get("approved_for_ingestion")]
        print(json.dumps({"total_sources": len(reg), "approved_sources": len(approved)}))
        return 0

    if args.command == "export-corpus":
        res = export_approved_corpus([], set(), Path("data/processed"))
        print(json.dumps({"exported": res["exported"], "status": res["status"]}))
        return 0 if res["exported"] else 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
