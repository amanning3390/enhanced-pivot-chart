# Enhanced Pivot Chart System

A professional-grade financial charting tool that generates comprehensive technical analysis charts with multiple indicators, pivot levels, and professional styling.

![Enhanced Pivot Chart](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Production-brightgreen.svg)

## 🚀 Features

### 📈 **Advanced Technical Analysis**
- **Multiple Moving Averages**: SMA20, SMA50, EMA20 with distinct colors
- **Bollinger Bands**: Upper, middle, lower bands with fill areas
- **Stochastic Oscillator**: %K and %D lines with overbought/oversold zones
- **RSI Indicator**: 14-period RSI with reference levels
- **MACD**: MACD line, signal line, and histogram
- **Volume Analysis**: Directional coloring and moving average overlay

### 🎨 **Professional Styling**
- **Multiple Themes**: Professional Dark, Light, and Classic themes
- **Anti-aliased Rendering**: High-quality output with smooth lines
- **Market Statistics**: Current price, 24h change, volume, and timezone info
- **Pivot Level Annotations**: Price values and interaction markers
- **Comprehensive Legends**: Indicator information and status

### 📊 **Export Capabilities**
- **PNG Export**: High-quality raster graphics (72-600 DPI)
- **SVG Export**: Scalable vector graphics for infinite quality
- **PDF Export**: Professional documents with metadata
- **Multiple Formats**: Automatic file extension handling

### ⚙️ **Configuration Management**
- **JSON Configuration**: Save and load chart settings
- **Command-line Interface**: Extensive options and backward compatibility
- **Flexible Panel Layout**: Enable/disable specific chart panels
- **Timezone Support**: Global timezone conversion and display

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Quick Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/enhanced-pivot-chart.git
cd enhanced-pivot-chart

# Create virtual environment
python3 -m venv chart_env
source chart_env/bin/activate  # On Windows: chart_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 🎯 Quick Start

```bash
# Generate default ETH/USDT chart
python3 eth_pivot_map.py

# Create Bitcoin chart with 90 days of data
python3 eth_pivot_map.py --pair BTCUSDT --days 90

# Generate Solana chart with light theme
python3 eth_pivot_map.py --pair SOLUSDT --theme light --outfile sol_chart.png

# Export as SVG for scalable graphics
python3 eth_pivot_map.py --pair ETHUSDT --export-format svg
```

## 📚 Usage Examples

### Basic Usage
```bash
# Different cryptocurrencies
python3 eth_pivot_map.py --pair ETHUSDT --days 180
python3 eth_pivot_map.py --pair BTCUSDT --days 90
python3 eth_pivot_map.py --pair SOLUSDT --days 60

# Different themes
python3 eth_pivot_map.py --pair ETHUSDT --theme professional_dark
python3 eth_pivot_map.py --pair ETHUSDT --theme light
python3 eth_pivot_map.py --pair ETHUSDT --theme classic
```

### Advanced Configuration
```bash
# Custom panel selection
python3 eth_pivot_map.py --pair ETHUSDT --panels price volume rsi

# Different export formats
python3 eth_pivot_map.py --pair ETHUSDT --export-format pdf
python3 eth_pivot_map.py --pair ETHUSDT --export-format svg

# Timezone customization
python3 eth_pivot_map.py --pair ETHUSDT --tz "America/New_York"
python3 eth_pivot_map.py --pair ETHUSDT --tz "Europe/London"
```

### Configuration Files
```bash
# Save configuration for reuse
python3 eth_pivot_map.py --pair ETHUSDT --save-config my_config.json

# Load saved configuration
python3 eth_pivot_map.py --config my_config.json
```

## 🏗️ Architecture

The system is built with a modular architecture:

- **`IndicatorEngine`**: Calculates technical indicators (Bollinger Bands, Stochastic, etc.)
- **`ThemeManager`**: Handles visual styling and color schemes
- **`LayoutManager`**: Manages panel arrangements and sizing
- **`RenderEngine`**: Creates chart visualizations with professional styling
- **`ExportManager`**: Handles multiple output formats (PNG, SVG, PDF)
- **`DataFetcher`**: Fetches and validates market data from Kraken API

## 📊 Supported Trading Pairs

### Major Cryptocurrencies
- **ETHUSDT** - Ethereum/Tether
- **BTCUSDT** - Bitcoin/Tether
- **SOLUSDT** - Solana/Tether
- **ADAUSDT** - Cardano/Tether
- **DOTUSDT** - Polkadot/Tether
- **LINKUSDT** - Chainlink/Tether
- **And many more...**

*Uses Kraken API - any valid Kraken trading pair is supported*

## 🎨 Themes

### Professional Dark (Default)
- Dark background with high contrast
- Optimized for screen viewing
- Reduced eye strain

### Light Theme
- White background with traditional colors
- Print-friendly and professional
- High readability

### Classic Theme
- Traditional matplotlib styling
- Academic/research appearance
- Maximum compatibility

## 🔧 Configuration

### Sample Configuration File
```json
{
  "pair": "ETHUSDT",
  "interval": 1440,
  "days": 180,
  "tz_name": "UTC",
  "theme": "professional_dark",
  "enabled_panels": ["price", "volume", "rsi", "macd", "stochastic"],
  "chart_size": [14, 10],
  "export_format": "png",
  "export_quality": 300,
  "bollinger_period": 20,
  "bollinger_std": 2.0,
  "stochastic_k": 14,
  "stochastic_d": 3,
  "include_fibonacci_pivots": true
}
```

## 🧪 Testing

```bash
# Run comprehensive test suite
python3 -m unittest discover -s . -p "test_*.py"

# Run specific test modules
python3 test_indicator_engine_comprehensive.py
python3 test_chart_integration.py
python3 test_export_validation.py
```

## 📖 Documentation

- **[Usage Guide](USAGE_GUIDE.txt)** - Comprehensive usage documentation
- **[API Documentation](docs/)** - Detailed API reference
- **[Examples](examples/)** - Sample configurations and use cases

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Kraken API** for providing reliable market data
- **Matplotlib** for powerful charting capabilities
- **Pandas** for efficient data manipulation
- **NumPy** for numerical computations

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/enhanced-pivot-chart/issues)
- **Documentation**: [Usage Guide](USAGE_GUIDE.txt)
- **Examples**: See the `examples/` directory

## 🔄 Version History

- **v2.0.0** - Enhanced architecture with modular components
- **v1.0.0** - Initial release with basic pivot chart functionality

---

**Made with ❤️ for the trading community**

*Generate professional-grade financial charts with ease!* 📈✨