"""Sleep quality analysis and recommendations

Analyzes recent sleep data and provides actionable recommendations.

Usage:
    python sleep_analysis.py
    python sleep_analysis.py --days 14
    
Requirements:
    - Saved OAuth connection from `oura-connect`
    - Active Oura subscription with recent data
"""

import sys
import os
import argparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from oura_client import OuraClient
from datetime import date, timedelta


def analyze_sleep_quality(days: int = 7) -> dict:
    """Analyze sleep quality over recent period
    
    Args:
        days: Number of days to analyze (default 7)
        
    Returns:
        dict with sleep metrics and recommendations
    """
    client = OuraClient.from_oauth()
    end = date.today()
    start = end - timedelta(days=days)
    
    try:
        sleep_data = client.get_sleep(start_date=start, end_date=end)
        
        if not sleep_data:
            return {
                "avg_duration": None,
                "avg_efficiency": None,
                "avg_hrv": None,
                "recommendation": "No sleep data available."
            }
        
        # Calculate averages
        durations = [s.total_sleep_duration for s in sleep_data if s.total_sleep_duration]
        efficiencies = [s.efficiency for s in sleep_data if s.efficiency]
        hrvs = [s.average_hrv for s in sleep_data if s.average_hrv]
        deep_sleep = [s.deep_sleep_duration for s in sleep_data if s.deep_sleep_duration]
        
        avg_duration = sum(durations) / len(durations) / 3600 if durations else None
        avg_efficiency = sum(efficiencies) / len(efficiencies) if efficiencies else None
        avg_hrv = sum(hrvs) / len(hrvs) if hrvs else None
        avg_deep = sum(deep_sleep) / len(deep_sleep) / 3600 if deep_sleep else None
        
        # Generate recommendation
        issues = []
        if avg_duration and avg_duration < 7:
            issues.append(f"Duration low ({avg_duration:.1f}h) — target 7-9 hours")
        if avg_efficiency and avg_efficiency < 85:
            issues.append(f"Efficiency low ({avg_efficiency:.0f}%) — optimize sleep environment")
        if avg_deep and avg_deep < 1.5:
            issues.append(f"Deep sleep low ({avg_deep:.1f}h) — avoid alcohol, cool bedroom")
        
        if not issues:
            recommendation = "✅ Sleep quality is good. Maintain current habits."
        else:
            recommendation = "⚠️ Sleep quality issues detected:\n  - " + "\n  - ".join(issues)
        
        return {
            "avg_duration": avg_duration,
            "avg_efficiency": avg_efficiency,
            "avg_hrv": avg_hrv,
            "avg_deep": avg_deep,
            "days_analyzed": len(sleep_data),
            "recommendation": recommendation
        }
    
    except Exception as e:
        return {
            "avg_duration": None,
            "avg_efficiency": None,
            "avg_hrv": None,
            "recommendation": f"Error fetching data: {str(e)}"
        }


def main():
    parser = argparse.ArgumentParser(description="Analyze sleep quality")
    parser.add_argument("--days", type=int, default=7, help="Number of days to analyze")
    args = parser.parse_args()
    
    analysis = analyze_sleep_quality(days=args.days)
    
    print("\n" + "="*50)
    print(f"SLEEP QUALITY ANALYSIS ({args.days} days)")
    print("="*50)
    
    if analysis['avg_duration']:
        print(f"Average duration: {analysis['avg_duration']:.1f} hours")
    if analysis['avg_efficiency']:
        print(f"Average efficiency: {analysis['avg_efficiency']:.0f}%")
    if analysis['avg_deep']:
        print(f"Average deep sleep: {analysis['avg_deep']:.1f} hours")
    if analysis['avg_hrv']:
        print(f"Average HRV: {analysis['avg_hrv']:.0f} ms")
    
    print()
    print(analysis['recommendation'])
    print("="*50 + "\n")
    
    # BMAL1 GG genetic note
    print("💡 TIP: If you have BMAL1 GG genotype (weak circadian rhythm),")
    print("   use strict sleep schedule (same bedtime every night) and")
    print("   bright morning light within 30 min of waking.")
    print()


if __name__ == "__main__":
    main()
