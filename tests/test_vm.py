import unittest

from src.interpreter import run
from src.isa import encode, parse
from test_parser import EXAMPLES


def execute(source):
    return run(b"".join(encode(fields) for fields in parse(source)))


class MemoryTests(unittest.TestCase):
    def test_copy(self):
        memory = execute((EXAMPLES / "copy.asm").read_text())
        for base in (400, 500):
            self.assertEqual([memory[base + i] for i in range(3)], [7, 12, 5])

    def test_shared_memory(self):
        memory = execute("READ R2, 0, R0\nWRITE 500, R2")
        self.assertEqual(memory[500], 71)

    def test_invalid_binary(self):
        for binary in (b"\x00", b"\xd5"):
            with self.subTest(binary=binary), self.assertRaises(ValueError):
                run(binary)

    def test_add(self):
        memory = execute((EXAMPLES / "add.asm").read_text())
        self.assertEqual(memory[400], 199)
        self.assertEqual(memory[500], 254)
