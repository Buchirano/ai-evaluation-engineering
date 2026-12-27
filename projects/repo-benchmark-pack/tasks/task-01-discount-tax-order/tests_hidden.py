from ledgerlite.pricing import total_cents


def test_discount_then_tax():
    assert total_cents(10000, "10", "10") == 9900


def test_discount_then_tax_other_rates():
    assert total_cents(25000, "20", "8") == 21600


def test_small_amounts():
    assert total_cents(999, "10", "10") == 989
