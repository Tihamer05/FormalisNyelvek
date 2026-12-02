import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from miniql import MiniQLError, check, execute, parse

def run_one(query):
    queries = parse(query)
    results = []
    for q in queries:
        table = check(q)
        results.append(execute(q, table))
    return results

class TestMiniQLValid(unittest.TestCase):
    def test_01(self):
        headers, rows = run_one("select * from people;")[0]
        self.assertEqual(headers, ["name", "age", "city"])
        self.assertEqual(len(rows), 5)

    def test_02(self):
        _, rows = run_one("select name, age from people where age > 40;")[0]
        self.assertEqual(rows, [["Anna", 41], ["Monika", 45]])

    def test_03(self):
        _, rows = run_one(
            'select name from people where (city = "Regen" or city = "Farkaslaka") and age >= 21;'
        )[0]
        self.assertEqual(rows, [["Bela"], ["Emilia"]])

    def test_04(self):
        _, rows = run_one("select name from people where not age >= 21;")[0]
        self.assertEqual(rows, [["Krisztian"]])

    def test_05(self):
        _, rows = run_one("select name, age from people order by age desc limit 2;")[0]
        self.assertEqual(rows, [["Monika", 45], ["Anna", 41]])

    def test_06(self):
        headers, rows = run_one("select count(*) from people where age >= 18;")[0]
        self.assertEqual(headers, ["count(*)"])
        self.assertEqual(rows, [[4]])

    def test_07(self):
        _, rows = run_one("select sum(age), min(age), max(age), avg(age) from people;")[0]
        self.assertEqual(rows, [[156, 17, 45, 31.2]])

    def test_08(self):
        _, rows = run_one("select name from people where age > 100;")[0]
        self.assertEqual(rows, [])

    def test_09(self):
        _, rows = run_one("select count(*), sum(age) from people where age > 100;")[0]
        self.assertEqual(rows, [[0, None]])

    def test_10(self):
        res = run_one("-- elso\nselect name from people limit 1;\nselect count(*) from people;")
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0][1], [["Anna"]])
        self.assertEqual(res[1][1], [[5]])


class TestMiniQLInvalid(unittest.TestCase):
    def assert_error(self, query, category):
        with self.assertRaises(MiniQLError) as ctx:
            run_one(query)
        self.assertEqual(ctx.exception.category, category)

    def test_11(self):
        self.assert_error("select name from people where age @ 18;", "Lexical error")

    def test_12(self):
        self.assert_error('select name from people where city = "Regen;', "Lexical error")

    def test_13(self):
        self.assert_error("select name from people", "Syntax error")

    def test_14(self):
        self.assert_error("select name people;", "Syntax error")

    def test_15(self):
        self.assert_error("select name from people where;", "Syntax error")

    def test_16(self):
        self.assert_error("select name from nincs;", "Semantic error")

    def test_17(self):
        self.assert_error("select name from people where agee > 18;", "Semantic error")

    def test_18(self):
        self.assert_error("select name, count(*) from people;", "Semantic error")

    def test_19(self):
        self.assert_error('select name from people where age > "abc";', "Type error")

    def test_20(self):
        self.assert_error("select sum(name) from people;", "Type error")


if __name__ == "__main__":
    unittest.main(verbosity=2)