"""Training readiness based on HRV and recovery status

Checks today's Oura data and recommends training intensity.

Usage:
    python hrv_readiness.py
    
Requirements:
    - Saved OAuth connection from `oura-connect`
    - Active Oura subscription with recent data
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from oura_client import OuraClient
from datetime import date


# User-specific HRV threshold (set based on individual baseline)
# COMT Val/Val users: NEVER trust perceived energy — use HRV only
HRV_THRESHOLD = 55  # milliseconds


def should_train_hard() -> dict:
    """Check if user is ready for high-intensity training
    
    Returns:
        dict with keys:
            - ready: bool (True if ready for intensity)
            - hrv: int (HRV balance score 0-100)
            - readiness: int (overall readiness score 0-100)
            - recommendation: str (training recommendation)
    """
    client = OuraClient.from_oauth()
    today = date.today()
    
    try:
        readiness_data = client.get_readiness(start_date=today, end_date=today)
        
        if not readiness_data:
            return {
                "ready": False,
                "hrv": None,
                "readiness": None,
                "recommendation": "No Oura data available for today. Recovery day recommended."
            }
        
        r = readiness_data[0]
        hrv = r.contributors.hrv_balance if r.contributors else None
        score = r.score
        
        # Decision logic
        if hrv is None or score is None:
            ready = False
            rec = "Incomplete data. Recovery day recommended."
        elif hrv >= HRV_THRESHOLD and score >= 75:
            ready = True
            rec = "✅ Ready for high-intensity training"
        elif hrv >= 45 and score >= 65:
            ready = False
            rec = "⚠️ Moderate intensity OK — no PRs, no max efforts"
        else:
            ready = False
            rec = "🛑 Recovery day — Zone 2 only or rest"
        
        return {
            "ready": ready,
            "hrv": hrv,
            "readiness": score,
            "recommendation": rec
        }
    
    except Exception as e:
        return {
            "ready": False,
            "hrv": None,
            "readiness": None,
            "recommendation": f"Error fetching data: {str(e)}"
        }


def main():
    result = should_train_hard()
    
    print("\n" + "="*50)
    print("TRAINING READINESS CHECK")
    print("="*50)
    print(f"Date: {date.today()}")
    print(f"HRV Balance: {result['hrv']}/100" if result['hrv'] else "HRV: N/A")
    print(f"Readiness: {result['readiness']}/100" if result['readiness'] else "Readiness: N/A")
    print()
    print(result['recommendation'])
    print("="*50 + "\n")
    
    # COMT Val/Val warning if readiness is high but HRV is low
    if result['readiness'] and result['hrv']:
        if result['readiness'] >= 75 and result['hrv'] < HRV_THRESHOLD:
            print("🚨 COMT WARNING:")
            print("Your readiness score is high, but HRV is below threshold.")
            print("If you have COMT Val/Val genotype, you mask fatigue.")
            print("TRUST HRV, NOT PERCEIVED ENERGY.")
            print()


if __name__ == "__main__":
    main()
