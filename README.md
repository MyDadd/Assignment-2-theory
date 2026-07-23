# Fraud Detection System

**Course:** Introduction to Artificial Intelligence  
**Option:** G — Fraud Detection System for Digital Payments and Banking Transactions  
**Lab Track:** Option B (Assigned Application)

A rule-based fraud detection agent that evaluates synthetic payment transactions in real time. Every transaction is passed through a six-rule detection engine, scored using a weighted risk function, and classified as APPROVE, FLAG FOR REVIEW, or BLOCK. Performance is measured against ground truth labels using all five PEAS metrics defined in the theory assignment.

---

## Running the Simulation

```bash
# No external dependencies — runs on Python 3.10+ standard library

# Default run: 50 transactions, 25% fraud
python main.py

# Custom stream size and fraud ratio
python main.py --transactions 100 --fraud-ratio 0.4

# Verbose mode: shows rule-level breakdown per transaction
python main.py --transactions 20 --fraud-ratio 0.5 --verbose
```

---

## Project Structure

```
fraud-detection-system/
├── main.py                  ← Entry point, runs detection over transaction stream
├── requirements.txt
├── environment/
│   └── transaction.py       ← Transaction dataclass (all observable fields)
├── agent/
│   ├── detector.py          ← Fraud detection agent: perceive → score → decide
│   └── rules.py             ← Six individual detection rules (velocity, geo, auth, etc.)
├── data/
│   └── generator.py         ← Synthetic transaction stream (legit + 3 fraud patterns)
└── metrics/
    └── tracker.py           ← Performance report: recall, FPR, F1, latency, loss prevented
```

---

## Task 1: PEAS Specification

### System Overview

The agent under analysis is an automated **Fraud Detection System** embedded within a digital payment infrastructure. It evaluates every incoming transaction in real time and decides whether to approve, flag for manual review, or block it — all within milliseconds and without disrupting the payment flow for legitimate users.

---

### Performance Measures

1. **Fraud Recall (True Positive Rate):** The fraction of genuinely fraudulent transactions the system correctly identifies. Every missed fraud event translates directly to financial loss for the institution or the cardholder.
2. **False Positive Rate:** The fraction of legitimate transactions incorrectly declined. High false positives damage customer trust, increase support overhead, and drive churn.
3. **Mean Detection Latency (ms):** The average time between a transaction being initiated and a decision being issued. Real-time payment rails enforce strict sub-second SLAs that the agent cannot violate.
4. **F1-Score (Weighted):** The harmonic mean of precision and recall, weighted to reflect the cost asymmetry between undetected fraud and unnecessary declines.
5. **Monthly Financial Loss Prevented (USD):** The total dollar value of fraudulent transactions successfully blocked, used as a top-level business performance indicator.

---

### Environment

The agent operates within **live digital payment networks** — covering card-present transactions at POS terminals, card-not-present e-commerce payments, mobile wallet transfers, and wire transactions. It serves multiple currencies, time zones, merchant categories, and device types simultaneously, processing millions of transactions per hour as a continuous real-time data stream. The environment is adversarial by nature: fraudsters actively study detection patterns and modify their behavior to evade them.

---

### Actuators

- **Transaction Approval/Denial Engine:** Issues a real-time pass or block decision to the payment gateway before the transaction settles.
- **Risk Score Broadcaster:** Transmits a numerical risk score to downstream systems such as card issuers and merchant risk platforms for their own downstream logic.
- **Fraud Analyst Alert Dispatcher:** Routes high-uncertainty cases (FLAG decisions) to a human review queue rather than making an autonomous block decision.
- **Account Temporary Freeze Module:** Suspends account access when behavioral patterns strongly indicate account takeover or credential compromise.
- **Customer Notification System:** Sends real-time SMS or email alerts to the cardholder for flagged transactions, enabling rapid self-verification.

---

### Sensors

- **Real-Time Transaction Stream:** Captures transaction amount, merchant ID, merchant category code, timestamp, currency, and payment channel for every event.
- **Cardholder Behavioral Profile:** Historical spending patterns, typical merchant categories, average transaction frequency, and known home and office geolocation anchors built from prior activity.
- **Device Fingerprint Data:** Device ID, operating system version, application or browser signature, IP address, and derived geolocation coordinates.
- **Network Metadata Signals:** IP reputation scores, VPN and proxy detection flags, and elapsed time since the last successful authentication on that account.
- **Velocity Signals:** Count of transactions in the last 1, 5, and 60 minutes originating from the same card, device, or IP address.
- **Authentication Event Signals:** OTP delivery and verification outcomes, biometric check results, and 3D Secure challenge responses.

---

## Task 2: Environment Classification

| Dimension | Classification | Justification |
|---|---|---|
| Fully Observable vs. Partially Observable | **Partially Observable** | The agent observes transaction metadata and behavioral signals, but the cardholder's true intent, device compromise status, and attacker strategy are entirely hidden from it. |
| Single-agent vs. Multi-agent | **Multi-agent** | Fraudsters act as adversarial agents who continuously adapt to evade detection, while card issuers, merchant risk engines, and customer verification services all operate as independent agents within the same environment. |
| Deterministic vs. Stochastic | **Stochastic** | Identical transaction features can belong to either a legitimate purchase or a stolen card being tested; observable inputs alone cannot determine the outcome with certainty. |
| Episodic vs. Sequential | **Sequential** | Each transaction must be assessed in the context of prior ones on the same account — a $1 probe charge followed immediately by a $4,000 purchase is far more suspicious than either event in isolation. |
| Static vs. Dynamic | **Dynamic** | Fraud patterns and attack vectors evolve continuously and independently of the agent's decisions; new attack types such as synthetic identity fraud emerge in production without warning. |
| Discrete vs. Continuous | **Continuous** | Risk scores, transaction amounts, velocity counts, and behavioral distance metrics are all real-valued — there are no natural discrete thresholds that cleanly separate fraud from legitimate activity. |

---

## Task 3: Critical Analysis

### 3.1 — Greatest Technical Challenge

The most punishing dimension for an engineer building this system is the **adversarial multi-agent nature** of the environment. Most machine learning deployment problems deal with passive distribution shift — the world changes on its own and the model needs to keep up. Fraud detection is structurally different: the attacker actively studies the detection system and modifies behavior in direct response to what it learns.

When the model learns to flag transactions above a certain amount from new devices, attackers begin making smaller test charges first. When geographic anomalies are penalized, attackers route transactions through local IP proxies. This feedback loop means no static trained model can remain effective for long. The technical implication is significant — the system needs continuous retraining pipelines, concept drift detectors, adversarial training strategies, and live production monitoring, all running in parallel. No other dimension in this classification forces that level of ongoing architectural complexity at inference time.

### 3.2 — Utility Function and Trade-off Analysis

The central engineering trade-off in fraud detection is between **security and customer experience**. A system tuned for maximum recall catches most fraud but blocks many legitimate transactions, frustrating real customers. A system tuned for high precision avoids false alarms but lets borderline fraud through. A utility function that captures this balance explicitly is:

```
U = α · FraudPrevented($) − β · FalseAlarmCost − γ · DetectionLatency(ms)
```

With baseline weights: **α = 0.50, β = 0.35, γ = 0.15**

- `FraudPrevented($)` is the financial value of blocked fraudulent transactions.
- `FalseAlarmCost` captures the combined cost of declined legitimate transactions — customer service calls, lost revenue, and churn risk.
- `DetectionLatency(ms)` penalizes decisions that violate the real-time payment processing SLA.

**Effect of doubling α to 1.0:**  
The agent would lower its internal decision threshold, flagging more borderline transactions as fraudulent. Fraud recall improves, but the false positive rate rises sharply. In practice, more legitimate customers get blocked at checkout — increasing call center load, damaging satisfaction scores, and potentially attracting regulatory scrutiny for disproportionate account restrictions. This mirrors the behavior seen in over-tuned fraud models at financial institutions that aggressively prioritize loss prevention over cardholder experience, often at the cost of long-term customer retention.

---

## Task 4: Structured Representation

```json
{
  "system_name": "Fraud Detection System for Digital Payments",
  "peas": {
    "performance_measures": [
      "fraud_recall",
      "false_positive_rate",
      "mean_detection_latency_ms",
      "f1_score_weighted",
      "monthly_financial_loss_prevented_usd"
    ],
    "environment": "Live digital payment networks spanning card-present, card-not-present, mobile wallet, and wire transfer channels — operating across multiple currencies, time zones, and merchant categories, within an adversarial landscape where fraudsters continuously adapt their strategies in response to the detection system",
    "actuators": [
      "transaction_approval_denial_engine",
      "risk_score_broadcaster_to_downstream_issuers",
      "fraud_analyst_alert_dispatcher",
      "account_temporary_freeze_module",
      "customer_sms_email_notification_system"
    ],
    "sensors": [
      "real_time_transaction_stream",
      "cardholder_behavioral_profile",
      "device_fingerprint_data",
      "network_metadata_signals",
      "velocity_signals",
      "authentication_event_signals"
    ]
  },
  "environment_classification": {
    "observability": {
      "choice": "Partially Observable",
      "justification": "The agent observes only transaction metadata and behavioral signals; the cardholder's true intent, device compromise status, and attacker strategy remain entirely hidden."
    },
    "agents": {
      "choice": "Multi-agent",
      "justification": "Fraudsters act as adversarial agents who actively adapt to evade detection, while card issuers, merchant risk engines, and verification services operate as independent co-agents in the same environment."
    },
    "determinism": {
      "choice": "Stochastic",
      "justification": "Identical transaction features can correspond to either a legitimate purchase or stolen card use; observable inputs alone cannot determine the outcome with certainty."
    },
    "episodic_sequential": {
      "choice": "Sequential",
      "justification": "Risk assessment of any transaction depends on the sequence of prior transactions on that account; a $1 probe charge followed by a large purchase is far more suspicious than either event in isolation."
    },
    "static_dynamic": {
      "choice": "Dynamic",
      "justification": "Fraud patterns and attack vectors evolve continuously and independently of the agent's decisions, requiring the model to adapt in production rather than remaining static post-deployment."
    },
    "discrete_continuous": {
      "choice": "Continuous",
      "justification": "Risk scores, transaction amounts, velocity counts, and behavioral distance metrics are all real-valued quantities with no natural discrete boundaries separating fraud from legitimate activity."
    }
  },
  "utility_function": "U = 0.50 * FraudPrevented_$ - 0.35 * FalseAlarmCost - 0.15 * DetectionLatency_ms"
}
```
