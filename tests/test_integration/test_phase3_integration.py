# tests/test_integration/test_phase3_integration.py
"""阶段3集成测试 - 监控与AI对话数据验证"""
import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.monitoring.internal_platform_collector import InternalPlatformCollector
from data_layer.collectors.ai_chat.chatgpt_export_collector import ChatGPTExportCollector
from data_layer.standardization import DataStandardizer
from analysis_layer.extractors.ai_interaction.ai_usage_extractor import AIUsageExtractor
from engine_layer.replacement_evaluator.evaluator_engine import EvaluatorEngine
from analysis_layer.base_analyzer import AnalysisResult


def test_monitoring_data_pipeline():
    """测试监控数据采集流水线"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        test_data = {
            "app_usage": [
                {
                    "employee_id": "emp_mon_001",
                    "timestamp": "2026-04-01T10:00:00",
                    "app_name": "VS Code",
                    "window_title": "main.py",
                    "duration_seconds": 3600,
                },
            ],
            "operation_logs": [
                {
                    "employee_id": "emp_mon_001",
                    "timestamp": "2026-04-01T09:00:00",
                    "operation_type": "login",
                    "details": {},
                },
            ],
        }
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(name="test", params={"data_file": temp_path})
        collector = InternalPlatformCollector(config)

        batch = collector.collect("emp_mon_001")

        assert batch.count() == 2
        assert batch.source == "internal_platform"

        # 验证数据类型
        data_types = {r.data_type.value for r in batch.records}
        assert "app_usage" in data_types
        assert "operation_log" in data_types
    finally:
        Path(temp_path).unlink()


def test_ai_chat_data_pipeline():
    """测试AI对话数据采集流水线"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        test_data = [
            {
                "id": "conv-test",
                "title": "测试对话",
                "create_time": 1711987200,
                "mapping": {
                    "msg-1": {
                        "message": {
                            "author": {"role": "user"},
                            "content": {"parts": ["测试问题"]}
                        }
                    }
                }
            }
        ]
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(name="test", params={"data_file": temp_path})
        collector = ChatGPTExportCollector(config)

        batch = collector.collect("emp_ai_001")

        assert batch.count() == 1
        assert batch.source == "chatgpt_export"

        # 分析AI使用能力
        extractor = AIUsageExtractor()
        result = extractor.analyze(batch, "software_engineer")

        assert "ai_collaboration" in result.core_capabilities
    finally:
        Path(temp_path).unlink()


def test_multi_source_data_fusion():
    """测试多数据源融合分析"""
    # 创建临时监控数据
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump({
            "app_usage": [{
                "employee_id": "emp_fusion_001",
                "timestamp": "2026-04-01T10:00:00",
                "app_name": "VS Code",
                "window_title": "main.py",
                "duration_seconds": 1800,
            }],
            "operation_logs": [],
        }, f)
        mon_path = f.name

    # 创建临时AI对话数据
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump([{
            "id": "conv-fusion",
            "title": "代码问题",
            "create_time": 1711987200,
            "mapping": {
                "msg-1": {
                    "message": {
                        "author": {"role": "user"},
                        "content": {"parts": ["如何优化这段代码？"]}
                    }
                }
            }
        }], f)
        ai_path = f.name

    try:
        # 采集监控数据
        mon_collector = InternalPlatformCollector(
            CollectorConfig(name="mon", params={"data_file": mon_path})
        )
        mon_batch = mon_collector.collect("emp_fusion_001")

        # 采集AI对话数据
        ai_collector = ChatGPTExportCollector(
            CollectorConfig(name="ai", params={"data_file": ai_path})
        )
        ai_batch = ai_collector.collect("emp_fusion_001")

        # 合并数据
        standardizer = DataStandardizer()
        merged = standardizer.merge_batches([mon_batch, ai_batch])

        assert merged.count() == 2

        # 分析
        ai_extractor = AIUsageExtractor()
        ai_result = ai_extractor.analyze(merged, "software_engineer")

        # 验证分析结果
        assert ai_result.core_capabilities["ai_collaboration"]["score"] > 0
    finally:
        Path(mon_path).unlink()
        Path(ai_path).unlink()


def test_full_pipeline_with_evaluation():
    """测试完整流水线包含评估"""
    # 创建AI对话数据
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump([{
            "id": "conv-full",
            "title": "工作问题",
            "create_time": 1711987200,
            "mapping": {
                "msg-1": {
                    "message": {
                        "author": {"role": "user"},
                        "content": {"parts": ["帮我写一个函数"]}
                    }
                },
                "msg-2": {
                    "message": {
                        "author": {"role": "assistant"},
                        "content": {"parts": ["好的，这是一个示例函数..."]}
                    }
                }
            }
        }], f)
        ai_path = f.name

    try:
        # 采集
        collector = ChatGPTExportCollector(
            CollectorConfig(name="ai", params={"data_file": ai_path})
        )
        batch = collector.collect("emp_full_001")

        # 分析
        extractor = AIUsageExtractor()
        analysis = extractor.analyze(batch, "software_engineer")

        # 评估
        evaluator = EvaluatorEngine()
        evaluation = evaluator.evaluate(analysis)

        # 验证评估结果
        assert evaluation.employee_id == "emp_full_001"
        assert 0 <= evaluation.replacement_rate <= 100
        assert evaluation.risk_level in ["irreplaceable", "low_risk", "medium_risk", "high_risk", "easy_replace"]
    finally:
        Path(ai_path).unlink()


def test_empty_data_handling():
    """测试空数据处理"""
    # 测试空文件
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump([], f)
        empty_path = f.name

    try:
        config = CollectorConfig(name="test", params={"data_file": empty_path})
        collector = ChatGPTExportCollector(config)

        batch = collector.collect("emp_empty_001")

        assert batch.count() == 0
        assert batch.is_empty()

        # 分析应能处理空数据
        extractor = AIUsageExtractor()
        result = extractor.analyze(batch, "software_engineer")

        assert result.employee_id == "emp_empty_001"
        assert result.confidence == 0.0
        assert result.core_capabilities["ai_collaboration"]["score"] == 0
    finally:
        Path(empty_path).unlink()


def test_multiple_ai_conversations():
    """测试多个AI对话记录"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        test_data = [
            {
                "id": "conv-1",
                "title": "代码调试",
                "create_time": 1711987200,
                "mapping": {
                    "msg-1": {
                        "message": {
                            "author": {"role": "user"},
                            "content": {"parts": ["帮我调试这个bug"]}
                        }
                    },
                    "msg-2": {
                        "message": {
                            "author": {"role": "assistant"},
                            "content": {"parts": ["让我看看问题在哪..."]}
                        }
                    }
                }
            },
            {
                "id": "conv-2",
                "title": "架构设计",
                "create_time": 1712073600,
                "mapping": {
                    "msg-1": {
                        "message": {
                            "author": {"role": "user"},
                            "content": {"parts": ["设计一个微服务架构"]}
                        }
                    },
                    "msg-2": {
                        "message": {
                            "author": {"role": "assistant"},
                            "content": {"parts": ["这是架构方案..."]}
                        }
                    },
                    "msg-3": {
                        "message": {
                            "author": {"role": "user"},
                            "content": {"parts": ["如何处理服务发现？"]}
                        }
                    },
                }
            }
        ]
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(name="test", params={"data_file": temp_path})
        collector = ChatGPTExportCollector(config)

        batch = collector.collect("emp_multi_001")

        assert batch.count() == 2

        # 分析
        extractor = AIUsageExtractor()
        result = extractor.analyze(batch, "software_engineer")

        # 验证多个对话记录被正确分析
        metrics = result.core_capabilities["ai_collaboration"]["metrics"]
        assert metrics["conversation_count"] == 2
        assert metrics["total_messages"] == 5  # 2 + 3 messages
        assert result.confidence > 0
    finally:
        Path(temp_path).unlink()


def test_monitoring_with_multiple_employees():
    """测试监控数据中的多员工过滤"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        test_data = {
            "app_usage": [
                {
                    "employee_id": "emp_filter_001",
                    "timestamp": "2026-04-01T10:00:00",
                    "app_name": "VS Code",
                    "window_title": "main.py",
                    "duration_seconds": 1800,
                },
                {
                    "employee_id": "emp_filter_002",
                    "timestamp": "2026-04-01T10:30:00",
                    "app_name": "Excel",
                    "window_title": "data.xlsx",
                    "duration_seconds": 2400,
                },
            ],
            "operation_logs": [
                {
                    "employee_id": "emp_filter_001",
                    "timestamp": "2026-04-01T09:00:00",
                    "operation_type": "login",
                    "details": {},
                },
                {
                    "employee_id": "emp_filter_002",
                    "timestamp": "2026-04-01T09:15:00",
                    "operation_type": "login",
                    "details": {},
                },
            ],
        }
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(name="test", params={"data_file": temp_path})
        collector = InternalPlatformCollector(config)

        # 只获取emp_filter_001的数据
        batch = collector.collect("emp_filter_001")

        # 应该只有该员工的2条记录
        assert batch.count() == 2
        for record in batch.records:
            assert record.employee_id == "emp_filter_001"
    finally:
        Path(temp_path).unlink()