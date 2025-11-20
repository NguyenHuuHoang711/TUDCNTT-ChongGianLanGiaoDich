# 🎯 Fraud Detection Dashboard — Quick Reference

## 📚 Documentation Files (Read in This Order)

1. **START HERE** → [`SETUP_GUIDE.md`](./SETUP_GUIDE.md)

   - System requirements
   - Installation steps
   - Running the dashboard
   - Troubleshooting guide
   - Quick reference commands

2. **WANT TO UNDERSTAND?** → [`IMPLEMENTATION_SUMMARY.md`](./IMPLEMENTATION_SUMMARY.md)

   - Technical architecture
   - Data flow diagrams
   - Component descriptions
   - Customization points
   - Performance characteristics

3. **WANT MORE DETAILS?** → [`DASHBOARD_README.md`](./DASHBOARD_README.md)

   - Feature overview
   - Data contract
   - Best practices
   - Future improvements

4. **VERIFY EVERYTHING** → [`CHECKLIST.md`](./CHECKLIST.md)
   - Requirements coverage
   - Files created
   - Testing status
   - Browser compatibility

---

## 🚀 Quick Start (TL;DR)

### Install & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the server
python3 manage.py runserver

# 3. Open browser
# http://127.0.0.1:8000/

# ⏱️ First load: 1-2 minutes (training model)
# ⚡ After that: instant (cached)
```

### Or Use Helper Script

```bash
chmod +x run_dashboard.sh
./run_dashboard.sh
```

### Test Without Browser

```bash
python3 test_dashboard.py
```

---

## 📊 What You'll See

### Chart 1: Precision/Recall/F1 vs Threshold

- **Purpose**: Understand trade-off between metrics as decision threshold changes
- **What it shows**: 3 lines (precision, recall, F1) with optimal threshold marked
- **Interactive**: Hover for values, click legend to hide/show lines

### Chart 2: Predicted Probability Distributions

- **Purpose**: Compare how model scores fraud vs non-fraud transactions
- **What it shows**: 2 histograms (fraud and non-fraud) showing prediction scores
- **Interactive**: See distribution differences, threshold marker

### Chart 3: Feature Comparison (TP vs FN)

- **Purpose**: Understand why model misses fraud (FN) vs catches it (TP)
- **What it shows**: Feature medians comparing True Positives vs False Negatives
- **Interactive**: See which features differ between TP and FN

---

## 📁 Project Structure

```
TUDCNTT/
├── performance_dashboard/        # NEW: Dashboard app
│   ├── views.py                 # Django view
│   ├── urls.py                  # URL routing
│   ├── model.py                 # ML pipeline (270+ lines)
│   ├── cache.py                 # Caching
│   └── templates/
│       └── performance_dashboard/
│           ├── dashboard.html   # Main UI
│           └── error.html       # Error page
├── config/                      # Project config (modified)
│   ├── settings.py             # Added app
│   └── urls.py                 # Added routing
├── manage.py
├── requirements.txt             # Dependencies
├── test_dashboard.py           # Test script
├── run_dashboard.sh            # Quick start
├── SETUP_GUIDE.md              # Setup (START HERE)
├── IMPLEMENTATION_SUMMARY.md   # Technical details
├── DASHBOARD_README.md         # Overview
├── CHECKLIST.md                # Verification
└── Synthetic_Financial_datasets_log.csv  # Data (471 MB)
```

---

## 🔧 Customization Examples

### Change Features Analyzed

Edit `performance_dashboard/model.py`, function `compute_fn_vs_tp_analysis()`:

```python
# Around line 145
feature_names = ['amount', 'hour_of_day', 'is_zero_balance_transfer']
# Add or remove features here
```

### Adjust Histogram Bins

Edit `performance_dashboard/model.py`, function `compute_probability_distributions()`:

```python
# Around line 111
n_bins = 25  # Change this number
```

### Modify Chart Colors

Edit `performance_dashboard/templates/performance_dashboard/dashboard.html`:

```javascript
// Look for borderColor, backgroundColor
borderColor: 'rgb(75, 192, 192)',  // Cyan
```

### Add Box Plot Plugin

Edit template to include:

```html
<script src="https://cdn.jsdelivr.net/npm/chartjs-chart-box-and-violin-plot@3.1.0/build/index.min.js"></script>
```

Then change `'bar'` to `'boxplot'` in chart configuration.

---

## 🔍 How It Works (30-Second Version)

1. **User visits** `http://127.0.0.1:8000/`
2. **Django calls** `dashboard_view()` in `views.py`
3. **View calls** `get_cached_data()` in `cache.py`
4. **On first request**, cache is empty:
   - `model.py` loads CSV file
   - Trains XGBoost model
   - Computes metrics
   - Caches results
5. **View renders** `dashboard.html` with metrics
6. **Browser loads** Chart.js, parses JSON, draws 3 charts
7. **Subsequent requests** use cached data (instant)

---

## ⚙️ Key Files Explained

| File                | Purpose                                     | Lines |
| ------------------- | ------------------------------------------- | ----- |
| `model.py`          | ML pipeline: load → train → compute metrics | 270+  |
| `cache.py`          | In-memory caching for performance           | 30    |
| `views.py`          | Django view: calls model, renders template  | 25    |
| `urls.py`           | URL routing: `/` → `dashboard_view()`       | 10    |
| `dashboard.html`    | HTML + Chart.js: renders 3 charts           | 200+  |
| `test_dashboard.py` | Verification script                         | 40    |

---

## 📈 Expected Performance

```
First Request:
  • CSV load:           10-30 seconds
  • Preprocessing:      5 seconds
  • Model training:     20-60 seconds
  • Metric computing:   5-15 seconds
  • TOTAL:              1-2 minutes ⏱️

Subsequent Requests:
  • Cached:             <100 ms ⚡
```

---

## 🐛 Common Issues & Fixes

| Issue                 | Fix                                    |
| --------------------- | -------------------------------------- |
| "CSV not found"       | Put file in project root               |
| "ModuleNotFoundError" | `pip install -r requirements.txt`      |
| "Connection refused"  | Run `python3 manage.py runserver`      |
| "Charts not showing"  | Check browser console (F12) for errors |
| "Port in use"         | `python3 manage.py runserver 8001`     |
| "Out of memory"       | Close other apps, CSV is 471 MB        |

See [`SETUP_GUIDE.md`](./SETUP_GUIDE.md) for detailed troubleshooting.

---

## 💡 Tips

### Faster Testing

```python
# In test_dashboard.py
# Reduce model size for testing
# Change n_estimators=100 to n_estimators=10 in model.py
```

### Persistent Cache

```python
# Save model to disk after training (advanced)
import pickle
with open('model.pkl', 'wb') as f:
    pickle.dump(xgb_model, f)
```

### Monitor Performance

```bash
# Watch resource usage
watch -n 1 'free -h; echo ---; ps aux | grep python'
```

---

## 📞 Need Help?

1. **Installation issues?** → See [`SETUP_GUIDE.md`](./SETUP_GUIDE.md) "Troubleshooting"
2. **Want to customize?** → See [`IMPLEMENTATION_SUMMARY.md`](./IMPLEMENTATION_SUMMARY.md) "Customization Points"
3. **Need technical details?** → See [`IMPLEMENTATION_SUMMARY.md`](./IMPLEMENTATION_SUMMARY.md)
4. **Verify everything works?** → See [`CHECKLIST.md`](./CHECKLIST.md)

---

## ✅ What's Included

- ✅ Real XGBoost model trained on 6M transactions
- ✅ Automatic data preprocessing & feature engineering
- ✅ Precision/Recall/F1 analysis with optimal threshold
- ✅ Probability distribution analysis
- ✅ Feature comparison (TP vs FN)
- ✅ 3 interactive Chart.js visualizations
- ✅ Smart caching (first load trains, then instant)
- ✅ Error handling & user-friendly messages
- ✅ Full documentation with examples
- ✅ Test script for verification
- ✅ Quick start script
- ✅ Production-ready foundation

---

## 🎯 Next Steps

1. ✅ Follow [`SETUP_GUIDE.md`](./SETUP_GUIDE.md)
2. 🏃 Run `./run_dashboard.sh` or `python3 manage.py runserver`
3. 🔗 Open `http://127.0.0.1:8000/`
4. 📊 Explore the 3 charts
5. 🎨 (Optional) Customize as needed
6. 🚀 (Optional) Deploy to production

---

## 📄 License

Educational & analysis purposes. Use freely.

---

**Happy analyzing! 🎉**

Start with [`SETUP_GUIDE.md`](./SETUP_GUIDE.md) →
