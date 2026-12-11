import unittest
from pathlib import Path

from src.isa import parse

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ParserTests(unittest.TestCase):
    def test_specification(self):
        self.assertEqual(parse((EXAMPLES / "spec.asm").read_text()), [
            (213, 65, 14), (71, 2, 536, 4), (208, 948, 7), (119, 0, 14)
        ])

    def test_bad_operands(self):
        for line in ("ADD R0, R16", "CONST 2048, R3", "READ R1, 0",
                     "WRITE 1073741824, R0", "ADD 1, R3", "XYZ"):
            with self.subTest(line=line), self.assertRaisesRegex(
                    ValueError, "строка 1"):
                parse(line)
