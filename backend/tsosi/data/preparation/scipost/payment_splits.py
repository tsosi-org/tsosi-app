"""
SciPost payments split into one transfer per year, to match the supporter's
own yearly data, e.g. a multi-year agreement paid at once that the supporter
declares as yearly costs.

Key: (subsidy ID, payment date, amount), stable across the API refreshes.
Value: the amount of each year. Their sum must equal the payment amount, else
the payment is left whole (e.g. corrected by SciPost).

The transfer of a year keeps the payment's invoice and payment dates if
they're in that year; its contract is that year.
"""

import logging

import pandas as pd

logger = logging.getLogger(__name__)

PAYMENT_SPLITS: dict[tuple[int, str, float], dict[int, float]] = {
    # FWF, "Five-year agreement, central to the Austrian consortium"
    # (2018-12 to 2023-12): FWF declares 6,750 EUR per year from 2018 to
    # 2023, and the payment of 2019-09-05 matches its 2019 cost.
    (22, "2018-12-24", 33750): {
        2018: 6750,
        2020: 6750,
        2021: 6750,
        2022: 6750,
        2023: 6750,
    },
}


def apply_payment_splits(data: pd.DataFrame) -> pd.DataFrame:
    """
    Split the payments of `PAYMENT_SPLITS` into one row per year.
    """
    rows = []
    for _, row in data.iterrows():
        key = (row["subsidy_id"], row["payment_date"], row["amount"])
        split = PAYMENT_SPLITS.get(key)  # type: ignore
        if split is None:
            rows.append(row)
            continue
        if sum(split.values()) != row["amount"]:
            logger.warning(
                f"SciPost payment {key} not split: the yearly amounts don't "
                "add up to its amount."
            )
            rows.append(row)
            continue
        for year, amount in split.items():
            part = row.copy()
            part["amount"] = amount
            part["subsidy_date_from"] = f"{year}-01-01"
            part["subsidy_date_until"] = f"{year}-12-31"
            for field in ["invoice_date", "payment_date"]:
                if not str(row[field]).startswith(str(year)):
                    part[field] = None
            part["split_from"] = (
                f"Payment of {row['amount']} EUR on {row['payment_date']}, "
                f"split by year"
            )
            rows.append(part)
    return pd.DataFrame(rows).reset_index(drop=True)
