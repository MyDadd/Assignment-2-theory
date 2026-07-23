"""
Fraud Detection Agent.

PEAS mapping:
  Sensors   : perceive() reads all observable transaction fields
  Actuators : approve(), flag_for_review(), block()
  Performance: tracked externally by metrics/tracker.py

The agent evaluates every transaction through a rule engine, computes a
weighted risk score, then applies a utility function to decide between
three possible actions:
  - APPROVE    (risk_score < LOW_THRESHOLD)
  - FLAG       (LOW_THRESHOLD <= risk_score < HIGH_THRESHOLD)
  - BLOCK      (risk_score >= HIGH_THRESHOLD)
"""

import time
from environment.transaction import Transaction
from agent.rules import ALL_RULES

# Decision thresholds — tune these to shift the precision/recall trade-off
LOW_THRESHOLD  = 0.35   # Below this: approve
HIGH_THRESHOLD = 0.65   # Above this: block; between: flag for human review

# Rule weights — higher weight = this rule contributes more to the final score
RULE_WEIGHTS = {
    "amount_anomaly":       0.20,
    "velocity_check":       0.25,
    "geolocation_mismatch": 0.20,
    "auth_failure":         0.25,
    "unusual_merchant":     0.05,
    "cnp_high_value":       0.05,
}

# Utility function weights (from Task 3 of theory assignment)
# U = alpha * FraudPrevented - beta * FalseAlarmCost - gamma * Latency
ALPHA = 0.50   # Weight on fraud prevention
BETA  = 0.35   # Weight on false alarm cost
GAMMA = 0.15   # Weight on detection latency


class FraudDetectionAgent:
    def __init__(self):
        self.rules = ALL_RULES
        self.decision_count = 0

    # ------------------------------------------------------------------
    # Sensors — perceive the transaction
    # ------------------------------------------------------------------

    def perceive(self, txn: Transaction) -> dict:
        """
        Extracts all observable features from the transaction.
        Returns a structured percept dictionary.
        This represents everything the agent can sense about a single event.
        """
        return {
            "transaction_id":         txn.transaction_id,
            "amount":                 txn.amount,
            "avg_historical_amount":  txn.avg_transaction_amount,
            "payment_channel":        txn.payment_channel,
            "merchant_category":      txn.merchant_category,
            "typical_categories":     txn.typical_merchant_categories,
            "ip_country":             txn.ip_country,
            "home_country":           txn.home_country,
            "is_vpn":                 txn.is_vpn,
            "txn_count_1min":         txn.txn_count_last_1_min,
            "txn_count_5min":         txn.txn_count_last_5_min,
            "txn_count_60min":        txn.txn_count_last_60_min,
            "otp_verified":           txn.otp_verified,
            "biometric_passed":       txn.biometric_passed,
            "time_since_last_login":  txn.time_since_last_login_min,
        }

    # ------------------------------------------------------------------
    # Rule engine — compute weighted risk score
    # ------------------------------------------------------------------

    def compute_risk_score(self, txn: Transaction) -> tuple[float, dict]:
        """
        Runs all detection rules and computes a single weighted risk score.

        Each rule returns a raw score (0.0–1.0) and a label.
        The final score is the weighted sum of all rule contributions,
        clamped to [0.0, 1.0].

        Returns:
            (risk_score, rule_breakdown) where rule_breakdown shows
            each rule's individual contribution for explainability.
        """
        breakdown = {}
        weighted_sum = 0.0
        total_weight = sum(RULE_WEIGHTS.values())

        for rule_fn in self.rules:
            raw_score, rule_name = rule_fn(txn)
            weight = RULE_WEIGHTS.get(rule_name, 0.0)
            contribution = raw_score * weight
            breakdown[rule_name] = {
                "raw_score":    round(raw_score, 3),
                "weight":       weight,
                "contribution": round(contribution, 3),
            }
            weighted_sum += contribution

        # Normalize by total weight so score stays in [0, 1]
        risk_score = min(weighted_sum / total_weight, 1.0)
        return round(risk_score, 4), breakdown

    # ------------------------------------------------------------------
    # Actuators — make and execute a decision
    # ------------------------------------------------------------------

    def approve(self, txn: Transaction) -> dict:
        return {"action": "APPROVE", "transaction_id": txn.transaction_id}

    def flag_for_review(self, txn: Transaction) -> dict:
        return {"action": "FLAG", "transaction_id": txn.transaction_id}

    def block(self, txn: Transaction) -> dict:
        return {"action": "BLOCK", "transaction_id": txn.transaction_id}

    # ------------------------------------------------------------------
    # Utility function (from Task 3.2)
    # ------------------------------------------------------------------

    def utility(self, risk_score: float, latency_ms: float) -> float:
        """
        U = alpha * FraudPrevented - beta * FalseAlarmCost - gamma * Latency

        FraudPrevented is approximated as risk_score (higher risk = more
        value in blocking). FalseAlarmCost is approximated as (1 - risk_score)
        weighted by how aggressively we blocked. Latency is normalized to [0,1]
        by assuming a 10ms SLA ceiling.
        """
        fraud_prevented  = risk_score
        false_alarm_cost = (1.0 - risk_score) * (1.0 if risk_score >= HIGH_THRESHOLD else 0.0)
        latency_norm     = min(latency_ms / 10.0, 1.0)

        return round(
            ALPHA * fraud_prevented
            - BETA  * false_alarm_cost
            - GAMMA * latency_norm,
            4
        )

    # ------------------------------------------------------------------
    # Main decision loop — one transaction at a time
    # ------------------------------------------------------------------

    def evaluate(self, txn: Transaction) -> dict:
        """
        Full agent cycle for a single transaction:
          1. Perceive
          2. Compute risk score via rule engine
          3. Apply threshold to select actuator
          4. Record utility
          5. Return full decision record

        This is the method called for every transaction in the stream.
        """
        t_start = time.perf_counter()

        percept    = self.perceive(txn)
        risk_score, breakdown = self.compute_risk_score(txn)

        t_end      = time.perf_counter()
        latency_ms = (t_end - t_start) * 1000

        # Select actuator based on risk score thresholds
        if risk_score >= HIGH_THRESHOLD:
            decision = self.block(txn)
        elif risk_score >= LOW_THRESHOLD:
            decision = self.flag_for_review(txn)
        else:
            decision = self.approve(txn)

        u = self.utility(risk_score, latency_ms)
        self.decision_count += 1

        return {
            "transaction_id": txn.transaction_id,
            "amount":         txn.amount,
            "risk_score":     risk_score,
            "action":         decision["action"],
            "latency_ms":     round(latency_ms, 4),
            "utility":        u,
            "rule_breakdown": breakdown,
            "ground_truth":   txn.is_fraud,   # used only in metrics
        }
