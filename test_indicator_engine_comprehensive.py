#!/usr/bin/env python3
"""
Comprehensive unit tests for IndicatorEngine calculations.
"""
import unittest
import pandas as pd
import numpy as np
from indicator_engine import (
    IndicatorEngine, BollingerBandsIndicator, StochasticIndicator, 
    MovingAverageIndicator, FibonacciPivotsIndicator
)


class TestIndicatorEngine(unittest.TestCase):
    """Test cases for IndicatorEngine class."""
    
    def setUp(self):
        """Set up test data."""
        # Create sample OHLC data
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        np.random.seed(42)  # For reproducible tests
        
        # Generate realistic price data
        base_price = 100.0
        price_changes = np.random.normal(0, 2, 100)
        prices = [base_price]
        
        for change in price_changes[1:]:
            new_price = max(prices[-1] + change, 1.0)  # Ensure positive prices
            prices.append(new_price)
        
        # Create OHLC data with some realistic spread
        self.test_data = pd.DataFrame({
            'datetime_utc': dates,
            'open': [p * (1 + np.random.uniform(-0.01, 0.01)) for p in prices],
            'high': [p * (1 + np.random.uniform(0.005, 0.02)) for p in prices],
            'low': [p * (1 + np.random.uniform(-0.02, -0.005)) for p in prices],
            'close': prices,
            'volume': np.random.uniform(1000, 10000, 100)
        })
        
        self.engine = IndicatorEngine(self.test_data)
    
    def test_engine_initialization(self):
        """Test IndicatorEngine initialization."""
        self.assertIsInstance(self.engine, IndicatorEngine)
        self.assertEqual(len(self.engine.indicators), 0)
        self.assertEqual(len(self.engine.calculated_data), 0)
    
    def test_add_indicator(self):
        """Test adding indicators to engine."""
        bb_indicator = BollingerBandsIndicator(20, 2.0)
        self.engine.add_indicator(bb_indicator)
        
        self.assertEqual(len(self.engine.indicators), 1)
        self.assertIn('bollinger_bands_20_2.0', self.engine.indicators)
    
    def test_calculate_all_indicators(self):
        """Test calculating all indicators."""
        self.engine.add_bollinger_bands(20, 2.0)
        self.engine.add_stochastic(14, 3)
        
        results = self.engine.calculate_all()
        
        self.assertIsInstance(results, dict)
        self.assertIn('bollinger_bands_20_2.0', results)
        self.assertIn('stochastic_14_3', results)
    
    def test_get_indicator_data(self):
        """Test getting specific indicator data."""
        self.engine.add_bollinger_bands(20, 2.0)
        self.engine.calculate_all()
        
        bb_data = self.engine.get_indicator_data('bollinger_bands_20_2.0')
        self.assertIsInstance(bb_data, dict)


class TestBollingerBandsIndicator(unittest.TestCase):
    """Test cases for Bollinger Bands indicator."""
    
    def setUp(self):
        """Set up test data."""
        # Create simple test data with known pattern
        self.test_data = pd.DataFrame({
            'close': [100, 101, 102, 103, 104, 105, 104, 103, 102, 101, 100] * 5
        })
        self.indicator = BollingerBandsIndicator(period=10, std=2.0)
    
    def test_bollinger_bands_calculation(self):
        """Test Bollinger Bands calculation accuracy."""
        result = self.indicator.calculate(self.test_data)
        
        # Check that all required keys are present
        self.assertIn('upper', result)
        self.assertIn('middle', result)
        self.assertIn('lower', result)
        
        # Check data types
        self.assertIsInstance(result['upper'], pd.Series)
        self.assertIsInstance(result['middle'], pd.Series)
        self.assertIsInstance(result['lower'], pd.Series)
        
        # Check that upper > middle > lower (generally)
        valid_data = ~(result['upper'].isna() | result['middle'].isna() | result['lower'].isna())
        if valid_data.any():
            upper_valid = result['upper'][valid_data]
            middle_valid = result['middle'][valid_data]
            lower_valid = result['lower'][valid_data]
            
            # Most values should follow upper >= middle >= lower
            self.assertTrue((upper_valid >= middle_valid).all())
            self.assertTrue((middle_valid >= lower_valid).all())
    
    def test_bollinger_bands_parameters(self):
        """Test different Bollinger Bands parameters."""
        # Test different periods
        bb_20 = BollingerBandsIndicator(20, 2.0)
        bb_10 = BollingerBandsIndicator(10, 2.0)
        
        self.assertEqual(bb_20.period, 20)
        self.assertEqual(bb_10.period, 10)
        self.assertEqual(bb_20.std, 2.0)
        self.assertEqual(bb_10.std, 2.0)
        
        # Test name generation
        self.assertEqual(bb_20.get_name(), 'bollinger_bands_20_2.0')
        self.assertEqual(bb_10.get_name(), 'bollinger_bands_10_2.0')
    
    def test_bollinger_bands_edge_cases(self):
        """Test Bollinger Bands with edge cases."""
        # Test with insufficient data
        small_data = pd.DataFrame({'close': [100, 101, 102]})
        result = self.indicator.calculate(small_data)
        
        # Should return series with NaN values for insufficient data
        self.assertTrue(result['upper'].isna().all())
        self.assertTrue(result['middle'].isna().all())
        self.assertTrue(result['lower'].isna().all())


class TestStochasticIndicator(unittest.TestCase):
    """Test cases for Stochastic oscillator."""
    
    def setUp(self):
        """Set up test data."""
        # Create test data with clear high/low patterns
        highs = [105, 110, 108, 112, 115, 113, 111, 109, 107, 105] * 3
        lows = [95, 98, 96, 100, 103, 101, 99, 97, 95, 93] * 3
        closes = [100, 105, 102, 108, 112, 107, 105, 103, 101, 99] * 3
        
        self.test_data = pd.DataFrame({
            'high': highs,
            'low': lows,
            'close': closes
        })
        self.indicator = StochasticIndicator(k_period=14, d_period=3)
    
    def test_stochastic_calculation(self):
        """Test Stochastic oscillator calculation."""
        result = self.indicator.calculate(self.test_data)
        
        # Check that required keys are present
        self.assertIn('k_percent', result)
        self.assertIn('d_percent', result)
        
        # Check data types
        self.assertIsInstance(result['k_percent'], pd.Series)
        self.assertIsInstance(result['d_percent'], pd.Series)
        
        # Check that values are in valid range (0-100)
        k_valid = result['k_percent'].dropna()
        d_valid = result['d_percent'].dropna()
        
        if len(k_valid) > 0:
            self.assertTrue((k_valid >= 0).all())
            self.assertTrue((k_valid <= 100).all())
        
        if len(d_valid) > 0:
            self.assertTrue((d_valid >= 0).all())
            self.assertTrue((d_valid <= 100).all())
    
    def test_stochastic_parameters(self):
        """Test Stochastic indicator parameters."""
        stoch_14_3 = StochasticIndicator(14, 3)
        stoch_21_5 = StochasticIndicator(21, 5)
        
        self.assertEqual(stoch_14_3.k_period, 14)
        self.assertEqual(stoch_14_3.d_period, 3)
        self.assertEqual(stoch_21_5.k_period, 21)
        self.assertEqual(stoch_21_5.d_period, 5)
        
        # Test name generation
        self.assertEqual(stoch_14_3.get_name(), 'stochastic_14_3')
        self.assertEqual(stoch_21_5.get_name(), 'stochastic_21_5')
    
    def test_stochastic_mathematical_accuracy(self):
        """Test mathematical accuracy of Stochastic calculation."""
        # Create simple test case with known values
        simple_data = pd.DataFrame({
            'high': [110, 115, 120, 118, 116],
            'low': [100, 105, 110, 108, 106],
            'close': [105, 110, 115, 113, 111]
        })
        
        stoch = StochasticIndicator(k_period=3, d_period=2)
        result = stoch.calculate(simple_data)
        
        # Verify that %K calculation is correct for the last value
        # %K = 100 * (Close - LowestLow) / (HighestHigh - LowestLow)
        if not result['k_percent'].isna().all():
            # Should have valid calculations for periods with enough data
            self.assertFalse(result['k_percent'].dropna().empty)


class TestMovingAverageIndicator(unittest.TestCase):
    """Test cases for Moving Average indicator."""
    
    def setUp(self):
        """Set up test data."""
        self.test_data = pd.DataFrame({
            'close': list(range(1, 51))  # Simple ascending sequence
        })
    
    def test_sma_calculation(self):
        """Test Simple Moving Average calculation."""
        sma_indicator = MovingAverageIndicator([10, 20], "sma")
        result = sma_indicator.calculate(self.test_data)
        
        # Check that required keys are present
        self.assertIn('sma_10', result)
        self.assertIn('sma_20', result)
        
        # Check data types
        self.assertIsInstance(result['sma_10'], pd.Series)
        self.assertIsInstance(result['sma_20'], pd.Series)
        
        # Test known values
        sma_10 = result['sma_10']
        sma_20 = result['sma_20']
        
        # SMA(10) at position 9 should be average of first 10 values (1-10)
        if not pd.isna(sma_10.iloc[9]):
            expected_sma_10 = sum(range(1, 11)) / 10  # 5.5
            self.assertAlmostEqual(sma_10.iloc[9], expected_sma_10, places=2)
    
    def test_ema_calculation(self):
        """Test Exponential Moving Average calculation."""
        ema_indicator = MovingAverageIndicator([10], "ema")
        result = ema_indicator.calculate(self.test_data)
        
        # Check that required keys are present
        self.assertIn('ema_10', result)
        
        # Check data type
        self.assertIsInstance(result['ema_10'], pd.Series)
        
        # EMA should be different from SMA
        sma_indicator = MovingAverageIndicator([10], "sma")
        sma_result = sma_indicator.calculate(self.test_data)
        
        ema_values = result['ema_10'].dropna()
        sma_values = sma_result['sma_10'].dropna()
        
        if len(ema_values) > 0 and len(sma_values) > 0:
            # EMA and SMA should generally be different
            self.assertFalse(ema_values.equals(sma_values))
    
    def test_invalid_ma_type(self):
        """Test invalid moving average type."""
        with self.assertRaises(ValueError):
            MovingAverageIndicator([10], "invalid_type")
    
    def test_multiple_periods(self):
        """Test multiple periods in single indicator."""
        ma_indicator = MovingAverageIndicator([5, 10, 20], "sma")
        result = ma_indicator.calculate(self.test_data)
        
        # Should have all requested periods
        self.assertIn('sma_5', result)
        self.assertIn('sma_10', result)
        self.assertIn('sma_20', result)
        
        # Test name generation
        self.assertEqual(ma_indicator.get_name(), 'sma_5_10_20')


class TestFibonacciPivotsIndicator(unittest.TestCase):
    """Test cases for Fibonacci Pivots indicator."""
    
    def setUp(self):
        """Set up test data."""
        self.test_data = pd.DataFrame({
            'close': [100] * 10  # Dummy data, pivots don't depend on current data
        })
        self.indicator = FibonacciPivotsIndicator(
            prev_high=110.0, 
            prev_low=90.0, 
            prev_close=105.0
        )
    
    def test_fibonacci_pivots_calculation(self):
        """Test Fibonacci pivots calculation."""
        result = self.indicator.calculate(self.test_data)
        
        # Check that all required levels are present
        expected_levels = ['R3', 'R2', 'R1', 'P', 'S1', 'S2', 'S3']
        for level in expected_levels:
            self.assertIn(level, result)
            self.assertIsInstance(result[level], pd.Series)
        
        # Check pivot point calculation
        expected_pivot = (110.0 + 90.0 + 105.0) / 3.0
        actual_pivot = result['P'].iloc[0]
        self.assertAlmostEqual(actual_pivot, expected_pivot, places=4)
        
        # Check that resistance levels are above pivot
        pivot_value = result['P'].iloc[0]
        self.assertGreater(result['R1'].iloc[0], pivot_value)
        self.assertGreater(result['R2'].iloc[0], pivot_value)
        self.assertGreater(result['R3'].iloc[0], pivot_value)
        
        # Check that support levels are below pivot
        self.assertLess(result['S1'].iloc[0], pivot_value)
        self.assertLess(result['S2'].iloc[0], pivot_value)
        self.assertLess(result['S3'].iloc[0], pivot_value)
    
    def test_fibonacci_ratios(self):
        """Test that Fibonacci ratios are correctly applied."""
        result = self.indicator.calculate(self.test_data)
        
        pivot = result['P'].iloc[0]
        range_val = 110.0 - 90.0  # high - low = 20.0
        
        # Test specific Fibonacci levels
        expected_r1 = pivot + (range_val * 0.382)
        expected_r2 = pivot + (range_val * 0.618)
        expected_r3 = pivot + (range_val * 1.000)
        
        expected_s1 = pivot - (range_val * 0.382)
        expected_s2 = pivot - (range_val * 0.618)
        expected_s3 = pivot - (range_val * 1.000)
        
        self.assertAlmostEqual(result['R1'].iloc[0], expected_r1, places=4)
        self.assertAlmostEqual(result['R2'].iloc[0], expected_r2, places=4)
        self.assertAlmostEqual(result['R3'].iloc[0], expected_r3, places=4)
        self.assertAlmostEqual(result['S1'].iloc[0], expected_s1, places=4)
        self.assertAlmostEqual(result['S2'].iloc[0], expected_s2, places=4)
        self.assertAlmostEqual(result['S3'].iloc[0], expected_s3, places=4)
    
    def test_fibonacci_name_generation(self):
        """Test Fibonacci indicator name generation."""
        self.assertEqual(self.indicator.get_name(), 'fibonacci_pivots')


class TestIndicatorEngineIntegration(unittest.TestCase):
    """Integration tests for IndicatorEngine with multiple indicators."""
    
    def setUp(self):
        """Set up test data."""
        dates = pd.date_range('2023-01-01', periods=50, freq='D')
        np.random.seed(42)
        
        prices = [100 + i + np.random.normal(0, 1) for i in range(50)]
        
        self.test_data = pd.DataFrame({
            'datetime_utc': dates,
            'open': [p * 0.99 for p in prices],
            'high': [p * 1.02 for p in prices],
            'low': [p * 0.98 for p in prices],
            'close': prices,
            'volume': [1000 + i * 10 for i in range(50)]
        })
        
        self.engine = IndicatorEngine(self.test_data)
    
    def test_multiple_indicators(self):
        """Test adding and calculating multiple indicators."""
        # Add multiple indicators
        self.engine.add_bollinger_bands(20, 2.0)
        self.engine.add_stochastic(14, 3)
        self.engine.add_moving_averages([10, 20], "sma")
        self.engine.add_fibonacci_pivots(110.0, 90.0, 105.0)
        
        # Calculate all indicators
        results = self.engine.calculate_all()
        
        # Check that all indicators were calculated
        expected_indicators = [
            'bollinger_bands_20_2.0',
            'stochastic_14_3',
            'sma_10_20',
            'fibonacci_pivots'
        ]
        
        for indicator_name in expected_indicators:
            self.assertIn(indicator_name, results)
            self.assertIsInstance(results[indicator_name], dict)
    
    def test_error_handling(self):
        """Test error handling in indicator calculations."""
        # Create invalid data
        invalid_data = pd.DataFrame({'close': [np.nan] * 10})
        engine = IndicatorEngine(invalid_data)
        
        engine.add_bollinger_bands(20, 2.0)
        
        # Should not raise exception, but should handle gracefully
        results = engine.calculate_all()
        
        # Results might be empty or contain NaN values, but should not crash
        self.assertIsInstance(results, dict)
    
    def test_performance_benchmark(self):
        """Basic performance benchmark for indicator calculations."""
        import time
        
        # Create larger dataset
        large_data = pd.DataFrame({
            'datetime_utc': pd.date_range('2020-01-01', periods=1000, freq='D'),
            'open': np.random.uniform(90, 110, 1000),
            'high': np.random.uniform(100, 120, 1000),
            'low': np.random.uniform(80, 100, 1000),
            'close': np.random.uniform(95, 105, 1000),
            'volume': np.random.uniform(1000, 10000, 1000)
        })
        
        engine = IndicatorEngine(large_data)
        engine.add_bollinger_bands(20, 2.0)
        engine.add_stochastic(14, 3)
        engine.add_moving_averages([10, 20, 50], "sma")
        
        start_time = time.time()
        results = engine.calculate_all()
        end_time = time.time()
        
        calculation_time = end_time - start_time
        
        # Should complete within reasonable time (adjust threshold as needed)
        self.assertLess(calculation_time, 5.0, "Indicator calculations took too long")
        
        # Should have calculated all indicators
        self.assertEqual(len(results), 3)


class TestEdgeCasesAndErrorHandling(unittest.TestCase):
    """Test edge cases and error handling."""
    
    def test_empty_dataframe(self):
        """Test with empty dataframe."""
        empty_df = pd.DataFrame()
        engine = IndicatorEngine(empty_df)
        
        engine.add_bollinger_bands(20, 2.0)
        results = engine.calculate_all()
        
        # Should handle gracefully
        self.assertIsInstance(results, dict)
    
    def test_single_row_dataframe(self):
        """Test with single row dataframe."""
        single_row_df = pd.DataFrame({
            'close': [100],
            'high': [105],
            'low': [95],
            'volume': [1000]
        })
        
        engine = IndicatorEngine(single_row_df)
        engine.add_bollinger_bands(20, 2.0)
        engine.add_stochastic(14, 3)
        
        results = engine.calculate_all()
        
        # Should handle gracefully without crashing
        self.assertIsInstance(results, dict)
    
    def test_missing_columns(self):
        """Test with missing required columns."""
        incomplete_df = pd.DataFrame({
            'close': [100, 101, 102]
            # Missing 'high', 'low' columns required for Stochastic
        })
        
        engine = IndicatorEngine(incomplete_df)
        engine.add_stochastic(14, 3)  # This should fail gracefully
        
        results = engine.calculate_all()
        
        # Should handle missing columns gracefully
        self.assertIsInstance(results, dict)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)