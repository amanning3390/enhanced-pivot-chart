#!/usr/bin/env python3
"""
Comprehensive tests for export format validation and cross-platform consistency.
"""
import unittest
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import tempfile
import os
import platform
from pathlib import Path
from PIL import Image
import xml.etree.ElementTree as ET

from export_manager import ExportManager, PNGExporter, SVGExporter, PDFExporter
from render_engine import RenderEngine
from theme_manager import ThemeManager
from layout_manager import LayoutManager


class TestExportFormatValidation(unittest.TestCase):
    """Test export format validation and file integrity."""
    
    def setUp(self):
        """Set up test environment."""
        # Create test figure
        self.fig, self.ax = plt.subplots(figsize=(8, 6))
        self.ax.plot([1, 2, 3, 4], [1, 4, 2, 3], label='Test Line')
        self.ax.set_title('Test Chart')
        self.ax.set_xlabel('X Axis')
        self.ax.set_ylabel('Y Axis')
        self.ax.legend()
        
        # Create temporary directory
        self.temp_dir = tempfile.mkdtemp()
        
        # Initialize export manager
        self.export_manager = ExportManager()
    
    def tearDown(self):
        """Clean up test environment."""
        plt.close(self.fig)
        plt.close('all')
        
        # Clean up temporary directory
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_png_format_validation(self):
        """Test PNG export format validation."""
        output_path = os.path.join(self.temp_dir, "test.png")
        
        # Export as PNG
        success = self.export_manager.export_chart(self.fig, output_path, "png")
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # Validate PNG file structure
        with open(output_path, 'rb') as f:
            # Check PNG signature
            signature = f.read(8)
            expected_signature = b'\x89PNG\r\n\x1a\n'
            self.assertEqual(signature, expected_signature)
        
        # Validate with PIL
        try:
            with Image.open(output_path) as img:
                self.assertEqual(img.format, 'PNG')
                self.assertGreater(img.width, 0)
                self.assertGreater(img.height, 0)
                
                # Check that image has content (not all white/transparent)
                extrema = img.getextrema()
                if isinstance(extrema[0], tuple):  # RGBA
                    # Check that not all pixels are the same
                    has_variation = any(min_val != max_val for min_val, max_val in extrema[:3])
                    self.assertTrue(has_variation, "PNG appears to be blank")
                else:  # Grayscale
                    self.assertNotEqual(extrema[0], extrema[1], "PNG appears to be blank")
                    
        except Exception as e:
            self.fail(f"PNG validation failed: {e}")
    
    def test_svg_format_validation(self):
        """Test SVG export format validation."""
        output_path = os.path.join(self.temp_dir, "test.svg")
        
        # Export as SVG
        success = self.export_manager.export_chart(self.fig, output_path, "svg")
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # Validate SVG file structure
        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Check XML declaration
            self.assertIn('<?xml', content)
            
            # Check SVG root element
            self.assertIn('<svg', content)
            self.assertIn('</svg>', content)
            
            # Check for essential SVG elements
            self.assertIn('xmlns', content)  # SVG namespace
        
        # Validate XML structure
        try:
            tree = ET.parse(output_path)
            root = tree.getroot()
            
            # Check SVG namespace
            self.assertTrue(root.tag.endswith('svg'))
            
            # Check for content elements
            elements = list(root.iter())
            self.assertGreater(len(elements), 1, "SVG should contain content elements")
            
            # Check for width and height attributes
            self.assertIn('width', root.attrib)
            self.assertIn('height', root.attrib)
            
        except ET.ParseError as e:
            self.fail(f"SVG XML validation failed: {e}")
    
    def test_pdf_format_validation(self):
        """Test PDF export format validation."""
        output_path = os.path.join(self.temp_dir, "test.pdf")
        
        # Export as PDF
        success = self.export_manager.export_chart(self.fig, output_path, "pdf")
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # Validate PDF file structure
        with open(output_path, 'rb') as f:
            # Check PDF signature
            signature = f.read(5)
            self.assertEqual(signature, b'%PDF-')
            
            # Read more to check version
            f.seek(0)
            first_line = f.readline().decode('ascii', errors='ignore')
            self.assertTrue(first_line.startswith('%PDF-'))
            
            # Check for EOF marker
            f.seek(-50, 2)  # Go to near end of file
            end_content = f.read().decode('ascii', errors='ignore')
            self.assertIn('%%EOF', end_content)
        
        # Validate file size is reasonable
        file_size = os.path.getsize(output_path)
        self.assertGreater(file_size, 1000, "PDF file seems too small")
        self.assertLess(file_size, 10 * 1024 * 1024, "PDF file seems too large")
    
    def test_export_quality_settings(self):
        """Test different quality settings for exports."""
        # Test PNG with different DPI settings
        dpi_values = [72, 150, 300, 600]
        file_sizes = []
        
        for dpi in dpi_values:
            output_path = os.path.join(self.temp_dir, f"test_{dpi}dpi.png")
            
            success = self.export_manager.export_chart(
                self.fig, output_path, "png", dpi=dpi
            )
            
            self.assertTrue(success)
            self.assertTrue(os.path.exists(output_path))
            
            # Check file size increases with DPI
            file_size = os.path.getsize(output_path)
            file_sizes.append(file_size)
            
            # Validate image dimensions scale with DPI
            with Image.open(output_path) as img:
                # Higher DPI should generally result in larger images
                expected_min_width = int(8 * dpi * 0.8)  # 8 inches * DPI * tolerance
                self.assertGreater(img.width, expected_min_width * 0.5)
        
        # Generally, higher DPI should result in larger files
        # (though compression can affect this)
        self.assertGreater(file_sizes[-1], file_sizes[0])
    
    def test_export_with_transparency(self):
        """Test export with transparency settings."""
        # Create figure with transparent background
        fig, ax = plt.subplots(figsize=(6, 4), facecolor='none')
        ax.plot([1, 2, 3], [1, 2, 1])
        ax.set_facecolor('none')
        
        try:
            # Test PNG with transparency
            png_path = os.path.join(self.temp_dir, "transparent.png")
            success = self.export_manager.export_chart(
                fig, png_path, "png", transparent=True
            )
            
            self.assertTrue(success)
            self.assertTrue(os.path.exists(png_path))
            
            # Validate PNG has alpha channel
            with Image.open(png_path) as img:
                self.assertIn(img.mode, ['RGBA', 'LA'], "PNG should have alpha channel")
            
            # Test SVG with transparency
            svg_path = os.path.join(self.temp_dir, "transparent.svg")
            success = self.export_manager.export_chart(
                fig, svg_path, "svg", transparent=True
            )
            
            self.assertTrue(success)
            self.assertTrue(os.path.exists(svg_path))
            
        finally:
            plt.close(fig)
    
    def test_file_extension_handling(self):
        """Test automatic file extension handling."""
        base_path = os.path.join(self.temp_dir, "test_file")
        
        # Test that correct extensions are added
        formats_and_extensions = [
            ("png", ".png"),
            ("svg", ".svg"),
            ("pdf", ".pdf")
        ]
        
        for format_name, expected_ext in formats_and_extensions:
            # Export without extension
            success = self.export_manager.export_chart(
                self.fig, base_path, format_name
            )
            
            self.assertTrue(success)
            
            # Check that file with correct extension exists
            expected_path = base_path + expected_ext
            self.assertTrue(os.path.exists(expected_path))
    
    def test_invalid_export_formats(self):
        """Test handling of invalid export formats."""
        output_path = os.path.join(self.temp_dir, "test.invalid")
        
        # Should return False for unsupported format
        success = self.export_manager.export_chart(
            self.fig, output_path, "invalid_format"
        )
        
        self.assertFalse(success)
        self.assertFalse(os.path.exists(output_path))
    
    def test_export_path_validation(self):
        """Test export path validation."""
        # Test valid path
        valid_path = os.path.join(self.temp_dir, "valid.png")
        is_valid, error_msg = self.export_manager.validate_export_path(valid_path)
        self.assertTrue(is_valid)
        self.assertEqual(error_msg, "")
        
        # Test path with non-existent directory (should be created)
        new_dir_path = os.path.join(self.temp_dir, "new_dir", "test.png")
        is_valid, error_msg = self.export_manager.validate_export_path(new_dir_path)
        self.assertTrue(is_valid)
        
        # Test invalid path (if possible on current platform)
        if platform.system() == "Windows":
            invalid_path = "C:\\invalid<>path\\test.png"
        else:
            invalid_path = "/root/test.png"  # Assuming no root access
        
        is_valid, error_msg = self.export_manager.validate_export_path(invalid_path)
        # This might be valid depending on permissions, so we just check it doesn't crash
        self.assertIsInstance(is_valid, bool)
        self.assertIsInstance(error_msg, str)


class TestCrossPlatformConsistency(unittest.TestCase):
    """Test cross-platform consistency of exports."""
    
    def setUp(self):
        """Set up test environment."""
        # Create consistent test data
        np.random.seed(42)
        dates = pd.date_range('2023-01-01', periods=30, freq='D')
        prices = [100 + i + np.random.normal(0, 1) for i in range(30)]
        
        self.test_data = pd.DataFrame({
            'datetime_utc': pd.to_datetime(dates, utc=True),
            'close': prices,
            'high': [p * 1.02 for p in prices],
            'low': [p * 0.98 for p in prices],
            'volume': [1000] * 30
        })
        
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        plt.close('all')
    
    def test_consistent_chart_generation(self):
        """Test that chart generation is consistent across runs."""
        # Generate the same chart multiple times
        charts = []
        
        for i in range(3):
            theme_manager = ThemeManager("professional_dark")
            layout_manager = LayoutManager(["price"], (8, 6))
            render_engine = RenderEngine(theme_manager, layout_manager)
            
            fig = render_engine.render_chart(
                df=self.test_data,
                indicators={},
                pivots={'P': 105.0},
                pair_label="CONSISTENCY_TEST",
                tz_name="UTC"
            )
            
            # Export to PNG
            output_path = os.path.join(self.temp_dir, f"consistency_{i}.png")
            export_manager = ExportManager()
            success = export_manager.export_chart(fig, output_path, "png", dpi=150)
            
            self.assertTrue(success)
            charts.append(output_path)
            plt.close(fig)
        
        # Compare file sizes (should be very similar)
        file_sizes = [os.path.getsize(path) for path in charts]
        
        # File sizes should be within 10% of each other
        avg_size = sum(file_sizes) / len(file_sizes)
        for size in file_sizes:
            size_diff_percent = abs(size - avg_size) / avg_size * 100
            self.assertLess(size_diff_percent, 10, 
                          f"File size variation too large: {size_diff_percent}%")
    
    def test_font_rendering_consistency(self):
        """Test that fonts render consistently."""
        theme_manager = ThemeManager("professional_dark")
        layout_manager = LayoutManager(["price"], (10, 6))
        render_engine = RenderEngine(theme_manager, layout_manager)
        
        # Generate chart with text elements
        fig = render_engine.render_chart(
            df=self.test_data,
            indicators={},
            pivots={'P': 105.0, 'R1': 110.0, 'S1': 100.0},
            pair_label="FONT_TEST_PAIR_WITH_LONG_NAME",
            tz_name="America/New_York"
        )
        
        # Export and validate
        output_path = os.path.join(self.temp_dir, "font_test.png")
        export_manager = ExportManager()
        success = export_manager.export_chart(fig, output_path, "png", dpi=200)
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # Validate image has reasonable size (fonts rendered properly)
        with Image.open(output_path) as img:
            self.assertGreater(img.width, 800)  # Should be reasonably sized
            self.assertGreater(img.height, 400)
        
        plt.close(fig)
    
    def test_color_consistency(self):
        """Test that colors are rendered consistently."""
        theme_manager = ThemeManager("professional_dark")
        colors = theme_manager.get_colors()
        
        # Create figure with specific colors
        fig, ax = plt.subplots(figsize=(8, 6))
        
        # Plot lines with theme colors
        x = range(10)
        ax.plot(x, [i for i in x], color=colors['bullish'], linewidth=2, label='Bullish')
        ax.plot(x, [i*0.8 for i in x], color=colors['bearish'], linewidth=2, label='Bearish')
        ax.plot(x, [i*1.2 for i in x], color=colors['text'], linewidth=1, label='Text')
        
        ax.set_facecolor(colors['background'])
        fig.patch.set_facecolor(colors['background'])
        
        try:
            # Export to different formats
            export_manager = ExportManager()
            
            formats = ['png', 'svg', 'pdf']
            for fmt in formats:
                output_path = os.path.join(self.temp_dir, f"color_test.{fmt}")
                success = export_manager.export_chart(fig, output_path, fmt)
                
                self.assertTrue(success, f"Failed to export {fmt}")
                self.assertTrue(os.path.exists(output_path), f"{fmt} file not created")
                
                # Basic file validation
                file_size = os.path.getsize(output_path)
                self.assertGreater(file_size, 100, f"{fmt} file too small")
        
        finally:
            plt.close(fig)


class TestExportErrorHandling(unittest.TestCase):
    """Test error handling in export functionality."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.export_manager = ExportManager()
        
        # Create test figure
        self.fig, self.ax = plt.subplots()
        self.ax.plot([1, 2, 3], [1, 2, 1])
    
    def tearDown(self):
        """Clean up."""
        plt.close(self.fig)
        plt.close('all')
        
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_invalid_figure_handling(self):
        """Test handling of invalid figure objects."""
        output_path = os.path.join(self.temp_dir, "test.png")
        
        # Test with None figure
        success = self.export_manager.export_chart(None, output_path, "png")
        self.assertFalse(success)
        
        # Test with invalid object
        success = self.export_manager.export_chart("not_a_figure", output_path, "png")
        self.assertFalse(success)
    
    def test_permission_error_handling(self):
        """Test handling of permission errors."""
        # Try to write to a read-only location (if possible)
        if platform.system() != "Windows":  # Unix-like systems
            readonly_path = "/root/test.png"  # Assuming no root access
            
            success = self.export_manager.export_chart(self.fig, readonly_path, "png")
            # Should handle gracefully (return False, not crash)
            self.assertFalse(success)
    
    def test_disk_space_simulation(self):
        """Test behavior when disk space is limited (simulated)."""
        # This is difficult to test reliably, so we just ensure
        # the export manager handles exceptions gracefully
        
        # Create a very large figure that might cause issues
        large_fig, large_ax = plt.subplots(figsize=(100, 100))
        large_ax.plot(range(10000), range(10000))
        
        try:
            output_path = os.path.join(self.temp_dir, "large_test.png")
            
            # This should either succeed or fail gracefully
            success = self.export_manager.export_chart(large_fig, output_path, "png", dpi=600)
            
            # If it succeeds, file should exist
            if success:
                self.assertTrue(os.path.exists(output_path))
            
            # Should not raise unhandled exceptions
            self.assertIsInstance(success, bool)
            
        finally:
            plt.close(large_fig)
    
    def test_corrupted_export_detection(self):
        """Test detection of corrupted exports."""
        output_path = os.path.join(self.temp_dir, "test.png")
        
        # Normal export
        success = self.export_manager.export_chart(self.fig, output_path, "png")
        self.assertTrue(success)
        
        # Verify file integrity
        self.assertTrue(os.path.exists(output_path))
        
        file_size = os.path.getsize(output_path)
        self.assertGreater(file_size, 100)  # Should have reasonable size
        
        # Verify PNG header
        with open(output_path, 'rb') as f:
            header = f.read(8)
            self.assertEqual(header[:4], b'\x89PNG')


class TestExportMetadata(unittest.TestCase):
    """Test export metadata and document properties."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.export_manager = ExportManager()
        
        # Create test figure
        self.fig, self.ax = plt.subplots()
        self.ax.plot([1, 2, 3], [1, 2, 1])
        self.ax.set_title("Test Chart")
    
    def tearDown(self):
        """Clean up."""
        plt.close(self.fig)
        plt.close('all')
        
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_pdf_metadata(self):
        """Test PDF metadata inclusion."""
        output_path = os.path.join(self.temp_dir, "metadata_test.pdf")
        
        custom_metadata = {
            'Title': 'Custom Chart Title',
            'Author': 'Test Author',
            'Subject': 'Test Subject',
            'Creator': 'Test Creator'
        }
        
        success = self.export_manager.export_chart(
            self.fig, output_path, "pdf", metadata=custom_metadata
        )
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # Basic validation that metadata was included
        # (Full PDF metadata parsing would require additional libraries)
        with open(output_path, 'rb') as f:
            content = f.read()
            
            # Check for metadata presence in PDF content
            # Note: This is a basic check; full validation would need PDF parsing
            self.assertIn(b'Title', content)
    
    def test_svg_metadata(self):
        """Test SVG metadata and structure."""
        output_path = os.path.join(self.temp_dir, "svg_metadata_test.svg")
        
        success = self.export_manager.export_chart(self.fig, output_path, "svg")
        self.assertTrue(success)
        
        # Parse SVG and check structure
        tree = ET.parse(output_path)
        root = tree.getroot()
        
        # Check SVG attributes
        self.assertIn('width', root.attrib)
        self.assertIn('height', root.attrib)
        self.assertIn('viewBox', root.attrib)
        
        # Check for content elements
        elements = list(root.iter())
        element_tags = [elem.tag.split('}')[-1] for elem in elements]  # Remove namespace
        
        # Should contain typical SVG elements
        svg_elements = {'svg', 'g', 'path', 'text', 'line', 'rect'}
        found_elements = set(element_tags) & svg_elements
        self.assertGreater(len(found_elements), 1, "SVG should contain drawing elements")


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)