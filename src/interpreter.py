"""Interpreter and JSON memory dump for variant 11."""

import argparse
import json
from pathlib import Path

from .isa import BYTE_BITS, FORMATS, WIDTHS, size

CONST, READ, WRITE, ADD = (FORMATS[k][0] for k in
                           ("CONST", "READ", "WRITE", "ADD"))
REGISTER_COUNT = 16
BYTE_LIMIT = 1 << BYTE_BITS


def fetch(memory, pc, end):
    """Fetch one instruction from unified memory and decode its fields."""
    opcode = memory[pc]
    if opcode not in WIDTHS:
        raise ValueError(f"адрес {pc}: неизвестный код {opcode}")
    following = pc + size(opcode)
    if following > end:
        raise ValueError(f"адрес {pc}: оборванная команда")
    cells = [memory[i] for i in range(pc, following)]
    if any(not 0 <= cell < BYTE_LIMIT for cell in cells):
        raise ValueError(f"адрес {pc}: команда содержит значение вне байта")
    bits = int.from_bytes(bytes(cells), "little") >> BYTE_BITS
    args = []
    for width in WIDTHS[opcode]:
        args.append(bits & ((1 << width) - 1))
        bits >>= width
    return following, opcode, args


def run(binary):
    """Execute sequentially to the end of the loaded program."""
    memory = dict(enumerate(binary))
    registers = [0] * REGISTER_COUNT
    pc = 0
    while pc < len(binary):
        pc, opcode, args = fetch(memory, pc, len(binary))
        b, c = args[:2]
        if opcode == CONST:
            registers[c] = b
        elif opcode == READ:
            registers[b] = memory.get(registers[args[2]] + c, 0)
        elif opcode == WRITE:
            memory[b] = registers[c]
        else:
            raise ValueError("операция АЛУ пока недоступна")
    return memory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    args = parser.parse_args()
    if not 0 <= args.start <= args.end:
        parser.error("требуется 0 <= start <= end")
    try:
        memory = run(args.binary.read_bytes())
        dump = {i: memory.get(i, 0) for i in range(args.start, args.end + 1)}
        args.output.write_text(json.dumps(dump, indent=2) + "\n",
                               encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
