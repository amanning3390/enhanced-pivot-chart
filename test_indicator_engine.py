#!/usr/bin/env python3
"""
Unit tests for IndicatorEngine and technical indicators.
"""
import unittest
import pandas as pd
import numpy as np
from indicator_engine import (
    IndicatorEngine, 
    BollingerBandsIndicator, 
    StochasticIndicator, 
    FibonacciPivotsIndicator,
    MovingAverageIndicator
)


class TestBollingerBandsIndicator(unittest.TestCase):
    """Test cases for Bollinger Bands indicator."""
    
    def setUp(self):
        """Set up test data."""
        # Create sample OHLC data
        dates = pd.date_range('2023-01-01', periods=50, freq='D')
        np.random.seed(42)  # For reproducible tests
        
        # Generate realistic price data
        base_price = 100
        price_changes = np.random.normal(0, 2, 50)
        prices = [base_price]
        
        for change in price_changes[1:]:
            new_price = prices[-1] + change
            prices.append(max(new_price, 1))  # Ensure positive prices
        
        self.df = pd.DataFrame({
            'datetime_utc': dates,
            'open': prices,
            'high': [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices],
            'close': prices,
            'volume': np.random.randint(1000, 10000, 50)
        })
    
    def test_bollinger_bands_calculation(self):
        """Test Bollinger Bands mathematical accuracy."""
        indicator = BollingerBandsIndicator(period=20, std=2.0)
        result = indicator.calculate(self.df)
        
        # Check that all expected keys are present
        self.assertIn('upper', result)
        self.assertIn('middle', result)
        self.assertIn('lower', result)
        
        # Check that series have correct length
        self.assertEqual(len(result['upper']), len(self.df))
        self.assertEqual(len(result['middle']), len(self.df))
        self.assertEqual(len(result['lower']), len(self.df))
        
        # Check that middle line is SMA
        close = self.df['close']
        expected_sma = close.rolling(window=20, min_periods=20).mean()
        pd.testing.assert_series_equal(result['middle'], expected_sma, check_names=False)
        
        # Check that upper and lower bands are calculated correctly
        std_dev = close.rolling(window=20, min_periods=20).std()
        expected_upper = expected_sma + (std_dev * 2.0)
        expected_lower = expected_sma - (std_dev * 2.0)
        
        pd.testing.assert_series_equal(result['upper'], expected_upper, check_names=False)
        pd.testing.assert_series_equal(result['lower'], expected_lower, check_names=False)
    
    def test_bollinger_bands_custom_parameters(self):
        """Test Bollinger Bands with custom parameters."""
        indicator = BollingerBandsIndicator(period=10, std=1.5)
        result = indicator.calculate(self.df)
        
        # Verify calculation with custom parameters
        close = self.df['close']
        expected_sma = close.rolling(window=10, min_periods=10).mean()
        std_dev = close.rolling(window=10, min_periods=10).std()
        expected_upper = expected_sma + (std_dev * 1.5)
        expected_lower = expected_sma - (std_dev * 1.5)
        
        pd.testing.assert_series_equal(result['middle'], expected_sma, check_names=False)
        pd.testing.assert_series_equal(result['upper'], expected_upper, check_names=False)
        pd.testing.assert_series_equal(result['lower'], expected_lower, check_names=False)
    
    def test_bollinger_bands_edge_cases(self):
        """Test Bollinger Bands with edge cases."""
        # Test with insufficient data
        small_df = self.df.head(5)
        indicator = BollingerBandsIndicator(period=20, std=2.0)
        result = indicator.calculate(small_df)
        
        # Should return NaN for insufficient data
        self.assertTrue(result['middle'].iloc[0:19].isna().all())
        
        # Test with constant prices (zero standard deviation)
        constant_df = self.df.copy()
        constant_df['close'] = 100.0
        result = indicator.calculate(constant_df)
        
        # Middle line should be constant
        self.assertTrue((result['middle'].dropna() == 100.0).all())
        # Upper and lower should equal middle when std is 0
        self.assertTrue(np.allclose(result['upper'].dropna(), result['middle'].dropna(), equal_nan=True))
        self.assertTrue(np.allclose(result['lower'].dropna(), result['middle'].dropna(), equal_nan=True))
    
    def test_bollinger_bands_name(self):
        """Test indicator name generation."""
        indicator = BollingerBandsIndicator(period=20, std=2.0)
        self.assertEqual(indicator.get_name(), "bollinger_bands_20_2.0")
        
        indicator2 = BollingerBandsIndicator(period=10, std=1.5)
        self.assertEqual(indicator2.get_name(), "bollinger_bands_10_1.5")



class TestStochasticIndicator(unittest.TestCase):
    """Test cases for Stochastic oscillator indicator."""
    
    def setUp(self):
        """Set up test data."""
        # Create sample OHLC data with known patterns
        dates = pd.date_range('2023-01-01', periods=50, freq='D')
        np.random.seed(42)  # For reproducible tests
        
        # Generate realistic OHLC data
        base_price = 100
        self.df = pd.DataFrame({
            'datetime_utc': dates,
            'open': np.random.uniform(95, 105, 50),
            'high': np.random.uniform(100, 110, 50),
            'low': np.random.uniform(90, 100, 50),
            'close': np.random.uniform(95, 105, 50),
            'volume': np.random.randint(1000, 10000, 50)
        })
        
        # Ensure high >= close >= low and high >= open >= low
        for i in range(len(self.df)):
            row = self.df.iloc[i]
            high = max(row['open'], row['close'], row['high'])
            low = min(row['open'], row['close'], row['low'])
            self.df.at[i, 'high'] = high
            self.df.at[i, 'low'] = low
    
    def test_stochastic_calculation(self):
        """Test Stochastic oscillator mathematical accuracy."""
        indicator = StochasticIndicator(k_period=14, d_period=3)
        result = indicator.calculate(self.df)
        
        # Check that all expected keys are present
        self.assertIn('k_percent', result)
        self.assertIn('d_percent', result)
        
        # Check that series have correct length
        self.assertEqual(len(result['k_percent']), len(self.df))
        self.assertEqual(len(result['d_percent']), len(self.df))
        
        # Manually calculate %K for verification
        high = self.df['high']
        low = self.df['low']
        close = self.df['close']
        
        lowest_low = low.rolling(window=14, min_periods=14).min()
        highest_high = high.rolling(window=14, min_periods=14).max()
        expected_k = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        
        pd.testing.assert_series_equal(result['k_percent'], expected_k, check_names=False)
        
        # Manually calculate %D for verification
        expected_d = expected_k.rolling(window=3, min_periods=3).mean()
        pd.testing.assert_series_equal(result['d_percent'], expected_d, check_names=False)
    
    def test_stochastic_range(self):
        """Test that Stochastic values are in correct range (0-100)."""
        indicator = StochasticIndicator(k_period=14, d_period=3)
        result = indicator.calculate(self.df)
        
        # %K should be between 0 and 100
        k_values = result['k_percent'].dropna()
        self.assertTrue((k_values >= 0).all())
        self.assertTrue((k_values <= 100).all())
        
        # %D should be between 0 and 100
        d_values = result['d_percent'].dropna()
        self.assertTrue((d_values >= 0).all())
        self.assertTrue((d_values <= 100).all())
    
    def test_stochastic_custom_parameters(self):
        """Test Stochastic with custom parameters."""
        indicator = StochasticIndicator(k_period=10, d_period=5)
        result = indicator.calculate(self.df)
        
        # Verify calculation with custom parameters
        high = self.df['high']
        low = self.df['low']
        close = self.df['close']
        
        lowest_low = low.rolling(window=10, min_periods=10).min()
        highest_high = high.rolling(window=10, min_periods=10).max()
        expected_k = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        expected_d = expected_k.rolling(window=5, min_periods=5).mean()
        
        pd.testing.assert_series_equal(result['k_percent'], expected_k, check_names=False)
        pd.testing.assert_series_equal(result['d_percent'], expected_d, check_names=False)
    
    def test_stochastic_edge_cases(self):
        """Test Stochastic with edge cases."""
        # Test with insufficient data
        small_df = self.df.head(5)
        indicator = StochasticIndicator(k_period=14, d_period=3)
        result = indicator.calculate(small_df)
        
        # Should return NaN for insufficient data
        self.assertTrue(result['k_percent'].iloc[0:13].isna().all())
        self.assertTrue(result['d_percent'].iloc[0:15].isna().all())  # k_period + d_period - 2
        
        # Test with constant prices (should result in 50% stochastic)
        constant_df = self.df.copy()
        constant_price = 100.0
        constant_df['high'] = constant_price
        constant_df['low'] = constant_price
        constant_df['close'] = constant_price
        
        result = indicator.calculate(constant_df)
        # When high == low == close, we get division by zero, should handle gracefully
        # The implementation should either return NaN or handle the edge case
        k_values = result['k_percent'].dropna()
        # With constant prices, the result is undefined (0/0), pandas returns NaN
        self.assertTrue(k_values.isna().all() or (k_values == 0).all())
    
    def test_stochastic_name(self):
        """Test indicator name generation."""
        indicator = StochasticIndicator(k_period=14, d_period=3)
        self.assertEqual(indicator.get_name(), "stochastic_14_3")
        
        indicator2 = StochasticIndicator(k_period=10, d_period=5)
        self.assertEqual(indicator2.get_name(), "stochastic_10_5")


class TestMovingAverageIndicator(unittest.TestCase):
    """Test cases for Moving Average indicator."""
    
    def setUp(self):
        """Set up test data."""
        # Create sample price data
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        np.random.seed(42)  # For reproducible tests
        
        # Generate realistic price data with trend
        base_price = 100
        trend = np.linspace(0, 20, 100)  # Upward trend
        noise = np.random.normal(0, 2, 100)
        prices = base_price + trend + noise
        
        self.df = pd.DataFrame({
            'datetime_utc': dates,
            'open': prices,
            'high': prices * 1.02,
            'low': prices * 0.98,
            'close': prices,
            'volume': np.random.randint(1000, 10000, 100)
        })
    
    def test_sma_calculation(self):
        """Test SMA calculation accuracy."""
        indicator = MovingAverageIndicator(periods=[20, 50], ma_type="sma")
        result = indicator.calculate(self.df)
        
        # Check that all expected keys are present
        self.assertIn('sma_20', result)
        self.assertIn('sma_50', result)
        
        # Check that series have correct length
        self.assertEqual(len(result['sma_20']), len(self.df))
        self.assertEqual(len(result['sma_50']), len(self.df))
        
        # Manually calculate SMA for verification
        close = self.df['close']
        expected_sma20 = close.rolling(window=20, min_periods=20).mean()
        expected_sma50 = close.rolling(window=50, min_periods=50).mean()
        
        pd.testing.assert_series_equal(result['sma_20'], expected_sma20, check_names=False)
        pd.testing.assert_series_equal(result['sma_50'], expected_sma50, check_names=False)
    
    def test_ema_calculation(self):
        """Test EMA calculation accuracy."""
        indicator = MovingAverageIndicator(periods=[20, 50], ma_type="ema")
        result = indicator.calculate(self.df)
        
        # Check that all expected keys are present
        self.assertIn('ema_20', result)
        self.assertIn('ema_50', result)
        
        # Manually calculate EMA for verification
        close = self.df['close']
        expected_ema20 = close.ewm(span=20, adjust=False).mean()
        expected_ema50 = close.ewm(span=50, adjust=False).mean()
        
        pd.testing.assert_series_equal(result['ema_20'], expected_ema20, check_names=False)
        pd.testing.assert_series_equal(result['ema_50'], expected_ema50, check_names=False)
    
    def test_single_period(self):
        """Test with single period."""
        indicator = MovingAverageIndicator(periods=[20], ma_type="sma")
        result = indicator.calculate(self.df)
        
        self.assertIn('sma_20', result)
        self.assertEqual(len(result), 1)
    
    def test_invalid_ma_type(self):
        """Test with invalid moving average type."""
        with self.assertRaises(ValueError):
            MovingAverageIndicator(periods=[20], ma_type="invalid")
    
    def test_ma_name_generation(self):
        """Test indicator name generation."""
        sma_indicator = MovingAverageIndicator(periods=[20, 50], ma_type="sma")
        self.assertEqual(sma_indicator.get_name(), "sma_20_50")
        
        ema_indicator = MovingAverageIndicator(periods=[12, 26], ma_type="ema")
        self.assertEqual(ema_indicator.get_name(), "ema_12_26")
        
        single_indicator = MovingAverageIndicator(periods=[20], ma_type="sma")
        self.assertEqual(single_indicator.get_name(), "sma_20")
    
    def test_engine_integration(self):
        """Test integration with IndicatorEngine."""
        engine = IndicatorEngine(self.df)
        
        # Add SMA indicators
        engine.add_moving_averages([20, 50], "sma")
        
        # Add EMA indicators  
        engine.add_moving_averages([20], "ema")
        
        # Calculate all indicators
        results = engine.calculate_all()
        
        # Check that results contain expected indicators
        self.assertIn("sma_20_50", results)
        self.assertIn("ema_20", results)
        
        # Check that SMA results contain expected keys
        sma_data = results["sma_20_50"]
        self.assertIn('sma_20', sma_data)
        self.assertIn('sma_50', sma_data)
        
        # Check that EMA results contain expected keys
        ema_data = results["ema_20"]
        self.assertIn('ema_20', ema_data)


class TestFibonacciPivotsIndicator(unittest.TestCase):
    """Test cases for Fibonacci Pivots indicator."""
    
    def setUp(self):
        """Set up test data."""
        # Create sample OHLC data
        dates = pd.date_range('2023-01-01', periods=10, freq='D')
        self.df = pd.DataFrame({
            'datetime_utc': dates,
            'open': [100] * 10,
            'high': [105] * 10,
            'low': [95] * 10,
            'close': [102] * 10,
            'volume': [1000] * 10
        })
        
        # Known previous day values for testing
        self.prev_high = 110.0
        self.prev_low = 90.0
        self.prev_close = 100.0
    
    def test_fibonacci_pivot_calculation(self):
        """Test Fibonacci pivot levels mathematical accuracy."""
        indicator = FibonacciPivotsIndicator(self.prev_high, self.prev_low, self.prev_close)
        result = indicator.calculate(self.df)
        
        # Check that all expected keys are present
        expected_levels = ['R3', 'R2', 'R1', 'P', 'S1', 'S2', 'S3']
        for level in expected_levels:
            self.assertIn(level, result)
        
        # Check that series have correct length
        for level in expected_levels:
            self.assertEqual(len(result[level]), len(self.df))
        
        # Manually calculate expected values
        pivot = (self.prev_high + self.prev_low + self.prev_close) / 3.0  # (110 + 90 + 100) / 3 = 100
        range_val = self.prev_high - self.prev_low  # 110 - 90 = 20
        
        expected_values = {
            'P': pivot,  # 100.0
            'R1': pivot + (range_val * 0.382),  # 100 + (20 * 0.382) = 107.64
            'R2': pivot + (range_val * 0.618),  # 100 + (20 * 0.618) = 112.36
            'R3': pivot + (range_val * 1.000),  # 100 + (20 * 1.0) = 120.0
            'S1': pivot - (range_val * 0.382),  # 100 - (20 * 0.382) = 92.36
            'S2': pivot - (range_val * 0.618),  # 100 - (20 * 0.618) = 87.64
            'S3': pivot - (range_val * 1.000),  # 100 - (20 * 1.0) = 80.0
        }
        
        # Verify calculated values
        for level, expected_value in expected_values.items():
            actual_values = result[level].unique()
            self.assertEqual(len(actual_values), 1)  # Should be constant
            self.assertAlmostEqual(actual_values[0], expected_value, places=2)
    
    def test_fibonacci_ratios(self):
        """Test that Fibonacci ratios are correctly applied."""
        indicator = FibonacciPivotsIndicator(120.0, 80.0, 100.0)
        result = indicator.calculate(self.df)
        
        # Calculate expected values
        pivot = (120.0 + 80.0 + 100.0) / 3.0  # 100.0
        range_val = 120.0 - 80.0  # 40.0
        
        # Test specific Fibonacci ratios
        self.assertAlmostEqual(result['R1'].iloc[0], pivot + (range_val * 0.382), places=2)
        self.assertAlmostEqual(result['R2'].iloc[0], pivot + (range_val * 0.618), places=2)
        self.assertAlmostEqual(result['R3'].iloc[0], pivot + (range_val * 1.000), places=2)
        self.assertAlmostEqual(result['S1'].iloc[0], pivot - (range_val * 0.382), places=2)
        self.assertAlmostEqual(result['S2'].iloc[0], pivot - (range_val * 0.618), places=2)
        self.assertAlmostEqual(result['S3'].iloc[0], pivot - (range_val * 1.000), places=2)
    
    def test_pivot_ordering(self):
        """Test that pivot levels are in correct order."""
        indicator = FibonacciPivotsIndicator(self.prev_high, self.prev_low, self.prev_close)
        result = indicator.calculate(self.df)
        
        # Extract values (they should all be the same since they're constant)
        values = {level: result[level].iloc[0] for level in result.keys()}
        
        # Check ordering: S3 < S2 < S1 < P < R1 < R2 < R3
        self.assertLess(values['S3'], values['S2'])
        self.assertLess(values['S2'], values['S1'])
        self.assertLess(values['S1'], values['P'])
        self.assertLess(values['P'], values['R1'])
        self.assertLess(values['R1'], values['R2'])
        self.assertLess(values['R2'], values['R3'])
    
    def test_constant_values(self):
        """Test that pivot levels are constant across all data points."""
        indicator = FibonacciPivotsIndicator(self.prev_high, self.prev_low, self.prev_close)
        result = indicator.calculate(self.df)
        
        for level, series in result.items():
            # All values in each series should be the same
            unique_values = series.unique()
            self.assertEqual(len(unique_values), 1, f"Level {level} should have constant values")
    
    def test_edge_cases(self):
        """Test Fibonacci pivots with edge cases."""
        # Test with equal high, low, close (no range)
        indicator = FibonacciPivotsIndicator(100.0, 100.0, 100.0)
        result = indicator.calculate(self.df)
        
        # When range is 0, all levels should equal the pivot
        pivot_value = 100.0
        for level, series in result.items():
            self.assertAlmostEqual(series.iloc[0], pivot_value, places=2)
        
        # Test with very large range
        indicator2 = FibonacciPivotsIndicator(1000.0, 0.0, 500.0)
        result2 = indicator2.calculate(self.df)
        
        # Should still calculate correctly
        expected_pivot = (1000.0 + 0.0 + 500.0) / 3.0
        self.assertAlmostEqual(result2['P'].iloc[0], expected_pivot, places=2)
    
    def test_fibonacci_name(self):
        """Test indicator name generation."""
        indicator = FibonacciPivotsIndicator(self.prev_high, self.prev_low, self.prev_close)
        self.assertEqual(indicator.get_name(), "fibonacci_pivots")
    
    def test_engine_integration(self):
        """Test integration with IndicatorEngine."""
        engine = IndicatorEngine(self.df)
        engine.add_fibonacci_pivots(self.prev_high, self.prev_low, self.prev_close)
        
        results = engine.calculate_all()
        
        # Check that results contain fibonacci pivots
        self.assertIn("fibonacci_pivots", results)
        
        # Check that fibonacci pivot data contains expected levels
        fib_data = results["fibonacci_pivots"]
        expected_levels = ['R3', 'R2', 'R1', 'P', 'S1', 'S2', 'S3']
        for level in expected_levels:
            self.assertIn(level, fib_data)


if __name__ == '__main__':
    unittest.main()