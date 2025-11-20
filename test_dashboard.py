#!/usr/bin/env python3
"""
Test script to verify the dashboard works with real data.
Run this directly: python3 test_dashboard.py
"""

import os
import sys
import django

# Add project directory to path
project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_dir)

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Now test the view
print("\n" + "="*70)
print("Testing Fraud Detection Dashboard")
print("="*70 + "\n")

try:
    from performance_dashboard.cache import get_cached_data
    
    print("Step 1: Loading and training model...")
    print("(This may take 1-2 minutes on first run)\n")
    
    data = get_cached_data()
    
    print("\n✓ Model trained successfully!\n")
    print("Dashboard data keys:", list(data.keys()))
    print("\nSample values:")
    print(f"  - Optimal threshold: {data['optimal_threshold']:.4f}")
    print(f"  - Number of thresholds: {len(data['thresholds'])}")
    print(f"  - Number of features analyzed: {len(data['features'])}")
    print(f"  - Non-fraud probability bins: {len(data['non_fraud_counts'])} bins")
    print(f"  - Fraud probability bins: {len(data['fraud_counts'])} bins")
    
    print("\n" + "="*70)
    print("✓ All tests passed! Dashboard is ready.")
    print("="*70)
    print("\nTo view the dashboard, run:")
    print("  python3 manage.py runserver")
    print("\nThen open: http://127.0.0.1:8000/\n")

except Exception as e:
    print(f"\n✗ Error: {type(e).__name__}")
    print(f"Details: {str(e)}\n")
    import traceback
    traceback.print_exc()
    sys.exit(1)
