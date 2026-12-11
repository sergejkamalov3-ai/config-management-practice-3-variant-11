import unittest

from test_parser import EXAMPLES
from test_vm import execute


class VectorTests(unittest.TestCase):
    def test_vectors(self):
        vectors = [list(range(10)), [9, 0] * 5,
                   [2047, 1, 1000, 42, 256, 199, 512, 17, 99, 1500]]
        for number, vector in enumerate(vectors, 1):
            with self.subTest(example=number):
                source = (EXAMPLES / f"vector{number}.asm").read_text()
                memory = execute(source)
                self.assertEqual([memory[400+i] for i in range(10)], vector)
                result = [memory[500+i] for i in range(10)]
                self.assertEqual(result, [v + 199 for v in vector])
