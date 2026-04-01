# tests/test_data_layer/test_claude_export_collector.py
"""测试Claude导出采集器"""
import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.ai_chat.claude_export_collector import ClaudeExportCollector


def test_claude_export_collector_missing_file():
    """测试文件不存在时的处理"""
    config = CollectorConfig(
        name="test",
        params={"data_file": "nonexistent.json"}
    )
    collector = ClaudeExportCollector(config)

    batch = collector.collect("emp001")

    assert batch.source == "claude_export"
    assert batch.count() == 0
    assert "error" in batch.metadata


def test_claude_export_collector_valid_file():
    """测试有效文件采集"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        # 模拟Claude导出格式
        test_data = [
            {
                "uuid": "conv-001",
                "name": "代码审查",
                "created_at": "2026-04-01T10:00:00Z",
                "chat_messages": [
                    {"sender": "human", "text": "帮我审查这段代码"},
                    {"sender": "assistant", "text": "好的，我来帮你检查..."}
                ]
            }
        ]
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(
            name="test",
            params={"data_file": temp_path}
        )
        collector = ClaudeExportCollector(config)

        batch = collector.collect("emp001")

        assert batch.count() == 1
        record = batch.records[0]
        assert record.data_type.value == "ai_conversation"
        assert record.content["title"] == "代码审查"
        assert len(record.content["messages"]) == 2
        assert "帮我审查这段代码" in record.content["messages"][0]["text"]
    finally:
        Path(temp_path).unlink()


def test_claude_export_collector_validate_config():
    """测试配置验证"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump([], f)
        temp_path = f.name

    try:
        config = CollectorConfig(
            name="test",
            enabled=True,
            params={"data_file": temp_path}
        )
        collector = ClaudeExportCollector(config)
        assert collector.validate_config() is True
    finally:
        Path(temp_path).unlink()