#!/usr/bin/env python3
"""
Configuration models for the enhanced pivot chart system.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass
class ChartConfig:
    """Configuration for chart generation and display options."""
    # Existing fields
    pair: str
    interval: int
    days: int
    tz_name: str
    
    # New configuration options
    theme: str = "professional_dark"
    enabled_panels: List[str] = field(default_factory=lambda: ["price", "volume", "rsi", "macd", "stochastic"])
    chart_size: Tuple[int, int] = (14, 10)
    export_format: str = "png"
    export_quality: int = 300
    
    # Indicator settings
    bollinger_period: int = 20
    bollinger_std: float = 2.0
    stochastic_k: int = 14
    stochastic_d: int = 3
    include_fibonacci_pivots: bool = True


@dataclass
class ThemeConfig:
    """Configuration for chart theming and visual styling."""
    name: str
    background_color: str
    grid_color: str
    text_color: str
    
    # Price colors
    bullish_color: str
    bearish_color: str
    
    # Pivot colors
    pivot_color: str
    resistance_colors: List[str]  # R1, R2, etc.
    support_colors: List[str]     # S1, S2, etc.
    
    # Indicator colors
    sma_colors: Dict[int, str]    # {20: "blue", 50: "orange"}
    ema_colors: Dict[int, str]
    bollinger_colors: Dict[str, str]  # {"upper": "red", "lower": "green", "middle": "yellow"}