from payment_failover import PaymentEvent, decide_action


def test_high_value_payment_requires_review():
    event = PaymentEvent("p-9", "u-2", 150_000, "USD", "US", 0.2)
    assert decide_action(event) == "review"


def test_low_risk_payment_is_approved():
    event = PaymentEvent("p-10", "u-2", 2500, "USD", "US", 0.1)
    assert decide_action(event) == "approve"
