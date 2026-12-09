import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from expense_analysis import clean_data

class TestExpenseAnalysis(unittest.TestCase):
    def test_normal_case(self):
        raw = pd.read_csv(ROOT / "data" / "expenses.csv")
        clean, audit = clean_data(raw)
        self.assertEqual(len(raw), 12)
        self.assertEqual(len(clean), 11)
        self.assertEqual(audit["duplicate_rows_removed"], 1)
        self.assertEqual(audit["imputed_amount_count"], 1)
        self.assertFalse(clean["amount"].isna().any())

    def test_empty_input(self):
        empty = pd.DataFrame(columns=["transaction_id","category","amount"])
        with self.assertRaisesRegex(ValueError, "empty"):
            clean_data(empty)

    def test_all_missing_amounts(self):
        missing = pd.DataFrame([["A","Travel",np.nan]], columns=["transaction_id","category","amount"])
        with self.assertRaisesRegex(ValueError, "All amounts"):
            clean_data(missing)

    def test_unexpected_category_is_flagged(self):
        data = pd.DataFrame([["A","Venue",100]], columns=["transaction_id","category","amount"])
        clean, audit = clean_data(data)
        self.assertEqual(len(clean), 1)
        self.assertEqual(audit["unexpected_categories"], ["Venue"])

if __name__ == "__main__":
    unittest.main()
