#!/usr/bin/env python3
"""
ExportManager for handling multiple chart export formats.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Tuple
import matplotlib.pyplot as plt
import matplotlib.figure as figure
from pathlib import Path
import os


class BaseExporter(ABC):
    """Abstract base class for chart exporters."""
    
    @abstractmethod
    def export(self, fig: figure.Figure, filepath: str, **kwargs) -> bool:
        """Export the figure to the specified format."""
        pass
    
    @abstractmethod
    def get_format_name(self) -> str:
        """Return the format name this exporter handles."""
        pass
    
    @abstractmethod
    def get_file_extension(self) -> str:
        """Return the file extension for this format."""
        pass


class ExportManager:
    """Manager for exporting charts to multiple formats."""
    
    def __init__(self):
        """Initialize with default exporters."""
        self.exporters: Dict[str, BaseExporter] = {}
        self._register_default_exporters()
    
    def _register_default_exporters(self) -> None:
        """Register default export formats."""
        self.exporters['png'] = PNGExporter()
        self.exporters['svg'] = SVGExporter()
        self.exporters['pdf'] = PDFExporter()
    
    def add_exporter(self, exporter: BaseExporter) -> None:
        """Add a custom exporter."""
        format_name = exporter.get_format_name().lower()
        self.exporters[format_name] = exporter
    
    def export_chart(self, fig: figure.Figure, filepath: str, 
                    export_format: str = 'png', **kwargs) -> bool:
        """Export chart to specified format."""
        format_name = export_format.lower()
        
        if format_name not in self.exporters:
            print(f"Error: Export format '{export_format}' not supported")
            return False
        
        # Ensure filepath has correct extension
        filepath = self._ensure_correct_extension(filepath, format_name)
        
        # Create directory if it doesn't exist
        dir_path = os.path.dirname(filepath)
        if dir_path:  # Only create directory if there is one
            os.makedirs(dir_path, exist_ok=True)
        
        try:
            return self.exporters[format_name].export(fig, filepath, **kwargs)
        except Exception as e:
            print(f"Error exporting to {export_format}: {e}")
            return False
    
    def _ensure_correct_extension(self, filepath: str, format_name: str) -> str:
        """Ensure filepath has the correct extension for the format."""
        if format_name not in self.exporters:
            return filepath
        
        expected_ext = self.exporters[format_name].get_file_extension()
        path = Path(filepath)
        
        if path.suffix.lower() != expected_ext.lower():
            return str(path.with_suffix(expected_ext))
        
        return filepath
    
    def get_supported_formats(self) -> list:
        """Return list of supported export formats."""
        return list(self.exporters.keys())
    
    def validate_export_path(self, filepath: str) -> Tuple[bool, str]:
        """Validate export path and return (is_valid, error_message)."""
        try:
            path = Path(filepath)
            
            # Check if parent directory exists or can be created
            parent_dir = path.parent
            if not parent_dir.exists():
                try:
                    parent_dir.mkdir(parents=True, exist_ok=True)
                except Exception as e:
                    return False, f"Cannot create directory {parent_dir}: {e}"
            
            # Check if we can write to the location
            if path.exists() and not os.access(path, os.W_OK):
                return False, f"No write permission for {filepath}"
            
            return True, ""
            
        except Exception as e:
            return False, f"Invalid path {filepath}: {e}"


class PNGExporter(BaseExporter):
    """PNG format exporter with quality settings."""
    
    def export(self, fig: figure.Figure, filepath: str, **kwargs) -> bool:
        """Export figure to PNG format with configurable quality settings."""
        # Default PNG export settings
        default_settings = {
            'dpi': 300,
            'bbox_inches': 'tight',
            'pad_inches': 0.1,
            'facecolor': fig.get_facecolor(),
            'edgecolor': 'none',
            'transparent': False
        }
        
        # Update with user-provided settings
        export_settings = {**default_settings, **kwargs}
        
        try:
            fig.savefig(filepath, format='png', **export_settings)
            print(f"Successfully exported PNG to: {filepath}")
            return True
        except Exception as e:
            print(f"Failed to export PNG: {e}")
            return False
    
    def get_format_name(self) -> str:
        return "PNG"
    
    def get_file_extension(self) -> str:
        return ".png"


class SVGExporter(BaseExporter):
    """SVG format exporter for vector graphics."""
    
    def export(self, fig: figure.Figure, filepath: str, **kwargs) -> bool:
        """Export figure to SVG format."""
        # Default SVG export settings
        default_settings = {
            'bbox_inches': 'tight',
            'pad_inches': 0.1,
            'facecolor': fig.get_facecolor(),
            'edgecolor': 'none',
            'transparent': False
        }
        
        # Update with user-provided settings
        export_settings = {**default_settings, **kwargs}
        
        try:
            fig.savefig(filepath, format='svg', **export_settings)
            print(f"Successfully exported SVG to: {filepath}")
            return True
        except Exception as e:
            print(f"Failed to export SVG: {e}")
            return False
    
    def get_format_name(self) -> str:
        return "SVG"
    
    def get_file_extension(self) -> str:
        return ".svg"


class PDFExporter(BaseExporter):
    """PDF format exporter with proper page sizing."""
    
    def export(self, fig: figure.Figure, filepath: str, **kwargs) -> bool:
        """Export figure to PDF format with proper page sizing and margins."""
        # Default PDF export settings
        default_settings = {
            'bbox_inches': 'tight',
            'pad_inches': 0.2,
            'facecolor': fig.get_facecolor(),
            'edgecolor': 'none',
            'transparent': False,
            'metadata': {
                'Title': 'Enhanced Pivot Chart',
                'Author': 'Enhanced Pivot Chart System',
                'Subject': 'Financial Chart Analysis',
                'Creator': 'Python Matplotlib',
                'Producer': 'Enhanced Pivot Chart System'
            }
        }
        
        # Update with user-provided settings
        export_settings = {**default_settings, **kwargs}
        
        try:
            fig.savefig(filepath, format='pdf', **export_settings)
            print(f"Successfully exported PDF to: {filepath}")
            return True
        except Exception as e:
            print(f"Failed to export PDF: {e}")
            return False
    
    def get_format_name(self) -> str:
        return "PDF"
    
    def get_file_extension(self) -> str:
        return ".pdf"