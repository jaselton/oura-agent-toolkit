"""Training recommendations based on Oura data + genetic factors

Provides daily training recommendations considering:
- HRV (recovery status)
- Sleep quality
- Recent activity load
- Genetic factors (optional)

Usage:
    python training_recommendations.py
    
Requirements:
    - Saved OAuth connection from `oura-connect`
    - Active Oura subscription with recent data
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from oura_client import OuraClient
from datetime import date, timedelta


# User-specific thresholds (customize based on individual baselines)
HRV_THRESHOLD = 55  # milliseconds
READINESS_THRESHOLD = 75
EFFICIENCY_THRESHOLD = 85


def get_training_recommendation() -> dict:
    """Get today's training recommendation
    
    Returns:
        dict with:
            - recommendation: str (training recommendation)
            - intensity: str ("high", "moderate", "low", "rest")
            - reason: str (explanation)
            - hrv: int
            - readiness: int
            - sleep_efficiency: int
    """
    client = OuraClient.from_oauth()
    today = date.today()
    yesterday = today - timedelta(days=1)
    
    try:
        # Get readiness
        readiness_data = client.get_readiness(start_date=today, end_date=today)
        r = readiness_data[0] if readiness_data else None
        
        # Get last night's sleep
        sleep_data = client.get_sleep(start_date=yesterday, end_date=today)
        s = sleep_data[-1] if sleep_data else None
        
        # Extract metrics
        hrv = r.contributors.hrv_balance if r and r.contributors else None
        readiness = r.score if r else None
        efficiency = s.efficiency if s else None
        sleep_hrs = s.total_sleep_duration / 3600 if s and s.total_sleep_duration else None
        
        # Decision logic
        reasons = []
        
        if hrv is None or readiness is None:
            intensity = "rest"
            recommendation = "🛑 Rest day — incomplete Oura data"
            reasons.append("Insufficient data for training decision")
        
        elif hrv >= HRV_THRESHOLD and readiness >= READINESS_THRESHOLD:
            if efficiency and efficiency >= EFFICIENCY_THRESHOLD and sleep_hrs and sleep_hrs >= 7:
                intensity = "high"
                recommendation = "✅ HIGH INTENSITY — all systems go"
                reasons.append(f"HRV {hrv}/100 (threshold {HRV_THRESHOLD})")
                reasons.append(f"Readiness {readiness}/100")
                reasons.append(f"Sleep {sleep_hrs:.1f}h at {efficiency}% efficiency")
            else:
                intensity = "moderate"
                recommendation = "⚠️ MODERATE INTENSITY — good recovery but sleep quality low"
                reasons.append(f"HRV {hrv}/100 and readiness {readiness}/100 are good")
                if efficiency:
                    reasons.append(f"But sleep efficiency {efficiency}% (target {EFFICIENCY_THRESHOLD}%+)")
        
        elif hrv >= 45 and readiness >= 65:
            intensity = "moderate"
            recommendation = "⚠️ MODERATE INTENSITY — no PRs, no max efforts"
            reasons.append(f"HRV {hrv}/100 (below threshold {HRV_THRESHOLD})")
            reasons.append(f"Readiness {readiness}/100 (below target {READINESS_THRESHOLD})")
            reasons.append("Body is recovering but not fully ready")
        
        else:
            intensity = "low"
            recommendation = "🛑 RECOVERY DAY — Zone 2 only or complete rest"
            reasons.append(f"HRV {hrv}/100 (well below threshold)")
            reasons.append(f"Readiness {readiness}/100 (low)")
            reasons.append("Body needs recovery before intensity")
        
        return {
            "recommendation": recommendation,
            "intensity": intensity,
            "reason": " | ".join(reasons),
            "hrv": hrv,
            "readiness": readiness,
            "sleep_efficiency": efficiency,
            "sleep_hours": sleep_hrs
        }
    
    except Exception as e:
        return {
            "recommendation": f"Error: {str(e)}",
            "intensity": "rest",
            "reason": "Unable to fetch Oura data",
            "hrv": None,
            "readiness": None,
            "sleep_efficiency": None,
            "sleep_hours": None
        }


def main():
    rec = get_training_recommendation()
    
    print("\n" + "="*60)
    print("TRAINING RECOMMENDATION")
    print("="*60)
    print(f"Date: {date.today()}")
    print()
    print(rec['recommendation'])
    print()
    print("METRICS:")
    if rec['hrv']:
        print(f"  HRV Balance: {rec['hrv']}/100")
    if rec['readiness']:
        print(f"  Readiness: {rec['readiness']}/100")
    if rec['sleep_hours']:
        print(f"  Sleep: {rec['sleep_hours']:.1f} hours")
    if rec['sleep_efficiency']:
        print(f"  Efficiency: {rec['sleep_efficiency']}%")
    print()
    print("REASON:")
    print(f"  {rec['reason']}")
    print()
    
    # Genetic-specific guidance
    if rec['intensity'] == "high":
        print("TRAINING GUIDANCE:")
        print("  ✅ OK for:")
        print("     - Max effort sets")
        print("     - PR attempts")
        print("     - High-volume training")
        print("     - Speed work")
    elif rec['intensity'] == "moderate":
        print("TRAINING GUIDANCE:")
        print("  ⚠️ Modify:")
        print("     - Reduce volume by 20-30%")
        print("     - No max lifts or sprints")
        print("     - Technical work OK")
        print("     - Build work capacity, not peak power")
    elif rec['intensity'] == "low":
        print("TRAINING GUIDANCE:")
        print("  🛑 Limit to:")
        print("     - Zone 2 cardio (conversational pace)")
        print("     - Mobility/flexibility work")
        print("     - Technique drills (no load)")
        print("     - Active recovery swim/walk")
    else:
        print("TRAINING GUIDANCE:")
        print("  🛑 Full rest recommended")
    
    print()
    
    # COMT and IL-6 genetic warnings
    if rec['readiness'] and rec['hrv']:
        if rec['readiness'] >= 75 and rec['hrv'] < HRV_THRESHOLD:
            print("🚨 COMT Val/Val OVERRIDE:")
            print("   Readiness is high but HRV is low — you mask fatigue.")
            print("   TRUST HRV, NOT PERCEIVED ENERGY.")
            print()
    
    if rec['intensity'] in ["moderate", "high"]:
        print("💡 IL-6 GG users: Extended recovery required.")
        print("   No back-to-back high-intensity days.")
        print()
    
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
