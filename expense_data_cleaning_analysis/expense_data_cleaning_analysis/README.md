# Expense Data Cleaning & Exploratory Analysis

## Purpose
This project demonstrates basic data cleaning and exploratory analysis for a fictional
college club. It uses Python, NumPy, Pandas and Matplotlib to clean expense records,
summarize category totals and create a labelled bar chart.

All records and INR amounts are fictional. The output is for learning only and must not
be used as verified financial or accounting data.

## Input and data provenance
- Input file: `data/expenses.csv`
- Each row represents one club expense/receipt.
- Columns: `transaction_id` (receipt identifier), `category` (expense type), and
  `amount` (fictional INR amount).
- The dataset was manually authored for this assignment; it contains no personal,
  confidential or external data.
- It contains 12 rows, one repeated transaction ID (`TX006`), one missing amount,
  and separate transactions with equal amounts.

## Short implementation plan
1. Read and preserve the raw CSV.
2. Record original row count and missing amount count.
3. Convert amount values to numeric, coercing invalid text to missing.
4. Remove later occurrences of a repeated transaction ID, keeping the first.
5. Reject an all-missing amount column; fill remaining missing amounts with the median.
6. Validate amounts/categories and flag categories outside the expected set.
7. Group by category, save totals and produce a labelled bar chart.

## Dependencies and setup
Python 3.9 or newer is recommended. Required packages are listed in `requirements.txt`:
NumPy, Pandas and Matplotlib.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Execution instructions
Run commands from the project root:

```bash
python src/expense_analysis.py
python -m unittest discover -s tests -v
```

The script reads `data/expenses.csv` and writes:
- `outputs/clean.csv` — cleaned records
- `outputs/category_totals.csv` — category totals
- `outputs/category_totals.png` — labelled bar chart
- `outputs/run_summary.json` — audit details

Test evidence is stored in `tests/test_report.csv`. A sample console output is in
`outputs/actual_run_output.txt`.

## Actual observations
The run processed 12 raw rows and produced 11
clean rows. It removed 1 later row for transaction ID
TX006 and imputed 1 missing amount using the median
INR 287.50.

Category totals:
- Printing: INR 867.50
- Refreshments: INR 1205.00
- Travel: INR 1550.00

The Refreshments total was independently checked as 450 + 300 + 180 + 275 = INR 1,205.00.

## Duplicate identification
The code uses Pandas `duplicated(subset=["transaction_id"], keep="first")`. This identifies
a repeated receipt identifier rather than treating equal amounts as duplicates. TX006
appears twice with the same category and amount, so the later row is treated as a
double-import. TX003 and TX006 both have INR 600 but different IDs, so both are retained.
Likewise, TX002 and TX008 both have INR 220 and different IDs.

## Missing-value policy
The missing amount is filled with the median of the remaining valid amounts after
duplicate removal. The median is less affected by unusually high or low values than the
mean. This is only a classroom estimate; a treasurer should verify the original receipt
and replace the imputed value before using any financial report.

## Testing evidence
`tests/test_report.csv` records the input, expected behavior, actual behavior and result
for the normal case, empty input, all-missing amounts, an unexpected category, and a
manual arithmetic cross-check. Automated tests can be run with the command above.

## Limitations
- Deduplication assumes transaction IDs uniquely identify receipts. A reused ID could
  cause a legitimate expense to be removed and requires human review.
- Median imputation changes the category total and is not an actual receipt value.
- The dataset is small, fictional and limited to three expected categories; findings
  cannot be generalized to real club spending.
