"""
Detection rules for the fraud agent.

Each rule takes a Transaction and returns a risk contribution score (0.0 to 1.0).
A score of 0.0 means no suspicion from this rule.
A score of 1.0 means maximum suspicion from this rule.

Rules are kept modular so they can be individually tuned, enabled, or disabled
without touching the core agent logic.
"""

from environment.transaction import Transaction


def rule_amount_anomaly(txn: Transaction) -> tuple[float, str]:
    """
    Flags transactions significantly above the cardholder's historical average.
    A legitimate purchase 10x above average is rare but not impossible.
    A fraudster testing a stolen card often makes large one-off charges.
    """
    if txn.avg_transaction_amount == 0:
        return 0.0, "amount_anomaly"

    ratio = txn.amount / txn.avg_transaction_amount

    if ratio >= 10:
        return 1.0, "amount_anomaly"
    elif ratio >= 5:
        return 0.75, "amount_anomaly"
    elif ratio >= 3:
        return 0.45, "amount_anomaly"
    elif ratio >= 2:
        return 0.20, "amount_anomaly"
    else:
        return 0.0, "amount_anomaly"


def rule_velocity_check(txn: Transaction) -> tuple[float, str]:
    """
    Multiple transactions in a short time window is a strong fraud signal.
    Card-testing attacks typically fire many small transactions in quick
    succession to verify which card numbers are active before a big charge.
    """
    if txn.txn_count_last_1_min >= 3:
        return 1.0, "velocity_check"
    elif txn.txn_count_last_5_min >= 5:
        return 0.85, "velocity_check"
    elif txn.txn_count_last_60_min >= 15:
        return 0.50, "velocity_check"
    elif txn.txn_count_last_5_min >= 3:
        return 0.35, "velocity_check"
    else:
        return 0.0, "velocity_check"


def rule_geolocation_mismatch(txn: Transaction) -> tuple[float, str]:
    """
    A transaction where the IP geolocation country differs from the
    cardholder's home country is a classic account takeover signal.
    Combined with VPN usage, the suspicion is significantly higher.
    """
    country_mismatch = txn.ip_country != txn.home_country

    if country_mismatch and txn.is_vpn:
        return 0.90, "geolocation_mismatch"
    elif country_mismatch:
        return 0.55, "geolocation_mismatch"
    elif txn.is_vpn:
        return 0.25, "geolocation_mismatch"
    else:
        return 0.0, "geolocation_mismatch"


def rule_auth_failure(txn: Transaction) -> tuple[float, str]:
    """
    Failed authentication signals are strong indicators of unauthorized access.
    A fraudster with a stolen card number typically cannot pass OTP or biometric
    checks tied to the real cardholder's registered device or phone number.
    """
    if not txn.otp_verified and not txn.biometric_passed:
        return 0.95, "auth_failure"
    elif not txn.otp_verified:
        return 0.60, "auth_failure"
    elif not txn.biometric_passed:
        return 0.35, "auth_failure"
    else:
        return 0.0, "auth_failure"


def rule_unusual_merchant_category(txn: Transaction) -> tuple[float, str]:
    """
    Transactions in merchant categories the cardholder has never used before
    are mildly suspicious, especially combined with other signals.
    A cardholder who has only ever bought groceries suddenly purchasing
    high-end electronics is worth noting.
    """
    if txn.merchant_category not in txn.typical_merchant_categories:
        return 0.30, "unusual_merchant"
    else:
        return 0.0, "unusual_merchant"


def rule_card_not_present_high_value(txn: Transaction) -> tuple[float, str]:
    """
    High-value card-not-present transactions (online/e-commerce) carry
    elevated risk because the physical card is never verified.
    """
    if txn.payment_channel == "card_not_present" and txn.amount >= 500:
        return 0.40, "cnp_high_value"
    elif txn.payment_channel == "card_not_present" and txn.amount >= 200:
        return 0.20, "cnp_high_value"
    else:
        return 0.0, "cnp_high_value"


# Registry of all active rules — order does not matter, all are evaluated
ALL_RULES = [
    rule_amount_anomaly,
    rule_velocity_check,
    rule_geolocation_mismatch,
    rule_auth_failure,
    rule_unusual_merchant_category,
    rule_card_not_present_high_value,
]
