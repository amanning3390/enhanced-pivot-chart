#!/usr/bin/env python3
"""
IndicatorEngine for calculating technical indicators.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
import pandas as pd
import numpy as np


class BaseIndicator(ABC):
    """Abstract base class for technical indicators."""
    
    @abstractmethod
    def calculate(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate the indicator and return named series."""
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Return the indicator name."""
        pass


class IndicatorEngine:
    """Engine for managing and calculating technical indicators."""
    
    def __init__(self, df: pd.DataFrame):
        """Initialize with OHLC data."""
        self.df = df.copy()
        self.indicators: Dict[str, BaseIndicator] = {}
        self.calculated_data: Dict[str, Any] = {}
    
    def add_indicator(self, indicator: BaseIndicator) -> None:
        """Add an indicator to the engine."""
        self.indicators[indicator.get_name()] = indicator
    
    def calculate_all(self) -> Dict[str, Any]:
        """Calculate all enabled indicators and return results."""
        self.calculated_data.clear()
        
        for name, indicator in self.indicators.items():
            try:
                result = indicator.calculate(self.df)
                self.calculated_data[name] = result
            except Exception as e:
                print(f"Warning: Failed to calculate {name}: {e}")
                continue
        
        return self.calculated_data
    
    def get_indicator_data(self, name: str) -> Dict[str, pd.Series]:
        """Get calculated data for a specific indicator."""
        return self.calculated_data.get(name, {})
    
    def add_bollinger_bands(self, period: int = 20, std: float = 2.0) -> None:
        """Add Bollinger Bands calculation."""
        indicator = BollingerBandsIndicator(period, std)
        self.add_indicator(indicator)
    
    def add_stochastic(self, k_period: int = 14, d_period: int = 3) -> None:
        """Add Stochastic oscillator."""
        indicator = StochasticIndicator(k_period, d_period)
        self.add_indicator(indicator)
    
    def add_fibonacci_pivots(self, prev_high: float, prev_low: float, prev_close: float) -> None:
        """Add Fibonacci pivot levels."""
        indicator = FibonacciPivotsIndicator(prev_high, prev_low, prev_close)
        self.add_indicator(indicator)
    
    def add_moving_averages(self, periods: List[int], ma_type: str = "sma") -> None:
        """Add moving averages for specified periods."""
        indicator = MovingAverageIndicator(periods, ma_type)
        self.add_indicator(indicator)


class BollingerBandsIndicator(BaseIndicator):
    """Bollinger Bands technical indicator."""
    
    def __init__(self, period: int = 20, std: float = 2.0):
        self.period = period
        self.std = std
    
    def calculate(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate Bollinger Bands."""
        close = df['close']
        sma = close.rolling(window=self.period, min_periods=self.period).mean()
        std_dev = close.rolling(window=self.period, min_periods=self.period).std()
        
        upper = sma + (std_dev * self.std)
        lower = sma - (std_dev * self.std)
        
        return {
            'upper': upper,
            'middle': sma,
            'lower': lower
        }
    
    def get_name(self) -> str:
        return f"bollinger_bands_{self.period}_{self.std}"


class StochasticIndicator(BaseIndicator):
    """Stochastic oscillator technical indicator."""
    
    def __init__(self, k_period: int = 14, d_period: int = 3):
        self.k_period = k_period
        self.d_period = d_period
    
    def calculate(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate Stochastic %K and %D."""
        high = df['high']
        low = df['low']
        close = df['close']
        
        # Calculate %K
        lowest_low = low.rolling(window=self.k_period, min_periods=self.k_period).min()
        highest_high = high.rolling(window=self.k_period, min_periods=self.k_period).max()
        
        k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        
        # Calculate %D (SMA of %K)
        d_percent = k_percent.rolling(window=self.d_period, min_periods=self.d_period).mean()
        
        return {
            'k_percent': k_percent,
            'd_percent': d_percent
        }
    
    def get_name(self) -> str:
        return f"stochastic_{self.k_period}_{self.d_period}"


class MovingAverageIndicator(BaseIndicator):
    """Moving Average indicator supporting both SMA and EMA with multiple periods."""
    
    def __init__(self, periods: List[int], ma_type: str = "sma"):
        """
        Initialize moving average indicator.
        
        Args:
            periods: List of periods to calculate (e.g., [20, 50])
            ma_type: Type of moving average ("sma" or "ema")
        """
        self.periods = periods
        self.ma_type = ma_type.lower()
        if self.ma_type not in ["sma", "ema"]:
            raise ValueError("ma_type must be 'sma' or 'ema'")
    
    def calculate(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate moving averages for all specified periods."""
        close = df['close']
        result = {}
        
        for period in self.periods:
            if self.ma_type == "sma":
                ma_series = close.rolling(window=period, min_periods=period).mean()
                key = f"sma_{period}"
            else:  # ema
                ma_series = close.ewm(span=period, adjust=False).mean()
                key = f"ema_{period}"
            
            result[key] = ma_series
        
        return result
    
    def get_name(self) -> str:
        periods_str = "_".join(map(str, self.periods))
        return f"{self.ma_type}_{periods_str}"


class FibonacciPivotsIndicator(BaseIndicator):
    """Fibonacci pivot levels indicator."""
    
    def __init__(self, prev_high: float, prev_low: float, prev_close: float):
        self.prev_high = prev_high
        self.prev_low = prev_low
        self.prev_close = prev_close
    
    def calculate(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate Fibonacci pivot levels."""
        # Calculate pivot point
        pivot = (self.prev_high + self.prev_low + self.prev_close) / 3.0
        
        # Calculate range
        range_val = self.prev_high - self.prev_low
        
        # Fibonacci ratios
        fib_ratios = {
            'R3': pivot + (range_val * 1.000),
            'R2': pivot + (range_val * 0.618),
            'R1': pivot + (range_val * 0.382),
            'P': pivot,
            'S1': pivot - (range_val * 0.382),
            'S2': pivot - (range_val * 0.618),
            'S3': pivot - (range_val * 1.000)
        }
        
        # Create series with constant values for all data points
        result = {}
        for level, value in fib_ratios.items():
            result[level] = pd.Series([value] * len(df), index=df.index)
        
        return result
    
    def get_name(self) -> str:
        return "fibonacci_pivots"