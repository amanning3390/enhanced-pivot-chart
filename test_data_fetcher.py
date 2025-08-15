#!/usr/bin/env python3
"""
Unit tests for enhanced data fetching and validation functionality.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
import numpy as np
import requests
from requests.exceptions import RequestException, Timeout, ConnectionError
import time
from data_fetcher import EnhancedDataFetcher, fetch_ohlc_enhanced


class TestEnhancedDataFetcher(unittest.TestCase):
    """Test cases for EnhancedDataFetcher class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.fetcher = EnhancedDataFetcher(max_retries=2, timeout=10, backoff_factor=0.1)
        
        # Sample valid OHLC data
        self.valid_ohlc_data = [
            [1640995200, "4000.0", "4100.0", "3950.0", "4050.0", "4025.0", "100.5", 150],
            [1641081600, "4050.0", "4200.0", "4000.0", "4150.0", "4075.0", "120.3", 180],
            [1641168000, "4150.0", "4250.0", "4100.0", "4200.0", "4175.0", "95.7", 140]
        ]
        
        # Sample API response
        self.valid_api_response = {
            "error": [],
            "result": {
                "ETHUSDT": self.valid_ohlc_data,
                "last": 1641168000
            }
        }
    
    def test_init_default_parameters(self):
        """Test initialization with default parameters."""
        fetcher = EnhancedDataFetcher()
        self.assertEqual(fetcher.max_retries, 3)
        self.assertEqual(fetcher.timeout, 30)
        self.assertEqual(fetcher.backoff_factor, 1.0)
        self.assertIsNotNone(fetcher.session)
    
    def test_init_custom_parameters(self):
        """Test initialization with custom parameters."""
        fetcher = EnhancedDataFetcher(max_retries=5, timeout=60, backoff_factor=2.0)
        self.assertEqual(fetcher.max_retries, 5)
        self.assertEqual(fetcher.timeout, 60)
        self.assertEqual(fetcher.backoff_factor, 2.0)
    
    def test_validate_fetch_parameters_valid(self):
        """Test parameter validation with valid inputs."""
        # Should not raise any exceptions
        self.fetcher._validate_fetch_parameters("ETHUSDT", 1440, None)
        self.fetcher._validate_fetch_parameters("BTCUSD", 60, 1640995200)
    
    def test_validate_fetch_parameters_invalid_pair(self):
        """Test parameter validation with invalid pair."""
        with self.assertRaises(ValueError):
            self.fetcher._validate_fetch_parameters("", 1440, None)
        
        with self.assertRaises(ValueError):
            self.fetcher._validate_fetch_parameters(None, 1440, None)
        
        with self.assertRaises(ValueError):
            self.fetcher._validate_fetch_parameters(123, 1440, None)
    
    def test_validate_fetch_parameters_invalid_interval(self):
        """Test parameter validation with invalid interval."""
        with self.assertRaises(ValueError):
            self.fetcher._validate_fetch_parameters("ETHUSDT", 0, None)
        
        with self.assertRaises(ValueError):
            self.fetcher._validate_fetch_parameters("ETHUSDT", -1, None)
        
        with self.assertRaises(ValueError):
            self.fetcher._validate_fetch_parameters("ETHUSDT", "1440", None)
    
    def test_validate_fetch_parameters_invalid_since(self):
        """Test parameter validation with invalid since parameter."""
        with self.assertRaises(ValueError):
            self.fetcher._validate_fetch_parameters("ETHUSDT", 1440, -1)
        
        with self.assertRaises(ValueError):
            self.fetcher._validate_fetch_parameters("ETHUSDT", 1440, "123")
    
    def test_parse_response_valid(self):
        """Test parsing valid API response."""
        df = self.fetcher._parse_response(self.valid_api_response, "ETHUSDT")
        
        self.assertEqual(len(df), 3)
        self.assertIn("datetime_utc", df.columns)
        self.assertTrue(pd.api.types.is_numeric_dtype(df["open"]))
        self.assertTrue(pd.api.types.is_numeric_dtype(df["high"]))
        self.assertTrue(pd.api.types.is_numeric_dtype(df["low"]))
        self.assertTrue(pd.api.types.is_numeric_dtype(df["close"]))
    
    def test_parse_response_api_error(self):
        """Test parsing response with API error."""
        error_response = {
            "error": ["EGeneral:Invalid arguments"],
            "result": {}
        }
        
        with self.assertRaises(RuntimeError) as context:
            self.fetcher._parse_response(error_response, "ETHUSDT")
        
        self.assertIn("Kraken API error", str(context.exception))
    
    def test_parse_response_no_result(self):
        """Test parsing response with no result data."""
        no_result_response = {
            "error": [],
            "result": {}
        }
        
        with self.assertRaises(RuntimeError) as context:
            self.fetcher._parse_response(no_result_response, "ETHUSDT")
        
        self.assertIn("No result data", str(context.exception))
    
    def test_parse_response_empty_ohlc(self):
        """Test parsing response with empty OHLC data."""
        empty_response = {
            "error": [],
            "result": {
                "ETHUSDT": [],
                "last": 1641168000
            }
        }
        
        with self.assertRaises(RuntimeError) as context:
            self.fetcher._parse_response(empty_response, "ETHUSDT")
        
        self.assertIn("Empty OHLC data", str(context.exception))
    
    def test_validate_data_quality_valid_data(self):
        """Test data quality validation with valid data."""
        df = pd.DataFrame({
            "time": [1640995200, 1641081600, 1641168000],
            "open": [4000.0, 4050.0, 4150.0],
            "high": [4100.0, 4200.0, 4250.0],
            "low": [3950.0, 4000.0, 4100.0],
            "close": [4050.0, 4150.0, 4200.0],
            "volume": [100.5, 120.3, 95.7],
            "datetime_utc": pd.to_datetime([1640995200, 1641081600, 1641168000], unit="s", utc=True)
        })
        
        self.assertTrue(self.fetcher.validate_data_quality(df))
    
    def test_validate_data_quality_empty_dataframe(self):
        """Test data quality validation with empty DataFrame."""
        df = pd.DataFrame()
        self.assertFalse(self.fetcher.validate_data_quality(df))
    
    def test_validate_data_quality_none_dataframe(self):
        """Test data quality validation with None DataFrame."""
        self.assertFalse(self.fetcher.validate_data_quality(None))
    
    def test_validate_data_quality_missing_columns(self):
        """Test data quality validation with missing required columns."""
        df = pd.DataFrame({
            "time": [1640995200, 1641081600],
            "open": [4000.0, 4050.0],
            # Missing high, low, close, volume, datetime_utc
        })
        
        self.assertFalse(self.fetcher.validate_data_quality(df))
    
    def test_validate_data_quality_insufficient_data(self):
        """Test data quality validation with insufficient data."""
        df = pd.DataFrame({
            "time": [1640995200],
            "open": [4000.0],
            "high": [4100.0],
            "low": [3950.0],
            "close": [4050.0],
            "volume": [100.5],
            "datetime_utc": pd.to_datetime([1640995200], unit="s", utc=True)
        })
        
        self.assertFalse(self.fetcher.validate_data_quality(df))
    
    def test_validate_data_quality_null_values(self):
        """Test data quality validation with null values in critical columns."""
        df = pd.DataFrame({
            "time": [1640995200, 1641081600, 1641168000],
            "open": [4000.0, None, 4150.0],  # Null value
            "high": [4100.0, 4200.0, 4250.0],
            "low": [3950.0, 4000.0, 4100.0],
            "close": [4050.0, 4150.0, 4200.0],
            "volume": [100.5, 120.3, 95.7],
            "datetime_utc": pd.to_datetime([1640995200, 1641081600, 1641168000], unit="s", utc=True)
        })
        
        self.assertFalse(self.fetcher.validate_data_quality(df))
    
    def test_validate_data_quality_negative_prices(self):
        """Test data quality validation with negative prices."""
        df = pd.DataFrame({
            "time": [1640995200, 1641081600, 1641168000],
            "open": [4000.0, 4050.0, 4150.0],
            "high": [4100.0, 4200.0, 4250.0],
            "low": [-100.0, 4000.0, 4100.0],  # Negative price
            "close": [4050.0, 4150.0, 4200.0],
            "volume": [100.5, 120.3, 95.7],
            "datetime_utc": pd.to_datetime([1640995200, 1641081600, 1641168000], unit="s", utc=True)
        })
        
        self.assertFalse(self.fetcher.validate_data_quality(df))
    
    def test_validate_data_quality_invalid_ohlc_relationships(self):
        """Test data quality validation with invalid OHLC relationships."""
        df = pd.DataFrame({
            "time": [1640995200, 1641081600, 1641168000],
            "open": [4000.0, 4050.0, 4150.0],
            "high": [3900.0, 4200.0, 4250.0],  # High < Open (invalid)
            "low": [3950.0, 4000.0, 4100.0],
            "close": [4050.0, 4150.0, 4200.0],
            "volume": [100.5, 120.3, 95.7],
            "datetime_utc": pd.to_datetime([1640995200, 1641081600, 1641168000], unit="s", utc=True)
        })
        
        self.assertFalse(self.fetcher.validate_data_quality(df))
    
    def test_validate_data_quality_negative_volume(self):
        """Test data quality validation with negative volume."""
        df = pd.DataFrame({
            "time": [1640995200, 1641081600, 1641168000],
            "open": [4000.0, 4050.0, 4150.0],
            "high": [4100.0, 4200.0, 4250.0],
            "low": [3950.0, 4000.0, 4100.0],
            "close": [4050.0, 4150.0, 4200.0],
            "volume": [100.5, -50.0, 95.7],  # Negative volume
            "datetime_utc": pd.to_datetime([1640995200, 1641081600, 1641168000], unit="s", utc=True)
        })
        
        self.assertFalse(self.fetcher.validate_data_quality(df))
    
    @patch('data_fetcher.time.sleep')  # Mock sleep to speed up tests
    @patch('requests.Session.get')
    def test_fetch_ohlc_success_first_attempt(self, mock_get, mock_sleep):
        """Test successful data fetch on first attempt."""
        # Mock successful response
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = self.valid_api_response
        mock_get.return_value = mock_response
        
        df = self.fetcher.fetch_ohlc("ETHUSDT", 1440)
        
        self.assertEqual(len(df), 3)
        self.assertIn("datetime_utc", df.columns)
        mock_get.assert_called_once()
        mock_sleep.assert_not_called()
    
    @patch('data_fetcher.time.sleep')
    @patch('requests.Session.get')
    def test_fetch_ohlc_success_after_retry(self, mock_get, mock_sleep):
        """Test successful data fetch after retry."""
        # First call fails, second succeeds
        mock_response_fail = Mock()
        mock_response_fail.raise_for_status.side_effect = RequestException("Network error")
        
        mock_response_success = Mock()
        mock_response_success.raise_for_status.return_value = None
        mock_response_success.json.return_value = self.valid_api_response
        
        mock_get.side_effect = [mock_response_fail, mock_response_success]
        
        df = self.fetcher.fetch_ohlc("ETHUSDT", 1440)
        
        self.assertEqual(len(df), 3)
        self.assertEqual(mock_get.call_count, 2)
        mock_sleep.assert_called_once()
    
    @patch('data_fetcher.time.sleep')
    @patch('requests.Session.get')
    def test_fetch_ohlc_max_retries_exceeded(self, mock_get, mock_sleep):
        """Test fetch failure after max retries exceeded."""
        # All calls fail
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = RequestException("Network error")
        mock_get.return_value = mock_response
        
        with self.assertRaises(RuntimeError) as context:
            self.fetcher.fetch_ohlc("ETHUSDT", 1440)
        
        self.assertIn("Failed to fetch data after", str(context.exception))
        self.assertEqual(mock_get.call_count, 3)  # max_retries + 1
        self.assertEqual(mock_sleep.call_count, 2)  # max_retries
    
    @patch('requests.Session.get')
    def test_fetch_ohlc_invalid_parameters(self, mock_get):
        """Test fetch with invalid parameters."""
        with self.assertRaises(ValueError):
            self.fetcher.fetch_ohlc("", 1440)
        
        with self.assertRaises(ValueError):
            self.fetcher.fetch_ohlc("ETHUSDT", 0)
        
        mock_get.assert_not_called()
    
    def test_get_data_statistics_valid_data(self):
        """Test getting statistics from valid data."""
        df = pd.DataFrame({
            "time": [1640995200, 1641081600, 1641168000],
            "open": [4000.0, 4050.0, 4150.0],
            "high": [4100.0, 4200.0, 4250.0],
            "low": [3950.0, 4000.0, 4100.0],
            "close": [4050.0, 4150.0, 4200.0],
            "volume": [100.5, 120.3, 95.7],
            "datetime_utc": pd.to_datetime([1640995200, 1641081600, 1641168000], unit="s", utc=True)
        })
        
        stats = self.fetcher.get_data_statistics(df)
        
        self.assertEqual(stats["total_candles"], 3)
        self.assertIn("date_range", stats)
        self.assertIn("price_range", stats)
        self.assertIn("volume_stats", stats)
        self.assertEqual(stats["price_range"]["min"], 3950.0)
        self.assertEqual(stats["price_range"]["max"], 4250.0)
    
    def test_get_data_statistics_empty_data(self):
        """Test getting statistics from empty data."""
        df = pd.DataFrame()
        stats = self.fetcher.get_data_statistics(df)
        self.assertEqual(stats, {})
        
        stats = self.fetcher.get_data_statistics(None)
        self.assertEqual(stats, {})


class TestBackwardCompatibility(unittest.TestCase):
    """Test backward compatibility functions."""
    
    @patch('data_fetcher.EnhancedDataFetcher.fetch_ohlc')
    def test_fetch_ohlc_enhanced_wrapper(self, mock_fetch):
        """Test the enhanced wrapper function."""
        mock_df = pd.DataFrame({"test": [1, 2, 3]})
        mock_fetch.return_value = mock_df
        
        result = fetch_ohlc_enhanced("ETHUSDT", 1440, 123456)
        
        self.assertEqual(result.equals(mock_df), True)
        mock_fetch.assert_called_once_with("ETHUSDT", 1440, 123456)


if __name__ == "__main__":
    # Run tests with verbose output
    unittest.main(verbosity=2)