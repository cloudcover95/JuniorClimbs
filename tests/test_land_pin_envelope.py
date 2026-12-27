import unittest
from core.land_pin_envelope import execute, selftest

class ClimbsEnvelopeTest(unittest.TestCase):
    def test_invariants(self):
        row = execute()
        self.assertEqual(row["domain"], "land")
        self.assertEqual(row["default_layer"], "L0")
        self.assertIs(row["c_kernel"], False)
        self.assertIs(row["model_pull"], False)
        self.assertIs(row["hid_on_equity"], False)

    def test_force_l0(self):
        self.assertEqual(execute(force_l0=True)["layer_used"], "L0")

    def test_selftest(self):
        self.assertEqual(selftest()["selftest"], "PASS")

if __name__ == "__main__":
    unittest.main()
