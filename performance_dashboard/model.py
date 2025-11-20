"""
Model module for fraud detection dashboard.

This module encapsulates the XGBoost model training, threshold optimization,
and performance metric computation. It loads data from the CSV, trains the model,
and returns performance metrics ready for visualization in the dashboard.
"""

import os
import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_curve
import statistics


# Get project root directory (parent of the app directory)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_FILE = os.path.join(PROJECT_ROOT, "Synthetic_Financial_datasets_log.csv")


def load_and_preprocess_data():
    """
    Load and preprocess the financial dataset.
    
    Returns:
        tuple: (X_features, y_final, df_clean, df_processed)
    """
    print("Loading CSV...")
    try:
        df = pd.read_csv(CSV_FILE)
    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found at {CSV_FILE}")
    
    # Handle NaN values
    df['oldbalanceDest'] = df['oldbalanceDest'].fillna(0.0)
    df['newbalanceDest'] = df['newbalanceDest'].fillna(0.0)
    y_target = df['isFraud']
    
    nan_indices = y_target[y_target.isna()].index
    df_clean = df.drop(nan_indices)
    y_target_clean = y_target.drop(nan_indices)
    
    # Feature engineering
    df_clean['hour_of_day'] = df_clean['step'] % 24
    df_clean['day_of_week'] = (df_clean['step'] // 24) % 7
    df_clean['is_origin_balance_broken'] = (
        (df_clean['oldbalanceOrg'] - df_clean['newbalanceOrig'] - df_clean['amount']) != 0
    ).astype(int)
    df_clean['is_dest_balance_broken'] = (
        (df_clean['newbalanceDest'] - df_clean['oldbalanceDest'] - df_clean['amount']) != 0
    ).astype(int)
    df_clean['is_zero_balance_transfer'] = np.where(
        (df_clean['oldbalanceOrg'] == 0) & (df_clean['amount'] > 0), 1, 0
    )
    df_clean['is_full_transfer'] = np.where(
        (df_clean['oldbalanceOrg'] == df_clean['amount']) & (df_clean['newbalanceOrig'] == 0), 1, 0
    )
    
    # One-hot encode 'type'
    df_processed = pd.get_dummies(df_clean, columns=['type'], drop_first=True)
    
    # Prepare features and target
    X_features = df_processed.drop(columns=[
        'isFraud', 'step', 'nameOrig', 'nameDest',
        'oldbalanceOrg', 'newbalanceOrig', 'oldbalanceDest', 'newbalanceDest'
    ])
    y_final = y_target_clean
    
    return X_features, y_final, df_clean, df_processed


def train_xgboost_model(X_features, y_final):
    """
    Train XGBoost model on the fraud detection dataset.
    
    Args:
        X_features: Feature matrix
        y_final: Target vector
        
    Returns:
        tuple: (model, X_test, y_test, y_probs)
    """
    print("Training XGBoost model...")
    X_train, X_test, y_train, y_test = train_test_split(
        X_features, y_final, test_size=0.3, random_state=42, stratify=y_final
    )
    
    count_neg = y_train.value_counts()[0]
    count_pos = y_train.value_counts()[1]
    scale_pos_weight_value = count_neg / count_pos
    
    xgb_model = XGBClassifier(
        objective='binary:logistic',
        n_estimators=100,
        random_state=42,
        scale_pos_weight=scale_pos_weight_value,
        use_label_encoder=False,
        eval_metric='logloss',
        verbosity=0
    )
    xgb_model.fit(X_train, y_train)
    
    y_probs = xgb_model.predict_proba(X_test)[:, 1]
    
    return xgb_model, X_test, y_test, y_probs


def compute_optimal_threshold(y_test, y_probs):
    """
    Compute optimal threshold based on F1-score.
    
    Args:
        y_test: Ground truth labels
        y_probs: Predicted probabilities
        
    Returns:
        tuple: (thresholds, precision, recall, fscores, optimal_threshold)
    """
    print("Computing optimal threshold...")
    precision, recall, thresholds = precision_recall_curve(y_test, y_probs)
    
    # Compute F1-scores (safe division)
    fscores = np.where(
        (precision + recall) == 0,
        0,
        (2 * precision * recall) / (precision + recall)
    )
    thresholds = np.append(thresholds, 1.0)
    
    ix = np.argmax(fscores)
    optimal_threshold = thresholds[ix]
    
    print(f"Optimal threshold: {optimal_threshold:.4f}, Best F1: {fscores[ix]:.4f}")
    
    return thresholds, precision, recall, fscores, optimal_threshold


def compute_probability_distributions(y_probs, y_test):
    """
    Compute probability distribution histograms for fraud vs non-fraud.
    
    Args:
        y_probs: Predicted probabilities
        y_test: Ground truth labels
        
    Returns:
        dict: Contains bin edges and counts for both classes
    """
    print("Computing probability distributions...")
    non_fraud_probs = y_probs[y_test == 0].tolist()
    fraud_probs = y_probs[y_test == 1].tolist()
    
    n_bins = 25
    bin_edges = [i / n_bins for i in range(0, n_bins + 1)]
    
    def counts_for_bins(values, edges):
        counts = [0] * (len(edges) - 1)
        for v in values:
            if v == edges[-1]:
                counts[-1] += 1
                continue
            for i in range(len(edges) - 1):
                if edges[i] <= v < edges[i + 1]:
                    counts[i] += 1
                    break
        return counts
    
    non_fraud_counts = counts_for_bins(non_fraud_probs, bin_edges)
    fraud_counts = counts_for_bins(fraud_probs, bin_edges)
    
    return {
        'bin_edges': bin_edges,
        'non_fraud_counts': non_fraud_counts,
        'fraud_counts': fraud_counts,
    }


def compute_fn_vs_tp_analysis(y_test, y_probs, X_test, df_clean, optimal_threshold, df_processed):
    """
    Analyze features comparing False Negatives vs True Positives.
    
    Args:
        y_test: Ground truth labels
        y_probs: Predicted probabilities
        X_test: Test features
        df_clean: Original cleaned dataframe
        optimal_threshold: Optimal decision threshold
        df_processed: Processed dataframe with engineered features
        
    Returns:
        list: Feature statistics for TP vs FN
    """
    print("Analyzing FN vs TP features...")
    
    y_pred_optimized = (y_probs >= optimal_threshold).astype(int)
    
    # Find True Positives: y_test=1 AND y_pred=1
    tp_mask = (y_test == 1) & (y_pred_optimized == 1)
    tp_indices = y_test[tp_mask].index
    
    # Find False Negatives: y_test=1 AND y_pred=0
    fn_mask = (y_test == 1) & (y_pred_optimized == 0)
    fn_indices = y_test[fn_mask].index
    
    print(f"True Positives (TP): {len(tp_indices)}, False Negatives (FN): {len(fn_indices)}")
    
    # Define features to analyze
    feature_names = ['amount', 'hour_of_day', 'is_zero_balance_transfer']
    
    features_data = []
    
    for feature_name in feature_names:
        tp_values = []
        fn_values = []
        
        # Gather TP values
        for idx in tp_indices:
            if idx in df_processed.index:
                val = df_processed.loc[idx, feature_name]
                if pd.notna(val):
                    tp_values.append(float(val))
        
        # Gather FN values
        for idx in fn_indices:
            if idx in df_processed.index:
                val = df_processed.loc[idx, feature_name]
                if pd.notna(val):
                    fn_values.append(float(val))
        
        if tp_values and fn_values:
            tp_sorted = sorted(tp_values)
            fn_sorted = sorted(fn_values)
            
            feature_data = {
                'name': feature_name,
                'tp_values': tp_values,
                'fn_values': fn_values,
                'tp_median': statistics.median(tp_sorted),
                'fn_median': statistics.median(fn_sorted),
                'tp_mean': statistics.mean(tp_values),
                'fn_mean': statistics.mean(fn_values),
                'tp_q1': tp_sorted[len(tp_sorted) // 4],
                'tp_q3': tp_sorted[3 * len(tp_sorted) // 4],
                'fn_q1': fn_sorted[len(fn_sorted) // 4],
                'fn_q3': fn_sorted[3 * len(fn_sorted) // 4],
            }
            features_data.append(feature_data)
    
    return features_data


def get_dashboard_data():
    """
    Main function to fetch all data needed for the dashboard.
    
    Returns:
        dict: All metrics and data for visualization
    """
    print("\n=== Loading and training fraud detection model ===\n")
    
    # Load and preprocess
    X_features, y_final, df_clean, df_processed = load_and_preprocess_data()
    
    # Train model
    xgb_model, X_test, y_test, y_probs = train_xgboost_model(X_features, y_final)
    
    # Compute metrics
    thresholds, precision, recall, fscores, optimal_threshold = compute_optimal_threshold(y_test, y_probs)
    prob_dist = compute_probability_distributions(y_probs, y_test)
    features_analysis = compute_fn_vs_tp_analysis(
        y_test, y_probs, X_test, df_clean, optimal_threshold, df_processed
    )
    
    # Prepare final context
    context = {
        'thresholds': [round(float(x), 2) for x in thresholds],
        'precision': [round(float(x), 4) for x in precision],
        'recall': [round(float(x), 4) for x in recall],
        'fscores': [round(float(x), 4) for x in fscores],
        'optimal_threshold': float(optimal_threshold),
        'prob_bins': prob_dist['bin_edges'],
        'non_fraud_counts': prob_dist['non_fraud_counts'],
        'fraud_counts': prob_dist['fraud_counts'],
        'features': features_analysis,
    }
    
    print("\n=== Dashboard data ready ===\n")
    return context


def get_full_cache():
    """
    Train model and return both the dashboard context and model artifacts
    needed for inference (so we train once and cache everything).

    Returns:
        dict: {
            'dashboard_context': { ... },
            'artifacts': {
                'model': trained XGB model,
                'feature_columns': list of feature column names (in order),
                'optimal_threshold': float
            }
        }
    """
    print("\n=== Loading and training model (full cache with artifacts) ===\n")

    # Load and preprocess
    X_features, y_final, df_clean, df_processed = load_and_preprocess_data()

    # Keep feature column order
    feature_columns = list(X_features.columns)

    # Train model
    xgb_model, X_test, y_test, y_probs = train_xgboost_model(X_features, y_final)

    # Compute metrics
    thresholds, precision, recall, fscores, optimal_threshold = compute_optimal_threshold(y_test, y_probs)
    prob_dist = compute_probability_distributions(y_probs, y_test)
    features_analysis = compute_fn_vs_tp_analysis(
        y_test, y_probs, X_test, df_clean, optimal_threshold, df_processed
    )

    # Dashboard context (serializable)
    dashboard_context = {
        'thresholds': [round(float(x), 2) for x in thresholds],
        'precision': [round(float(x), 4) for x in precision],
        'recall': [round(float(x), 4) for x in recall],
        'fscores': [round(float(x), 4) for x in fscores],
        'optimal_threshold': float(optimal_threshold),
        'prob_bins': prob_dist['bin_edges'],
        'non_fraud_counts': prob_dist['non_fraud_counts'],
        'fraud_counts': prob_dist['fraud_counts'],
        'features': features_analysis,
    }

    artifacts = {
        'model': xgb_model,
        'feature_columns': feature_columns,
        'optimal_threshold': float(optimal_threshold),
    }

    print("\n=== Full cache ready ===\n")
    return {'dashboard_context': dashboard_context, 'artifacts': artifacts}
