# tests/test_data_layer/test_ai_chat_collectors.py
"""测试AI对话采集器"""
import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.ai_chat.base_ai_chat_collector import BaseAIChatCollector
from data_layer.collectors.ai_chat.chatgpt_export_collector import ChatGPTExportCollector


def test_base_ai_chat_collector_supported_types():
    """测试基类支持的数据类型"""
    config = CollectorConfig(name="test")
    collector = ChatGPTExportCollector(config)

    supported = collector.get_supported_data_types()
    assert "ai_prompt" in supported
    assert "ai_response" in supported
    assert "ai_conversation" in supported


def test_chatgpt_export_collector_missing_file():
    """测试文件不存在时的处理"""
    config = CollectorConfig(
        name="test",
        params={"data_file": "nonexistent.json"}
    )
    collector = ChatGPTExportCollector(config)

    batch = collector.collect("emp001")

    assert batch.source == "chatgpt_export"
    assert batch.count() == 0
    assert "error" in batch.metadata


def test_chatgpt_export_collector_valid_file():
    """测试有效文件采集"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        # 模拟ChatGPT导出格式
        test_data = [
            {
                "id": "conv-001",
                "title": "Python问题",
                "create_time": 1711987200,  # 2024-04-01
                "mapping": {
                    "msg-1": {
                        "message": {
                            "author": {"role": "user"},
                            "content": {"parts": ["如何写一个函数？"]}
                        }
                    },
                    "msg-2": {
                        "message": {
                            "author": {"role": "assistant"},
                            "content": {"parts": ["在Python中，使用def关键字定义函数..."]}
                        }
                    }
                }
            }
        ]
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(
            name="test",
            params={"data_file": temp_path}
        )
        collector = ChatGPTExportCollector(config)

        batch = collector.collect("emp001")

        assert batch.count() == 1
        record = batch.records[0]
        assert record.data_type.value == "ai_conversation"
        assert record.content["title"] == "Python问题"
        assert len(record.content["messages"]) == 2
        assert "如何写一个函数？" in record.content["messages"][0]["text"]
    finally:
        Path(temp_path).unlink()


def test_chatgpt_export_collector_validate_config():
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
        collector = ChatGPTExportCollector(config)
        assert collector.validate_config() is True
    finally:
        Path(temp_path).unlink()