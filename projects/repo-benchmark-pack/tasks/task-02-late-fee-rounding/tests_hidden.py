from ledgerlite.fees import late_fee_cents


def test_half_cent_rounds_up():
    assert late_fee_cents(1500, 1) == 23


def test_half_cent_rounds_up_larger():
    assert late_fee_cents(3500, 1) == 53


def test_half_cent_multi_month():
    assert late_fee_cents(2500, 3) == 113
