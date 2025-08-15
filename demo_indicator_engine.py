#!/usr/bin/env python3
"""
Demonstration script for the IndicatorEngine with additional technical indicators.
"""
import pandas as pd
import numpy as np
from indicator_engine import IndicatorEngine

def create_sample_data():
    """Create sample OHLC data for demonstration."""
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    np.random.seed(42)
    
    # Generate realistic price data with trend
    base_price = 100
    trend = np.linspace(0, 20, 100)
    noise = np.random.normal(0, 2, 100)
    prices = base_price + trend + noise
    
    df = pd.DataFrame({
        'datetime_utc': dates,
        'open': prices,
        'high': prices * 1.02,
        'low': prices * 0.98,
        'close': prices,
        'volume': np.random.randint(1000, 10000, 100)
    })
    
    return df

def main():
    """Demonstrate IndicatorEngine functionality."""
    print("IndicatorEngine Demonstration")
    print("=" * 40)
    
    # Create sample data
    df = create_sample_data()
    print(f"Created sample data with {len(df)} rows")
    print(f"Price range: {df['close'].min():.2f} - {df['close'].max():.2f}")
    print()
    
    # Initialize IndicatorEngine
    engine = IndicatorEngine(df)
    
    # Add various indicators
    print("Adding indicators...")
    engine.add_bollinger_bands(period=20, std=2.0)
    engine.add_stochastic(k_period=14, d_period=3)
    engine.add_moving_averages([20, 50], "sma")
    engine.add_moving_averages([20], "ema")
    
    # Use previous day's data for Fibonacci pivots
    prev_high = df['high'].iloc[-2]
    prev_low = df['low'].iloc[-2]
    prev_close = df['close'].iloc[-2]
    engine.add_fibonacci_pivots(prev_high, prev_low, prev_close)
    
    print(f"Added {len(engine.indicators)} indicators")
    print()
    
    # Calculate all indicators
    print("Calculating indicators...")
    results = engine.calculate_all()
    
    # Display results summary
    print("Results Summary:")
    print("-" * 20)
    
    for indicator_name, data in results.items():
        print(f"\n{indicator_name}:")
        for key, series in data.items():
            valid_count = series.dropna().count()
            if valid_count > 0:
                latest_value = series.dropna().iloc[-1]
                print(f"  {key}: {latest_value:.4f} (last valid value, {valid_count} total values)")
            else:
                print(f"  {key}: No valid values")
    
    print("\nDemonstration complete!")

if __name__ == "__main__":
    main()