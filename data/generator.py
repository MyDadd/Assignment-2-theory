"""
Synthetic transaction stream generator.

Produces a realistic mix of legitimate and fraudulent transactions
for testing and demonstration purposes.

Fraud patterns simulated:
  1. Card testing  — many small rapid transactions
  2. Account takeover — geo mismatch + auth failure + high amount
  3. CNP fraud     — card-not-present, high value, unusual merchant
  4. Velocity burst — many transactions in 60 minutes
"""

import random
import uuid
from datetime import datetime
from environment.transaction import Transaction

MERCHANT_CATEGORIES = [
    "grocery", "electronics", "travel", "dining",
    "fuel", "clothing", "healthcare", "entertainment"
]

COUNTRIES = ["PK", "US", "UK", "DE", "AE", "IN", "CN", "NG"]


def _random_id(prefix=""):
    return prefix + str(uuid.uuid4())[:6].upper()


def generate_legitimate(cardholder_id: str = None) -> Transaction:
    """Generates a single transaction that matches normal cardholder behaviour."""
    cid = cardholder_id or _random_id("CH")
    typical_cats = random.sample(MERCHANT_CATEGORIES, k=3)
    avg_amount = random.uniform(20, 200)
    home_country = random.choice(COUNTRIES)

    return Transaction(
        transaction_id         = _random_id("TXN"),
        amount                 = round(random.uniform(avg_amount * 0.5, avg_amount * 1.8), 2),
        currency               = "USD",
        merchant_id            = _random_id("MRC"),
        merchant_category      = random.choice(typical_cats),      # stays in known cats
        payment_channel        = random.choice(["card_present", "mobile_wallet"]),
        timestamp              = datetime.now(),
        cardholder_id          = cid,
        avg_transaction_amount = avg_amount,
        typical_merchant_categories = typical_cats,
        home_country           = home_country,
        device_id              = _random_id("DEV"),
        ip_country             = home_country,                      # matches home
        is_vpn                 = False,
        time_since_last_login_min = random.uniform(5, 1440),
        txn_count_last_1_min   = random.randint(0, 1),
        txn_count_last_5_min   = random.randint(0, 2),
        txn_count_last_60_min  = random.randint(1, 6),
        otp_verified           = True,
        biometric_passed       = True,
        is_fraud               = False,
    )


def generate_card_testing(cardholder_id: str = None) -> Transaction:
    """
    Card testing attack: rapid small transactions to verify card is active
    before attempting a large fraudulent charge.
    """
    cid = cardholder_id or _random_id("CH")
    avg_amount = random.uniform(20, 200)
    home_country = random.choice(COUNTRIES)
    attacker_country = random.choice([c for c in COUNTRIES if c != home_country])

    return Transaction(
        transaction_id         = _random_id("TXN"),
        amount                 = round(random.uniform(1, 15), 2),  # small test charge
        currency               = "USD",
        merchant_id            = _random_id("MRC"),
        merchant_category      = "electronics",
        payment_channel        = "card_not_present",
        timestamp              = datetime.now(),
        cardholder_id          = cid,
        avg_transaction_amount = avg_amount,
        typical_merchant_categories = ["grocery", "dining", "fuel"],
        home_country           = home_country,
        device_id              = _random_id("DEV"),
        ip_country             = attacker_country,
        is_vpn                 = random.choice([True, True, False]),
        time_since_last_login_min = random.uniform(0.1, 2),
        txn_count_last_1_min   = random.randint(3, 8),             # velocity spike
        txn_count_last_5_min   = random.randint(6, 15),
        txn_count_last_60_min  = random.randint(10, 30),
        otp_verified           = False,
        biometric_passed       = False,
        is_fraud               = True,
    )


def generate_account_takeover(cardholder_id: str = None) -> Transaction:
    """
    Account takeover: attacker has stolen credentials and logs in from
    a foreign IP, then attempts a high-value purchase.
    """
    cid = cardholder_id or _random_id("CH")
    avg_amount = random.uniform(30, 150)
    home_country = "PK"
    attacker_country = random.choice(["NG", "CN", "RU"])

    return Transaction(
        transaction_id         = _random_id("TXN"),
        amount                 = round(random.uniform(800, 3000), 2),  # large charge
        currency               = "USD",
        merchant_id            = _random_id("MRC"),
        merchant_category      = "electronics",
        payment_channel        = "card_not_present",
        timestamp              = datetime.now(),
        cardholder_id          = cid,
        avg_transaction_amount = avg_amount,
        typical_merchant_categories = ["grocery", "dining", "healthcare"],
        home_country           = home_country,
        device_id              = _random_id("DEV"),
        ip_country             = attacker_country,                  # foreign IP
        is_vpn                 = True,
        time_since_last_login_min = random.uniform(0.5, 3),
        txn_count_last_1_min   = random.randint(0, 1),
        txn_count_last_5_min   = random.randint(1, 3),
        txn_count_last_60_min  = random.randint(2, 6),
        otp_verified           = False,                             # auth failed
        biometric_passed       = False,
        is_fraud               = True,
    )


def generate_cnp_fraud(cardholder_id: str = None) -> Transaction:
    """
    Card-not-present fraud: stolen card used for an online purchase
    in an unusual merchant category the real cardholder never uses.
    """
    cid = cardholder_id or _random_id("CH")
    avg_amount = random.uniform(20, 100)
    home_country = random.choice(COUNTRIES)

    return Transaction(
        transaction_id         = _random_id("TXN"),
        amount                 = round(random.uniform(300, 1200), 2),
        currency               = "USD",
        merchant_id            = _random_id("MRC"),
        merchant_category      = "travel",                          # outside normal cats
        payment_channel        = "card_not_present",
        timestamp              = datetime.now(),
        cardholder_id          = cid,
        avg_transaction_amount = avg_amount,
        typical_merchant_categories = ["grocery", "fuel", "dining"],
        home_country           = home_country,
        device_id              = _random_id("DEV"),
        ip_country             = home_country,
        is_vpn                 = False,
        time_since_last_login_min = random.uniform(10, 200),
        txn_count_last_1_min   = 0,
        txn_count_last_5_min   = random.randint(0, 2),
        txn_count_last_60_min  = random.randint(1, 4),
        otp_verified           = random.choice([True, False]),
        biometric_passed       = random.choice([True, False]),
        is_fraud               = True,
    )


FRAUD_GENERATORS = [
    generate_card_testing,
    generate_account_takeover,
    generate_cnp_fraud,
]


def generate_stream(total: int = 50, fraud_ratio: float = 0.25) -> list[Transaction]:
    """
    Generates a mixed stream of legitimate and fraudulent transactions.

    Args:
        total       : Total number of transactions to generate
        fraud_ratio : Fraction that should be fraudulent (default 25%)

    Returns:
        Shuffled list of Transaction objects
    """
    n_fraud = int(total * fraud_ratio)
    n_legit = total - n_fraud

    stream = []

    for _ in range(n_legit):
        stream.append(generate_legitimate())

    for _ in range(n_fraud):
        generator = random.choice(FRAUD_GENERATORS)
        stream.append(generator())

    random.shuffle(stream)
    return stream
