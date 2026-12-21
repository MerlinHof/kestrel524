import unittest
from balance import summarize


class MassBalanceTest(unittest.TestCase):
    def test_move_pack_and_hit_target(self):
        rows = [("body", 100, 100), ("battery", 50, 40)]
        mass, cg, new_x = summarize(rows, 85)
        self.assertEqual((mass, cg, new_x), (150, 80, 55))
        self.assertEqual(summarize([rows[0], ("battery", 50, new_x)], 85)[1], 85)

    def test_reject_ambiguous_or_unphysical_budget(self):
        for rows in ([("body", 1, 0)], [("battery", 0, 0)],
                     [("battery", 1, 0), ("battery", 1, 1)],
                     [("battery", float("nan"), 1)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                summarize(rows, 85)


if __name__ == "__main__":
    unittest.main()
