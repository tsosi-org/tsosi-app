import pandas as pd

from tsosi.data.preparation.scipost import payment_splits
from tsosi.data.preparation.scipost.payment_splits import apply_payment_splits


def payment(subsidy_id, payment_date, amount, invoice_date=None):
    return {
        "subsidy_id": subsidy_id,
        "payment_date": payment_date,
        "invoice_date": invoice_date,
        "amount": amount,
        "subsidy_date_from": "2018-12-01",
        "subsidy_date_until": "2023-12-31",
    }


def test_payment_split_by_year(monkeypatch):
    monkeypatch.setattr(
        payment_splits,
        "PAYMENT_SPLITS",
        {(22, "2018-12-24", 300): {2018: 100, 2020: 200}},
    )
    data = pd.DataFrame(
        [
            payment(22, "2018-12-24", 300.0, invoice_date="2018-12-17"),
            payment(22, "2019-09-05", 100.0),
        ]
    )
    result = apply_payment_splits(data)

    assert result["amount"].tolist() == [100, 200, 100.0]
    first, second, other = result.to_dict(orient="records")
    # The year of the payment keeps its dates
    assert first["payment_date"] == "2018-12-24"
    assert first["invoice_date"] == "2018-12-17"
    assert (first["subsidy_date_from"], first["subsidy_date_until"]) == (
        "2018-01-01",
        "2018-12-31",
    )
    assert pd.isna(second["payment_date"])
    assert pd.isna(second["invoice_date"])
    assert (second["subsidy_date_from"], second["subsidy_date_until"]) == (
        "2020-01-01",
        "2020-12-31",
    )
    assert "split by year" in second["split_from"]
    # Other payments are unchanged
    assert other["payment_date"] == "2019-09-05"
    assert other["subsidy_date_from"] == "2018-12-01"


def test_payment_not_split_when_amounts_differ(monkeypatch):
    monkeypatch.setattr(
        payment_splits,
        "PAYMENT_SPLITS",
        {(22, "2018-12-24", 300): {2018: 100, 2020: 100}},
    )
    data = pd.DataFrame([payment(22, "2018-12-24", 300.0)])
    result = apply_payment_splits(data)

    assert result["amount"].tolist() == [300.0]
    assert result["subsidy_date_from"].tolist() == ["2018-12-01"]
