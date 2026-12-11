import unittest

from src.isa import encode, parse
from test_parser import EXAMPLES


class EncodingTests(unittest.TestCase):
    def test_reference_bytes(self):
        source = (EXAMPLES / "spec.asm").read_text()
        expected = ["d54170", "47822104", "d0b40300c001", "77e0"]
        self.assertEqual([encode(row).hex() for row in parse(source)],
                         expected)
