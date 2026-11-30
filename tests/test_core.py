import pytest

from normalizer import normalize, normalize_row

GOOD = {"trade_id": "T-001", "side": "b", "isin": "zz0000000018", "quantity": "1,000",
        "price": "101.5", "currency": "usd", "settle_date": "12/03/2026"}


def test_normalizes_a_good_row():
    assert normalize_row(GOOD) == {
        "trade_id": "T-001", "side": "BUY", "isin": "ZZ0000000018", "quantity": 1000,
        "price": "101.5000", "currency": "USD", "settle_date": "2026-12-03"}


@pytest.mark.parametrize("field,value", [
    ("side", "hold"), ("isin", "BAD"), ("currency", "US"),
    ("quantity", "ten"), ("settle_date", "3rd Dec")])
def test_rejects_bad_values(field, value):
    with pytest.raises(ValueError):
        normalize_row({**GOOD, field: value})


def test_collects_errors_without_stopping():
    result = normalize([
        "trade_id,side,isin,quantity,price,currency,settle_date",
        "T-001,b,ZZ0000000018,100,10,usd,2026-12-01",
        "T-002,x,ZZ0000000026,100,10,usd,2026-12-01"])
    assert len(result["trades"]) == 1
    assert result["errors"][0]["line"] == 3
