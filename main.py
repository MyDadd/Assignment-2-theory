"""
Fraud Detection System Simulation
===================================
Entry point. Runs the detection agent over a synthetic transaction stream
and prints a full performance report.

Usage:
    python main.py                        # 50 transactions, 25% fraud
    python main.py --transactions 100     # custom stream size
    python main.py --fraud-ratio 0.4      # 40% fraud in stream
    python main.py --verbose              # print rule breakdown per transaction
"""

import argparse
import sys

from data.generator import generate_stream
from agent.detector import FraudDetectionAgent
from metrics.tracker import Tracker


def run(n_transactions: int, fraud_ratio: float, verbose: bool):
    print(f"\nFraud Detection System — Simulation Starting")
    print(f"Stream size   : {n_transactions} transactions")
    print(f"Fraud ratio   : {fraud_ratio:.0%}")
    print(f"Verbose mode  : {'ON' if verbose else 'OFF'}\n")

    # Generate synthetic transaction stream
    stream = generate_stream(total=n_transactions, fraud_ratio=fraud_ratio)

    # Initialise agent and tracker
    agent   = FraudDetectionAgent()
    tracker = Tracker()

    print(f"  Processing {len(stream)} transactions...\n")

    for txn in stream:
        result = agent.evaluate(txn)
        tracker.record(result)

        if verbose:
            print(f"  [{result['action']:<8}] {txn.transaction_id}  "
                  f"${txn.amount:>8.2f}  "
                  f"risk={result['risk_score']:.4f}  "
                  f"truth={'FRAUD' if txn.is_fraud else 'LEGIT'}")
            for rule, data in result["rule_breakdown"].items():
                if data["raw_score"] > 0:
                    print(f"             ↳ {rule:<30} score={data['raw_score']:.3f}  "
                          f"weight={data['weight']}  contrib={data['contribution']:.3f}")
            print()

    # Print final performance report
    tracker.report()


def main():
    parser = argparse.ArgumentParser(description="Fraud Detection System Simulation")
    parser.add_argument("--transactions", type=int,   default=50,
                        help="Total number of transactions to process (default: 50)")
    parser.add_argument("--fraud-ratio",  type=float, default=0.25,
                        help="Fraction of transactions that are fraudulent (default: 0.25)")
    parser.add_argument("--verbose",      action="store_true",
                        help="Print rule-level breakdown for each transaction")
    args = parser.parse_args()

    if not (0.0 < args.fraud_ratio < 1.0):
        print("Error: --fraud-ratio must be between 0.0 and 1.0")
        sys.exit(1)

    try:
        run(
            n_transactions = args.transactions,
            fraud_ratio    = args.fraud_ratio,
            verbose        = args.verbose,
        )
    except KeyboardInterrupt:
        print("\nSimulation interrupted.")
        sys.exit(0)


if __name__ == "__main__":
    main()
