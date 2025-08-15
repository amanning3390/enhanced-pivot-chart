#!/usr/bin/env python3
"""
ThemeManager for handling chart styling and themes.
"""
from typing import Dict, Any
import matplotlib.pyplot as plt
import matplotlib as mpl
from chart_config import ThemeConfig


class ThemeManager:
    """Manager for chart themes and styling."""
    
    def __init__(self, theme_name: str = "professional_dark"):
        """Initialize with a theme name."""
        self.theme_name = theme_name
        self.theme = self.load_theme(theme_name)
    
    def load_theme(self, theme_name: str) -> ThemeConfig:
        """Load a theme configuration by name."""
        themes = {
            "professional_dark": self._get_professional_dark_theme(),
            "light": self._get_light_theme(),
            "classic": self._get_classic_theme()
        }
        
        if theme_name not in themes:
            print(f"Warning: Theme '{theme_name}' not found, using 'professional_dark'")
            theme_name = "professional_dark"
        
        return themes[theme_name]
    
    def _get_professional_dark_theme(self) -> ThemeConfig:
        """Get the professional dark theme configuration."""
        return ThemeConfig(
            name="professional_dark",
            background_color="#1e1e1e",
            grid_color="#404040",
            text_color="#ffffff",
            bullish_color="#00ff88",
            bearish_color="#ff4444",
            pivot_color="#ffaa00",
            resistance_colors=["#ff6b6b", "#ff5252", "#ff1744"],  # R1, R2, R3
            support_colors=["#4caf50", "#388e3c", "#2e7d32"],     # S1, S2, S3
            sma_colors={20: "#2196f3", 50: "#ff9800"},
            ema_colors={20: "#9c27b0"},
            bollinger_colors={
                "upper": "#f44336",
                "middle": "#ffeb3b", 
                "lower": "#4caf50"
            }
        )
    
    def _get_light_theme(self) -> ThemeConfig:
        """Get the light theme configuration."""
        return ThemeConfig(
            name="light",
            background_color="#ffffff",
            grid_color="#e0e0e0",
            text_color="#000000",
            bullish_color="#4caf50",
            bearish_color="#f44336",
            pivot_color="#ff9800",
            resistance_colors=["#e57373", "#ef5350", "#f44336"],
            support_colors=["#81c784", "#66bb6a", "#4caf50"],
            sma_colors={20: "#1976d2", 50: "#f57c00"},
            ema_colors={20: "#7b1fa2"},
            bollinger_colors={
                "upper": "#d32f2f",
                "middle": "#f57f17",
                "lower": "#388e3c"
            }
        )
    
    def _get_classic_theme(self) -> ThemeConfig:
        """Get the classic matplotlib theme configuration."""
        return ThemeConfig(
            name="classic",
            background_color="#ffffff",
            grid_color="#b0b0b0",
            text_color="#000000",
            bullish_color="#008000",
            bearish_color="#800000",
            pivot_color="#000080",
            resistance_colors=["#800000", "#a00000", "#c00000"],
            support_colors=["#008000", "#00a000", "#00c000"],
            sma_colors={20: "#0000ff", 50: "#ff8000"},
            ema_colors={20: "#800080"},
            bollinger_colors={
                "upper": "#ff0000",
                "middle": "#ffff00",
                "lower": "#00ff00"
            }
        )
    
    def apply_style(self) -> None:
        """Apply matplotlib style settings based on current theme."""
        # Set the style parameters
        plt.style.use('default')  # Reset to default first
        
        # Configure matplotlib parameters with professional styling
        mpl.rcParams.update({
            # Figure and axes styling
            'figure.facecolor': self.theme.background_color,
            'figure.edgecolor': 'none',
            'axes.facecolor': self.theme.background_color,
            'axes.edgecolor': self.theme.text_color,
            'axes.labelcolor': self.theme.text_color,
            'axes.linewidth': 0.8,
            'axes.spines.left': True,
            'axes.spines.bottom': True,
            'axes.spines.top': False,
            'axes.spines.right': False,
            
            # Professional grid styling
            'axes.grid': True,
            'axes.grid.axis': 'both',
            'grid.color': self.theme.grid_color,
            'grid.alpha': 0.25,
            'grid.linewidth': 0.5,
            'grid.linestyle': '-',
            
            # Anti-aliasing and high-quality rendering
            'figure.dpi': 100,
            'savefig.dpi': 300,
            'savefig.bbox': 'tight',
            'savefig.pad_inches': 0.1,
            'savefig.facecolor': self.theme.background_color,
            'savefig.edgecolor': 'none',
            'path.simplify': True,
            'path.simplify_threshold': 0.1,
            'agg.path.chunksize': 10000,
            
            # Text and font styling improvements
            'text.color': self.theme.text_color,
            'text.antialiased': True,
            'font.family': ['DejaVu Sans', 'Arial', 'sans-serif'],
            'font.size': 10,
            'font.weight': 'normal',
            
            # Tick styling
            'xtick.color': self.theme.text_color,
            'ytick.color': self.theme.text_color,
            'xtick.labelsize': 9,
            'ytick.labelsize': 9,
            'xtick.major.size': 4,
            'ytick.major.size': 4,
            'xtick.minor.size': 2,
            'ytick.minor.size': 2,
            'xtick.major.width': 0.8,
            'ytick.major.width': 0.8,
            'xtick.minor.width': 0.6,
            'ytick.minor.width': 0.6,
            'xtick.direction': 'out',
            'ytick.direction': 'out',
            
            # Legend styling
            'legend.facecolor': self.theme.background_color,
            'legend.edgecolor': self.theme.text_color,
            'legend.framealpha': 0.9,
            'legend.fancybox': True,
            'legend.shadow': False,
            'legend.frameon': True,
            'legend.fontsize': 9,
            'legend.borderpad': 0.4,
            'legend.columnspacing': 2.0,
            'legend.handlelength': 2.0,
            'legend.handletextpad': 0.8,
            'legend.labelspacing': 0.5,
            
            # Title and label sizes
            'axes.titlesize': 12,
            'axes.labelsize': 10,
            'figure.titlesize': 14,
            
            # Line styling for better appearance
            'lines.linewidth': 1.2,
            'lines.antialiased': True,
            'lines.solid_capstyle': 'round',
            'patch.linewidth': 0.5,
            'patch.antialiased': True,
            
            # Image settings for better quality
            'image.cmap': 'viridis',
            'image.interpolation': 'bilinear',
            'image.resample': True
        })
    
    def get_colors(self) -> Dict[str, Any]:
        """Return color palette for indicators."""
        return {
            'bullish': self.theme.bullish_color,
            'bearish': self.theme.bearish_color,
            'pivot': self.theme.pivot_color,
            'sma': self.theme.sma_colors,
            'ema': self.theme.ema_colors,
            'bollinger': self.theme.bollinger_colors,
            'text': self.theme.text_color,
            'background': self.theme.background_color,
            'grid': self.theme.grid_color
        }
    
    def get_pivot_colors(self) -> Dict[str, str]:
        """Return specific colors for pivot levels."""
        return {
            'P': self.theme.pivot_color,
            'R1': self.theme.resistance_colors[0] if len(self.theme.resistance_colors) > 0 else self.theme.pivot_color,
            'R2': self.theme.resistance_colors[1] if len(self.theme.resistance_colors) > 1 else self.theme.pivot_color,
            'R3': self.theme.resistance_colors[2] if len(self.theme.resistance_colors) > 2 else self.theme.pivot_color,
            'S1': self.theme.support_colors[0] if len(self.theme.support_colors) > 0 else self.theme.pivot_color,
            'S2': self.theme.support_colors[1] if len(self.theme.support_colors) > 1 else self.theme.pivot_color,
            'S3': self.theme.support_colors[2] if len(self.theme.support_colors) > 2 else self.theme.pivot_color
        }
    
    def get_fibonacci_pivot_colors(self) -> Dict[str, str]:
        """Return specific colors for Fibonacci pivot levels."""
        # Use slightly different shades for Fibonacci pivots to distinguish from classic pivots
        fib_resistance_colors = [self._adjust_color_brightness(color, 0.8) for color in self.theme.resistance_colors]
        fib_support_colors = [self._adjust_color_brightness(color, 0.8) for color in self.theme.support_colors]
        
        return {
            'P': self.theme.pivot_color,
            'R0.382': fib_resistance_colors[0] if len(fib_resistance_colors) > 0 else self.theme.pivot_color,
            'R0.618': fib_resistance_colors[1] if len(fib_resistance_colors) > 1 else self.theme.pivot_color,
            'R1.0': fib_resistance_colors[2] if len(fib_resistance_colors) > 2 else self.theme.pivot_color,
            'S0.382': fib_support_colors[0] if len(fib_support_colors) > 0 else self.theme.pivot_color,
            'S0.618': fib_support_colors[1] if len(fib_support_colors) > 1 else self.theme.pivot_color,
            'S1.0': fib_support_colors[2] if len(fib_support_colors) > 2 else self.theme.pivot_color
        }
    
    def _adjust_color_brightness(self, hex_color: str, factor: float) -> str:
        """Adjust the brightness of a hex color by a factor (0.0 to 1.0)."""
        try:
            # Remove '#' if present
            hex_color = hex_color.lstrip('#')
            
            # Convert to RGB
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            
            # Adjust brightness
            r = int(r * factor)
            g = int(g * factor)
            b = int(b * factor)
            
            # Ensure values are within valid range
            r = max(0, min(255, r))
            g = max(0, min(255, g))
            b = max(0, min(255, b))
            
            # Convert back to hex
            return f"#{r:02x}{g:02x}{b:02x}"
        except (ValueError, IndexError):
            # Return original color if adjustment fails
            return hex_color
    
    def validate_color(self, color: str) -> str:
        """Validate a color string and return a fallback if invalid."""
        if not color:
            return self.theme.text_color
        
        # Check if it's a valid hex color
        if color.startswith('#') and len(color) == 7:
            try:
                int(color[1:], 16)
                return color
            except ValueError:
                pass
        
        # Check if it's a named matplotlib color
        try:
            import matplotlib.colors as mcolors
            if color in mcolors.CSS4_COLORS or color in mcolors.BASE_COLORS:
                return color
        except ImportError:
            pass
        
        # Return fallback color
        print(f"Warning: Invalid color '{color}', using fallback")
        return self.theme.text_color
    
    def get_pivot_colors_by_type(self, pivot_type: str = "classic") -> Dict[str, str]:
        """Return pivot colors based on pivot type (classic or fibonacci)."""
        if pivot_type.lower() == "fibonacci":
            return self.get_fibonacci_pivot_colors()
        else:
            return self.get_pivot_colors()
    
    def apply_high_quality_settings(self) -> None:
        """Apply additional high-quality rendering settings for professional output."""
        # Enable anti-aliasing for all plot elements
        mpl.rcParams.update({
            'text.usetex': False,  # Avoid LaTeX for better compatibility
            'mathtext.default': 'regular',
            'axes.unicode_minus': False,  # Use ASCII minus for better compatibility
            
            # Enhanced line rendering
            'lines.markersize': 6,
            'lines.markeredgewidth': 0.5,
            'lines.markerfacecolor': 'auto',
            'lines.markeredgecolor': 'auto',
            
            # Better scatter plot appearance
            'scatter.marker': 'o',
            'scatter.edgecolors': 'face',
            
            # Improved bar chart appearance
            'patch.force_edgecolor': True,
            'patch.facecolor': 'C0',
            
            # Better error bar styling
            'errorbar.capsize': 3,
            
            # Improved histogram appearance
            'hist.bins': 'auto'
        })
    
    def configure_subplot_spacing(self, fig) -> None:
        """Configure professional subplot spacing and margins."""
        fig.subplots_adjust(
            left=0.08,      # Left margin
            bottom=0.08,    # Bottom margin  
            right=0.95,     # Right margin
            top=0.92,       # Top margin
            wspace=0.15,    # Width spacing between subplots
            hspace=0.25     # Height spacing between subplots
        )
    
    def get_theme_config(self) -> ThemeConfig:
        """Return the current theme configuration."""
        return self.theme