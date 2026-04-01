# data_layer/collectors/__init__.py
"""数据采集器模块"""
from .docs import PDFCollector, MarkdownCollector

__all__ = ["PDFCollector", "MarkdownCollector"]