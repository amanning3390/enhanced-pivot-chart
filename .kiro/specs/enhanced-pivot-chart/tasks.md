# Implementation Plan

- [x] 1. Set up enhanced project structure and core interfaces
  - Create modular class structure for IndicatorEngine, ThemeManager, LayoutManager, and RenderEngine
  - Define dataclass models for ChartConfig and ThemeConfig
  - Implement base interfaces and abstract methods for extensibility
  - _Requirements: 1.1, 5.1, 6.3_

- [x] 2. Implement enhanced data fetching and validation
  - Add retry logic with exponential backoff to fetch_ohlc function
  - Implement data quality validation methods for OHLC data
  - Add error handling for API failures and malformed responses
  - Create unit tests for data fetching and validation logic
  - _Requirements: 6.1, 6.3_

- [x] 3. Create IndicatorEngine with additional technical indicators
- [x] 3.1 Implement Bollinger Bands calculation
  - Write Bollinger Bands calculation method with configurable period and standard deviation
  - Add upper band, lower band, and middle line calculations
  - Create unit tests for mathematical accuracy of Bollinger Bands
  - _Requirements: 2.1_

- [x] 3.2 Implement Stochastic oscillator calculation
  - Write Stochastic %K and %D calculation methods
  - Add configurable periods for K and D lines
  - Create unit tests for Stochastic oscillator accuracy
  - _Requirements: 2.3_

- [x] 3.3 Add additional moving averages (SMA20, EMA20)
  - Extend existing moving average functions to support multiple periods
  - Implement EMA calculation method if not already present
  - Create tests for multiple moving average calculations
  - _Requirements: 2.2_

- [x] 3.4 Implement Fibonacci pivot point calculations
  - Write Fibonacci pivot calculation method using 0.382, 0.618, 1.0 ratios
  - Add both Fibonacci resistance and support levels
  - Create unit tests for Fibonacci pivot accuracy
  - _Requirements: 3.1_

- [x] 4. Create ThemeManager for professional styling
- [x] 4.1 Implement base ThemeManager class
  - Create ThemeManager class with theme loading and application methods
  - Define professional dark theme configuration with color schemes
  - Implement matplotlib style application methods
  - _Requirements: 1.1, 1.2_

- [x] 4.2 Add pivot-specific color coding
  - Implement distinct colors for resistance levels (red tones) and support levels (green tones)
  - Add color mapping for different pivot types (classic vs Fibonacci)
  - Create color validation and fallback mechanisms
  - _Requirements: 1.2, 3.2_

- [x] 4.3 Implement grid and anti-aliasing improvements
  - Add professional grid styling with subtle appearance
  - Configure anti-aliasing and high-quality rendering settings
  - Implement font and text styling improvements
  - _Requirements: 1.3, 1.4, 4.4_

- [x] 5. Create LayoutManager for dynamic panel arrangement
- [x] 5.1 Implement dynamic GridSpec generation
  - Write LayoutManager class that creates GridSpec based on enabled panels
  - Calculate appropriate height ratios for different panel combinations
  - Add support for toggling individual panels on/off
  - _Requirements: 5.2_

- [x] 5.2 Add configurable chart sizing
  - Implement support for multiple chart sizes and aspect ratios
  - Add validation for chart dimensions and DPI settings
  - Create methods for calculating optimal panel proportions
  - _Requirements: 5.1_

- [x] 6. Enhance RenderEngine with new visualization features
- [x] 6.1 Implement enhanced price panel rendering
  - Modify price panel to display multiple moving averages (SMA20, SMA50, EMA20)
  - Add Bollinger Bands rendering with fill between upper and lower bands
  - Implement improved pivot line rendering with distinct colors
  - _Requirements: 2.1, 2.2, 1.2_

- [x] 6.2 Create volume panel with directional coloring
  - Implement volume bar rendering with color coding based on price direction
  - Add volume moving average overlay option
  - Create volume panel layout and styling
  - _Requirements: 2.4_

- [x] 6.3 Implement Stochastic oscillator panel
  - Create new panel for Stochastic %K and %D lines
  - Add overbought (80) and oversold (20) reference lines
  - Implement proper scaling and labeling for Stochastic panel
  - _Requirements: 2.3_

- [x] 6.4 Add pivot level annotations and labels
  - Implement pivot level labels showing price values directly on chart
  - Add visual markers for price interactions with pivot levels
  - Create annotation positioning logic to avoid overlaps
  - _Requirements: 3.2, 3.3_

- [x] 7. Implement comprehensive chart header and information display
- [x] 7.1 Create market statistics header
  - Add current price, 24h change, and volume statistics display
  - Implement header panel layout and positioning
  - Add formatting for price changes (colors for positive/negative)
  - _Requirements: 4.2_

- [x] 7.2 Enhance legend and indicator information
  - Create comprehensive legend showing all indicators and their parameters
  - Add indicator status and calculation period information
  - Implement legend positioning and styling
  - _Requirements: 4.1_

- [x] 7.3 Add timestamp and timezone information
  - Display both local time and UTC timestamps in chart header
  - Add timezone conversion validation and error handling
  - Implement clear time labeling for chart context
  - _Requirements: 4.3_

- [x] 8. Create ExportManager for multiple output formats
- [x] 8.1 Implement PNG export with quality settings
  - Enhance existing PNG export with configurable DPI and quality
  - Add compression and optimization options
  - Create export validation and error handling
  - _Requirements: 5.3_

- [x] 8.2 Add SVG export capability
  - Implement SVG export functionality for vector graphics
  - Add SVG-specific styling and optimization
  - Create SVG export tests and validation
  - _Requirements: 5.3_

- [x] 8.3 Add PDF export capability
  - Implement PDF export with proper page sizing and margins
  - Add PDF metadata and document properties
  - Create PDF export validation and testing
  - _Requirements: 5.3_

- [x] 9. Integrate all components and update main chart generation
- [x] 9.1 Refactor make_chart function to use new architecture
  - Update make_chart to instantiate and use new component classes
  - Integrate IndicatorEngine, ThemeManager, LayoutManager, and RenderEngine
  - Maintain backward compatibility with existing command-line interface
  - _Requirements: 6.2_

- [x] 9.2 Add configuration management
  - Implement ChartConfig dataclass usage throughout the system
  - Add configuration validation and default value handling
  - Create configuration file support for persistent settings
  - _Requirements: 5.4_

- [x] 9.3 Update command-line interface with new options
  - Add command-line arguments for new features (theme, panels, export format)
  - Implement argument validation and help text
  - Add backward compatibility for existing usage patterns
  - _Requirements: 5.2, 5.3, 5.4_

- [x] 10. Create comprehensive test suite
- [x] 10.1 Write unit tests for all indicator calculations
  - Test mathematical accuracy of Bollinger Bands, Stochastic, and Fibonacci pivots
  - Add edge case testing for indicator calculations
  - Create performance benchmarks for indicator computation
  - _Requirements: 6.3_

- [x] 10.2 Create integration tests for chart generation
  - Test end-to-end chart generation with various configurations
  - Add tests for different panel combinations and themes
  - Create visual regression tests for chart appearance consistency
  - _Requirements: 6.2_

- [x] 10.3 Add export format validation tests
  - Test PNG, SVG, and PDF export functionality
  - Validate output file quality and format compliance
  - Add cross-platform export consistency tests
  - _Requirements: 5.3_