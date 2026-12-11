"""Command-line assembler for variant 11."""

import argparse
from pathlib import Path

from .isa import parse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    try:
        program = parse(args.source.read_text(encoding="utf-8"))
        if args.test:
            for fields in program:
                print(", ".join(f"{k}={v}" for k, v in zip("ABCD", fields)))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
