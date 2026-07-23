"""
Performance metrics tracker.

Maps directly to the PEAS performance measures defined in the theory assignment:
  1. Fraud Recall (True Positive Rate)
  2. False Positive Rate
  3. Mean Detection Latency (ms)
  4. F1-Score (Weighted)
  5. Monthly Financial Loss Prevented (USD)
"""

import time


class Tracker:
    def __init__(self):
        self.results = []
        self.start_time = time.time()

    def record(self, result: dict):
        """Records the outcome of a single transaction evaluation."""
        self.results.append(result)

    def _compute_metrics(self):
        """
        Computes all PEAS performance measures from recorded results.

        Decision mapping for evaluation:
          BLOCK or FLAG  = predicted positive (suspicious)
          APPROVE        = predicted negative (legitimate)
        """
        tp = fp = tn = fn = 0
        total_latency = 0.0
        financial_loss_prevented = 0.0

        for r in self.results:
            predicted_fraud = r["action"] in ("BLOCK", "FLAG")
            actual_fraud    = r["ground_truth"]
            total_latency  += r["latency_ms"]

            if predicted_fraud and actual_fraud:
                tp += 1
                financial_loss_prevented += r["amount"]
            elif predicted_fraud and not actual_fraud:
                fp += 1
            elif not predicted_fraud and not actual_fraud:
                tn += 1
            else:
                fn += 1  # missed fraud

        total = len(self.results)
        recall      = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        precision   = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        fpr         = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        f1          = (2 * precision * recall / (precision + recall)
                       if (precision + recall) > 0 else 0.0)
        avg_latency = total_latency / total if total > 0 else 0.0
        elapsed_ms  = (time.time() - self.start_time) * 1000

        return {
            "total":                    total,
            "true_positives":           tp,
            "false_positives":          fp,
            "true_negatives":           tn,
            "false_negatives":          fn,
            "fraud_recall":             round(recall, 4),
            "precision":                round(precision, 4),
            "false_positive_rate":      round(fpr, 4),
            "f1_score_weighted":        round(f1, 4),
            "avg_latency_ms":           round(avg_latency, 4),
            "financial_loss_prevented": round(financial_loss_prevented, 2),
            "total_elapsed_ms":         round(elapsed_ms, 2),
        }

    def report(self):
        """Prints a formatted performance report to the terminal."""
        m = self._compute_metrics()

        print("\n" + "=" * 58)
        print("     FRAUD DETECTION AGENT — PERFORMANCE REPORT")
        print("=" * 58)
        print(f"  Total transactions processed : {m['total']}")
        print(f"  True Positives  (caught)     : {m['true_positives']}")
        print(f"  False Positives (wrong block) : {m['false_positives']}")
        print(f"  True Negatives  (correct pass): {m['true_negatives']}")
        print(f"  False Negatives (missed fraud): {m['false_negatives']}")
        print("-" * 58)
        print(f"  Fraud Recall (TPR)           : {m['fraud_recall']:.2%}")
        print(f"  Precision                    : {m['precision']:.2%}")
        print(f"  False Positive Rate          : {m['false_positive_rate']:.2%}")
        print(f"  F1-Score (Weighted)          : {m['f1_score_weighted']:.4f}")
        print(f"  Avg Detection Latency        : {m['avg_latency_ms']:.4f} ms")
        print(f"  Financial Loss Prevented     : ${m['financial_loss_prevented']:,.2f}")
        print(f"  Total Simulation Time        : {m['total_elapsed_ms']:.2f} ms")
        print("=" * 58)

        print("\n  Transaction Decision Log:")
        header = f"  {'ID':<10} {'Amount':>9}  {'Risk':>6}  {'Action':<8}  {'Truth':<8}  {'Latency'}"
        print(header)
        print("  " + "-" * 58)

        for r in self.results:
            truth  = "FRAUD" if r["ground_truth"] else "LEGIT"
            marker = " ✗" if (r["action"] in ("BLOCK","FLAG")) != r["ground_truth"] else ""
            print(
                f"  {r['transaction_id']:<10} "
                f"${r['amount']:>8.2f}  "
                f"{r['risk_score']:>6.4f}  "
                f"{r['action']:<8}  "
                f"{truth:<8}  "
                f"{r['latency_ms']:.4f}ms"
                f"{marker}"
            )

        print()
        incorrect = [r for r in self.results
                     if (r["action"] in ("BLOCK","FLAG")) != r["ground_truth"]]
        if incorrect:
            print(f"  ✗ = incorrect decision ({len(incorrect)} total)\n")
