"""Instruction formats in field order A, B, C, D."""

FORMATS = {
    "CONST": (213, (11, 4), ("number", "reg")),
    "READ": (71, (4, 12, 4), ("reg", "number", "reg")),
    "WRITE": (208, (30, 4), ("number", "reg")),
    "ADD": (119, (4, 4), ("reg", "reg")),
}


def operand(token, width, kind):
    """Read an unsigned decimal operand of the specified width."""
    if kind == "reg":
        if not token.upper().startswith("R"):
            raise ValueError(f"ожидается регистр: {token}")
        token = token[1:]
    if not token.isascii() or not token.isdecimal():
        raise ValueError(f"ожидается целое число: {token}")
    value = int(token)
    if value >= 1 << width:
        raise ValueError(f"{value} выходит за границы поля ({width} бит)")
    return value


def parse_line(line):
    """Translate a nonempty instruction into its field tuple."""
    words = line.split(maxsplit=1)
    name = words[0].upper()
    if name not in FORMATS:
        raise ValueError(f"неизвестная команда {name}")
    opcode, widths, kinds = FORMATS[name]
    args = words[1].split(",") if len(words) > 1 else []
    if len(args) != len(widths):
        raise ValueError(f"{name}: ожидается {len(widths)} операнда")
    values = (operand(arg.strip(), w, k)
              for arg, w, k in zip(args, widths, kinds))
    return (opcode, *values)


def parse(source):
    """Parse a listing, attaching line numbers to syntax errors."""
    program = []
    for number, line in enumerate(source.splitlines(), 1):
        line = line.partition(";")[0].strip()
        if line:
            try:
                program.append(parse_line(line))
            except ValueError as error:
                raise ValueError(f"строка {number}: {error}") from error
    return program


WIDTHS = {opcode: widths for opcode, widths, _ in FORMATS.values()}
BYTE_BITS = 8


def size(opcode):
    """Return the number of bytes occupied by an instruction."""
    bits = BYTE_BITS + sum(WIDTHS[opcode])
    return (bits + BYTE_BITS - 1) // BYTE_BITS


def encode(fields):
    """Pack validated instruction fields least significant bits first."""
    opcode, *values = fields
    word = opcode
    shift = BYTE_BITS
    for value, width in zip(values, WIDTHS[opcode]):
        word |= value << shift
        shift += width
    return word.to_bytes(size(opcode), "little")
