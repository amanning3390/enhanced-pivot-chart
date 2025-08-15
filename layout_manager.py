#!/usr/bin/env python3
"""
LayoutManager for handling chart panel layouts and arrangements.
"""
from typing import List, Dict, Tuple, Optional
from matplotlib.gridspec import GridSpec
import matplotlib.pyplot as plt
from interfaces import LayoutInterface


class LayoutManager(LayoutInterface):
    """Manager for chart layout and panel arrangements."""
    
    def __init__(self, enabled_panels: List[str]):
        """Initialize with list of enabled panels."""
        self.enabled_panels = enabled_panels.copy() if enabled_panels else ['price']
        self.panel_configs = self._get_panel_configurations()
        self._validated_panels = None  # Cache for validated panels
    
    def _get_panel_configurations(self) -> Dict[str, Dict]:
        """Get configuration for each panel type."""
        return {
            'price': {
                'height_ratio': 3.0,
                'required': True,
                'description': 'Main price chart with candlesticks/line and moving averages'
            },
            'volume': {
                'height_ratio': 1.0,
                'required': False,
                'description': 'Volume bars with directional coloring'
            },
            'rsi': {
                'height_ratio': 1.0,
                'required': False,
                'description': 'RSI oscillator with overbought/oversold levels'
            },
            'macd': {
                'height_ratio': 1.5,
                'required': False,
                'description': 'MACD line, signal line, and histogram'
            },
            'stochastic': {
                'height_ratio': 1.0,
                'required': False,
                'description': 'Stochastic %K and %D oscillator'
            }
        }
    
    def validate_panels(self) -> List[str]:
        """Validate and return list of valid enabled panels."""
        if self._validated_panels is not None:
            return self._validated_panels
            
        valid_panels = []
        
        # Always include price panel as it's required
        if 'price' not in self.enabled_panels:
            valid_panels.append('price')
        
        # Add other valid panels in order
        for panel in self.enabled_panels:
            if panel in self.panel_configs:
                if panel not in valid_panels:
                    valid_panels.append(panel)
            else:
                print(f"Warning: Unknown panel '{panel}' ignored")
        
        # Cache the result
        self._validated_panels = valid_panels
        return valid_panels
    
    def create_gridspec(self, figure_size: Tuple[int, int] = (14, 10)) -> GridSpec:
        """Create dynamic grid layout based on enabled panels."""
        return self.create_dynamic_gridspec(figure_size)
    
    def get_panel_ratios(self) -> List[float]:
        """Calculate height ratios for panels."""
        valid_panels = self.validate_panels()
        ratios = []
        
        for panel in valid_panels:
            if panel in self.panel_configs:
                ratios.append(self.panel_configs[panel]['height_ratio'])
            else:
                ratios.append(1.0)  # Default ratio
        
        return ratios
    
    def get_panel_order(self) -> List[str]:
        """Get the ordered list of panels for rendering."""
        # Define preferred order
        preferred_order = ['price', 'volume', 'rsi', 'macd', 'stochastic']
        valid_panels = self.validate_panels()
        
        # Sort panels according to preferred order
        ordered_panels = []
        for panel in preferred_order:
            if panel in valid_panels:
                ordered_panels.append(panel)
        
        # Add any remaining panels not in preferred order
        for panel in valid_panels:
            if panel not in ordered_panels:
                ordered_panels.append(panel)
        
        return ordered_panels
    
    def get_panel_config(self, panel_name: str) -> Dict:
        """Get configuration for a specific panel."""
        return self.panel_configs.get(panel_name, {
            'height_ratio': 1.0,
            'required': False,
            'description': 'Unknown panel'
        })
    
    def calculate_figure_size(self, base_width: int = 14, base_height: int = 10) -> Tuple[int, int]:
        """Calculate optimal figure size based on enabled panels."""
        valid_panels = self.validate_panels()
        panel_count = len(valid_panels)
        
        # Adjust height based on number of panels
        height_multiplier = min(1.0 + (panel_count - 1) * 0.2, 2.0)
        adjusted_height = int(base_height * height_multiplier)
        
        return (base_width, adjusted_height)
    
    def validate_chart_dimensions(self, width: int, height: int, dpi: int = 100) -> bool:
        """Validate chart dimensions and DPI settings."""
        # Check minimum dimensions
        if width < 4 or height < 3:
            print(f"Warning: Chart dimensions too small ({width}x{height}). Minimum is 4x3.")
            return False
        
        # Check maximum dimensions (to prevent memory issues)
        if width > 50 or height > 50:
            print(f"Warning: Chart dimensions too large ({width}x{height}). Maximum is 50x50.")
            return False
        
        # Check DPI range
        if dpi < 50 or dpi > 600:
            print(f"Warning: DPI value {dpi} out of range. Should be between 50-600.")
            return False
        
        # Check aspect ratio (should be reasonable)
        aspect_ratio = width / height
        if aspect_ratio < 0.5 or aspect_ratio > 3.0:
            print(f"Warning: Aspect ratio {aspect_ratio:.2f} may not be optimal. Consider 0.5-3.0 range.")
        
        return True
    
    def get_supported_aspect_ratios(self) -> Dict[str, Tuple[float, str]]:
        """Get dictionary of supported aspect ratios."""
        return {
            'standard': (4/3, '4:3 - Standard chart ratio'),
            'widescreen': (16/9, '16:9 - Widescreen format'),
            'golden': (1.618, '1.618:1 - Golden ratio'),
            'square': (1.0, '1:1 - Square format'),
            'portrait': (3/4, '3:4 - Portrait orientation'),
            'ultrawide': (21/9, '21:9 - Ultra-wide format')
        }
    
    def calculate_size_for_aspect_ratio(self, aspect_ratio: float, base_area: int = 140) -> Tuple[int, int]:
        """Calculate width and height for a given aspect ratio and area."""
        # Calculate dimensions maintaining the aspect ratio
        # area = width * height, aspect_ratio = width / height
        # So: width = sqrt(area * aspect_ratio), height = sqrt(area / aspect_ratio)
        
        import math
        width = math.sqrt(base_area * aspect_ratio)
        height = math.sqrt(base_area / aspect_ratio)
        
        return (int(round(width)), int(round(height)))
    
    def get_optimal_panel_proportions(self, chart_size: Tuple[int, int]) -> Dict[str, float]:
        """Calculate optimal panel proportions based on chart size and enabled panels."""
        valid_panels = self.validate_panels()
        width, height = chart_size
        
        # Base proportions from panel configs
        base_ratios = self.get_panel_ratios()
        total_ratio = sum(base_ratios)
        
        proportions = {}
        for i, panel in enumerate(valid_panels):
            panel_ratio = base_ratios[i] if i < len(base_ratios) else 1.0
            proportion = (panel_ratio / total_ratio) if total_ratio > 0 else 1.0 / len(valid_panels)
            proportions[panel] = proportion
        
        return proportions
    
    def suggest_optimal_size(self, target_aspect_ratio: Optional[float] = None, 
                           min_height_per_panel: int = 2) -> Tuple[int, int]:
        """Suggest optimal chart size based on panels and constraints."""
        valid_panels = self.validate_panels()
        panel_count = len(valid_panels)
        
        # Calculate minimum height needed
        min_total_height = panel_count * min_height_per_panel
        
        # Use target aspect ratio or default to golden ratio
        if target_aspect_ratio is None:
            target_aspect_ratio = 1.618  # Golden ratio
        
        # Calculate width based on aspect ratio
        suggested_width = int(min_total_height * target_aspect_ratio)
        suggested_height = max(min_total_height, 8)  # Minimum reasonable height
        
        # Ensure dimensions are within reasonable bounds
        suggested_width = max(8, min(suggested_width, 30))
        suggested_height = max(6, min(suggested_height, 25))
        
        return (suggested_width, suggested_height)
    
    def create_size_variants(self, base_size: Tuple[int, int]) -> Dict[str, Tuple[int, int]]:
        """Create size variants (small, medium, large, xlarge) based on base size."""
        base_width, base_height = base_size
        
        return {
            'small': (int(base_width * 0.7), int(base_height * 0.7)),
            'medium': base_size,
            'large': (int(base_width * 1.3), int(base_height * 1.3)),
            'xlarge': (int(base_width * 1.6), int(base_height * 1.6))
        }
    
    def validate_and_adjust_size(self, requested_size: Tuple[int, int], 
                                dpi: int = 100) -> Tuple[int, int]:
        """Validate requested size and adjust if necessary."""
        width, height = requested_size
        
        # Validate the dimensions
        if not self.validate_chart_dimensions(width, height, dpi):
            # Return a safe default size
            return self.suggest_optimal_size()
        
        # Adjust for panel count if needed
        valid_panels = self.validate_panels()
        panel_count = len(valid_panels)
        
        # Ensure minimum height per panel
        min_height_needed = panel_count * 2
        if height < min_height_needed:
            height = min_height_needed
            # Maintain aspect ratio
            aspect_ratio = width / requested_size[1]
            width = int(height * aspect_ratio)
        
        return (width, height)
    
    def get_layout_info(self) -> Dict[str, any]:
        """Get comprehensive layout information."""
        valid_panels = self.validate_panels()
        ratios = self.get_panel_ratios()
        
        return {
            'enabled_panels': self.enabled_panels.copy(),
            'valid_panels': valid_panels,
            'panel_count': len(valid_panels),
            'height_ratios': ratios,
            'total_height_ratio': sum(ratios),
            'panel_order': self.get_panel_order(),
            'panel_configs': {panel: self.get_panel_config(panel) for panel in valid_panels},
            'height_percentages': {panel: self.get_panel_height_percentage(panel) for panel in valid_panels}
        }
    
    def get_panel_index(self, panel_name: str) -> int:
        """Get the grid index for a specific panel."""
        ordered_panels = self.get_panel_order()
        try:
            return ordered_panels.index(panel_name)
        except ValueError:
            return -1  # Panel not found
    
    def toggle_panel(self, panel_name: str) -> bool:
        """Toggle a panel on/off. Returns True if panel was added, False if removed."""
        # Clear cache when panels change
        self._validated_panels = None
        
        if panel_name == 'price':
            print("Warning: Cannot toggle price panel - it's required")
            return True  # Price panel is always enabled
        
        if panel_name not in self.panel_configs:
            print(f"Warning: Unknown panel '{panel_name}'")
            return False
        
        if panel_name in self.enabled_panels:
            self.enabled_panels.remove(panel_name)
            return False
        else:
            self.enabled_panels.append(panel_name)
            return True
    
    def enable_panel(self, panel_name: str) -> bool:
        """Enable a specific panel. Returns True if successful."""
        if panel_name not in self.panel_configs:
            print(f"Warning: Unknown panel '{panel_name}'")
            return False
        
        if panel_name not in self.enabled_panels:
            self.enabled_panels.append(panel_name)
            self._validated_panels = None  # Clear cache
        
        return True
    
    def disable_panel(self, panel_name: str) -> bool:
        """Disable a specific panel. Returns True if successful."""
        if panel_name == 'price':
            print("Warning: Cannot disable price panel - it's required")
            return False
        
        if panel_name in self.enabled_panels:
            self.enabled_panels.remove(panel_name)
            self._validated_panels = None  # Clear cache
            return True
        
        return False
    
    def is_panel_enabled(self, panel_name: str) -> bool:
        """Check if a panel is currently enabled."""
        return panel_name in self.validate_panels()
    
    def get_enabled_panels(self) -> List[str]:
        """Get list of currently enabled panels."""
        return self.enabled_panels.copy()
    
    def set_enabled_panels(self, panels: List[str]) -> None:
        """Set the list of enabled panels."""
        self.enabled_panels = panels.copy() if panels else ['price']
        self._validated_panels = None  # Clear cache
    
    def create_dynamic_gridspec(self, figure_size: Tuple[int, int] = (14, 10), 
                               hspace: float = 0.3, wspace: float = 0.0) -> GridSpec:
        """Create dynamic grid layout with enhanced spacing control."""
        valid_panels = self.validate_panels()
        height_ratios = self.get_panel_ratios()
        
        if not valid_panels:
            # Fallback to price panel only
            valid_panels = ['price']
            height_ratios = [3.0]
        
        # Create GridSpec with calculated ratios and spacing
        gs = GridSpec(
            len(valid_panels), 1,
            height_ratios=height_ratios,
            hspace=hspace,
            wspace=wspace,
            figure=None  # Will be set when used with a figure
        )
        
        return gs
    
    def get_panel_count(self) -> int:
        """Get the number of enabled panels."""
        return len(self.validate_panels())
    
    def get_total_height_ratio(self) -> float:
        """Get the total height ratio for all panels."""
        return sum(self.get_panel_ratios())
    
    def get_panel_height_percentage(self, panel_name: str) -> float:
        """Get the height percentage for a specific panel."""
        if panel_name not in self.validate_panels():
            return 0.0
        
        panel_ratio = self.get_panel_config(panel_name)['height_ratio']
        total_ratio = self.get_total_height_ratio()
        
        return (panel_ratio / total_ratio) * 100.0 if total_ratio > 0 else 0.0