# data_layer/gateway/__init__.py
"""数据采集网关模块"""
from .base_collector import BaseCollector, CollectorConfig

__all__ = ["BaseCollector", "CollectorConfig"]