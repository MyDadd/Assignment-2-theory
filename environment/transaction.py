"""
Transaction entity — the core percept the fraud detection agent receives.

Each transaction represents a single payment event with all observable
metadata the agent can sense at decision time.
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Transaction:
    # Core payment fields
    transaction_id: str
    amount: float                  # Transaction amount in USD
    currency: str                  # e.g. "USD", "GBP", "PKR"
    merchant_id: str               # Unique merchant identifier
    merchant_category: str         # e.g. "electronics", "grocery", "travel"
    payment_channel: str           # "card_present", "card_not_present", "mobile_wallet"
    timestamp: datetime

    # Cardholder behavioral profile (built from history)
    cardholder_id: str
    avg_transaction_amount: float  # Cardholder's historical average
    typical_merchant_categories: list
    home_country: str

    # Device and network signals
    device_id: str
    ip_country: str                # Country derived from IP geolocation
    is_vpn: bool                   # VPN/proxy detected
    time_since_last_login_min: float  # Minutes since last authentication

    # Velocity signals (pre-computed from recent history)
    txn_count_last_1_min: int      # Transactions on this card in last 1 minute
    txn_count_last_5_min: int      # Transactions on this card in last 5 minutes
    txn_count_last_60_min: int     # Transactions on this card in last 60 minutes

    # Authentication signals
    otp_verified: bool
    biometric_passed: bool

    # Ground truth label — only used for metrics evaluation, never seen by agent
    is_fraud: bool = False

    def __post_init__(self):
        if not self.transaction_id:
            self.transaction_id = str(uuid.uuid4())[:8]

    def __repr__(self):
        return (
            f"Transaction(id={self.transaction_id}, amount=${self.amount:.2f}, "
            f"channel={self.payment_channel}, fraud={self.is_fraud})"
        )
