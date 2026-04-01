# tests/test_data_layer/test_monitoring_collectors.py
"""测试监控软件采集器"""
import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.monitoring.base_monitoring_collector import BaseMonitoringCollector
from data_layer.collectors.monitoring.internal_platform_collector import InternalPlatformCollector


def test_base_monitoring_collector_supported_types():
    """测试基类支持的数据类型"""
    config = CollectorConfig(name="test")
    collector = InternalPlatformCollector(config)

    assert "app_usage" in collector.get_supported_data_types()
    assert "operation_log" in collector.get_supported_data_types()


def test_internal_platform_collector_missing_file():
    """测试文件不存在时的处理"""
    config = CollectorConfig(
        name="test",
        params={"data_file": "nonexistent.json"}
    )
    collector = InternalPlatformCollector(config)

    batch = collector.collect("emp001")

    assert batch.source == "internal_platform"
    assert batch.employee_id == "emp001"
    assert batch.count() == 0
    assert "error" in batch.metadata


def test_internal_platform_collector_valid_file():
    """测试有效文件采集"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        test_data = {
            "app_usage": [
                {
                    "employee_id": "emp001",
                    "timestamp": "2026-04-01T10:00:00",
                    "app_name": "VS Code",
                    "window_title": "main.py - VS Code",
                    "duration_seconds": 300,
                },
                {
                    "employee_id": "emp002",
                    "timestamp": "2026-04-01T10:00:00",
                    "app_name": "Chrome",
                    "window_title": "Google",
                    "duration_seconds": 60,
                },
            ],
            "operation_logs": [
                {
                    "employee_id": "emp001",
                    "timestamp": "2026-04-01T09:00:00",
                    "operation_type": "login",
                    "details": {"ip": "192.168.1.1"},
                },
            ],
        }
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(
            name="test",
            params={"data_file": temp_path}
        )
        collector = InternalPlatformCollector(config)

        batch = collector.collect("emp001")

        assert batch.count() == 2
        # 验证应用使用记录
        app_records = [r for r in batch.records if r.data_type.value == "app_usage"]
        assert len(app_records) == 1
        assert app_records[0].content["app_name"] == "VS Code"

        # 验证操作日志记录
        op_records = [r for r in batch.records if r.data_type.value == "operation_log"]
        assert len(op_records) == 1
        assert op_records[0].content["operation_type"] == "login"
    finally:
        Path(temp_path).unlink()


def test_internal_platform_collector_validate_config():
    """测试配置验证"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump({}, f)
        temp_path = f.name

    try:
        # 有效配置
        config = CollectorConfig(
            name="test",
            enabled=True,
            params={"data_file": temp_path}
        )
        collector = InternalPlatformCollector(config)
        assert collector.validate_config() is True

        # 禁用的配置
        config_disabled = CollectorConfig(
            name="test",
            enabled=False,
            params={"data_file": temp_path}
        )
        collector_disabled = InternalPlatformCollector(config_disabled)
        assert collector_disabled.validate_config() is False
    finally:
        Path(temp_path).unlink()