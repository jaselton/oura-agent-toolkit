"""Quick test to verify Oura API connection

Usage:
    export OURA_API_TOKEN="your_token_here"
    python test_connection.py
"""

from oura_client import OuraClient
from datetime import date, timedelta

def test_connection():
    """Test Oura API connection and print recent data"""
    print("\n" + "="*50)
    print("OURA API CONNECTION TEST")
    print("="*50)
    
    try:
        client = OuraClient()
        print("✅ API token loaded")
        
        # Test readiness endpoint
        today = date.today()
        yesterday = today - timedelta(days=1)
        
        print(f"\nFetching data for {yesterday}...")
        
        readiness = client.get_readiness(start_date=yesterday, end_date=yesterday)
        if readiness:
            r = readiness[0]
            print(f"✅ Readiness: {r.score}/100")
            if r.contributors:
                print(f"   HRV Balance: {r.contributors.hrv_balance}/100")
        
        sleep = client.get_sleep(start_date=yesterday, end_date=yesterday)
        if sleep:
            s = sleep[0]
            duration = s.total_sleep_duration / 3600 if s.total_sleep_duration else 0
            print(f"✅ Sleep: {duration:.1f} hours ({s.efficiency}% efficiency)")
        
        print("\n" + "="*50)
        print("CONNECTION SUCCESSFUL")
        print("="*50 + "\n")
        
        return True
        
    except ValueError as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nMake sure OURA_API_TOKEN environment variable is set.")
        print("Get your token at: https://cloud.ouraring.com/personal-access-tokens\n")
        return False
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nCheck that:")
        print("1. Your API token is valid")
        print("2. You have an active Oura subscription")
        print("3. Your ring has synced recently\n")
        return False


if __name__ == "__main__":
    import sys
    success = test_connection()
    sys.exit(0 if success else 1)
