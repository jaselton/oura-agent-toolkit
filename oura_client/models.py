"""Oura data models"""

from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class Sleep:
    """Oura sleep session data
    
    Key fields:
        total_sleep_duration: Total sleep time in seconds
        efficiency: Sleep efficiency percentage (0-100)
        average_hrv: Average HRV in milliseconds
        average_heart_rate: Average HR in bpm
        deep_sleep_duration: Deep sleep in seconds
        rem_sleep_duration: REM sleep in seconds
    """
    id: str
    day: str
    total_sleep_duration: Optional[int] = None
    efficiency: Optional[int] = None
    average_hrv: Optional[int] = None
    average_heart_rate: Optional[float] = None
    deep_sleep_duration: Optional[int] = None
    rem_sleep_duration: Optional[int] = None
    light_sleep_duration: Optional[int] = None
    awake_time: Optional[int] = None
    bedtime_start: Optional[str] = None
    bedtime_end: Optional[str] = None
    latency: Optional[int] = None
    average_breath: Optional[float] = None
    heart_rate: Optional[Dict[str, Any]] = None
    hrv: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        """Extract nested data if present"""
        pass


@dataclass
class ReadinessContributors:
    """Readiness score contributors"""
    activity_balance: Optional[int] = None
    body_temperature: Optional[int] = None
    hrv_balance: Optional[int] = None
    previous_day_activity: Optional[int] = None
    previous_night: Optional[int] = None
    recovery_index: Optional[int] = None
    resting_heart_rate: Optional[int] = None
    sleep_balance: Optional[int] = None


@dataclass
class Readiness:
    """Oura daily readiness data
    
    Key fields:
        score: Overall readiness score (0-100)
        contributors: Breakdown of factors affecting readiness
    """
    id: str
    day: str
    score: Optional[int] = None
    temperature_deviation: Optional[float] = None
    temperature_trend_deviation: Optional[float] = None
    timestamp: Optional[str] = None
    contributors: Optional[ReadinessContributors] = None
    
    def __post_init__(self):
        """Convert contributors dict to ReadinessContributors object"""
        if self.contributors and isinstance(self.contributors, dict):
            self.contributors = ReadinessContributors(**self.contributors)


@dataclass
class Activity:
    """Oura daily activity data
    
    Key fields:
        steps: Step count
        total_calories: Total calories burned
        active_calories: Active calories burned
        met_min_high: High-intensity activity minutes
    """
    id: str
    day: str
    score: Optional[int] = None
    active_calories: Optional[int] = None
    total_calories: Optional[int] = None
    steps: Optional[int] = None
    equivalent_walking_distance: Optional[int] = None
    high_activity_met_minutes: Optional[int] = None
    high_activity_time: Optional[int] = None
    medium_activity_met_minutes: Optional[int] = None
    medium_activity_time: Optional[int] = None
    low_activity_met_minutes: Optional[int] = None
    low_activity_time: Optional[int] = None
    sedentary_met_minutes: Optional[int] = None
    sedentary_time: Optional[int] = None
    inactivity_alerts: Optional[int] = None
    average_met_minutes: Optional[float] = None
    class_5_min: Optional[str] = None
    met: Optional[Dict[str, Any]] = None
    timestamp: Optional[str] = None
    
    # Legacy field names for backward compatibility
    @property
    def met_min_high(self) -> Optional[int]:
        """Alias for high_activity_met_minutes"""
        return self.high_activity_met_minutes


@dataclass
class DailyStress:
    """Oura daily stress data
    
    Key fields:
        stress_high: Percentage of day in high stress (0-100)
        recovery_high: Percentage of day in recovery (0-100)
    """
    id: str
    day: str
    stress_high: Optional[int] = None
    recovery_high: Optional[int] = None
    day_summary: Optional[str] = None
