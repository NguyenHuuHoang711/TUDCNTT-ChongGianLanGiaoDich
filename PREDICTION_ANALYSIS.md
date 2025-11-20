# Fraud Detection Model - Expanded Test Analysis

**Test Date:** November 19, 2025  
**Model:** XGBoost Classifier  
**Optimal Threshold:** 0.9964256882667542  
**Test Transactions:** 15 (5 Original + 10 Edge-Cases)

---

## Executive Summary

The model was tested on **15 transactions**:

- **5 Original baseline transactions** (IDs 1–5): All 5 predictions **matched** expected labels ✓
- **5 Legitimate transactions** (IDs 6–9, 10 part A): All 4 predictions **matched** expected labels ✓
- **6 Fraud transactions** (IDs 10–15): 5 out of 6 predictions **matched**; 1 **False Negative** (ID 11) ✗

**Overall Accuracy:** 14 out of 15 correct = **93.33%**  
**Key Issue:** ID 11 (CASH_OUT with `is_zero_balance_transfer` violation) was classified as NOT_FRAUD but expected as FRAUD.

---

## Detailed Results Table

| ID     | Type     | Amount    | Prob (Fraud) | Predicted     | Expected      | Status     | Notes                                                                     |
| ------ | -------- | --------- | ------------ | ------------- | ------------- | ---------- | ------------------------------------------------------------------------- |
| **1**  | TRANSFER | 10,000.0  | 0.9999994    | 1 (FRAUD)     | 1             | ✓ PASS     | Full transfer: `is_full_transfer=1`                                       |
| **2**  | CASH_OUT | 5,000.0   | 8.75e-09     | 0 (LEGIT)     | 0             | ✓ PASS     | Normal withdrawal                                                         |
| **3**  | PAYMENT  | 500.0     | 1.25e-08     | 0 (LEGIT)     | 0             | ✓ PASS     | Normal payment                                                            |
| **4**  | TRANSFER | 100.0     | 1.42e-09     | 0 (LEGIT)     | 0             | ✓ PASS     | Small amount, normal balance                                              |
| **5**  | TRANSFER | 200,000.0 | 0.9999999    | 1 (FRAUD)     | 1             | ✓ PASS     | Full transfer: `is_full_transfer=1`                                       |
| **6**  | TRANSFER | 1,000.0   | 2.53e-09     | 0 (LEGIT)     | 0             | ✓ PASS     | Partial transfer, legit                                                   |
| **7**  | CASH_IN  | 50,000.0  | 3.59e-09     | 0 (LEGIT)     | 0             | ✓ PASS     | CASH_IN rarely fraudulent                                                 |
| **8**  | PAYMENT  | 500.0     | 1.09e-08     | 0 (LEGIT)     | 0             | ✓ PASS     | Normal payment                                                            |
| **9**  | TRANSFER | 1.0       | 4.15e-08     | 0 (LEGIT)     | 0             | ✓ PASS     | Micro-transfer, legit                                                     |
| **10** | TRANSFER | 50,000.0  | 0.9999996    | 1 (FRAUD)     | 1             | ✓ PASS     | Full transfer: `is_full_transfer=1`                                       |
| **11** | CASH_OUT | 20,000.0  | **3.02e-08** | **0 (LEGIT)** | **1 (FRAUD)** | ✗ **FAIL** | Zero-balance violation: `is_zero_balance_transfer=1` — **FALSE NEGATIVE** |
| **12** | TRANSFER | 10.0      | 0.9999994    | 1 (FRAUD)     | 1             | ✓ PASS     | Micro full transfer: `is_full_transfer=1`                                 |
| **13** | CASH_OUT | 5,000.0   | 0.9999995    | 1 (FRAUD)     | 1             | ✓ PASS     | Full transfer: `is_full_transfer=1`                                       |
| **14** | TRANSFER | 10,000.0  | 1.0          | 1 (FRAUD)     | 1             | ✓ PASS     | Full transfer: `is_full_transfer=1`                                       |
| **15** | CASH_OUT | 100,000.0 | 0.9999999    | 1 (FRAUD)     | 1             | ✓ PASS     | Full transfer: `is_full_transfer=1`                                       |

---

## Pattern Analysis

### ✓ Strong Signal: `is_full_transfer` Violations

Transactions with **full transfer** pattern (oldbalanceOrig == amount AND newbalanceOrig == 0):

- **IDs 1, 5, 10, 12, 13, 14, 15:** All correctly classified as FRAUD
- **Probability range:** 0.9999994 → 1.0 (very high confidence)
- **Status:** Perfect detection

**Key insight:** The model strongly associates full transfers with fraud, which aligns with fraud patterns in the training data.

### ✗ Weak Signal: `is_zero_balance_transfer` Violations

Transactions with **zero-balance withdrawal** pattern (oldbalanceOrg == 0 AND amount > 0):

- **ID 11 (CASH_OUT, 20,000 from balance 0):** Predicted as LEGIT; Expected as FRAUD
- **Probability:** 3.02e-08 (extremely low, very high confidence in LEGIT)
- **Status:** FALSE NEGATIVE

**Key insight:** Despite violating the `is_zero_balance_transfer` rule, this transaction received an extremely low fraud probability. This suggests:

1. The training data may have fewer or clearer examples of this pattern for CASH_OUT
2. CASH_OUT as a transaction type may have different fraud characteristics than TRANSFER
3. The model may rely more heavily on `is_full_transfer` than `is_zero_balance_transfer`

### Legitimate Transactions (IDs 2–4, 6–9)

All legitimate transactions achieved:

- **Probability range:** 1.42e-09 → 1.09e-08 (extremely low, near-zero)
- **All classified correctly:** 100% accuracy
- **Status:** Excellent legit detection

---

## Recommendations

1. **Investigate ID 11 Anomaly:**

   - Check if CASH_OUT + zero-balance is rare in training data
   - Consider adding `is_zero_balance_transfer × is_cashout` interaction feature
   - Review if this pattern actually represents fraud in production

2. **Feature Interaction Analysis:**

   - `is_full_transfer` appears to be the primary fraud signal
   - `is_zero_balance_transfer` alone may not be strong enough for CASH_OUT
   - Consider weighted combination or ensemble with rule-based fallback

3. **Model Robustness:**

   - 93.33% accuracy on edge-cases is good but shows vulnerability to specific patterns
   - Consider retraining with augmented CASH_OUT + zero-balance examples if this represents real fraud

4. **Threshold Tuning:**
   - Current threshold (0.9965) is very high and conservative
   - May be missing some fraud in lower-probability range
   - Review precision/recall tradeoff for this specific violation pattern

---

## Conclusion

The XGBoost model demonstrates **strong performance** on most fraud patterns, especially full transfers. However, it shows a **blind spot** for zero-balance CASH_OUT transactions. This is a targeted edge-case that should be monitored in production or addressed through:

- Retraining with more CASH_OUT examples
- Adding explicit rules for zero-balance violations
- Using ensemble methods combining ML and rule-based detection

**Current Model Status:** Production-ready with caveat for CASH_OUT monitoring.
