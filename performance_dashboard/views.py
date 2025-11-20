import json
import pandas as pd
from django.shortcuts import render
from .cache import get_cached_data


def dashboard_view(request):
    """
    Render the fraud detection model performance dashboard.

    Fetches real model performance data (thresholds, precision, recall, F1-score,
    probability distributions, and feature comparisons) and passes them to the
    dashboard template for visualization using Chart.js.

    Note: Model training occurs on first request and is cached for speed.
    """
    try:
        # Fetch cached payload (contains serializable dashboard_context and artifacts)
        cached = get_cached_data()

        # Support both legacy (dashboard-only) and new full-cache shape
        if isinstance(cached, dict) and 'dashboard_context' in cached:
            context = cached['dashboard_context'].copy()
        else:
            # Fallback (older shape) — assume entire dict is the context
            context = cached.copy()

        # Convert Python objects to JSON strings for safe embedding in template
        for key in list(context.keys()):
            context[key + '_json'] = json.dumps(context[key], default=str)

        return render(request, 'performance_dashboard/dashboard.html', context)

    except Exception as e:
        # Return error page if model training fails
        error_context = {
            'error': str(e),
            'error_type': type(e).__name__,
        }
        return render(request, 'performance_dashboard/error.html', error_context, status=500)


def predict_transaction_view(request):
    """
    Handle GET (show form) and POST (run a single-row inference) for a transaction.

    The view reuses the cached trained model and the cached feature column order
    so that the single-row input is prepared exactly as the training data.
    """
    try:
        cached = get_cached_data()
        # artifacts expected under cached['artifacts']
        artifacts = cached.get('artifacts') if isinstance(cached, dict) else None

        if artifacts is None:
            raise RuntimeError('Model artifacts not available in cache. Please reload the server to train and cache the model first.')

        model = artifacts['model']
        feature_columns = artifacts['feature_columns']
        optimal_threshold = float(artifacts.get('optimal_threshold', 0.5))

        result = None
        form_values = {}

        if request.method == 'POST':
            # Collect and coerce form inputs
            step = int(request.POST.get('step', 0))
            tx_type = request.POST.get('type', 'TRANSFER')
            amount = float(request.POST.get('amount', 0.0))
            oldbalanceOrg = float(request.POST.get('oldbalanceOrg', 0.0))
            newbalanceOrig = float(request.POST.get('newbalanceOrig', 0.0))
            oldbalanceDest = float(request.POST.get('oldbalanceDest', 0.0))
            newbalanceDest = float(request.POST.get('newbalanceDest', 0.0))

            form_values = {
                'step': step,
                'type': tx_type,
                'amount': amount,
                'oldbalanceOrg': oldbalanceOrg,
                'newbalanceOrig': newbalanceOrig,
                'oldbalanceDest': oldbalanceDest,
                'newbalanceDest': newbalanceDest,
            }

            # Re-apply the same feature engineering used during training
            hour_of_day = int(step % 24)
            day_of_week = int((step // 24) % 7)
            is_origin_balance_broken = int((oldbalanceOrg - newbalanceOrig - amount) != 0)
            is_dest_balance_broken = int((newbalanceDest - oldbalanceDest - amount) != 0)
            is_zero_balance_transfer = 1 if (oldbalanceOrg == 0 and amount > 0) else 0
            is_full_transfer = 1 if (oldbalanceOrg == amount and newbalanceOrig == 0) else 0

            # Build a single-row input with exact column order and defaults
            row = {c: 0 for c in feature_columns}

            # Numeric / engineered columns
            if 'amount' in row:
                row['amount'] = float(amount)
            if 'hour_of_day' in row:
                row['hour_of_day'] = int(hour_of_day)
            if 'day_of_week' in row:
                row['day_of_week'] = int(day_of_week)
            if 'is_origin_balance_broken' in row:
                row['is_origin_balance_broken'] = int(is_origin_balance_broken)
            if 'is_dest_balance_broken' in row:
                row['is_dest_balance_broken'] = int(is_dest_balance_broken)
            if 'is_zero_balance_transfer' in row:
                row['is_zero_balance_transfer'] = int(is_zero_balance_transfer)
            if 'is_full_transfer' in row:
                row['is_full_transfer'] = int(is_full_transfer)

            # One-hot encoded type columns: e.g. 'type_CASH_OUT'
            type_col = f"type_{tx_type}"
            if type_col in row:
                row[type_col] = 1

            # Create DataFrame in correct column order
            df_input = pd.DataFrame([row], columns=feature_columns)

            # Predict probability
            y_prob = float(model.predict_proba(df_input)[:, 1][0])
            predicted_label = 1 if y_prob >= optimal_threshold else 0
            predicted_text = 'FRAUD' if predicted_label == 1 else 'LEGIT'

            result = {
                'probability': round(y_prob, 6),
                'predicted_label': predicted_label,
                'predicted_text': predicted_text,
                'used_threshold': optimal_threshold,
            }

        # Render form and (optionally) results
        return render(request, 'performance_dashboard/predict_form.html', {
            'result': result,
            'form_values': form_values,
            'optimal_threshold': optimal_threshold,
            'type_options': ['CASH_IN', 'CASH_OUT', 'DEBIT', 'PAYMENT', 'TRANSFER'],
        })

    except Exception as e:
        error_context = {
            'error': str(e),
            'error_type': type(e).__name__,
        }
        return render(request, 'performance_dashboard/error.html', error_context, status=500)
