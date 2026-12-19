import unittest
from mygs import execute

class RuntimeTests(unittest.TestCase):
    def test_dependency(self):
        order = []
        out = execute({"a": lambda: order.append("a"), "b": lambda: order.append("b")}, {"b": ["a"]}, 2)
        self.assertEqual(order, ["a", "b"])
        self.assertFalse(out["failed"])

    def test_cycle(self):
        with self.assertRaises(ValueError):
            execute({"a": lambda: None}, {"a": ["a"]})

    def test_failure(self):
        def fail():
            raise RuntimeError()
        out = execute({"a": fail, "b": lambda: 1}, {"b": ["a"]})
        self.assertEqual(out["blocked"], ["b"])

    def test_unknown(self):
        with self.assertRaises(ValueError):
            execute({"a": lambda: None}, {"a": ["missing"]})

if __name__ == "__main__":
    unittest.main()
