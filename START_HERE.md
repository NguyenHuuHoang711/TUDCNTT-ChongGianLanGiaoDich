# 🎯 START HERE — Fraud Detection Dashboard Quick Guide

## ⚡ 60-Second Setup

```bash
# 1. Install (2 minutes)
pip install -r requirements.txt

# 2. Run (instant)
python3 manage.py runserver

# 3. Open browser
# http://127.0.0.1:8000/

# ⏱️ Wait 1-2 minutes for first load (model training)
# ⚡ Then it's instant after
```

---

## 📊 What You'll See

Three interactive charts showing fraud model performance:

1. **Precision/Recall/F1 vs Threshold** — Line chart showing metric trade-offs
2. **Probability Distributions** — Histograms comparing fraud vs legitimate
3. **Feature Comparison** — TP vs FN analysis showing why frauds are missed

---

## ✅ Requirements Met

- ✅ Django app (performance_dashboard)
- ✅ Root URL (`/`) routing
- ✅ Real XGBoost model training
- ✅ 3 interactive charts
- ✅ Caching for speed
- ✅ Error handling
- ✅ Documented code

---

## 📚 Documentation

| Document                  | Purpose              | Time   |
| ------------------------- | -------------------- | ------ |
| **This file**             | 60-second overview   | 1 min  |
| SETUP_GUIDE.md            | Complete setup guide | 15 min |
| IMPLEMENTATION_SUMMARY.md | Technical details    | 20 min |
| VISUALIZATION_GUIDE.md    | Understanding charts | 10 min |
| DOCUMENTATION_INDEX.md    | All docs directory   | 5 min  |

**→ Read SETUP_GUIDE.md for detailed instructions**

---

## 🚀 Common Commands

```bash
# Start dashboard
python3 manage.py runserver

# Test without browser
python3 test_dashboard.py

# Check setup
python3 manage.py check

# Use different port
python3 manage.py runserver 8001
```

---

## 🐛 Common Issues

| Issue            | Fix                                |
| ---------------- | ---------------------------------- |
| Module not found | `pip install -r requirements.txt`  |
| CSV not found    | File must be in project root       |
| Port in use      | `python3 manage.py runserver 8001` |
| Blank page       | Check browser console (F12)        |
| First load slow  | Normal! Takes 1-2 min for training |

**→ See SETUP_GUIDE.md for full troubleshooting**

---

## 📁 Project Structure

```
TUDCNTT/
├── performance_dashboard/     ← NEW: Dashboard app
│   ├── views.py              ← Django view
│   ├── model.py              ← ML pipeline
│   ├── cache.py              ← Caching
│   └── templates/            ← HTML & charts
├── config/                    ← Modified for routing
├── requirements.txt           ← Dependencies
├── test_dashboard.py         ← Test script
└── [8 documentation files]   ← Guides & references
```

---

## 🎯 Next Steps

1. **Install**: `pip install -r requirements.txt`
2. **Run**: `python3 manage.py runserver`
3. **Open**: `http://127.0.0.1:8000/`
4. **Wait**: 1-2 minutes for first load
5. **Explore**: 3 interactive charts!

---

## 💡 Customization

Want to change something?

### Features Analyzed

Edit `performance_dashboard/model.py` line ~145:

```python
feature_names = ['amount', 'hour_of_day', 'is_zero_balance_transfer']
```

### Histogram Bins

Edit `performance_dashboard/model.py` line ~111:

```python
n_bins = 25
```

See IMPLEMENTATION_SUMMARY.md for more options.

---

## 📞 Need Help?

- **Setup issues?** → SETUP_GUIDE.md → Troubleshooting
- **Want details?** → IMPLEMENTATION_SUMMARY.md
- **Understanding charts?** → VISUALIZATION_GUIDE.md
- **All documentation?** → DOCUMENTATION_INDEX.md

---

## ✨ Summary

✅ Django fraud detection dashboard
✅ Real XGBoost model on 6M transactions
✅ 3 interactive Chart.js visualizations
✅ Smart caching (fast after first load)
✅ Comprehensive documentation
✅ Production-ready code

**Ready? Run this:**

```bash
python3 manage.py runserver
```

Then open: **http://127.0.0.1:8000/**

---

**Good luck! 🚀**
