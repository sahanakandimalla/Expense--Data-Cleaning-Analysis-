"""Expense data cleaning and exploratory analysis."""
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

EXPECTED_CATEGORIES = {"Refreshments", "Printing", "Travel"}

def clean_data(raw: pd.DataFrame):
    required = {"transaction_id", "category", "amount"}
    missing_cols = required - set(raw.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")
    if raw.empty:
        raise ValueError("Input dataset is empty.")

    data = raw.copy()
    original_rows = len(data)
    missing_before = int(data["amount"].isna().sum())

    # Convert text-formatted amounts to numbers; invalid strings become NaN.
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce")
    missing_after_conversion = int(data["amount"].isna().sum())

    # A repeated transaction ID is treated as a duplicate import.
    duplicate_mask = data.duplicated(subset=["transaction_id"], keep="first")
    duplicate_ids = data.loc[duplicate_mask, "transaction_id"].astype(str).tolist()
    data = data.loc[~duplicate_mask].copy()

    if data["amount"].notna().sum() == 0:
        raise ValueError("All amounts are missing or non-numeric; cannot calculate totals.")

    # Classroom policy: median imputation. This is an estimate, not verified accounting data.
    median_amount = float(np.nanmedian(data["amount"].to_numpy(dtype=float)))
    imputed_count = int(data["amount"].isna().sum())
    data["amount"] = data["amount"].fillna(median_amount)

    if (data["amount"] < 0).any():
        raise ValueError("Negative amounts found; review before summarizing.")
    if data["category"].isna().any() or (data["category"].astype(str).str.strip() == "").any():
        raise ValueError("Missing or blank category found.")

    unexpected = sorted(set(data["category"].astype(str)) - EXPECTED_CATEGORIES)
    audit = {
        "original_rows": original_rows,
        "clean_rows": len(data),
        "missing_amounts_before": missing_before,
        "missing_amounts_after_numeric_conversion": missing_after_conversion,
        "duplicate_rows_removed": len(duplicate_ids),
        "duplicate_transaction_ids_removed": duplicate_ids,
        "imputed_amount_count": imputed_count,
        "median_imputation_amount": median_amount,
        "unexpected_categories": unexpected,
    }
    return data, audit

def analyze(raw_path: Path, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(raw_path)
    clean, audit = clean_data(raw)
    clean.to_csv(output_dir / "clean.csv", index=False)

    totals = clean.groupby("category", as_index=False)["amount"].sum()
    totals = totals.sort_values("category")
    totals.to_csv(output_dir / "category_totals.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(totals["category"], totals["amount"])
    ax.set_title("College Club Expenses by Category")
    ax.set_xlabel("Expense category")
    ax.set_ylabel("Total expense (fictional INR)")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "category_totals.png", dpi=160)
    plt.close(fig)

    audit["category_totals_inr"] = {
        row["category"]: round(float(row["amount"]), 2)
        for _, row in totals.iterrows()
    }
    with open(output_dir / "run_summary.json", "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)
    return clean, totals, audit

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/expenses.csv")
    parser.add_argument("--output-dir", default="outputs")
    args = parser.parse_args()
    clean, totals, audit = analyze(Path(args.input), Path(args.output_dir))
    print(f"Rows: {audit['original_rows']} raw -> {audit['clean_rows']} clean")
    print(f"Duplicate rows removed: {audit['duplicate_rows_removed']}")
    print(f"Missing values imputed: {audit['imputed_amount_count']} "
          f"(median INR {audit['median_imputation_amount']:.2f})")
    print("\\nCategory totals (INR):")
    print(totals.to_string(index=False))
    if audit["unexpected_categories"]:
        print("Review unexpected categories:", audit["unexpected_categories"])

if __name__ == "__main__":
    main()
