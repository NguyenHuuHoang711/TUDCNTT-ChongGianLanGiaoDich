# Fraud Detection Dashboard — Complete Setup Guide

## 📋 Table of Contents

1. [System Requirements](#system-requirements)
2. [Installation Steps](#installation-steps)
3. [Running the Dashboard](#running-the-dashboard)
4. [Understanding the Data](#understanding-the-data)
5. [Architecture Overview](#architecture-overview)
6. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Software

- **Python**: 3.8 or later
- **pip**: Package manager (comes with Python)
- **Virtual Environment** (optional but recommended): venv

### Hardware

- **RAM**: 8 GB minimum (16 GB+ recommended for large datasets)
- **CPU**: Multi-core processor (helps with XGBoost training)
- **Disk**: 500+ MB free (for CSV and dependencies)

### Data

- CSV file: `Synthetic_Financial_datasets_log.csv` (471 MB)
- Must be placed in project root directory

---

## Installation Steps

### Step 1: Verify Python Installation

```bash
python3 --version
pip --version
```

Expected output: Python 3.8+ and pip version info

### Step 2: Create Virtual Environment (Recommended)

```bash
cd /home/dell/code/python/TUDCNTT

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate     # On Windows
```

### Step 3: Install Dependencies

```bash
# Make sure you're in the project directory
cd /home/dell/code/python/TUDCNTT

# Install all required packages
pip install -r requirements.txt
```

**What gets installed:**

- `Django` — Web framework
- `pandas` — Data manipulation
- `numpy` — Numerical computing
- `xgboost` — ML model
- `scikit-learn` — ML utilities

### Step 4: Verify Installation

```bash
# Run Django system check
python3 manage.py check

# Should output: "System check identified no issues (0 silenced)."
```

---

## Running the Dashboard

### Quick Start (Recommended)

```bash
# Make the script executable
chmod +x run_dashboard.sh

# Run the dashboard
./run_dashboard.sh
```

Or manually:

```bash
python3 manage.py runserver
```

### First Load (Important!)

⏱️ **Expected time: 1-2 minutes**

The first time you access the dashboard, the server will:

1. Load the 471 MB CSV file (~10-30 seconds)
2. Preprocess data and create features (~5 seconds)
3. Train the XGBoost model (~20-60 seconds, depends on CPU)
4. Compute performance metrics (~5-15 seconds)
5. Display results

**This is normal!** Subsequent refreshes will load instantly from cache.

### Access the Dashboard

Open your browser and navigate to:

```
http://127.0.0.1:8000/
```

You should see:

- Title: "Fraud Detection — Model Performance Dashboard"
- Three interactive charts below

### Stop the Server

Press `Ctrl + C` in the terminal where the server is running.

---

## Understanding the Data

### Dataset: Synthetic_Financial_datasets_log.csv

**Size**: 471 MB
**Rows**: ~6 million transactions
**Columns**: 11 original + 6 engineered features

### Original Features

- `step` — Time step of transaction
- `type` — Type of transaction (PAYMENT, TRANSFER, etc.)
- `amount` — Transaction amount
- `nameOrig` — Originating account
- `oldbalanceOrg` — Originating account balance before transaction
- `newbalanceOrig` — Originating account balance after transaction
- `nameDest` — Destination account
- `oldbalanceDest` — Destination account balance before transaction
- `newbalanceDest` — Destination account balance after transaction
- `isFraud` — **Target variable** (0 = legitimate, 1 = fraudulent)

### Engineered Features (Created by model.py)

1. `hour_of_day` — Hour extracted from step (0-23)
2. `day_of_week` — Day of week extracted from step (0-6)
3. `is_origin_balance_broken` — Check if balance equation holds
4. `is_dest_balance_broken` — Check if destination balance equation holds
5. `is_zero_balance_transfer` — Check if transferring from empty account
6. `is_full_transfer` — Check if account was drained completely

---

## Architecture Overview

### Project Structure

```
TUDCNTT/                          # Project root
├── config/                       # Project configuration
│   ├── settings.py              # Django settings (includes app)
│   ├── urls.py                  # Root URL routing
│   ├── asgi.py
│   └── wsgi.py
├── home/                        # Original app (not used for dashboard)
├── performance_dashboard/       # NEW: Dashboard app
│   ├── __init__.py
│   ├── views.py                 # Main view (calls cache → model)
│   ├── urls.py                  # Dashboard URLs
│   ├── model.py                 # ML pipeline (data → metrics)
│   ├── cache.py                 # In-memory caching
│   ├── templates/
│   │   └── performance_dashboard/
│   │       ├── dashboard.html   # Main UI with charts
│   │       └── error.html       # Error page
│   └── migrations/
├── manage.py                    # Django management
├── requirements.txt             # Dependencies
├── run_dashboard.sh             # Quick start script
├── test_dashboard.py            # Test script
├── DASHBOARD_README.md          # Dashboard documentation
├── IMPLEMENTATION_SUMMARY.md    # Technical details
└── Synthetic_Financial_datasets_log.csv  # Data file
```

### Data Flow Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    User Browser                          │
│              http://127.0.0.1:8000/                      │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ HTTP GET /
                         ↓
┌─────────────────────────────────────────────────────────┐
│              Django URL Router (urls.py)                 │
│              Matches '' → dashboard_view()               │
└────────────────────────┬────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────┐
│           views.py: dashboard_view(request)              │
│               Calls cache.get_cached_data()              │
└────────────────────────┬────────────────────────────────┘
                         │
                         ↓
                ┌────────────────┐
                │ CACHE CHECK    │
                └────────┬───────┘
            ┌───────────┴───────────┐
            │                       │
         NO │                       │ YES
            ↓                       ↓
    ┌──────────────────┐   ┌──────────────────┐
    │ First Request    │   │  Use Cached      │
    │ TRAIN MODEL      │   │  Data (Instant)  │
    └────────┬─────────┘   └────────┬─────────┘
             │                      │
             ↓                      │
    ┌──────────────────┐            │
    │  model.py        │            │
    │  get_dashboard   │            │
    │  _data()         │            │
    └────────┬─────────┘            │
             │                      │
        ┌────┴──────────────────┐   │
        │  1. Load CSV           │   │
        │  2. Preprocess         │   │
        │  3. Train XGBoost      │   │
        │  4. Compute Threshold  │   │
        │  5. Analyze Features   │   │
        └────┬──────────────────┘   │
             │                       │
             └───────────┬───────────┘
                         │
                    ↓────┴────────┐
                                  ↓
┌─────────────────────────────────────────────────────────┐
│            Python Dict (Metrics)                         │
│  {                                                       │
│    'thresholds': [...],                                 │
│    'precision': [...],                                  │
│    'recall': [...],                                     │
│    'fscores': [...],                                    │
│    'optimal_threshold': 0.XXXX,                         │
│    'prob_bins': [...],                                  │
│    'non_fraud_counts': [...],                           │
│    'fraud_counts': [...],                               │
│    'features': [...]                                    │
│  }                                                       │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ json.dumps()
                         ↓
┌─────────────────────────────────────────────────────────┐
│        JSON Strings (Safe for HTML embedding)            │
│  {                                                       │
│    'thresholds_json': '[0.0, 0.02, 0.04, ...]',        │
│    'precision_json': '[0.5, 0.51, 0.52, ...]',         │
│    ...                                                  │
│  }                                                       │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ render(context)
                         ↓
┌─────────────────────────────────────────────────────────┐
│     Django Template (dashboard.html)                     │
│     Replaces {{ variable }} with values                  │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ JSON.parse()
                         ↓
┌─────────────────────────────────────────────────────────┐
│     JavaScript (Chart.js)                               │
│     Creates 3 interactive charts:                        │
│     1. Precision/Recall/F1 vs Threshold                 │
│     2. Probability Distributions                        │
│     3. Feature Comparison (TP vs FN)                    │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ HTML + SVG Canvas
                         ↓
┌─────────────────────────────────────────────────────────┐
│                    User's Browser                        │
│                  Rendered Dashboard                      │
└─────────────────────────────────────────────────────────┘
```

### Model Training Pipeline

```
1. load_and_preprocess_data()
   └─ Load CSV file
   └─ Handle NaN values
   └─ Create 6 engineered features
   └─ One-hot encode 'type'
   └─ Drop non-feature columns
   └─ Return X_features, y_target

2. train_xgboost_model()
   └─ Split: 70% train, 30% test
   └─ Compute class weights (handle imbalance)
   └─ Train XGBoost (100 trees)
   └─ Get predictions on test set

3. compute_optimal_threshold()
   └─ Compute precision-recall curve
   └─ Calculate F1-score for each threshold
   └─ Find threshold with max F1
   └─ Return: thresholds, precision, recall, fscores

4. compute_probability_distributions()
   └─ Separate predictions by class
   └─ Create 25 bins (0.0 to 1.0)
   └─ Count examples in each bin
   └─ Return: bin_edges, counts for each class

5. compute_fn_vs_tp_analysis()
   └─ Find all True Positives (y=1, pred=1)
   └─ Find all False Negatives (y=1, pred=0)
   └─ For each feature (amount, hour_of_day, ...):
      └─ Compute: median, mean, Q1, Q3 for both groups
   └─ Return: feature statistics
```

---

## Troubleshooting

### Problem: "Module not found" errors

**Error message:**

```
ModuleNotFoundError: No module named 'xgboost'
```

**Solution:**

```bash
pip install -r requirements.txt
# or individually:
pip install xgboost scikit-learn pandas numpy django
```

### Problem: "CSV file not found"

**Error message:**

```
FileNotFoundError: CSV file not found at .../Synthetic_Financial_datasets_log.csv
```

**Solution:**

1. Check file exists:
   ```bash
   ls -lh /home/dell/code/python/TUDCNTT/Synthetic_Financial_datasets_log.csv
   ```
2. File must be in project root (same directory as `manage.py`)
3. Check filename spelling exactly matches

### Problem: "Connection refused" when opening dashboard

**Solution:**

1. Make sure server is running: `python3 manage.py runserver`
2. Check port isn't in use: `netstat -tulpn | grep 8000` (Linux)
3. Try different port: `python3 manage.py runserver 8001`
4. Open http://127.0.0.1:8000/ (not localhost or 0.0.0.0)

### Problem: Blank page or charts not showing

**Solution:**

1. Check browser console (F12) for JavaScript errors
2. Check if Chart.js CDN is accessible (requires internet)
3. Try clearing browser cache: Ctrl+Shift+Del
4. Try different browser (Chrome, Firefox, etc.)

### Problem: "CSRF token missing" error

**Solution:**

- This shouldn't happen for GET requests
- Check Django settings has `CsrfViewMiddleware`
- Restart the server

### Problem: Server crashes with memory error

**Solution:**

- CSV file is 471 MB, requires 2-4 GB RAM available
- Close other applications
- Increase system swap space
- Use more powerful machine

### Problem: Dashboard is slow

**First load:** 1-2 minutes is normal (training)
**Subsequent loads:** Should be instant

**If subsequent loads are slow:**

- Check if server was restarted (clears cache)
- Check RAM usage (`top` or Task Manager)
- Consider implementing persistent cache (file/database)

### Problem: "Port 8000 already in use"

**Solution:**

```bash
# Find what's using port 8000
lsof -i :8000

# Kill the process (if safe)
kill -9 <PID>

# Or use different port
python3 manage.py runserver 8001
```

---

## Quick Reference

### Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Check Django setup
python3 manage.py check

# Run dashboard
python3 manage.py runserver

# Test model training
python3 test_dashboard.py

# Run on different port
python3 manage.py runserver 8001

# Django shell (for debugging)
python3 manage.py shell

# Run admin panel
# Create superuser first: python3 manage.py createsuperuser
# Then open: http://127.0.0.1:8000/admin/
```

### File Locations

```
Config:         /home/dell/code/python/TUDCNTT/config/
Dashboard app:  /home/dell/code/python/TUDCNTT/performance_dashboard/
CSV data:       /home/dell/code/python/TUDCNTT/Synthetic_Financial_datasets_log.csv
Django DB:      /home/dell/code/python/TUDCNTT/db.sqlite3
```

---

## Support & Further Help

### Documentation Files

- `DASHBOARD_README.md` — General overview
- `IMPLEMENTATION_SUMMARY.md` — Technical details
- Django docs: https://docs.djangoproject.com/
- Chart.js docs: https://www.chartjs.org/

### Test the Setup

```bash
python3 test_dashboard.py
```

This script will:

- Load CSV
- Train model
- Compute metrics
- Print summary
- Confirm everything works

---

## Next Steps

1. ✅ Complete installation and run dashboard
2. 📊 Explore the three charts and metrics
3. 🔧 Customize features/bins if desired (edit `model.py`)
4. 💾 (Optional) Save model to file for production
5. 🚀 (Optional) Deploy to cloud (AWS, Azure, GCP)

**Happy analyzing!** 🎉
