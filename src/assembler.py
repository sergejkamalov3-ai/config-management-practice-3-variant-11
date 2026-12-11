"""Command-line assembler for variant 11."""

import argparse
from pathlib import Path

from .isa import encode, parse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    try:
        program = parse(args.source.read_text(encoding="utf-8"))
        chunks = [encode(fields) for fields in program]
        binary = b"".join(chunks)
        args.output.write_bytes(binary)
        print(f"Размер файла: {len(binary)} байт")
        if args.test:
            for chunk in chunks:
                print(", ".join(f"0x{byte:02X}" for byte in chunk))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
