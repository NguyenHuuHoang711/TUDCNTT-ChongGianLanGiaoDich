# 📊 DASHBOARD VISUALIZATION GUIDE

## What You'll See When You Run It

### Visual Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  Fraud Detection — Model Performance Dashboard                  │
│  This demo uses generated mock data. Replace the data...        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Precision / Recall / F1 vs Threshold (lower is stricter)      │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │         ╱                                                   │ │
│  │    1.0 │       ━━━━ Precision                              │ │
│  │        │      ╱ ╲                                           │ │
│  │    0.8 │  ━━━      ╲ ━━━━━ Recall                          │ │
│  │        │ ╱           ╲     ··· F1-score                    │ │
│  │    0.6 │              ╲  ╱                                 │ │
│  │        │               ╲╱                                  │ │
│  │    0.4 │                ║  ← Optimal: 0.42                 │ │
│  │        │                ║                                  │ │
│  │    0.2 │                ║                                  │ │
│  │        │                ║                                  │ │
│  │    0.0 │────────────────────────────────────────→ Threshold│ │
│  │        0.0        0.5        Optimal    1.0                │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Predicted Probability Distributions (Non-fraud vs Fraud)      │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ Count │     ┌─┐                              ┌────┐         │ │
│  │       │     │ │ ┌─┐  ┌─┐   ┌─┐   ┌─┐     ┌─┤    ├─┐       │ │
│  │       │ ┌─┐ │ │ │ │  │ │ ┌─┤ │ ┌─┤ │   ┌─┤    │ │       │ │
│  │       │ │ │ │ │ │ │  │ │ │ │ │ │ │ │ ┌─┤ │    │ │       │ │
│  │       │ │ │ │ │ │ │  │ │ │ │ │ │ │ │ │ │ │    │ │ ┌─┐   │ │
│  │   └───┴─┴─┴─┴─┴─┴──────┴───┴─┴─┴─┴─┴─┴─┴──────┴─┴─┴─┘   │ │
│  │   0.0 0.04  0.2   Prob →  0.5   ║ thr:0.42  0.8  1.0      │ │
│  │     ■ Non-fraud  ▪ Fraud                                    │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Feature Comparison: TP vs FN (medians + IQR as bars)          │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ Value│     Feature 1        Feature 2      Feature 3       │ │
│  │   100│        │              ├─┤           ├──┤            │ │
│  │       │    ├───┤ ├─┤        │ │ ├────┤    │  │ ├──┤      │ │
│  │    50 │    │ TP  FN        │ │ │    │    │  │ │  │      │ │
│  │       │    ├───┤ ├─┤       │ │ ├────┤   │  │ ├──┤      │ │
│  │     0 │    └───┘ └─┘       └─┘ └────┘   └──┘ └──┘      │ │
│  │       │                                                  │ │
│  │       └────────────────────────────────────────────────  │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Chart 1: Precision/Recall/F1 vs Threshold

### What It Shows

- **Three lines** tracking how model metrics change as decision threshold varies
- **X-axis**: Decision threshold from 0.0 (very lenient) to 1.0 (very strict)
- **Y-axis**: Metric score from 0.0 to 1.0

### The Three Lines

1. **Precision** (How many predicted frauds are actually fraud?)

   - High at high thresholds (strict)
   - Gets lower at low thresholds (lenient)

2. **Recall** (How many actual frauds do we catch?)

   - Low at high thresholds (miss frauds)
   - Gets higher at low thresholds (catch more)

3. **F1-Score** (Balanced metric)
   - Combines precision and recall
   - Usually peaks somewhere in the middle

### The Vertical Line

- **Optimal threshold**: Where F1-score is highest
- This is the recommended decision point
- Example: "When predicted probability ≥ 0.42, classify as fraud"

### Interactive Features

- **Hover** over points to see exact values
- **Click legend** items to show/hide lines
- **Zoom** and **pan** (with mouse)

### What to Look For

- Where F1-score peaks (optimal point)
- Trade-off: higher threshold = more precision, less recall
- Depending on use case, you might prefer different points

---

## Chart 2: Probability Distributions

### What It Shows

- **How the model scores** fraud vs legitimate transactions
- **Distribution comparison** between the two classes

### The Histogram

- **X-axis**: Predicted probability (0.0 to 1.0)
  - Divided into 25 bins (e.g., 0.00-0.04, 0.04-0.08, etc.)
- **Y-axis**: Number of transactions in that probability range
- **Two colors**:
  - Cyan bars: Non-fraud transactions
  - Orange bars: Fraud transactions

### What Good Model Performance Looks Like

```
Non-fraud (cyan):  Peaks on LEFT (low probabilities)
Fraud (orange):    Peaks on RIGHT (high probabilities)
```

If they're mixed or overlapping:

- Model has trouble distinguishing the classes
- Need better features or more data

### The Vertical Line

- **Optimal threshold** marked for reference
- Ideally separates the two distributions well

### Interactive Features

- Hover for exact counts
- Click legend to toggle classes
- See class imbalance visually

### What to Look For

- **Separation**: Are the distributions well-separated?
- **Threshold placement**: Does it make sense given distributions?
- **Overlap**: Is there ambiguous region?

---

## Chart 3: Feature Comparison (TP vs FN)

### What It Shows

- **Why the model misses frauds** (False Negatives)
- **Comparison** with successfully caught frauds (True Positives)
- **Feature differences** between FN and TP groups

### The Bars

- **X-axis**: Different features (e.g., amount, hour_of_day)
- **Y-axis**: Median value of each feature
- **Two colors per feature**:
  - Blue: True Positive median
  - Orange: False Negative median

### Example Interpretation

```
Feature: Amount
  TP median: $50
  FN median: $65
  → Frauds missed are higher amounts

Feature: Hour of Day
  TP median: 14 (2 PM)
  FN median: 3 (3 AM)
  → Frauds missed happen at odd hours
```

### What This Tells You

- **Feature differences between TP and FN**
- Which cases the model struggles with
- Improvement areas for feature engineering

### Current Display

- Shows **medians** and bar comparisons
- Stores IQR (interquartile range) for box plots
- Can upgrade to full box plots

### Future Enhancement

- Replace with real **box plots** showing:
  - Full distribution (not just median)
  - Quartiles (Q1, Q3)
  - Whiskers and outliers
- Still includes raw value arrays for this

### Interactive Features

- Hover for exact values
- Compare across features
- Identify patterns

---

## How to Interpret Performance

### Good Dashboard Indicators

✅ **Chart 1 (Precision/Recall/F1)**

- F1-score peaks near middle (0.3-0.7)
- Clear trade-off visible
- Metrics reasonably high (>0.7 for most)

✅ **Chart 2 (Probability Distributions)**

- Clear separation: cyan peaks left, orange peaks right
- Little overlap between distributions
- Threshold line falls between peaks

✅ **Chart 3 (Feature Comparison)**

- Noticeable differences between TP and FN
- Missed cases (FN) have distinct patterns
- Suggests room for feature engineering

### Warning Signs

⚠️ **Mixed/overlapping distributions**

- Model struggles to distinguish classes
- May need more training data
- May need better features

⚠️ **F1-score peaks too low** (<0.6)

- Model performance is weak
- Review training data quality
- Check for class imbalance

⚠️ **Tiny difference between TP and FN**

- Model doesn't have enough signal
- May need additional features
- Consider different model

---

## Interactive Usage Tips

### General

- **Refresh page**: Shows latest cached results
- **Browser back**: Works normally
- **Different port**: `python3 manage.py runserver 8001`

### Chart Interaction

- **Hover tooltip**: Shows exact values
- **Legend click**: Toggle datasets on/off
- **Zoom**: Scroll wheel or pinch on mobile
- **Pan**: Click+drag on chart
- **Reset**: Double-click chart

### For Investigation

1. First check Chart 1: Is F1-score good?
2. Then check Chart 2: Is separation clear?
3. Finally check Chart 3: What's different about missed cases?
4. Based on findings, consider:
   - Different threshold
   - New features
   - Model retraining with more data

---

## Common Questions

### Q: Why does F1 dip at the edges?

A: At threshold 0.0, everything predicts fraud (perfect recall, poor precision).
At threshold 1.0, nothing predicts fraud (zero recall).
F1 balances both.

### Q: Can I change the threshold?

A: Currently dashboard is read-only. To use different threshold:

1. Find it on Chart 1
2. Modify `optimal_threshold` in model.py
3. Restart server

### Q: Why are some False Negatives similar to True Positives?

A: Some fraud patterns are hard to distinguish with available features.
These require either:

- More/better features
- Different model
- Ensemble approach

### Q: What if distributions overlap completely?

A: Model can't separate classes with current features.
Actions:

- Feature engineering (new features)
- More training data
- Different model algorithm

### Q: How often should I retrain?

A: Depends on:

- New data available?
- Model performance degrading?
- Model drift detected?
- Monthly recommended for production

---

## Dashboard Performance Expectations

### First Load

- ⏱️ Takes 1-2 minutes
- 📊 Trains XGBoost model
- 💾 Caches results

### After First Load

- ⚡ <100ms load time
- 🔄 Instant refresh
- 🎉 Great user experience

### If Performance Degrades

- Clear browser cache (Ctrl+Shift+Del)
- Restart Django server (clears memory cache)
- Check system RAM (open other apps may cause slowdown)

---

## Customization Opportunities

### Make It Your Own

1. **Change chart colors** (in dashboard.html)
2. **Add more features** to comparison (in model.py)
3. **Adjust bin count** for histogram (in model.py)
4. **Switch to box plots** (add plugin, update template)
5. **Deploy to cloud** (Heroku, AWS, etc.)

See `IMPLEMENTATION_SUMMARY.md` for code changes.

---

## Next Steps

1. ✅ See the three charts in action
2. 🎯 Understand what each metric means
3. 🔍 Investigate why some frauds are missed
4. 🛠️ Modify features or threshold based on findings
5. 🚀 Deploy to production when satisfied

---

**Ready to explore? 🚀**

```bash
python3 manage.py runserver
# Then open: http://127.0.0.1:8000/
```
