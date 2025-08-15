#!/usr/bin/env python3
"""
Base interfaces and abstract classes for the enhanced pivot chart system.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Tuple
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import matplotlib.axes as axes


class DataFetcherInterface(ABC):
    """Interface for data fetching implementations."""
    
    @abstractmethod
    def fetch_ohlc(self, pair: str, interval: int, since: Optional[int] = None) -> pd.DataFrame:
        """Fetch OHLC data for the given parameters."""
        pass
    
    @abstractmethod
    def validate_data_quality(self, df: pd.DataFrame) -> bool:
        """Validate the quality and completeness of OHLC data."""
        pass


class IndicatorInterface(ABC):
    """Interface for technical indicator implementations."""
    
    @abstractmethod
    def calculate(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate the indicator and return named series."""
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Return the indicator name."""
        pass
    
    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """Return the indicator parameters."""
        pass


class ThemeInterface(ABC):
    """Interface for theme implementations."""
    
    @abstractmethod
    def apply_style(self) -> None:
        """Apply matplotlib style settings."""
        pass
    
    @abstractmethod
    def get_colors(self) -> Dict[str, Any]:
        """Return color palette for indicators."""
        pass
    
    @abstractmethod
    def get_pivot_colors(self) -> Dict[str, str]:
        """Return specific colors for pivot levels."""
        pass


class LayoutInterface(ABC):
    """Interface for layout management implementations."""
    
    @abstractmethod
    def create_gridspec(self, figure_size: Tuple[int, int]) -> GridSpec:
        """Create dynamic grid layout based on enabled panels."""
        pass
    
    @abstractmethod
    def get_panel_ratios(self) -> List[float]:
        """Calculate height ratios for panels."""
        pass
    
    @abstractmethod
    def validate_panels(self) -> List[str]:
        """Validate and return list of valid enabled panels."""
        pass


class RendererInterface(ABC):
    """Interface for panel renderer implementations."""
    
    @abstractmethod
    def render(self, ax: axes.Axes, df: pd.DataFrame, **kwargs) -> None:
        """Render the panel content."""
        pass
    
    @abstractmethod
    def get_panel_name(self) -> str:
        """Return the panel name this renderer handles."""
        pass
    
    @abstractmethod
    def get_required_data(self) -> List[str]:
        """Return list of required data columns/indicators."""
        pass


class ExportInterface(ABC):
    """Interface for export implementations."""
    
    @abstractmethod
    def export(self, figure: plt.Figure, filepath: str, **kwargs) -> bool:
        """Export figure to specified format and filepath."""
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """Return list of supported export formats."""
        pass
    
    @abstractmethod
    def validate_export_parameters(self, **kwargs) -> bool:
        """Validate export parameters."""
        pass


class ChartGeneratorInterface(ABC):
    """Interface for chart generator implementations."""
    
    @abstractmethod
    def generate_chart(self, config: Any) -> plt.Figure:
        """Generate a complete chart based on configuration."""
        pass
    
    @abstractmethod
    def save_chart(self, figure: plt.Figure, filepath: str, format: str = "png") -> bool:
        """Save chart to file."""
        pass
    
    @abstractmethod
    def validate_configuration(self, config: Any) -> bool:
        """Validate chart configuration."""
        pass


class PivotCalculatorInterface(ABC):
    """Interface for pivot calculation implementations."""
    
    @abstractmethod
    def calculate_pivots(self, prev_high: float, prev_low: float, prev_close: float) -> Dict[str, float]:
        """Calculate pivot levels."""
        pass
    
    @abstractmethod
    def get_pivot_type(self) -> str:
        """Return the type of pivot calculation (classic, fibonacci, etc.)."""
        pass
    
    @abstractmethod
    def get_level_names(self) -> List[str]:
        """Return list of pivot level names."""
        pass


class ConfigurationInterface(ABC):
    """Interface for configuration management."""
    
    @abstractmethod
    def load_config(self, config_path: Optional[str] = None) -> Any:
        """Load configuration from file or defaults."""
        pass
    
    @abstractmethod
    def save_config(self, config: Any, config_path: str) -> bool:
        """Save configuration to file."""
        pass
    
    @abstractmethod
    def validate_config(self, config: Any) -> bool:
        """Validate configuration parameters."""
        pass
    
    @abstractmethod
    def merge_configs(self, base_config: Any, override_config: Any) -> Any:
        """Merge two configurations with override taking precedence."""
        pass