"""
Performance metrics tracker.

Maps directly to the PEAS performance measures:
  1. Packages sorted correctly per run
  2. Average steps per delivery
  3. False placement rate
  4. Total simulation time (ms)
"""

import time


class Tracker:
    def __init__(self):
        self.deliveries = []
        self.start_time = time.time()

    def record(self, result: dict):
        """Records the outcome of a single delivery."""
        self.deliveries.append(result)

    def report(self):
        """Prints a formatted performance report to the terminal."""
        total = len(self.deliveries)
        if total == 0:
            print("No deliveries recorded.")
            return

        correct = sum(1 for d in self.deliveries if d["correct"])
        false_placements = total - correct
        false_placement_rate = (false_placements / total) * 100
        avg_steps = sum(d["steps_this_delivery"] for d in self.deliveries) / total
        elapsed_ms = (time.time() - self.start_time) * 1000

        print("\n" + "=" * 50)
        print("       WAREHOUSE ROBOT — PERFORMANCE REPORT")
        print("=" * 50)
        print(f"  Total packages processed : {total}")
        print(f"  Correctly sorted         : {correct}")
        print(f"  False placements         : {false_placements}")
        print(f"  False placement rate     : {false_placement_rate:.1f}%")
        print(f"  Avg steps per delivery   : {avg_steps:.1f}")
        print(f"  Total simulation time    : {elapsed_ms:.1f} ms")
        print("=" * 50)

        print("\n  Delivery Log:")
        print(f"  {'#':<4} {'Label':<8} {'Destination':<14} {'Arrived At':<14} {'Result'}")
        print(f"  {'-'*4} {'-'*8} {'-'*14} {'-'*14} {'-'*10}")
        for i, d in enumerate(self.deliveries, 1):
            status = "OK" if d["correct"] else "WRONG BIN"
            print(f"  {i:<4} {d['label']:<8} {str(d['destination']):<14} {str(d['arrived_at']):<14} {status}")
        print()
