#!/usr/bin/env python3
"""
Enhanced data fetching with retry logic, validation, and error handling.

This module provides an enhanced data fetcher that implements:
- Exponential backoff retry logic for API failures
- Comprehensive data quality validation for OHLC data
- Robust error handling for malformed responses
- Backward compatibility with existing fetch_ohlc function
- Detailed logging and statistics

Requirements addressed: 6.1, 6.3
"""
import time
import logging
from typing import Dict, List, Optional, Tuple
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import numpy as np
from interfaces import DataFetcherInterface

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnhancedDataFetcher(DataFetcherInterface):
    """Enhanced data fetcher with retry logic and validation."""
    
    def __init__(self, 
                 max_retries: int = 3, 
                 timeout: int = 30,
                 backoff_factor: float = 1.0,
                 base_url: str = "https://api.kraken.com/0/public/OHLC"):
        """
        Initialize the enhanced data fetcher.
        
        Args:
            max_retries: Maximum number of retry attempts
            timeout: Request timeout in seconds
            backoff_factor: Exponential backoff factor for retries
            base_url: Base URL for the API endpoint
        """
        self.max_retries = max_retries
        self.timeout = timeout
        self.backoff_factor = backoff_factor
        self.base_url = base_url
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """Create a requests session with retry configuration."""
        session = requests.Session()
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=self.max_retries,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"],
            backoff_factor=self.backoff_factor
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def fetch_ohlc(self, pair: str, interval: int, since: Optional[int] = None) -> pd.DataFrame:
        """
        Fetch OHLC data with retry logic and validation.
        
        Args:
            pair: Trading pair symbol (e.g., "ETHUSDT")
            interval: Candle interval in minutes
            since: Optional timestamp to fetch data from
            
        Returns:
            DataFrame with OHLC data
            
        Raises:
            RuntimeError: If API fails after all retries or data is invalid
            ValueError: If parameters are invalid
        """
        # Validate input parameters
        self._validate_fetch_parameters(pair, interval, since)
        
        params = {"pair": pair, "interval": interval}
        if since:
            params["since"] = since
        
        # Attempt to fetch data with retry logic
        for attempt in range(self.max_retries + 1):
            try:
                logger.info(f"Fetching OHLC data for {pair}, attempt {attempt + 1}")
                
                response = self.session.get(
                    self.base_url, 
                    params=params, 
                    timeout=self.timeout
                )
                response.raise_for_status()
                
                # Parse and validate response
                data = response.json()
                df = self._parse_response(data, pair)
                
                # Validate data quality
                if not self.validate_data_quality(df):
                    raise RuntimeError("Data quality validation failed")
                
                logger.info(f"Successfully fetched {len(df)} candles for {pair}")
                return df
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed on attempt {attempt + 1}: {e}")
                if attempt == self.max_retries:
                    raise RuntimeError(f"Failed to fetch data after {self.max_retries + 1} attempts: {e}")
                
                # Exponential backoff
                wait_time = self.backoff_factor * (2 ** attempt)
                logger.info(f"Waiting {wait_time} seconds before retry...")
                time.sleep(wait_time)
                
            except (ValueError, KeyError, RuntimeError) as e:
                logger.error(f"Data parsing/validation error: {e}")
                if attempt == self.max_retries:
                    raise RuntimeError(f"Data processing failed after {self.max_retries + 1} attempts: {e}")
                
                # Wait before retry for data issues too
                wait_time = self.backoff_factor * (2 ** attempt)
                time.sleep(wait_time)
    
    def _validate_fetch_parameters(self, pair: str, interval: int, since: Optional[int]) -> None:
        """Validate fetch parameters."""
        if not pair or not isinstance(pair, str):
            raise ValueError("Pair must be a non-empty string")
        
        if not isinstance(interval, int) or interval <= 0:
            raise ValueError("Interval must be a positive integer")
        
        if since is not None and (not isinstance(since, int) or since < 0):
            raise ValueError("Since must be a non-negative integer timestamp")
    
    def _parse_response(self, data: Dict, pair: str) -> pd.DataFrame:
        """Parse API response into DataFrame."""
        if data.get("error"):
            raise RuntimeError(f"Kraken API error: {data['error']}")
        
        result = data.get("result", {})
        if not result:
            raise RuntimeError("No result data in API response")
        
        # Auto-detect the pair key (Kraken sometimes returns different canonical pair names)
        keys = [k for k in result.keys() if k != "last"]
        if not keys:
            raise RuntimeError("No OHLC data returned in result")
        
        pair_key = keys[0]
        rows = result[pair_key]
        
        if not rows:
            raise RuntimeError("Empty OHLC data array")
        
        # Define expected columns
        cols = ["time", "open", "high", "low", "close", "vwap", "volume", "count"]
        
        try:
            df = pd.DataFrame(rows, columns=cols)
        except ValueError as e:
            raise RuntimeError(f"Failed to create DataFrame from API data: {e}")
        
        # Convert to numeric types with error handling
        for col in cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        
        # Check for conversion errors
        if df.isnull().any().any():
            null_cols = df.columns[df.isnull().any()].tolist()
            logger.warning(f"Found null values in columns after conversion: {null_cols}")
        
        # Convert epoch seconds to datetime
        try:
            df["datetime_utc"] = pd.to_datetime(df["time"], unit="s", utc=True)
        except Exception as e:
            raise RuntimeError(f"Failed to convert timestamps: {e}")
        
        return df
    
    def validate_data_quality(self, df: pd.DataFrame) -> bool:
        """
        Validate the quality and completeness of OHLC data.
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            True if data passes quality checks, False otherwise
        """
        if df is None or df.empty:
            logger.error("DataFrame is None or empty")
            return False
        
        # Check required columns
        required_cols = ["time", "open", "high", "low", "close", "volume", "datetime_utc"]
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            logger.error(f"Missing required columns: {missing_cols}")
            return False
        
        # Check for minimum number of rows
        if len(df) < 2:
            logger.error(f"Insufficient data: only {len(df)} rows")
            return False
        
        # Check for null values in critical columns
        critical_cols = ["open", "high", "low", "close"]
        for col in critical_cols:
            null_count = df[col].isnull().sum()
            if null_count > 0:
                logger.error(f"Found {null_count} null values in {col}")
                return False
        
        # Check for negative or zero prices
        for col in critical_cols:
            invalid_count = (df[col] <= 0).sum()
            if invalid_count > 0:
                logger.error(f"Found {invalid_count} non-positive values in {col}")
                return False
        
        # Check OHLC relationships (high >= low, high >= open, high >= close, low <= open, low <= close)
        invalid_hl = (df["high"] < df["low"]).sum()
        if invalid_hl > 0:
            logger.error(f"Found {invalid_hl} candles where high < low")
            return False
        
        invalid_ho = (df["high"] < df["open"]).sum()
        if invalid_ho > 0:
            logger.error(f"Found {invalid_ho} candles where high < open")
            return False
        
        invalid_hc = (df["high"] < df["close"]).sum()
        if invalid_hc > 0:
            logger.error(f"Found {invalid_hc} candles where high < close")
            return False
        
        invalid_lo = (df["low"] > df["open"]).sum()
        if invalid_lo > 0:
            logger.error(f"Found {invalid_lo} candles where low > open")
            return False
        
        invalid_lc = (df["low"] > df["close"]).sum()
        if invalid_lc > 0:
            logger.error(f"Found {invalid_lc} candles where low > close")
            return False
        
        # Check for duplicate timestamps
        duplicate_times = df["time"].duplicated().sum()
        if duplicate_times > 0:
            logger.warning(f"Found {duplicate_times} duplicate timestamps")
        
        # Check for chronological order
        if not df["time"].is_monotonic_increasing:
            logger.warning("Timestamps are not in chronological order")
        
        # Check for reasonable price ranges (detect obvious outliers)
        for col in critical_cols:
            q1 = df[col].quantile(0.25)
            q3 = df[col].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 3 * iqr
            upper_bound = q3 + 3 * iqr
            
            outliers = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
            if outliers > len(df) * 0.05:  # More than 5% outliers
                logger.warning(f"High number of outliers in {col}: {outliers}")
        
        # Check volume data
        if "volume" in df.columns:
            negative_volume = (df["volume"] < 0).sum()
            if negative_volume > 0:
                logger.error(f"Found {negative_volume} negative volume values")
                return False
        
        logger.info("Data quality validation passed")
        return True
    
    def get_data_statistics(self, df: pd.DataFrame) -> Dict[str, any]:
        """Get basic statistics about the fetched data."""
        if df is None or df.empty:
            return {}
        
        stats = {
            "total_candles": len(df),
            "date_range": {
                "start": df["datetime_utc"].min().isoformat() if not df["datetime_utc"].empty else None,
                "end": df["datetime_utc"].max().isoformat() if not df["datetime_utc"].empty else None
            },
            "price_range": {
                "min": float(df["low"].min()) if "low" in df.columns else None,
                "max": float(df["high"].max()) if "high" in df.columns else None
            },
            "volume_stats": {
                "total": float(df["volume"].sum()) if "volume" in df.columns else None,
                "average": float(df["volume"].mean()) if "volume" in df.columns else None
            },
            "data_quality": {
                "null_values": df.isnull().sum().to_dict(),
                "duplicate_timestamps": df["time"].duplicated().sum() if "time" in df.columns else 0
            }
        }
        
        return stats


def fetch_ohlc_enhanced(pair: str, interval: int = 1440, since: int = None) -> pd.DataFrame:
    """
    Enhanced wrapper function that maintains compatibility with existing code.
    
    This function provides the same interface as the original fetch_ohlc but with
    enhanced error handling, retry logic, and data validation.
    """
    fetcher = EnhancedDataFetcher()
    return fetcher.fetch_ohlc(pair, interval, since)


# Maintain backward compatibility
def fetch_ohlc(pair: str, interval: int = 1440, since: int = None) -> pd.DataFrame:
    """Backward compatible fetch_ohlc function with enhanced features."""
    return fetch_ohlc_enhanced(pair, interval, since)