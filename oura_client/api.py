"""Oura Ring v2 API client"""

from __future__ import annotations

import os
import requests
from typing import Callable, List, Optional
from datetime import date
from .models import Sleep, Readiness, Activity, DailyStress
from .oauth import OuraOAuthConnection


class OuraClient:
    """Client for Oura Ring v2 API
    
    Usage:
        client = OuraClient.from_oauth()  # Uses saved OAuth connection
        client = OuraClient(api_token="your_token")  # Explicit bearer token
        
        sleep = client.get_sleep(start_date="2026-04-01", end_date="2026-04-14")
        readiness = client.get_readiness(start_date="2026-04-01", end_date="2026-04-14")
    """
    
    BASE_URL = "https://api.ouraring.com/v2/usercollection"
    
    def __init__(
        self,
        api_token: Optional[str] = None,
        access_token_provider: Optional[Callable[[], str]] = None,
    ):
        """Initialize Oura client
        
        Args:
            api_token: Explicit bearer token. Environment fallback is
                ``OURA_API_TOKEN`` for legacy deployments.
            access_token_provider: Callable that returns a current bearer token.
                Use this for OAuth refresh-token based connections.
        """
        self.api_token = api_token or os.getenv("OURA_API_TOKEN")
        self.access_token_provider = access_token_provider
        if not self.api_token and not self.access_token_provider:
            raise ValueError(
                "Oura bearer token required. Use OuraClient.from_oauth(), "
                "set OURA_API_TOKEN for legacy deployments, or pass api_token."
            )
        
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })

    @classmethod
    def from_oauth(cls, connection: Optional[OuraOAuthConnection] = None) -> "OuraClient":
        """Create a client backed by a saved OAuth connection."""
        connection = connection or OuraOAuthConnection()
        return cls(access_token_provider=connection.access_token)
    
    def _get(self, endpoint: str, params: dict) -> dict:
        """Make GET request to Oura API
        
        Args:
            endpoint: API endpoint (e.g., "sleep", "daily_readiness")
            params: Query parameters
            
        Returns:
            JSON response as dict
        """
        url = f"{self.BASE_URL}/{endpoint}"
        token = self.access_token_provider() if self.access_token_provider else self.api_token
        self.session.headers.update({"Authorization": f"Bearer {token}"})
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
