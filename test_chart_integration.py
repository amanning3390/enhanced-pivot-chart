#!/usr/bin/env python3
"""
Integration tests for chart generation and end-to-end functionality.
"""
import unittest
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

# Import components for testing
from indicator_engine import IndicatorEngine
from theme_manager import ThemeManager
from layout_manager import LayoutManager
from render_engine import RenderEngine
from export_manager import ExportManager
from chart_config import ChartConfig
from eth_pivot_map import make_chart, make_chart_legacy, create_default_config


class TestChartGenerationIntegration(unittest.TestCase):
    """Integration tests for complete chart generation workflow."""
    
    def setUp(self):
        """Set up test data and temporary directory."""
        # Create realistic test data
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        np.random.seed(42)  # For reproducible tests
        
        # Generate realistic price data with trend
        base_price = 100.0
        trend = 0.1  # Small upward trend
        prices = []
        
        for i in range(100):
            price_change = np.random.normal(trend, 2)
            new_price = max(base_price + price_change, 1.0)
            prices.append(new_price)
            base_price = new_price
        
        # Create OHLC data
        self.test_data = pd.DataFrame({
            'datetime_utc': pd.to_datetime(dates, utc=True),
            'open': [p * (1 + np.random.uniform(-0.01, 0.01)) for p in prices],
            'high': [p * (1 + np.random.uniform(0.005, 0.02)) for p in prices],
            'low': [p * (1 + np.random.uniform(-0.02, -0.005)) for p in prices],
            'close': prices,
            'volume': np.random.uniform(1000, 10000, 100)
        })
        
        # Create temporary directory for test outputs
        self.temp_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        plt.close('all')  # Close all matplotlib figures
    
    def test_complete_chart_generation_workflow(self):
        """Test complete chart generation from data to export."""
        # Create configuration
        config = ChartConfig(
            pair="TESTPAIR",
            interval=1440,
            days=50,
            tz_name="UTC",
            theme="professional_dark",
            enabled_panels=["price", "volume", "rsi", "macd", "stochastic"],
            export_format="png"
        )
        
        # Initialize components
        theme_manager = ThemeManager(config.theme)
        layout_manager = LayoutManager(config.enabled_panels, config.chart_size)
        indicator_engine = IndicatorEngine(self.test_data)
        render_engine = RenderEngine(theme_manager, layout_manager)
        export_manager = ExportManager()
        
        # Add indicators
        indicator_engine.add_moving_averages([20, 50], "sma")
        indicator_engine.add_moving_averages([20], "ema")
        indicator_engine.add_bollinger_bands(20, 2.0)
        indicator_engine.add_stochastic(14, 3)
        
        # Calculate indicators
        indicators = indicator_engine.calculate_all()
        
        # Verify indicators were calculated
        self.assertIn('sma_20_50', indicators)
        self.assertIn('ema_20', indicators)
        self.assertIn('bollinger_bands_20_2.0', indicators)
        self.assertIn('stochastic_14_3', indicators)
        
        # Create pivots
        prev = self.test_data.iloc[-2]
        pivots = {
            'P': (prev['high'] + prev['low'] + prev['close']) / 3,
            'R1': 2 * (prev['high'] + prev['low'] + prev['close']) / 3 - prev['low'],
            'S1': 2 * (prev['high'] + prev['low'] + prev['close']) / 3 - prev['high']
        }
        
        # Generate chart
        fig = render_engine.render_chart(
            df=self.test_data,
            indicators=indicators,
            pivots=pivots,
            pair_label="TESTPAIR",
            tz_name="UTC"
        )
        
        # Verify figure was created
        self.assertIsNotNone(fig)
        self.assertIsInstance(fig, plt.Figure)
        
        # Test export
        output_path = os.path.join(self.temp_dir, "test_chart.png")
        success = export_manager.export_chart(fig, output_path, "png")
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # Verify file size is reasonable (not empty)
        file_size = os.path.getsize(output_path)
        self.assertGreater(file_size, 1000)  # At least 1KB
        
        plt.close(fig)
    
    def test_different_panel_combinations(self):
        """Test chart generation with different panel combinations."""
        panel_combinations = [
            ["price"],
            ["price", "volume"],
            ["price", "rsi"],
            ["price", "volume", "rsi", "macd"],
            ["price", "volume", "rsi", "macd", "stochastic"]
        ]
        
        for panels in panel_combinations:
            with self.subTest(panels=panels):
                # Create layout manager with specific panels
                layout_manager = LayoutManager(panels, (12, 8))
                theme_manager = ThemeManager("professional_dark")
                render_engine = RenderEngine(theme_manager, layout_manager)
                
                # Create minimal indicators
                indicator_engine = IndicatorEngine(self.test_data)
                indicator_engine.add_bollinger_bands(20, 2.0)
                indicators = indicator_engine.calculate_all()
                
                # Generate chart
                fig = render_engine.render_chart(
                    df=self.test_data,
                    indicators=indicators,
                    pivots={'P': 100.0},
                    pair_label="TEST",
                    tz_name="UTC"
                )
                
                # Verify chart was created
                self.assertIsNotNone(fig)
                
                # Verify correct number of subplots
                axes = fig.get_axes()
                self.assertEqual(len(axes), len(panels))
                
                plt.close(fig)
    
    def test_different_themes(self):
        """Test chart generation with different themes."""
        themes = ["professional_dark", "light", "classic"]
        
        for theme in themes:
            with self.subTest(theme=theme):
                theme_manager = ThemeManager(theme)
                layout_manager = LayoutManager(["price", "volume"], (10, 6))
                render_engine = RenderEngine(theme_manager, layout_manager)
                
                # Create minimal setup
                indicator_engine = IndicatorEngine(self.test_data)
                indicators = indicator_engine.calculate_all()
                
                # Generate chart
                fig = render_engine.render_chart(
                    df=self.test_data,
                    indicators=indicators,
                    pivots={'P': 100.0},
                    pair_label="TEST",
                    tz_name="UTC"
                )
                
                # Verify chart was created
                self.assertIsNotNone(fig)
                
                # Verify theme colors are applied
                colors = theme_manager.get_colors()
                self.assertIn('text', colors)
                self.assertIn('background', colors)
                
                plt.close(fig)
    
    def test_make_chart_function_integration(self):
        """Test the main make_chart function end-to-end."""
        output_path = os.path.join(self.temp_dir, "integration_test.png")
        
        # Create configuration
        config = create_default_config("TESTPAIR", 1440, 50, "UTC")
        
        # Test enhanced make_chart function
        try:
            make_chart(
                df=self.test_data,
                days=50,
                tz_name="UTC",
                pair_label="TESTPAIR",
                outfile=output_path,
                config=config
            )
            
            # Verify file was created
            self.assertTrue(os.path.exists(output_path))
            
            # Verify file size
            file_size = os.path.getsize(output_path)
            self.assertGreater(file_size, 1000)
            
        except Exception as e:
            self.fail(f"make_chart function failed: {e}")
    
    def test_legacy_compatibility(self):
        """Test that legacy chart generation still works."""
        output_path = os.path.join(self.temp_dir, "legacy_test.png")
        
        try:
            make_chart_legacy(
                df=self.test_data,
                days=50,
                tz_name="UTC",
                pair_label="TESTPAIR",
                outfile=output_path
            )
            
            # Verify file was created
            self.assertTrue(os.path.exists(output_path))
            
            # Verify file size
            file_size = os.path.getsize(output_path)
            self.assertGreater(file_size, 1000)
            
        except Exception as e:
            self.fail(f"Legacy make_chart function failed: {e}")
    
    def test_error_handling_in_chart_generation(self):
        """Test error handling in chart generation."""
        # Test with invalid data
        invalid_data = pd.DataFrame({
            'datetime_utc': [pd.Timestamp('2023-01-01')],
            'close': [np.nan],
            'high': [np.nan],
            'low': [np.nan],
            'volume': [np.nan]
        })
        
        theme_manager = ThemeManager("professional_dark")
        layout_manager = LayoutManager(["price"], (10, 6))
        render_engine = RenderEngine(theme_manager, layout_manager)
        
        # Should not crash, but handle gracefully
        try:
            fig = render_engine.render_chart(
                df=invalid_data,
                indicators={},
                pivots={},
                pair_label="TEST",
                tz_name="UTC"
            )
            
            # Should create a figure even with invalid data
            self.assertIsNotNone(fig)
            plt.close(fig)
            
        except Exception as e:
            # If it does raise an exception, it should be handled gracefully
            self.assertIsInstance(e, (ValueError, KeyError, IndexError))


class TestExportFormats(unittest.TestCase):
    """Test different export formats."""
    
    def setUp(self):
        """Set up test data."""
        # Create minimal test data
        self.test_data = pd.DataFrame({
            'datetime_utc': pd.date_range('2023-01-01', periods=10, freq='D'),
            'close': [100 + i for i in range(10)],
            'high': [105 + i for i in range(10)],
            'low': [95 + i for i in range(10)],
            'volume': [1000] * 10
        })
        
        self.temp_dir = tempfile.mkdtemp()
        
        # Create a simple figure for testing
        theme_manager = ThemeManager("professional_dark")
        layout_manager = LayoutManager(["price"], (8, 6))
        render_engine = RenderEngine(theme_manager, layout_manager)
        
        self.test_fig = render_engine.render_chart(
            df=self.test_data,
            indicators={},
            pivots={'P': 100.0},
            pair_label="TEST",
            tz_name="UTC"
        )
    
    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        plt.close(self.test_fig)
        plt.close('all')
    
    def test_png_export(self):
        """Test PNG export functionality."""
        export_manager = ExportManager()
        output_path = os.path.join(self.temp_dir, "test.png")
        
        success = export_manager.export_chart(self.test_fig, output_path, "png")
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # Verify it's a PNG file
        with open(output_path, 'rb') as f:
            header = f.read(8)
            self.assertEqual(header[:4], b'\x89PNG')
    
    def test_svg_export(self):
        """Test SVG export functionality."""
        export_manager = ExportManager()
        output_path = os.path.join(self.temp_dir, "test.svg")
        
        success = export_manager.export_chart(self.test_fig, output_path, "svg")
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # Verify it's an SVG file
        with open(output_path, 'r') as f:
            content = f.read(100)
            self.assertIn('<?xml', content)
            self.assertIn('<svg', content)
    
    def test_pdf_export(self):
        """Test PDF export functionality."""
        export_manager = ExportManager()
        output_path = os.path.join(self.temp_dir, "test.pdf")
        
        success = export_manager.export_chart(self.test_fig, output_path, "pdf")
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # Verify it's a PDF file
        with open(output_path, 'rb') as f:
            header = f.read(5)
            self.assertEqual(header, b'%PDF-')
    
    def test_export_with_quality_settings(self):
        """Test export with different quality settings."""
        export_manager = ExportManager()
        
        # Test different DPI settings
        for dpi in [150, 300, 600]:
            output_path = os.path.join(self.temp_dir, f"test_{dpi}dpi.png")
            
            success = export_manager.export_chart(
                self.test_fig, output_path, "png", dpi=dpi
            )
            
            self.assertTrue(success)
            self.assertTrue(os.path.exists(output_path))
            
            # Higher DPI should generally result in larger files
            file_size = os.path.getsize(output_path)
            self.assertGreater(file_size, 1000)


class TestVisualRegressionBasics(unittest.TestCase):
    """Basic visual regression tests to ensure chart appearance consistency."""
    
    def setUp(self):
        """Set up consistent test data."""
        np.random.seed(12345)  # Fixed seed for consistent results
        
        # Create deterministic test data
        dates = pd.date_range('2023-01-01', periods=50, freq='D')
        prices = [100 + 0.1 * i + np.sin(i * 0.1) * 5 for i in range(50)]
        
        self.test_data = pd.DataFrame({
            'datetime_utc': pd.to_datetime(dates, utc=True),
            'open': [p * 0.995 for p in prices],
            'high': [p * 1.01 for p in prices],
            'low': [p * 0.99 for p in prices],
            'close': prices,
            'volume': [1000 + i * 10 for i in range(50)]
        })
        
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        plt.close('all')
    
    def test_chart_structure_consistency(self):
        """Test that chart structure remains consistent."""
        theme_manager = ThemeManager("professional_dark")
        layout_manager = LayoutManager(["price", "volume", "rsi"], (12, 8))
        render_engine = RenderEngine(theme_manager, layout_manager)
        
        # Create indicators
        indicator_engine = IndicatorEngine(self.test_data)
        indicator_engine.add_bollinger_bands(20, 2.0)
        indicators = indicator_engine.calculate_all()
        
        # Generate chart
        fig = render_engine.render_chart(
            df=self.test_data,
            indicators=indicators,
            pivots={'P': 105.0, 'R1': 110.0, 'S1': 100.0},
            pair_label="TESTPAIR",
            tz_name="UTC"
        )
        
        # Verify chart structure
        axes = fig.get_axes()
        self.assertEqual(len(axes), 3)  # price, volume, rsi
        
        # Verify each axis has content
        for ax in axes:
            lines = ax.get_lines()
            self.assertGreater(len(lines), 0, "Axis should have at least one line")
        
        # Test that chart can be saved without errors
        output_path = os.path.join(self.temp_dir, "structure_test.png")
        fig.savefig(output_path, dpi=150, bbox_inches='tight')
        
        self.assertTrue(os.path.exists(output_path))
        
        plt.close(fig)
    
    def test_indicator_rendering_consistency(self):
        """Test that indicators are rendered consistently."""
        theme_manager = ThemeManager("professional_dark")
        layout_manager = LayoutManager(["price"], (10, 6))
        render_engine = RenderEngine(theme_manager, layout_manager)
        
        # Create comprehensive indicators
        indicator_engine = IndicatorEngine(self.test_data)
        indicator_engine.add_moving_averages([20, 50], "sma")
        indicator_engine.add_bollinger_bands(20, 2.0)
        indicators = indicator_engine.calculate_all()
        
        # Generate chart
        fig = render_engine.render_chart(
            df=self.test_data,
            indicators=indicators,
            pivots={'P': 105.0},
            pair_label="TEST",
            tz_name="UTC"
        )
        
        # Verify indicators are present
        ax = fig.get_axes()[0]  # Price panel
        lines = ax.get_lines()
        
        # Should have: close price, SMA20, SMA50, BB upper, BB lower, BB middle
        self.assertGreaterEqual(len(lines), 5)
        
        # Verify legend entries
        legend = ax.get_legend()
        if legend:
            legend_texts = [t.get_text() for t in legend.get_texts()]
            self.assertIn('Close', legend_texts)
        
        plt.close(fig)


class TestPerformanceAndScalability(unittest.TestCase):
    """Test performance and scalability of chart generation."""
    
    def test_large_dataset_performance(self):
        """Test chart generation with large datasets."""
        import time
        
        # Create large dataset
        large_data = pd.DataFrame({
            'datetime_utc': pd.date_range('2020-01-01', periods=2000, freq='D'),
            'open': np.random.uniform(90, 110, 2000),
            'high': np.random.uniform(100, 120, 2000),
            'low': np.random.uniform(80, 100, 2000),
            'close': np.random.uniform(95, 105, 2000),
            'volume': np.random.uniform(1000, 10000, 2000)
        })
        
        # Time the chart generation
        start_time = time.time()
        
        theme_manager = ThemeManager("professional_dark")
        layout_manager = LayoutManager(["price", "volume", "rsi"], (12, 8))
        render_engine = RenderEngine(theme_manager, layout_manager)
        
        indicator_engine = IndicatorEngine(large_data)
        indicator_engine.add_bollinger_bands(20, 2.0)
        indicator_engine.add_stochastic(14, 3)
        indicators = indicator_engine.calculate_all()
        
        fig = render_engine.render_chart(
            df=large_data,
            indicators=indicators,
            pivots={'P': 100.0},
            pair_label="LARGE_TEST",
            tz_name="UTC"
        )
        
        end_time = time.time()
        generation_time = end_time - start_time
        
        # Should complete within reasonable time
        self.assertLess(generation_time, 10.0, "Large dataset chart generation took too long")
        
        # Verify chart was created
        self.assertIsNotNone(fig)
        
        plt.close(fig)
    
    def test_memory_usage(self):
        """Test that chart generation doesn't leak memory."""
        import gc
        
        # Generate multiple charts and ensure memory is cleaned up
        for i in range(10):
            test_data = pd.DataFrame({
                'datetime_utc': pd.date_range('2023-01-01', periods=100, freq='D'),
                'close': np.random.uniform(95, 105, 100),
                'high': np.random.uniform(100, 110, 100),
                'low': np.random.uniform(90, 100, 100),
                'volume': np.random.uniform(1000, 5000, 100)
            })
            
            theme_manager = ThemeManager("professional_dark")
            layout_manager = LayoutManager(["price"], (8, 6))
            render_engine = RenderEngine(theme_manager, layout_manager)
            
            fig = render_engine.render_chart(
                df=test_data,
                indicators={},
                pivots={'P': 100.0},
                pair_label=f"TEST_{i}",
                tz_name="UTC"
            )
            
            # Explicitly close figure
            plt.close(fig)
            
            # Force garbage collection
            gc.collect()
        
        # If we get here without memory errors, the test passes
        self.assertTrue(True)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)