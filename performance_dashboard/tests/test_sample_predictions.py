import os
import csv
import pandas as pd
import pytest

from performance_dashboard.cache import get_cached_data


THRESHOLD = 0.9964256882667542


def build_sample_dataframe():
    """Create DataFrame with 5 original + 10 edge-case transactions (raw columns)."""
    rows = [
        # --- Original 5 samples (IDs 1-5) ---
        # ID, step, type, amount, oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest, expected
        (1, 300, 'TRANSFER', 10000.00, 10000.00, 0.00, 5000.00, 15000.00, 1),
        (2, 300, 'CASH_OUT', 5000.00, 10000.00, 5000.00, 0.00, 0.00, 0),
        (3, 100, 'PAYMENT', 500.00, 8000.00, 7500.00, 200.00, 700.00, 0),
        (4, 500, 'TRANSFER', 100.00, 50000.00, 49900.00, 10000.00, 10100.00, 0),
        (5, 600, 'TRANSFER', 200000.00, 200000.00, 0.00, 10.00, 10.00, 1),
        
        # --- A. Legitimate transactions (IDs 6-9, EXPECTED_LABEL = 0) ---
        # No full_transfer, no zero_balance_transfer violations
        (6, 400, 'TRANSFER', 1000.00, 1500.00, 500.00, 2000.00, 3000.00, 0),
        (7, 500, 'CASH_IN', 50000.00, 1000.00, 51000.00, 0.00, 0.00, 0),
        (8, 200, 'PAYMENT', 500.00, 2000.00, 1500.00, 0.00, 0.00, 0),
        (9, 120, 'TRANSFER', 1.00, 10000.00, 9999.00, 5000.00, 5001.00, 0),
        
        # --- B. Fraud transactions (IDs 10-15, EXPECTED_LABEL = 1) ---
        # Violations: is_full_transfer and/or is_zero_balance_transfer
        (10, 450, 'TRANSFER', 50000.00, 50000.00, 0.00, 10000.00, 60000.00, 1),
        (11, 550, 'CASH_OUT', 20000.00, 0.00, 0.00, 5000.00, 1000.00, 1),
        (12, 300, 'TRANSFER', 10.00, 10.00, 0.00, 0.00, 10.00, 1),
        (13, 600, 'CASH_OUT', 5000.00, 5000.00, 0.00, 1000.00, 2000.00, 1),
        (14, 700, 'TRANSFER', 10000.00, 10000.00, 0.00, 50000.00, 60000.00, 1),
        (15, 800, 'CASH_OUT', 100000.00, 100000.00, 0.00, 0.00, 0.00, 1),
    ]

    df = pd.DataFrame(rows, columns=[
        'ID', 'step', 'type', 'amount', 'oldbalanceOrg', 'newbalanceOrig', 'oldbalanceDest', 'newbalanceDest', 'EXPECTED_LABEL'
    ])
    return df


def preprocess_for_model(df_raw, feature_columns):
    """
    Recreate the same feature engineering used during training and return a
    DataFrame with columns in the exact order of `feature_columns`.
    """
    df = df_raw.copy()

    # Engineered features
    df['hour_of_day'] = df['step'] % 24
    df['day_of_week'] = (df['step'] // 24) % 7
    df['is_origin_balance_broken'] = ((df['oldbalanceOrg'] - df['newbalanceOrig'] - df['amount']) != 0).astype(int)
    df['is_dest_balance_broken'] = ((df['newbalanceDest'] - df['oldbalanceDest'] - df['amount']) != 0).astype(int)
    df['is_zero_balance_transfer'] = ((df['oldbalanceOrg'] == 0) & (df['amount'] > 0)).astype(int)
    df['is_full_transfer'] = ((df['oldbalanceOrg'] == df['amount']) & (df['newbalanceOrig'] == 0)).astype(int)

    # Prepare output rows
    rows = []
    for _, r in df.iterrows():
        row = {c: 0 for c in feature_columns}

        # numeric/engineered fields
        if 'amount' in row:
            row['amount'] = float(r['amount'])
        if 'hour_of_day' in row:
            row['hour_of_day'] = int(r['hour_of_day'])
        if 'day_of_week' in row:
            row['day_of_week'] = int(r['day_of_week'])
        if 'is_origin_balance_broken' in row:
            row['is_origin_balance_broken'] = int(r['is_origin_balance_broken'])
        if 'is_dest_balance_broken' in row:
            row['is_dest_balance_broken'] = int(r['is_dest_balance_broken'])
        if 'is_zero_balance_transfer' in row:
            row['is_zero_balance_transfer'] = int(r['is_zero_balance_transfer'])
        if 'is_full_transfer' in row:
            row['is_full_transfer'] = int(r['is_full_transfer'])

        # One-hot for type: training used get_dummies with drop_first=True; but we
        # simply set the explicit dummy column if present in feature_columns.
        type_col = f"type_{r['type']}"
        if type_col in row:
            row[type_col] = 1

        rows.append(row)

    df_input = pd.DataFrame(rows, columns=feature_columns)
    return df_input


def write_results(results_df, out_path):
    # Prefer CSV for portability
    results_df.to_csv(out_path, index=False)


def test_sample_predictions_creates_summary(tmp_path):
    """
    Pytest test that loads cached model artifacts, runs predictions on 5 sample
    transactions, writes `prediction_summary.csv` and asserts it exists and has 5 rows.
    """
    # Ensure cache/model artifacts are available (this will trigger training if needed)
    cached = get_cached_data()
    assert isinstance(cached, dict), "Cached payload should be a dict containing 'artifacts'"

    artifacts = cached.get('artifacts')
    assert artifacts is not None, "Model artifacts are required for this test"

    model = artifacts['model']
    feature_columns = artifacts['feature_columns']

    # Build samples and preprocess
    df_raw = build_sample_dataframe()
    df_input = preprocess_for_model(df_raw, feature_columns)

    # Predict probabilities
    probs = model.predict_proba(df_input)[:, 1]
    preds = (probs >= THRESHOLD).astype(int)

    # Assemble results
    results = []
    for i, orig in df_raw.iterrows():
        print(
        f"[TEST] ID={int(orig['ID'])} | Type={orig['type']} | "
        f"Amount={orig['amount']} | Prob={probs[i]:.6f} | "
        f"Pred={int(preds[i])} | Expected={int(orig['EXPECTED_LABEL'])}"
        )

        results.append({
            'ID': int(orig['ID']),
            'Type': orig['type'],
            'Amount': float(orig['amount']),
            'Prob (Fraud)': float(probs[i]),
            'Predicted Label': int(preds[i]),
            'EXPECTED_LABEL': int(orig['EXPECTED_LABEL']),
            'Match?': bool(int(preds[i]) == int(orig['EXPECTED_LABEL']))
        })

    results_df = pd.DataFrame(results, columns=['ID', 'Type', 'Amount', 'Prob (Fraud)', 'Predicted Label', 'EXPECTED_LABEL', 'Match?'])

    out_file = tmp_path / 'prediction_summary.csv'
    write_results(results_df, str(out_file))

    # Assertions
    assert out_file.exists(), "prediction_summary.csv should be created"
    df_out = pd.read_csv(out_file)
    assert len(df_out) == 15, "Output CSV should contain 15 rows (5 original + 10 edge-cases)"

    # Save a copy to repository root for quick inspection as well (optional)
    repo_out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'prediction_summary.csv')
    try:
        results_df.to_csv(repo_out, index=False)
    except Exception:
        # Non-fatal if writing to repo root fails in CI or permissioned env
        pass

@pytest.mark.parametrize("sample_index", range(15))
def test_single_prediction(sample_index):
    cached = get_cached_data()
    model = cached["artifacts"]["model"]
    feature_columns = cached["artifacts"]["feature_columns"]

    df_raw = build_sample_dataframe()
    df_input = preprocess_for_model(df_raw, feature_columns)

    # Predict for one sample only
    prob = model.predict_proba(df_input.iloc[[sample_index]])[0][1]
    pred = int(prob >= THRESHOLD)
    expected = int(df_raw.iloc[sample_index]["EXPECTED_LABEL"])

    print(
        f"[CASE {sample_index+1}] prob={prob:.6f}, pred={pred}, expected={expected}"
    )

    # Check correctness
    assert pred == expected

import logging
import os
import pytest

# =========================================
# 1. Setup logging (console + file)
# =========================================

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(),  # in ra console
        logging.FileHandler(f"{LOG_DIR}/test_run.log", mode='w')  # ghi ra file
    ]
)

logger = logging.getLogger(__name__)


# =========================================
# 2. Fake model function (bạn thay bằng model thật)
# =========================================
def run_model_and_predict(sample_index: int):
    """Fake model — bạn thay bằng model thật."""
    return {
        "sample_index": sample_index,
        "prediction": sample_index * 2,  
        "status": "ok"
    }


# =========================================
# 3. Test chính: chạy toàn bộ samples + log chi tiết
# =========================================
def test_sample_predictions_creates_summary():
    logger.info("🚀 BẮT ĐẦU TEST CHÍNH")

    results = []

    for i in range(15):
        logger.info(f"▶ Running prediction for sample {i}")
        pred = run_model_and_predict(i)
        results.append(pred)

        # ghi ra file riêng cho từng sample
        with open(f"{LOG_DIR}/sample_{i}.txt", "w") as f:
            f.write(str(pred))

        assert pred is not None
        assert "prediction" in pred

    logger.info("🎉 HOÀN THÀNH TEST CHÍNH")
    assert len(results) == 15


# =========================================
# 4. 15 test nhỏ – pytest parametrize
# =========================================
@pytest.mark.parametrize("sample_index", list(range(15)))
def test_single_sample_prediction(sample_index):
    logger.info(f"🔍 TEST SAMPLE {sample_index}")

    pred = run_model_and_predict(sample_index)

    assert pred is not None
    assert isinstance(pred["prediction"], int)


# =========================================
# 5. Test logging hoạt động (Bổ sung)
# =========================================
def test_logging_file_exists():
    logger.info("Checking if log file exists...")
    assert os.path.exists(f"{LOG_DIR}/test_run.log")
