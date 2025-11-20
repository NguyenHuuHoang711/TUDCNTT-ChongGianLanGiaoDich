# Fraud Detection Model Performance Dashboard

A Django-based dashboard for visualizing the performance of an XGBoost fraud detection model. The dashboard displays:

1. **Precision/Recall/F1-Score vs Threshold** — Interactive line chart showing how metrics change with decision threshold, with optimal threshold marked
2. **Probability Distributions** — Histogram comparing predicted probability distributions for fraud vs non-fraud cases
3. **Feature Analysis (TP vs FN)** — Bar chart comparing feature statistics between True Positives and False Negatives

## Quick Start

### Prerequisites

- Python 3.8+
- The CSV file: `Synthetic_Financial_datasets_log.csv` (placed in project root)

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations (if needed)
python3 manage.py migrate

# Start the development server
python3 manage.py runserver
```

Then open your browser to: **http://127.0.0.1:8000/**

### First Load

⚠️ **Important:** The first request will take **1-2 minutes** because the dashboard needs to:

- Load the 471 MB CSV file
- Preprocess the data
- Train the XGBoost model
- Compute performance metrics

After the first load, results are cached in memory, so subsequent refreshes are instant.

## Project Structure

```
performance_dashboard/
├── views.py              # Main view that renders the dashboard
├── urls.py               # URL routing
├── model.py              # Model training and metric computation
├── cache.py              # Simple in-memory cache for performance
├── templates/
│   └── performance_dashboard/
│       ├── dashboard.html # Main template with Chart.js
│       └── error.html     # Error page
└── __init__.py
```

## How It Works

### Backend Flow

1. **views.py** → `dashboard_view(request)`

   - Calls `cache.get_cached_data()` to fetch model data
   - On first call, triggers model training
   - Converts Python objects to JSON strings for safe embedding

2. **cache.py** → `get_cached_data()`

   - Returns cached data if available
   - Otherwise calls `model.get_dashboard_data()` on first request
   - Caches results globally to avoid retraining

3. **model.py** → `get_dashboard_data()`
   - Main orchestration function
   - Calls sub-functions in sequence:
     - `load_and_preprocess_data()` — loads CSV, handles NaN, creates features
     - `train_xgboost_model()` — trains XGBoost classifier
     - `compute_optimal_threshold()` — finds optimal decision threshold by F1
     - `compute_probability_distributions()` — creates histogram data
     - `compute_fn_vs_tp_analysis()` — analyzes feature differences between FN and TP

### Frontend Flow

1. **dashboard.html** template loads Chart.js from CDN
2. Parses JSON context variables (passed from view)
3. Renders three charts using Chart.js:
   - Line chart (Precision/Recall/F1)
   - Bar chart (Probability distributions)
   - Bar chart (Feature medians: TP vs FN)
4. Marks optimal threshold on first two charts

## Key Features

### Mock vs Real Data

- **Currently:** Uses real model with actual CSV data
- **Before:** Was using mock/generated data for testing

### Data Contract

The view passes the following context to the template:

```python
context = {
    'thresholds': list[float],           # Decision thresholds (0.0 to 1.0)
    'precision': list[float],             # Precision at each threshold
    'recall': list[float],                # Recall at each threshold
    'fscores': list[float],               # F1-score at each threshold
    'optimal_threshold': float,           # Best threshold (max F1)

    'prob_bins': list[float],             # Bin edges for histogram
    'non_fraud_counts': list[int],        # Histogram counts for non-fraud class
    'fraud_counts': list[int],            # Histogram counts for fraud class

    'features': [                         # Feature statistics
        {
            'name': str,                  # Feature name
            'tp_values': list[float],     # All TP values for this feature
            'fn_values': list[float],     # All FN values for this feature
            'tp_median': float,           # Median of TP values
            'fn_median': float,           # Median of FN values
            'tp_mean': float,             # Mean of TP values
            'fn_mean': float,             # Mean of FN values
            'tp_q1': float,               # 1st quartile (TP)
            'tp_q3': float,               # 3rd quartile (TP)
            'fn_q1': float,               # 1st quartile (FN)
            'fn_q3': float,               # 3rd quartile (FN)
        },
        ...
    ]
}
```

## Customization

### Changing Features Analyzed

Edit `model.py`, function `compute_fn_vs_tp_analysis()`:

```python
feature_names = ['amount', 'hour_of_day', 'is_zero_balance_transfer']
```

Modify the list to include other features from your dataset.

### Adjusting Number of Bins

Edit `model.py`, function `compute_probability_distributions()`:

```python
n_bins = 25  # Change this value
```

### Implementing Real Box Plots

Currently, the template shows medians + IQR as bar charts. To show full box plots:

1. Add the Chart.js box plot plugin to `dashboard.html`:

   ```html
   <script src="https://cdn.jsdelivr.net/npm/chartjs-chart-box-and-violin-plot@3.1.0/build/index.min.js"></script>
   ```

2. Change the feature chart type from `'bar'` to `'boxplot'` and pass raw arrays

## Troubleshooting

### Error: "CSV file not found"

- Ensure `Synthetic_Financial_datasets_log.csv` is in the project root directory

### Error: "Import could not be resolved"

- Install dependencies: `pip install -r requirements.txt`
- Or manually: `pip install pandas numpy xgboost scikit-learn django`

### Dashboard Loading Takes Too Long

- First load trains the model (1-2 minutes) — this is normal
- Subsequent loads are instant (cached in memory)
- Restarting the server clears the cache

### Charts Not Displaying

- Check browser console (F12) for JavaScript errors
- Ensure Chart.js CDN is accessible (internet required)
- Try clearing browser cache and reloading

## Performance Notes

- **CSV Load:** ~10-30 seconds
- **Model Training:** ~20-60 seconds (depends on CPU)
- **Metric Computation:** ~5-15 seconds
- **Total First Load:** 1-2 minutes
- **Cached Load:** <100ms

To optimize:

- Use a faster CPU or pre-compute model on a separate machine
- Save trained model to disk using pickle/joblib
- Use database instead of in-memory cache for multi-server deployment

## Future Improvements

- [ ] Save trained model to disk (pickle/joblib)
- [ ] Add database-backed caching for production
- [ ] Implement full box plots with Chart.js plugin
- [ ] Add refresh button to retrain model
- [ ] Add download/export charts as PNG
- [ ] Add more features to comparison analysis
- [ ] Multi-server caching with Redis
- [ ] Model performance over time (track historical metrics)

## Test Script

Run the test script to verify everything works:

```bash
python3 test_dashboard.py
```

This will:

- Load and preprocess data
- Train the model
- Compute metrics
- Print a summary of the results

## Requirements

See `requirements.txt`:

```
Django>=5.0
pandas>=1.5.0
numpy>=1.24.0
xgboost>=2.0.0
scikit-learn>=1.0.0
```

## License

This project is provided as-is for educational and analysis purposes.
