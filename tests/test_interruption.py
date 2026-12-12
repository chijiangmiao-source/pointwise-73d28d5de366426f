import unittest
from blindstore.audit import differences
from blindstore.interruption import run_case


class Interruption(unittest.TestCase):
    def test_reopen_and_resume(self):
        for op, moment in [('confirm', 'half'), ('confirm', 'durable'), ('fold', 'half')]:
            with self.subTest(operation=op, moment=moment):
                left = run_case(op, moment, 37)[3]
                right = run_case(op, moment, 91)[3]
                self.assertEqual(differences(left, right), (0, None))
