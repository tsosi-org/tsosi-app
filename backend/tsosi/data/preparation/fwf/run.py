"""
FWF (Austrian Science Fund) publishes its yearly costs for open science
infrastructures (incl. tax where applicable):
- 2015 to 2024: PDF linked on
  https://www.fwf.ac.at/en/about-us/what-we-do/open-science/open-science-infrastructures
- the current year on that page (2025)
- 2026: sent by FWF by e-mail on 2026-12-01, before publication.

The raw CSV (`_no_git/data/raw/fwf/<date>_fwf_raw.csv`) has one row per
infrastructure and year, with FWF's names.

`overrides.csv` aligns the supports already declared by their beneficiary
on its data, so that they're merged: its amount (FWF's include the tax) or
its receipt date (SciPost got the 2024 and 2025 payments in June 2025). FWF's
amount is kept in `fwf_amount`.
"""

import os
import sys
from datetime import date
from pathlib import Path

import pandas as pd

BASE_DIR = str(Path(os.getcwd()).resolve())

if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

NAME = "fwf"
RAW_FOLDER = Path(BASE_DIR) / "_no_git/data/raw" / NAME
CONFIG_FOLDER = Path(BASE_DIR) / "tsosi/data/preparation" / NAME
LOOKUP_PATH = CONFIG_FOLDER / "infrastructure_lookup.csv"
OVERRIDES_PATH = CONFIG_FOLDER / "overrides.csv"


def apply_overrides(df: pd.DataFrame) -> pd.DataFrame:
    overrides = pd.read_csv(OVERRIDES_PATH, delimiter=";", dtype=str)
    key = ["infrastructure/name", "year"]
    unknown = overrides.merge(df[key], how="left", indicator=True)
    unknown = unknown[unknown["_merge"] == "left_only"]
    if len(unknown):
        raise ValueError(f"Overrides without FWF data: {unknown[key]}")
    df = df.merge(overrides, how="left", on=key, suffixes=("", "_override"))
    df["fwf_amount"] = df["amount"]
    df["amount"] = df["amount_override"].fillna(df["amount"])
    df["comment"] = df["comment_override"].fillna(df["comment"])
    return df.drop(columns=["amount_override", "comment_override"])


def main(raw_file_name: str = "2026-12-01_fwf_raw.csv") -> None:
    df = pd.read_csv(RAW_FOLDER / raw_file_name, delimiter=";", dtype=str)
    df = df.rename(
        columns={
            "contract/date_start": "date_start",
            "contract/date_end": "date_end",
        }
    )

    lookup = pd.read_csv(LOOKUP_PATH, delimiter=";", dtype=str)
    df = df.merge(lookup, how="left", on="infrastructure/name")
    missing = df[df["recipient/name"].isna()]["infrastructure/name"].unique()
    if len(missing):
        raise ValueError(f"Infrastructures missing from the lookup: {missing}")

    df = apply_overrides(df)

    export_path = RAW_FOLDER / f"{date.today().isoformat()}_{NAME}_full.xlsx"
    df.to_excel(export_path, index=False)
    print(f"{len(df)} transfers written to {export_path}")


if __name__ == "__main__":
    main(*sys.argv[1:])
