# Design Document

## Overview

This design enhances the existing ETH pivot map chart generator by implementing a modular, extensible architecture that supports advanced visualization features, multiple technical indicators, and professional chart styling. The solution maintains backward compatibility while adding significant new capabilities through a plugin-style indicator system and configurable theming engine.

## Architecture

### Core Components

The enhanced system follows a modular architecture with clear separation of concerns:

```
ChartGenerator
├── DataProcessor (existing, enhanced)
├── IndicatorEngine (new)
├── ThemeManager (new)
├── LayoutManager (new)
├── RenderEngine (enhanced)
└── ExportManager (new)
```

### Data Flow

1. **Data Acquisition**: Enhanced fetch_ohlc with retry logic and validation
2. **Indicator Calculation**: Centralized indicator engine processes all technical indicators
3. **Theme Application**: Theme manager applies styling rules and color schemes
4. **Layout Composition**: Layout manager arranges panels and components
5. **Rendering**: Enhanced render engine creates the final visualization
6. **Export**: Export manager handles multiple output formats and quality settings

## Components and Interfaces

### IndicatorEngine

```python
class IndicatorEngine:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.indicators = {}
    
    def calculate_all(self) -> Dict[str, pd.Series]:
        """Calculate all enabled indicators"""
        
    def add_bollinger_bands(self, period: int = 20, std: float = 2.0):
        """Add Bollinger Bands calculation"""
        
    def add_stochastic(self, k_period: int = 14, d_period: int = 3):
        """Add Stochastic oscillator"""
        
    def add_fibonacci_pivots(self, prev_high: float, prev_low: float, prev_close: float):
        """Add Fibonacci pivot levels"""
```

### ThemeManager

```python
class ThemeManager:
    def __init__(self, theme_name: str = "professional_dark"):
        self.theme = self.load_theme(theme_name)
    
    def apply_style(self):
        """Apply matplotlib style settings"""
        
    def get_colors(self) -> Dict[str, str]:
        """Return color palette for indicators"""
        
    def get_pivot_colors(self) -> Dict[str, str]:
        """Return specific colors for pivot levels"""
```

### LayoutManager

```python
class LayoutManager:
    def __init__(self, enabled_panels: List[str]):
        self.panels = enabled_panels
        
    def create_gridspec(self) -> GridSpec:
        """Create dynamic grid layout based on enabled panels"""
        
    def get_panel_ratios(self) -> List[float]:
        """Calculate height ratios for panels"""
```

### Enhanced RenderEngine

```python
class RenderEngine:
    def __init__(self, theme_manager: ThemeManager, layout_manager: LayoutManager):
        self.theme = theme_manager
        self.layout = layout_manager
        
    def render_price_panel(self, ax, df, indicators, pivots):
        """Render enhanced price panel with multiple MAs and Bollinger Bands"""
        
    def render_volume_panel(self, ax, df):
        """Render volume bars with directional coloring"""
        
    def render_stochastic_panel(self, ax, df, stoch_data):
        """Render Stochastic oscillator panel"""
        
    def add_pivot_annotations(self, ax, pivots, current_price):
        """Add pivot level labels and interaction markers"""
```

## Data Models

### Enhanced Chart Configuration

```python
@dataclass
class ChartConfig:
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
```

### Theme Configuration

```python
@dataclass
class ThemeConfig:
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
```

## Error Handling

### API Resilience

```python
class DataFetcher:
    def __init__(self, max_retries: int = 3, timeout: int = 30):
        self.max_retries = max_retries
        self.timeout = timeout
        
    def fetch_with_retry(self, pair: str, interval: int) -> pd.DataFrame:
        """Fetch data with exponential backoff retry logic"""
        
    def validate_data_quality(self, df: pd.DataFrame) -> bool:
        """Validate completeness and consistency of OHLC data"""
```

### Graceful Degradation

- If API fails, use cached data if available
- If specific indicators fail to calculate, continue with available ones
- If theme loading fails, fall back to default matplotlib styling
- If export format is unsupported, default to PNG

## Testing Strategy

### Unit Tests

1. **Indicator Calculations**: Test mathematical accuracy of all technical indicators
2. **Theme Application**: Verify color schemes and styling are applied correctly
3. **Data Validation**: Test data quality checks and error handling
4. **Layout Management**: Test panel arrangement and sizing logic

### Integration Tests

1. **End-to-End Chart Generation**: Test complete workflow from data fetch to export
2. **Multiple Format Export**: Verify PNG, SVG, and PDF output quality
3. **Theme Switching**: Test different theme applications
4. **Panel Configuration**: Test various panel combinations

### Visual Regression Tests

1. **Chart Appearance**: Compare generated charts against reference images
2. **Cross-Platform Consistency**: Ensure consistent rendering across different systems
3. **Performance Benchmarks**: Monitor rendering time for large datasets

## Implementation Phases

### Phase 1: Core Infrastructure
- Implement IndicatorEngine with basic additional indicators
- Create ThemeManager with professional dark theme
- Enhance error handling and data validation

### Phase 2: Advanced Indicators
- Add Bollinger Bands and Stochastic oscillator
- Implement Fibonacci pivot calculations
- Create volume panel with directional coloring

### Phase 3: Visual Enhancements
- Implement pivot level annotations and labels
- Add comprehensive chart header with market statistics
- Enhance legend and information display

### Phase 4: Export and Configuration
- Add multiple export format support
- Implement configurable panel layouts
- Add batch processing capabilities

## Performance Considerations

### Optimization Strategies

1. **Lazy Calculation**: Only calculate indicators that are enabled and visible
2. **Caching**: Cache calculated indicators to avoid recalculation
3. **Vectorized Operations**: Use NumPy/Pandas vectorized operations for all calculations
4. **Memory Management**: Process data in chunks for very large datasets

### Scalability

- Support for multiple timeframes without performance degradation
- Efficient handling of real-time data updates
- Optimized rendering for high-resolution outputs

## Security and Reliability

### Data Security
- Validate all API responses to prevent injection attacks
- Sanitize user inputs for file paths and parameters
- Implement rate limiting for API calls

### Reliability
- Comprehensive error logging and monitoring
- Graceful handling of network failures
- Data integrity checks throughout the pipeline