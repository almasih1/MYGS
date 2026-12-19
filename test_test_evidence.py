import unittest
from test_evidence import evaluate_test_run

class EvidenceTests(unittest.TestCase):
    def test_pass(self):
        r = evaluate_test_run("python -m pytest", exit_code=0, output="3 passed in 1s")
        self.assertTrue(r.ok)
        self.assertEqual(r.executed, 3)

    def test_zero(self):
        self.assertFalse(evaluate_test_run("pytest", exit_code=0, output="no tests ran").ok)

    def test_unknown(self):
        self.assertFalse(evaluate_test_run("pytest", exit_code=0, output="success").ok)

    def test_failure(self):
        self.assertFalse(evaluate_test_run("pytest", exit_code=1, output="1 failed, 3 passed").ok)

    def test_timeout(self):
        self.assertFalse(evaluate_test_run("pytest", exit_code=None, output="", timed_out=True).ok)
