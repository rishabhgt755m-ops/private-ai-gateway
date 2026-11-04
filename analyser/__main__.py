"""Command-line entry point for the private log analyser."""

import argparse
import json
import sys

from analyser.pipeline import analyse_logs


def main():
    parser = argparse.ArgumentParser(
        description="Analyse bounded local platform logs."
    )
    parser.add_argument("--input", required=True, help="Input JSONL log file")
    parser.add_argument("--reports", required=True, help="Private report directory")
    args = parser.parse_args()

    try:
        result = analyse_logs(args.input, args.reports)
    except (OSError, ValueError) as exc:
        print(
            f"Analysis failed: {type(exc).__name__}",
            file=sys.stderr,
        )
        return 1

    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
