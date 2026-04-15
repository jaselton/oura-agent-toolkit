"""Oura Ring v2 API client"""

import os
import requests
from typing import List, Optional
from datetime import date
from .models import Sleep, Readiness, Activity, DailyStress


class OuraClient:
    """Client for Oura Ring v2 API
    
    Usage:
        client = OuraClient()  # Uses OURA_API_TOKEN env var
        client = OuraClient(api_token="your_token")  # Explicit token
        
        sleep = client.get_sleep(start_date="2026-04-01", end_date="2026-04-14")
        readiness = client.get_readiness(start_date="2026-04-01", end_date="2026-04-14")
    """
    
    BASE_URL = "https://api.ouraring.com/v2/usercollection"
    
    def __init__(self, api_token: Optional[str] = None):
        """Initialize Oura client
        
        Args:
            api_token: Oura personal access token. If None, uses OURA_API_TOKEN env var.
        """
        self.api_token = api_token or os.getenv("OURA_API_TOKEN")
        if not self.api_token:
            raise ValueError(
                "Oura API token required. Set OURA_API_TOKEN env var or pass api_token parameter."
            )
        
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        })
    
    def _get(self, endpoint: str, params: dict) -> dict:
        """Make GET request to Oura API
        
        Args:
            endpoint: API endpoint (e.g., "sleep", "daily_readiness")
            params: Query parameters
            
        Returns:
            JSON response as dict
        """
        url = f"{self.BASE_URL}/{endpoint}"
        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def get_sleep(
        self, 
        start_date: str | date,
        end_date: str | date
    ) -> List[Sleep]:
        """Get sleep data for date range
        
        Args:
            start_date: Start date (YYYY-MM-DD string or date object)
            end_date: End date (YYYY-MM-DD string or date object)
            
        Returns:
            List of Sleep objects
        """
        if isinstance(start_date, date):
            start_date = start_date.isoformat()
        if isinstance(end_date, date):
            end_date = end_date.isoformat()
        
        params = {"start_date": start_date, "end_date": end_date}
        data = self._get("sleep", params)
        return [Sleep(**item) for item in data.get("data", [])]
    
    def get_readiness(
        self,
        start_date: str | date,
        end_date: str | date
    ) -> List[Readiness]:
        """Get daily readiness data for date range
        
        Args:
            start_date: Start date (YYYY-MM-DD string or date object)
            end_date: End date (YYYY-MM-DD string or date object)
            
        Returns:
            List of Readiness objects
        """
        if isinstance(start_date, date):
            start_date = start_date.isoformat()
        if isinstance(end_date, date):
            end_date = end_date.isoformat()
        
        params = {"start_date": start_date, "end_date": end_date}
        data = self._get("daily_readiness", params)
        return [Readiness(**item) for item in data.get("data", [])]
    
    def get_activity(
        self,
        start_date: str | date,
        end_date: str | date
    ) -> List[Activity]:
        """Get daily activity data for date range
        
        Args:
            start_date: Start date (YYYY-MM-DD string or date object)
            end_date: End date (YYYY-MM-DD string or date object)
            
        Returns:
            List of Activity objects
        """
        if isinstance(start_date, date):
            start_date = start_date.isoformat()
        if isinstance(end_date, date):
            end_date = end_date.isoformat()
        
        params = {"start_date": start_date, "end_date": end_date}
        data = self._get("daily_activity", params)
        return [Activity(**item) for item in data.get("data", [])]
    
    def get_stress(
        self,
        start_date: str | date,
        end_date: str | date
    ) -> List[DailyStress]:
        """Get daily stress data for date range
        
        Args:
            start_date: Start date (YYYY-MM-DD string or date object)
            end_date: End date (YYYY-MM-DD string or date object)
            
        Returns:
            List of DailyStress objects
        """
        if isinstance(start_date, date):
            start_date = start_date.isoformat()
        if isinstance(end_date, date):
            end_date = end_date.isoformat()
        
        params = {"start_date": start_date, "end_date": end_date}
        data = self._get("daily_stress", params)
        return [DailyStress(**item) for item in data.get("data", [])]
