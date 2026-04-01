# data_layer/collectors/docs/__init__.py
"""文档类采集器"""
from .pdf_collector import PDFCollector
from .markdown_collector import MarkdownCollector

__all__ = ["PDFCollector", "MarkdownCollector"]