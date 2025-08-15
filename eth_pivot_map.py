#!/usr/bin/env python3
import argparse
import datetime as dt
import io
import math
import sys
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import requests
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

# Import enhanced components
from data_fetcher import fetch_ohlc_enhanced
from indicator_engine import IndicatorEngine
from theme_manager import ThemeManager
from layout_manager import LayoutManager
from render_engine import RenderEngine
from export_manager import ExportManager
from chart_config import ChartConfig, ThemeConfig

KRAKEN_OHLC_URL = "https://api.kraken.com/0/public/OHLC"

def fetch_ohlc(pair: str, interval: int = 1440, since: int = None) -> pd.DataFrame:
    """
    Enhanced OHLC fetch function with retry logic and validation.
    Maintains backward compatibility while providing enhanced features.
    """
    return fetch_ohlc_enhanced(pair, interval, since)

def sma(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window=window, min_periods=window).mean()

def ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()

def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    up = np.where(delta > 0, delta, 0.0)
    down = np.where(delta < 0, -delta, 0.0)
    roll_up = pd.Series(up, index=series.index).ewm(alpha=1/period, adjust=False).mean()
    roll_down = pd.Series(down, index=series.index).ewm(alpha=1/period, adjust=False).mean()
    rs = roll_up / (roll_down.replace(0, np.nan))
    rsi = 100 - (100 / (1 + rs))
    return rsi.bfill()

def macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
    macd_line = ema(series, fast) - ema(series, slow)
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    hist = macd_line - signal_line
    return macd_line, signal_line, hist

def classic_pivots(prev_high: float, prev_low: float, prev_close: float) -> Dict[str, float]:
    P = (prev_high + prev_low + prev_close) / 3.0
    R1 = (2 * P) - prev_low
    R2 = P + (prev_high - prev_low)
    S1 = (2 * P) - prev_high
    S2 = P - (prev_high - prev_low)
    return {"P": P, "R1": R1, "R2": R2, "S1": S1, "S2": S2}

def make_chart(df: pd.DataFrame, days: int, tz_name: str, pair_label: str, outfile: str, 
               config: ChartConfig = None) -> None:
    """
    Enhanced chart generation using new component architecture.
    Maintains backward compatibility while providing enhanced features.
    """
    # Create default config if not provided (backward compatibility)
    if config is None:
        config = ChartConfig(
            pair=pair_label,
            interval=1440,
            days=days,
            tz_name=tz_name,
            theme="professional_dark",
            enabled_panels=["price", "volume", "rsi", "macd", "stochastic"],
            export_format="png"
        )
    
    # Prepare data
    df = df.copy()
    df = df.sort_values("datetime_utc")
    
    # Limit to the last N days for charting (if available)
    if days and len(df) > days:
        df_plot = df.iloc[-days:].copy()
    else:
        df_plot = df.copy()
    
    # Timezone conversion for x-axis labels
    if tz_name:
        try:
            df_plot["datetime_local"] = df_plot["datetime_utc"].dt.tz_convert(tz_name)
        except Exception:
            df_plot["datetime_local"] = df_plot["datetime_utc"]
            tz_name = "UTC"
    else:
        df_plot["datetime_local"] = df_plot["datetime_utc"]
        tz_name = "UTC"
    
    # Initialize enhanced components
    theme_manager = ThemeManager(config.theme)
    layout_manager = LayoutManager(config.enabled_panels)
    indicator_engine = IndicatorEngine(df_plot)
    render_engine = RenderEngine(theme_manager, layout_manager)
    export_manager = ExportManager()
    
    # Add indicators to engine
    indicator_engine.add_moving_averages([20, 50], "sma")
    indicator_engine.add_moving_averages([20], "ema")
    indicator_engine.add_bollinger_bands(config.bollinger_period, config.bollinger_std)
    indicator_engine.add_stochastic(config.stochastic_k, config.stochastic_d)
    
    # Add Fibonacci pivots if enabled
    if config.include_fibonacci_pivots and len(df_plot) >= 2:
        prev = df_plot.iloc[-2]
        indicator_engine.add_fibonacci_pivots(prev["high"], prev["low"], prev["close"])
    
    # Calculate all indicators
    indicators = indicator_engine.calculate_all()
    
    # Calculate classic pivots for backward compatibility
    if len(df_plot) < 2:
        raise RuntimeError("Not enough candles to compute pivots.")
    prev = df_plot.iloc[-2]
    pivots = classic_pivots(prev_high=prev["high"], prev_low=prev["low"], prev_close=prev["close"])
    
    # Add legacy indicators to dataframe for backward compatibility
    df_plot = _add_legacy_indicators(df_plot)
    
    # Generate chart using new render engine
    fig = render_engine.render_chart(
        df=df_plot,
        indicators=indicators,
        pivots=pivots,
        pair_label=pair_label,
        tz_name=tz_name
    )
    
    # Export chart
    success = export_manager.export_chart(
        fig=fig,
        filepath=outfile,
        export_format=config.export_format,
        dpi=config.export_quality
    )
    
    if success:
        print(f"Successfully saved enhanced chart to {outfile}")
    else:
        print(f"Failed to save chart to {outfile}")
    
    # Close figure to free memory
    plt.close(fig)


def _add_legacy_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add legacy indicators to dataframe for backward compatibility."""
    df = df.copy()
    
    # Add legacy moving averages
    df["close_sma50"] = sma(df["close"], 50)
    df["close_sma20"] = sma(df["close"], 20)
    df["close_ema20"] = ema(df["close"], 20)
    
    # Add legacy RSI
    df["rsi14"] = rsi(df["close"], 14)
    
    # Add legacy MACD
    macd_line, signal_line, hist = macd(df["close"], 12, 26, 9)
    df["macd"] = macd_line
    df["signal"] = signal_line
    df["hist"] = hist
    
    return df


def make_chart_legacy(df: pd.DataFrame, days: int, tz_name: str, pair_label: str, outfile: str) -> None:
    """
    Legacy chart generation function for backward compatibility.
    This maintains the exact original behavior.
    """
    # Prepare series
    df = df.copy()
    df = df.sort_values("datetime_utc")
    df["close_sma50"] = sma(df["close"], 50)
    df["rsi14"] = rsi(df["close"], 14)
    macd_line, signal_line, hist = macd(df["close"], 12, 26, 9)
    df["macd"] = macd_line
    df["signal"] = signal_line
    df["hist"] = hist

    # Use previous full candle for pivots (last row may be in-progress)
    if len(df) < 2:
        raise RuntimeError("Not enough candles to compute pivots.")
    prev = df.iloc[-2]
    piv = classic_pivots(prev_high=prev["high"], prev_low=prev["low"], prev_close=prev["close"])

    # Limit to the last N days for charting (if available)
    if days and len(df) > days:
        df_plot = df.iloc[-days:]
    else:
        df_plot = df

    # Timezone conversion for x-axis labels
    if tz_name:
        try:
            df_plot["datetime_local"] = df_plot["datetime_utc"].dt.tz_convert(tz_name)
        except Exception:
            df_plot["datetime_local"] = df_plot["datetime_utc"]
            tz_name = "UTC"
    else:
        df_plot["datetime_local"] = df_plot["datetime_utc"]
        tz_name = "UTC"

    # Build figure
    plt.figure(figsize=(12, 9))
    gs = GridSpec(6, 1, height_ratios=[3, 1, 2, 0, 0, 0])

    # Top pane: Price + MA50 + Pivots
    ax_price = plt.subplot(gs[0, 0])
    ax_price.plot(df_plot["datetime_local"], df_plot["close"], label="Close")
    ax_price.plot(df_plot["datetime_local"], df_plot["close_sma50"], label="SMA 50")

    # Pivot lines (horizontal across full width)
    x0, x1 = df_plot["datetime_local"].iloc[0], df_plot["datetime_local"].iloc[-1]
    for key in ["P", "R1", "R2", "S1", "S2"]:
        ax_price.hlines(piv[key], xmin=x0, xmax=x1, linestyles="dashed", label=key)

    ax_price.set_title(f"{pair_label} — Daily Pivot Map (Classic)  |  TZ: {tz_name}")
    ax_price.set_ylabel("Price")
    ax_price.legend(loc="best")

    # Middle pane: RSI(14)
    ax_rsi = plt.subplot(gs[1, 0], sharex=ax_price)
    ax_rsi.plot(df_plot["datetime_local"], df_plot["rsi14"], label="RSI(14)")
    ax_rsi.axhline(70, linestyle="--")
    ax_rsi.axhline(30, linestyle="--")
    ax_rsi.set_ylabel("RSI")
    ax_rsi.set_ylim(0, 100)
    ax_rsi.legend(loc="best")

    # Bottom pane: MACD
    ax_macd = plt.subplot(gs[2, 0], sharex=ax_price)
    ax_macd.plot(df_plot["datetime_local"], df_plot["macd"], label="MACD(12,26)")
    ax_macd.plot(df_plot["datetime_local"], df_plot["signal"], label="Signal(9)")
    # Histogram bars
    ax_macd.bar(df_plot["datetime_local"], df_plot["hist"], width=0.8, align="center")
    ax_macd.set_ylabel("MACD")
    ax_macd.legend(loc="best")

    # Footnote with pivot values (rounded)
    pv = f"P:{piv['P']:.2f}  R1:{piv['R1']:.2f}  R2:{piv['R2']:.2f}  S1:{piv['S1']:.2f}  S2:{piv['S2']:.2f}"
    plt.suptitle(pv, y=0.02)

    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    plt.savefig(outfile, dpi=160, bbox_inches="tight")
    print(f"Saved chart to {outfile}")

def load_config_from_file(config_path: str) -> ChartConfig:
    """Load configuration from JSON file."""
    import json
    from pathlib import Path
    
    try:
        config_file = Path(config_path)
        if not config_file.exists():
            print(f"Config file {config_path} not found, using defaults")
            return None
        
        with open(config_file, 'r') as f:
            config_data = json.load(f)
        
        # Create ChartConfig from loaded data
        config = ChartConfig(**config_data)
        print(f"Loaded configuration from {config_path}")
        return config
        
    except Exception as e:
        print(f"Error loading config from {config_path}: {e}")
        return None


def save_config_to_file(config: ChartConfig, config_path: str) -> bool:
    """Save configuration to JSON file."""
    import json
    from pathlib import Path
    from dataclasses import asdict
    
    try:
        config_file = Path(config_path)
        config_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert dataclass to dict
        config_dict = asdict(config)
        
        with open(config_file, 'w') as f:
            json.dump(config_dict, f, indent=2)
        
        print(f"Saved configuration to {config_path}")
        return True
        
    except Exception as e:
        print(f"Error saving config to {config_path}: {e}")
        return False


def validate_config(config: ChartConfig) -> Tuple[bool, List[str]]:
    """Validate configuration and return (is_valid, error_messages)."""
    errors = []
    
    # Validate pair
    if not config.pair or not isinstance(config.pair, str):
        errors.append("Invalid pair: must be a non-empty string")
    
    # Validate interval
    if config.interval <= 0:
        errors.append("Invalid interval: must be positive")
    
    # Validate days
    if config.days <= 0:
        errors.append("Invalid days: must be positive")
    
    # Validate theme
    valid_themes = ["professional_dark", "light", "classic"]
    if config.theme not in valid_themes:
        errors.append(f"Invalid theme: must be one of {valid_themes}")
    
    # Validate panels
    valid_panels = ["price", "volume", "rsi", "macd", "stochastic"]
    for panel in config.enabled_panels:
        if panel not in valid_panels:
            errors.append(f"Invalid panel '{panel}': must be one of {valid_panels}")
    
    # Validate chart size
    if len(config.chart_size) != 2 or any(s <= 0 for s in config.chart_size):
        errors.append("Invalid chart_size: must be tuple of two positive numbers")
    
    # Validate export format
    valid_formats = ["png", "svg", "pdf"]
    if config.export_format not in valid_formats:
        errors.append(f"Invalid export_format: must be one of {valid_formats}")
    
    # Validate export quality
    if config.export_quality <= 0 or config.export_quality > 600:
        errors.append("Invalid export_quality: must be between 1 and 600")
    
    # Validate indicator settings
    if config.bollinger_period <= 0:
        errors.append("Invalid bollinger_period: must be positive")
    
    if config.bollinger_std <= 0:
        errors.append("Invalid bollinger_std: must be positive")
    
    if config.stochastic_k <= 0:
        errors.append("Invalid stochastic_k: must be positive")
    
    if config.stochastic_d <= 0:
        errors.append("Invalid stochastic_d: must be positive")
    
    return len(errors) == 0, errors


def create_default_config(pair: str, interval: int, days: int, tz_name: str) -> ChartConfig:
    """Create a default configuration with sensible defaults."""
    return ChartConfig(
        pair=pair,
        interval=interval,
        days=days,
        tz_name=tz_name,
        theme="professional_dark",
        enabled_panels=["price", "volume", "rsi", "macd", "stochastic"],
        chart_size=(14, 10),
        export_format="png",
        export_quality=300,
        bollinger_period=20,
        bollinger_std=2.0,
        stochastic_k=14,
        stochastic_d=3,
        include_fibonacci_pivots=True
    )


def main():
    parser = argparse.ArgumentParser(description="Enhanced Daily Pivot Map for Kraken pairs (ETH/USDT default)")
    parser.add_argument("--pair", type=str, default="ETHUSDT", help="Kraken pair symbol (e.g., ETHUSDT, ETHUSD)")
    parser.add_argument("--interval", type=int, default=1440, help="Candle interval minutes (1440 = 1D)")
    parser.add_argument("--days", type=int, default=180, help="Days of history to display")
    parser.add_argument("--tz", type=str, default="America/Chicago", help="Timezone name for display (e.g., America/Chicago)")
    parser.add_argument("--outfile", type=str, default=None, help="Output file path")
    
    # New enhanced options
    parser.add_argument("--theme", type=str, default="professional_dark", 
                       choices=["professional_dark", "light", "classic"], 
                       help="Chart theme")
    parser.add_argument("--panels", type=str, nargs='+', 
                       default=["price", "volume", "rsi", "macd", "stochastic"],
                       choices=["price", "volume", "rsi", "macd", "stochastic"],
                       help="Enabled chart panels")
    parser.add_argument("--export-format", type=str, default="png", 
                       choices=["png", "svg", "pdf"], 
                       help="Export format")
    parser.add_argument("--config", type=str, default=None, 
                       help="Path to configuration file")
    parser.add_argument("--save-config", type=str, default=None, 
                       help="Save current configuration to file")
    parser.add_argument("--legacy", action="store_true", 
                       help="Use legacy chart generation (original behavior)")
    
    args = parser.parse_args()

    # Load configuration
    config = None
    if args.config:
        config = load_config_from_file(args.config)
    
    if config is None:
        # Create config from command line arguments
        config = create_default_config(args.pair, args.interval, args.days, args.tz)
        config.theme = args.theme
        config.enabled_panels = args.panels
        config.export_format = args.export_format
    
    # Validate configuration
    is_valid, errors = validate_config(config)
    if not is_valid:
        print("Configuration validation errors:")
        for error in errors:
            print(f"  - {error}")
        sys.exit(1)
    
    # Save configuration if requested
    if args.save_config:
        save_config_to_file(config, args.save_config)
    
    # Fetch data
    df = fetch_ohlc(config.pair, interval=config.interval)

    # Generate output filename
    pair_label = config.pair.upper()
    now = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    if args.outfile:
        outfile = args.outfile
    else:
        ext = "." + config.export_format
        outfile = f"pivot_map_{pair_label}_{now}{ext}"

    # Generate chart
    if args.legacy:
        print("Using legacy chart generation...")
        make_chart_legacy(df, days=config.days, tz_name=config.tz_name, 
                         pair_label=pair_label, outfile=outfile)
    else:
        print("Using enhanced chart generation...")
        make_chart(df, days=config.days, tz_name=config.tz_name, 
                  pair_label=pair_label, outfile=outfile, config=config)

if __name__ == "__main__":
    main()
