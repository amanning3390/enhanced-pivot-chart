#!/usr/bin/env python3
"""
RenderEngine for creating chart visualizations.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.axes as axes
import numpy as np
from theme_manager import ThemeManager
from layout_manager import LayoutManager


class BaseRenderer(ABC):
    """Abstract base class for panel renderers."""
    
    @abstractmethod
    def render(self, ax: axes.Axes, df: pd.DataFrame, **kwargs) -> None:
        """Render the panel content."""
        pass
    
    @abstractmethod
    def get_panel_name(self) -> str:
        """Return the panel name this renderer handles."""
        pass


class RenderEngine:
    """Engine for rendering chart panels and components."""
    
    def __init__(self, theme_manager: ThemeManager, layout_manager: LayoutManager):
        """Initialize with theme and layout managers."""
        self.theme_manager = theme_manager
        self.layout_manager = layout_manager
        self.renderers: Dict[str, BaseRenderer] = {}
        self._register_default_renderers()
    
    def _register_default_renderers(self) -> None:
        """Register default panel renderers."""
        self.renderers['price'] = PriceRenderer(self.theme_manager)
        self.renderers['volume'] = VolumeRenderer(self.theme_manager)
        self.renderers['rsi'] = RSIRenderer(self.theme_manager)
        self.renderers['macd'] = MACDRenderer(self.theme_manager)
        self.renderers['stochastic'] = StochasticRenderer(self.theme_manager)
    
    def add_renderer(self, renderer: BaseRenderer) -> None:
        """Add a custom renderer."""
        self.renderers[renderer.get_panel_name()] = renderer
    
    def render_chart(self, df: pd.DataFrame, indicators: Dict[str, Any], 
                    pivots: Dict[str, float], pair_label: str, tz_name: str) -> plt.Figure:
        """Render the complete chart with all panels."""
        # Apply theme
        self.theme_manager.apply_style()
        
        # Create figure and gridspec
        fig_size = self.layout_manager.calculate_figure_size()
        fig = plt.figure(figsize=fig_size)
        gs = self.layout_manager.create_gridspec(fig_size)
        
        # Get panel order
        panel_order = self.layout_manager.get_panel_order()
        
        # Render each panel
        axes_dict = {}
        for i, panel_name in enumerate(panel_order):
            if panel_name in self.renderers:
                ax = fig.add_subplot(gs[i, 0])
                axes_dict[panel_name] = ax
                
                # Share x-axis with price panel for all panels except price itself
                if panel_name != 'price' and 'price' in axes_dict:
                    ax.sharex(axes_dict['price'])
                
                # Render the panel
                self.renderers[panel_name].render(
                    ax, df, 
                    indicators=indicators, 
                    pivots=pivots,
                    pair_label=pair_label,
                    tz_name=tz_name
                )
        
        # Add overall title and formatting
        self._add_chart_header(fig, pair_label, tz_name, pivots, indicators)
        
        # Improved layout with better spacing to prevent overlaps
        plt.tight_layout(rect=[0, 0.08, 1, 0.92], h_pad=2.0, w_pad=1.0)
        return fig
    
    def _add_chart_header(self, fig: plt.Figure, pair_label: str, 
                         tz_name: str, pivots: Dict[str, float], indicators: Dict[str, Any]) -> None:
        """Add comprehensive chart header with market statistics and pivot information."""
        # Format pivot values
        pivot_text = "  ".join([f"{k}:{v:.2f}" for k, v in pivots.items()])
        fig.suptitle(pivot_text, y=0.02, fontsize=10)
        
        # Add market statistics header at the top with proper spacing
        self._add_market_statistics_header(fig, pair_label, tz_name)
        
        # Add comprehensive legend and indicator information with spacing
        self._add_comprehensive_legend(fig, indicators)
    
    def _add_market_statistics_header(self, fig: plt.Figure, pair_label: str, tz_name: str) -> None:
        """Add market statistics header with current price, 24h change, and volume."""
        # Get the first axes to extract data for statistics
        axes = fig.get_axes()
        if not axes:
            return
        
        # Try to get data from the price panel (first axes)
        price_ax = axes[0]
        lines = price_ax.get_lines()
        
        if not lines:
            return
        
        # Get price data from the close price line
        close_line = None
        for line in lines:
            if line.get_label() == 'Close':
                close_line = line
                break
        
        if not close_line:
            return
        
        # Extract price data
        price_data = close_line.get_ydata()
        if len(price_data) == 0:
            return
        
        current_price = price_data[-1]
        
        # Calculate 24h change if we have enough data
        change_24h = 0.0
        change_24h_percent = 0.0
        if len(price_data) > 1:
            # Assume the data represents 24h period or use available data
            start_price = price_data[0]
            change_24h = current_price - start_price
            change_24h_percent = (change_24h / start_price) * 100 if start_price != 0 else 0.0
        
        # Get volume data if available
        volume_info = ""
        volume_ax = None
        for ax in axes:
            if hasattr(ax, 'containers') and ax.containers:  # Volume bars
                volume_ax = ax
                break
        
        if volume_ax and volume_ax.containers:
            # Get volume data from bar chart
            volume_bars = volume_ax.containers[0]
            if volume_bars:
                volumes = [bar.get_height() for bar in volume_bars]
                if volumes:
                    total_volume = sum(volumes)
                    volume_info = f" | Vol: {self._format_volume(total_volume)}"
        
        # Format the header text
        colors = self.theme_manager.get_colors()
        change_color = colors['bullish'] if change_24h >= 0 else colors['bearish']
        change_symbol = "+" if change_24h >= 0 else ""
        
        # Get timestamp information
        timestamp_info = self._get_timestamp_info(fig, tz_name)
        
        # Create header text WITHOUT the 24h change (to avoid overlap)
        base_header_text = f"{pair_label} | Price: {current_price:.4f}"
        change_text = f"24h: {change_symbol}{change_24h:.4f} ({change_symbol}{change_24h_percent:.2f}%)"
        volume_text = volume_info
        
        # Add base header text
        fig.text(0.02, 0.96, base_header_text, fontsize=10, fontweight='bold',
                color=colors['text'], ha='left', va='top',
                bbox=dict(boxstyle='round,pad=0.4', 
                         facecolor=colors['background'], 
                         alpha=0.9, 
                         edgecolor=colors['grid'],
                         linewidth=0.5))
        
        # Add colored change indicator with proper spacing
        # Calculate position more accurately based on actual text width
        base_text_width = len(base_header_text) * 0.0055  # More accurate character width
        change_x_pos = 0.02 + base_text_width + 0.01  # Add small buffer
        
        fig.text(change_x_pos, 0.96, change_text, fontsize=10, fontweight='bold',
                color=change_color, ha='left', va='top',
                bbox=dict(boxstyle='round,pad=0.3', 
                         facecolor=colors['background'], 
                         alpha=0.8, 
                         edgecolor=change_color,
                         linewidth=0.5))
        
        # Add volume information if available
        if volume_info:
            volume_x_pos = change_x_pos + len(change_text) * 0.0055 + 0.01
            fig.text(volume_x_pos, 0.96, volume_text, fontsize=10, fontweight='bold',
                    color=colors['text'], ha='left', va='top')
        
        # Add timestamp information with better positioning
        if timestamp_info:
            fig.text(0.98, 0.96, timestamp_info, fontsize=9,
                    color=colors['text'], ha='right', va='top',
                    alpha=0.9,
                    bbox=dict(boxstyle='round,pad=0.3', 
                             facecolor=colors['background'], 
                             alpha=0.8, 
                             edgecolor=colors['grid'],
                             linewidth=0.5))
    
    def _format_volume(self, volume: float) -> str:
        """Format volume with appropriate units (K, M, B)."""
        if volume >= 1_000_000_000:
            return f"{volume / 1_000_000_000:.2f}B"
        elif volume >= 1_000_000:
            return f"{volume / 1_000_000:.2f}M"
        elif volume >= 1_000:
            return f"{volume / 1_000:.2f}K"
        else:
            return f"{volume:.0f}"
    
    def _add_comprehensive_legend(self, fig: plt.Figure, indicators: Dict[str, Any]) -> None:
        """Add comprehensive legend showing all indicators and their parameters."""
        colors = self.theme_manager.get_colors()
        
        # Collect indicator information
        indicator_info = []
        
        # Moving averages
        sma_data = indicators.get('sma_20_50', {})
        if sma_data:
            if 'sma_20' in sma_data:
                indicator_info.append("SMA(20)")
            if 'sma_50' in sma_data:
                indicator_info.append("SMA(50)")
        
        ema_data = indicators.get('ema_20', {})
        if ema_data and 'ema_20' in ema_data:
            indicator_info.append("EMA(20)")
        
        # Bollinger Bands
        bollinger_data = indicators.get('bollinger_bands_20_2.0', {})
        if bollinger_data and 'upper' in bollinger_data:
            indicator_info.append("BB(20,2.0)")
        
        # Stochastic
        stoch_data = indicators.get('stochastic_14_3', {})
        if stoch_data and 'k_percent' in stoch_data:
            indicator_info.append("Stoch(14,3)")
        
        # Volume SMA
        volume_ma_data = indicators.get('volume_sma_20', {})
        if volume_ma_data and 'volume_sma_20' in volume_ma_data:
            indicator_info.append("Vol SMA(20)")
        
        # Fibonacci pivots
        fib_data = indicators.get('fibonacci_pivots', {})
        if fib_data:
            indicator_info.append("Fib Pivots")
        
        # Create indicator status text
        if indicator_info:
            indicator_text = "Indicators: " + " | ".join(indicator_info)
            
            # Add indicator information at the bottom right with better spacing
            fig.text(0.98, 0.04, indicator_text, fontsize=8,
                    color=colors['text'], ha='right', va='bottom',
                    alpha=0.8,
                    bbox=dict(boxstyle='round,pad=0.3', 
                             facecolor=colors['background'], 
                             alpha=0.7, 
                             edgecolor=colors['grid'],
                             linewidth=0.5))
    
    def _get_timestamp_info(self, fig: plt.Figure, tz_name: str) -> str:
        """Get timestamp and timezone information for display."""
        from datetime import datetime
        import pytz
        
        try:
            # Get current time in UTC
            utc_now = datetime.utcnow()
            utc_str = utc_now.strftime("%H:%M:%S UTC")
            
            # Try to get local time in specified timezone
            if tz_name and tz_name != 'UTC':
                try:
                    local_tz = pytz.timezone(tz_name)
                    local_time = utc_now.replace(tzinfo=pytz.UTC).astimezone(local_tz)
                    local_str = local_time.strftime(f"%H:%M:%S {tz_name}")
                    return f"{local_str} | {utc_str}"
                except Exception:
                    # Fallback to UTC if timezone conversion fails
                    return f"TZ: {tz_name} | {utc_str}"
            else:
                return utc_str
                
        except Exception:
            # Fallback if datetime operations fail
            return f"TZ: {tz_name}" if tz_name else "UTC"
    
    def _validate_timezone(self, tz_name: str) -> bool:
        """Validate timezone name and return True if valid."""
        if not tz_name:
            return False
        
        try:
            import pytz
            pytz.timezone(tz_name)
            return True
        except Exception:
            return False
        
        # Add calculation status information
        self._add_calculation_status(fig, indicators, colors)
    
    def _add_calculation_status(self, fig: plt.Figure, indicators: Dict[str, Any], colors: Dict[str, Any]) -> None:
        """Add indicator calculation status and period information."""
        status_info = []
        
        # Check which indicators are active and their status
        total_indicators = 0
        active_indicators = 0
        
        expected_indicators = [
            'sma_20_50', 'ema_20', 'bollinger_bands_20_2.0', 
            'stochastic_14_3', 'volume_sma_20', 'fibonacci_pivots'
        ]
        
        for indicator_name in expected_indicators:
            total_indicators += 1
            if indicator_name in indicators and indicators[indicator_name]:
                active_indicators += 1
        
        # Create status text
        status_text = f"Status: {active_indicators}/{total_indicators} indicators active"
        
        # Add status information at the bottom left with better spacing
        fig.text(0.02, 0.04, status_text, fontsize=8,
                color=colors['text'], ha='left', va='bottom',
                alpha=0.8,
                bbox=dict(boxstyle='round,pad=0.3', 
                         facecolor=colors['background'], 
                         alpha=0.7, 
                         edgecolor=colors['grid'],
                         linewidth=0.5))


class PriceRenderer(BaseRenderer):
    """Renderer for the main price panel."""
    
    def __init__(self, theme_manager: ThemeManager):
        self.theme_manager = theme_manager
    
    def render(self, ax: axes.Axes, df: pd.DataFrame, **kwargs) -> None:
        """Render enhanced price panel with multiple moving averages, Bollinger Bands, and improved pivots."""
        indicators = kwargs.get('indicators', {})
        pivots = kwargs.get('pivots', {})
        pair_label = kwargs.get('pair_label', '')
        tz_name = kwargs.get('tz_name', 'UTC')
        
        colors = self.theme_manager.get_colors()
        pivot_colors = self.theme_manager.get_pivot_colors()
        
        # Plot price line
        ax.plot(df['datetime_local'], df['close'], 
               color=colors['text'], label='Close', linewidth=1.5)
        
        # Plot multiple moving averages (SMA20, SMA50, EMA20)
        self._render_moving_averages(ax, df, indicators, colors)
        
        # Plot Bollinger Bands with fill
        self._render_bollinger_bands(ax, df, indicators, colors)
        
        # Plot improved pivot lines with distinct colors
        self._render_pivot_lines(ax, df, pivots, pivot_colors, colors)
        
        # Add pivot level annotations and labels
        self._add_pivot_annotations(ax, df, pivots, pivot_colors, colors)
        
        ax.set_title(f"{pair_label} — Enhanced Pivot Chart | TZ: {tz_name}")
        ax.set_ylabel("Price")
        ax.legend(loc='upper left', fontsize=7, framealpha=0.9, 
                 bbox_to_anchor=(0.01, 0.99), ncol=2)
    
    def _render_moving_averages(self, ax: axes.Axes, df: pd.DataFrame, 
                               indicators: Dict[str, Any], colors: Dict[str, Any]) -> None:
        """Render multiple moving averages (SMA20, SMA50, EMA20)."""
        # Look for SMA data in indicators
        sma_data = indicators.get('sma_20_50', {})
        if sma_data:
            if 'sma_20' in sma_data:
                ax.plot(df['datetime_local'], sma_data['sma_20'], 
                       color=colors['sma'][20], label='SMA 20', alpha=0.8, linewidth=1.2)
            if 'sma_50' in sma_data:
                ax.plot(df['datetime_local'], sma_data['sma_50'], 
                       color=colors['sma'][50], label='SMA 50', alpha=0.8, linewidth=1.2)
        
        # Look for EMA data in indicators
        ema_data = indicators.get('ema_20', {})
        if ema_data and 'ema_20' in ema_data:
            ax.plot(df['datetime_local'], ema_data['ema_20'], 
                   color=colors['ema'][20], label='EMA 20', alpha=0.8, linewidth=1.2)
        
        # Fallback: check if moving averages are directly in dataframe (legacy support)
        if 'close_sma20' in df.columns:
            ax.plot(df['datetime_local'], df['close_sma20'], 
                   color=colors['sma'][20], label='SMA 20', alpha=0.8, linewidth=1.2)
        if 'close_sma50' in df.columns:
            ax.plot(df['datetime_local'], df['close_sma50'], 
                   color=colors['sma'][50], label='SMA 50', alpha=0.8, linewidth=1.2)
        if 'close_ema20' in df.columns:
            ax.plot(df['datetime_local'], df['close_ema20'], 
                   color=colors['ema'][20], label='EMA 20', alpha=0.8, linewidth=1.2)
    
    def _render_bollinger_bands(self, ax: axes.Axes, df: pd.DataFrame, 
                               indicators: Dict[str, Any], colors: Dict[str, Any]) -> None:
        """Render Bollinger Bands with fill between upper and lower bands."""
        bollinger_data = indicators.get('bollinger_bands_20_2.0', {})
        if bollinger_data and 'upper' in bollinger_data and 'lower' in bollinger_data:
            # Plot the bands
            ax.plot(df['datetime_local'], bollinger_data['upper'], 
                   color=colors['bollinger']['upper'], alpha=0.7, label='BB Upper', linewidth=1.0)
            ax.plot(df['datetime_local'], bollinger_data['lower'], 
                   color=colors['bollinger']['lower'], alpha=0.7, label='BB Lower', linewidth=1.0)
            
            # Plot middle line if available
            if 'middle' in bollinger_data:
                ax.plot(df['datetime_local'], bollinger_data['middle'], 
                       color=colors['bollinger']['middle'], alpha=0.6, label='BB Middle', 
                       linewidth=0.8, linestyle='--')
            
            # Fill between upper and lower bands
            ax.fill_between(df['datetime_local'], 
                          bollinger_data['upper'], bollinger_data['lower'],
                          alpha=0.08, color=colors['bollinger']['middle'], 
                          label='BB Fill')
    
    def _render_pivot_lines(self, ax: axes.Axes, df: pd.DataFrame, pivots: Dict[str, float], 
                           pivot_colors: Dict[str, str], colors: Dict[str, Any]) -> None:
        """Render improved pivot lines with distinct colors for resistance and support."""
        if not pivots or len(df) == 0:
            return
        
        x_min, x_max = df['datetime_local'].iloc[0], df['datetime_local'].iloc[-1]
        
        # Define line styles for different pivot types
        line_styles = {
            'P': '-',      # Solid line for main pivot
            'R1': '--', 'R2': '--', 'R3': '--',  # Dashed for resistance
            'S1': '--', 'S2': '--', 'S3': '--',  # Dashed for support
            # Fibonacci pivots (if present)
            'R0.382': ':', 'R0.618': ':', 'R1.0': ':',  # Dotted for Fibonacci
            'S0.382': ':', 'S0.618': ':', 'S1.0': ':'
        }
        
        # Define line widths for different pivot importance
        line_widths = {
            'P': 1.5,      # Thicker for main pivot
            'R1': 1.2, 'S1': 1.2,  # Medium for primary levels
            'R2': 1.0, 'S2': 1.0,  # Standard for secondary levels
            'R3': 0.8, 'S3': 0.8   # Thinner for tertiary levels
        }
        
        for level, value in pivots.items():
            color = pivot_colors.get(level, colors['pivot'])
            line_style = line_styles.get(level, '--')
            line_width = line_widths.get(level, 1.0)
            
            # Add alpha based on pivot importance
            alpha = 0.9 if level == 'P' else 0.7 if level in ['R1', 'S1'] else 0.6
            
            ax.hlines(value, xmin=x_min, xmax=x_max, 
                     colors=color, linestyles=line_style, 
                     linewidths=line_width, label=level, alpha=alpha)
    
    def _add_pivot_annotations(self, ax: axes.Axes, df: pd.DataFrame, pivots: Dict[str, float], 
                              pivot_colors: Dict[str, str], colors: Dict[str, Any]) -> None:
        """Add pivot level labels showing price values and interaction markers."""
        if not pivots or len(df) == 0:
            return
        
        current_price = df['close'].iloc[-1] if len(df) > 0 else 0
        x_position = df['datetime_local'].iloc[-1] if len(df) > 0 else 0
        
        # Sort pivots by value for better label positioning
        sorted_pivots = sorted(pivots.items(), key=lambda x: x[1], reverse=True)
        
        # Track used y-positions to avoid overlaps
        used_positions = []
        min_spacing = (max(pivots.values()) - min(pivots.values())) * 0.02  # 2% of price range
        
        for level, value in sorted_pivots:
            color = pivot_colors.get(level, colors['pivot'])
            
            # Adjust position to avoid overlaps
            adjusted_value = self._adjust_annotation_position(value, used_positions, min_spacing)
            used_positions.append(adjusted_value)
            
            # Create annotation with price value
            annotation_text = f"{level}: {value:.2f}"
            
            # Determine if price is near this pivot level (within 1% for interaction marker)
            price_diff_percent = abs(current_price - value) / value * 100
            is_near_pivot = price_diff_percent <= 1.0
            
            # Add price value annotation with better positioning
            ax.annotate(annotation_text, 
                       xy=(x_position, value), 
                       xytext=(15, 0 if adjusted_value == value else (adjusted_value - value) * 500),
                       textcoords='offset points',
                       color=color, 
                       fontsize=7, 
                       alpha=0.9,
                       bbox=dict(boxstyle='round,pad=0.2', 
                                facecolor=color, 
                                alpha=0.15, 
                                edgecolor=color, 
                                linewidth=0.5),
                       ha='left',
                       va='center',
                       clip_on=True)
            
            # Add interaction marker if price is near pivot level
            if is_near_pivot:
                self._add_pivot_interaction_marker(ax, df, value, color, level)
    
    def _adjust_annotation_position(self, target_value: float, used_positions: List[float], 
                                   min_spacing: float) -> float:
        """Adjust annotation position to avoid overlaps."""
        adjusted_value = target_value
        
        for used_pos in used_positions:
            if abs(adjusted_value - used_pos) < min_spacing:
                # Move annotation up or down to avoid overlap
                if adjusted_value > used_pos:
                    adjusted_value = used_pos + min_spacing
                else:
                    adjusted_value = used_pos - min_spacing
        
        return adjusted_value
    
    def _add_pivot_interaction_marker(self, ax: axes.Axes, df: pd.DataFrame, 
                                     pivot_value: float, color: str, level: str) -> None:
        """Add visual markers for price interactions with pivot levels."""
        if len(df) < 2:
            return
        
        # Look for recent price interactions with this pivot level
        recent_data = df.tail(20)  # Check last 20 data points
        
        interactions = []
        for i in range(1, len(recent_data)):
            prev_close = recent_data['close'].iloc[i-1]
            curr_close = recent_data['close'].iloc[i]
            curr_time = recent_data['datetime_local'].iloc[i]
            
            # Check if price crossed the pivot level
            if (prev_close <= pivot_value <= curr_close) or (prev_close >= pivot_value >= curr_close):
                interactions.append((curr_time, pivot_value))
        
        # Add markers for interactions
        for interaction_time, interaction_price in interactions[-3:]:  # Show last 3 interactions
            ax.scatter(interaction_time, interaction_price, 
                      color=color, s=50, alpha=0.8, 
                      marker='o', edgecolors='white', linewidths=1,
                      zorder=10)
            
            # Add small arrow pointing to the interaction
            ax.annotate('', xy=(interaction_time, interaction_price),
                       xytext=(interaction_time, interaction_price + (pivot_value * 0.005)),
                       arrowprops=dict(arrowstyle='->', color=color, alpha=0.6, lw=1))
    
    def get_panel_name(self) -> str:
        return "price"


class VolumeRenderer(BaseRenderer):
    """Renderer for volume panel with directional coloring and moving average overlay."""
    
    def __init__(self, theme_manager: ThemeManager):
        self.theme_manager = theme_manager
    
    def render(self, ax: axes.Axes, df: pd.DataFrame, **kwargs) -> None:
        """Render volume bars with color coding based on price direction and optional moving average."""
        colors = self.theme_manager.get_colors()
        indicators = kwargs.get('indicators', {})
        
        # Calculate price direction for coloring
        price_up = df['close'] >= df['open']
        bar_colors = [colors['bullish'] if up else colors['bearish'] for up in price_up]
        
        # Calculate bar width based on data frequency
        bar_width = self._calculate_bar_width(df)
        
        # Render volume bars with directional coloring
        bars = ax.bar(df['datetime_local'], df['volume'], 
                     color=bar_colors, alpha=0.7, width=bar_width,
                     edgecolor='none')
        
        # Add volume moving average overlay if available
        self._render_volume_moving_average(ax, df, indicators, colors)
        
        # Styling and formatting
        ax.set_ylabel("Volume")
        ax.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        
        # Add subtle grid for better readability
        ax.grid(True, alpha=0.3, axis='y')
        
        # Set y-axis to start from 0 for better volume visualization
        ax.set_ylim(bottom=0)
    
    def _calculate_bar_width(self, df: pd.DataFrame) -> float:
        """Calculate appropriate bar width based on data frequency."""
        if len(df) < 2:
            return 0.8
        
        # Calculate average time difference between data points
        time_diff = (df['datetime_local'].iloc[1] - df['datetime_local'].iloc[0]).total_seconds()
        
        # Adjust bar width based on timeframe
        if time_diff <= 300:  # 5 minutes or less
            return 0.9
        elif time_diff <= 3600:  # 1 hour or less
            return 0.8
        elif time_diff <= 86400:  # 1 day or less
            return 0.7
        else:
            return 0.6
    
    def _render_volume_moving_average(self, ax: axes.Axes, df: pd.DataFrame, 
                                     indicators: Dict[str, Any], colors: Dict[str, Any]) -> None:
        """Render volume moving average overlay if available."""
        # Check if volume moving average is available in indicators
        volume_ma_data = indicators.get('volume_sma_20', {})
        if volume_ma_data and 'volume_sma_20' in volume_ma_data:
            ax.plot(df['datetime_local'], volume_ma_data['volume_sma_20'], 
                   color=colors['text'], alpha=0.8, linewidth=1.5, 
                   label='Volume SMA(20)', linestyle='-')
            ax.legend(loc='upper right', fontsize=7, framealpha=0.9)
            return
        
        # Fallback: calculate simple volume moving average if not in indicators
        if 'volume' in df.columns and len(df) >= 20:
            volume_sma = df['volume'].rolling(window=20, min_periods=10).mean()
            ax.plot(df['datetime_local'], volume_sma, 
                   color=colors['text'], alpha=0.8, linewidth=1.5, 
                   label='Volume SMA(20)', linestyle='-')
            ax.legend(loc='upper right', fontsize=7, framealpha=0.9)
    
    def get_panel_name(self) -> str:
        return "volume"


class RSIRenderer(BaseRenderer):
    """Renderer for RSI panel."""
    
    def __init__(self, theme_manager: ThemeManager):
        self.theme_manager = theme_manager
    
    def render(self, ax: axes.Axes, df: pd.DataFrame, **kwargs) -> None:
        """Render RSI oscillator."""
        colors = self.theme_manager.get_colors()
        
        if 'rsi14' in df.columns:
            ax.plot(df['datetime_local'], df['rsi14'], 
                   color=colors['text'], label='RSI(14)')
        
        # Add reference lines
        ax.axhline(70, color=colors['bearish'], linestyle='--', alpha=0.5)
        ax.axhline(30, color=colors['bullish'], linestyle='--', alpha=0.5)
        ax.axhline(50, color=colors['text'], linestyle='-', alpha=0.3)
        
        ax.set_ylabel("RSI")
        ax.set_ylim(0, 100)
        ax.legend(loc='upper right', fontsize=7, framealpha=0.9)
    
    def get_panel_name(self) -> str:
        return "rsi"


class MACDRenderer(BaseRenderer):
    """Renderer for MACD panel."""
    
    def __init__(self, theme_manager: ThemeManager):
        self.theme_manager = theme_manager
    
    def render(self, ax: axes.Axes, df: pd.DataFrame, **kwargs) -> None:
        """Render MACD lines and histogram."""
        colors = self.theme_manager.get_colors()
        
        if all(col in df.columns for col in ['macd', 'signal', 'hist']):
            ax.plot(df['datetime_local'], df['macd'], 
                   color=colors['text'], label='MACD(12,26)')
            ax.plot(df['datetime_local'], df['signal'], 
                   color=colors['sma'][20], label='Signal(9)')
            
            # Histogram bars
            hist_colors = [colors['bullish'] if h >= 0 else colors['bearish'] 
                          for h in df['hist']]
            ax.bar(df['datetime_local'], df['hist'], 
                   color=hist_colors, alpha=0.6, width=0.8)
        
        ax.axhline(0, color=colors['text'], linestyle='-', alpha=0.3)
        ax.set_ylabel("MACD")
        ax.legend(loc='upper right', fontsize=7, framealpha=0.9)
    
    def get_panel_name(self) -> str:
        return "macd"


class StochasticRenderer(BaseRenderer):
    """Renderer for Stochastic oscillator panel with proper scaling and reference lines."""
    
    def __init__(self, theme_manager: ThemeManager):
        self.theme_manager = theme_manager
    
    def render(self, ax: axes.Axes, df: pd.DataFrame, **kwargs) -> None:
        """Render Stochastic %K and %D lines with overbought/oversold reference lines."""
        colors = self.theme_manager.get_colors()
        indicators = kwargs.get('indicators', {})
        
        # Look for stochastic data in indicators
        stoch_data = indicators.get('stochastic_14_3', {})
        if stoch_data and 'k_percent' in stoch_data and 'd_percent' in stoch_data:
            # Plot %K line (faster line)
            ax.plot(df['datetime_local'], stoch_data['k_percent'], 
                   color=colors['text'], label='%K(14)', alpha=0.9, linewidth=1.2)
            
            # Plot %D line (slower, smoothed line)
            ax.plot(df['datetime_local'], stoch_data['d_percent'], 
                   color=colors['sma'][20], label='%D(3)', alpha=0.9, linewidth=1.2)
        else:
            # Show message if no stochastic data available
            ax.text(0.5, 0.5, 'Stochastic data not available', 
                   transform=ax.transAxes, ha='center', va='center',
                   color=colors['text'], alpha=0.6, fontsize=10)
        
        # Add overbought (80) and oversold (20) reference lines
        ax.axhline(80, color=colors['bearish'], linestyle='--', alpha=0.6, linewidth=1.0)
        ax.axhline(20, color=colors['bullish'], linestyle='--', alpha=0.6, linewidth=1.0)
        ax.axhline(50, color=colors['text'], linestyle='-', alpha=0.3, linewidth=0.8)
        
        # Add reference line labels
        ax.text(df['datetime_local'].iloc[-1] if len(df) > 0 else 0, 82, 'Overbought', 
               color=colors['bearish'], alpha=0.7, fontsize=8, ha='right')
        ax.text(df['datetime_local'].iloc[-1] if len(df) > 0 else 0, 18, 'Oversold', 
               color=colors['bullish'], alpha=0.7, fontsize=8, ha='right')
        
        # Styling and formatting
        ax.set_ylabel("Stochastic (%)")
        ax.set_ylim(0, 100)
        
        # Add horizontal grid for better readability
        ax.grid(True, alpha=0.3, axis='y')
        
        # Set y-axis ticks at key levels
        ax.set_yticks([0, 20, 50, 80, 100])
        
        # Add legend with better positioning
        ax.legend(loc='upper right', fontsize=7, framealpha=0.9)
        
        # Highlight overbought/oversold zones with subtle background colors
        if len(df) > 0:
            x_min, x_max = df['datetime_local'].iloc[0], df['datetime_local'].iloc[-1]
            ax.axhspan(80, 100, alpha=0.05, color=colors['bearish'], zorder=0)
            ax.axhspan(0, 20, alpha=0.05, color=colors['bullish'], zorder=0)
    
    def get_panel_name(self) -> str:
        return "stochastic"