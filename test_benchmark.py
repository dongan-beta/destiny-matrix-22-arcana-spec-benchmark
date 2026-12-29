import unittest
from datetime import date
from benchmark import calendar, chart, check_observations, reduce22


class Regression(unittest.TestCase):
    def test_input(self):
        with self.assertRaises(ValueError):
            date.fromisoformat("1900-02-29")
        self.assertEqual(chart(date(2000, 2, 29))["e"], 3)
        self.assertEqual(chart(date(2024, 2, 29))["e"], 6)
        self.assertEqual([reduce22(i) for i in (22, 23, 29, 31, 999)], [22, 5, 11, 4, 9])
        with self.assertRaises(ValueError):
            reduce22(0)

    def test_discriminating_date(self):
        d = date(1999, 12, 22)
        p, q = chart(d), chart(d, "e")
        self.assertEqual((p["e"], p["e1"], p["s1"], q["s1"]), (7, 5, 12, 14))
        self.assertEqual((p["x1"], p["x"], p["x2"]), (20, 5, 22))
        self.assertEqual({k for k in p if p[k] != q[k]},
                         {"s1", "s2", "p1", "p2", "s3", "s4", "p3", "p4"})

    def test_order(self):
        for day, tail in [(date(1998, 9, 9), (18, 9, 9)), (date(2005, 5, 6), (9, 9, 18))]:
            p = chart(day)
            self.assertEqual(tuple(p[k] for k in ("d1", "d2", "d")), tail)

    def test_data(self):
        self.assertEqual(check_observations()["DIFF"], 48)
        result = calendar()
        for row in result["tails"]:
            p = chart(date.fromisoformat(row["first_date"]))
            self.assertEqual(row["tail"], "-".join(str(p[k]) for k in ("d1", "d2", "d")))


if __name__ == "__main__":
    unittest.main()
