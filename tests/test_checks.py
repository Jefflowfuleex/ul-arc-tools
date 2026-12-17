import tempfile
import unittest
from pathlib import Path
from openpyxl import Workbook
from research_checks import preflight, check_references, check_terms

class Checks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
    def sheet(self, rows, header=("Gene", "LogFC")):
        p = self.root / "synthetic.xlsx"
        w = Workbook()
        w.active.append(header)
        for row in rows:
            w.active.append(row)
        w.save(p)
        w.close()
        return p
    def test_preflight(self):
        self.assertEqual(preflight(self.sheet([["EXAMPLE_A", 1.2]]))["status"], "REVIEW")
    def test_numeric_text(self):
        self.assertEqual(preflight(self.sheet([["EXAMPLE_A", "-2"]]))["status"], "REVIEW_NUMERIC_TEXT")
    def test_invalid(self):
        for value in ["NaN", "=1+1", True, None, "bad"]:
            self.assertEqual(preflight(self.sheet([["EXAMPLE_A", value]]))["status"], "HOLD")
    def test_duplicates(self):
        result = preflight(self.sheet([["EXAMPLE_A", 1], ["EXAMPLE_A", 2]]))
        self.assertEqual(result["duplicate_id"], 1)
        self.assertEqual(result["status"], "HOLD")
    def test_missing_and_formula(self):
        for gene in [None, "=1+1"]:
            self.assertEqual(preflight(self.sheet([[gene, 1]]))["status"], "HOLD")
    def test_header_error(self):
        with self.assertRaises(ValueError):
            preflight(self.sheet([["EXAMPLE_A", 1]], ("A", "B")))
    def test_empty(self):
        self.assertEqual(preflight(self.sheet([]))["status"], "HOLD")
    def test_references(self):
        p = self.root / "refs.csv"
        p.write_text("authors,title,journal,year,volume,pages,doi\nExample,Invented,Demo,2026,1,1,10.0000/example\nExample,Invented,Demo,2026,1,1,https://doi.org/10.0000/example\n", encoding="utf8")
        r = check_references(p)
        self.assertEqual(r["duplicate_doi_rows"], [[1, 2]])
        self.assertEqual(r["status"], "HOLD")
    def test_malformed_references(self):
        p = self.root / "refs.csv"
        p.write_text("authors,title,journal,year,volume,pages,doi\nExample,Invented,Demo,2026,1,1,not-a-doi\n", encoding="utf8")
        self.assertEqual(check_references(p)["invalid_format_rows"], [1])
    def test_terms(self):
        text = self.root / "text.txt"
        text.write_text("TERM1 TERM 例词", encoding="utf8")
        g = self.root / "glossary.csv"
        g.write_text("variant,preferred\nTERM,Term\n例词,示例\n", encoding="utf8")
        r = check_terms(text, g)
        self.assertEqual([x["variant"] for x in r["suggestions"]], ["TERM", "例词"])
        self.assertEqual(r["suggestions"][0]["start"], 6)

if __name__ == "__main__":
    unittest.main()
