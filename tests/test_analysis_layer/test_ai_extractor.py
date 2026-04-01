"""测试AI使用能力提取器"""
import pytest
from datetime import datetime

from analysis_layer.extractors.ai_interaction.ai_usage_extractor import AIUsageExtractor
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


def test_ai_usage_extractor_dimensions():
    """测试支持的维度"""
    extractor = AIUsageExtractor()
    assert "ai_collaboration" in extractor.get_supported_dimensions()


def test_ai_usage_extractor_analyze():
    """测试AI协作能力分析"""
    extractor = AIUsageExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.AI_CONVERSATION,
                source="chatgpt",
                timestamp=datetime.now(),
                content={
                    "conversation_id": "conv-001",
                    "title": "Python问题",
                    "messages": [
                        {"role": "user", "text": "如何写一个函数？"},
                        {"role": "assistant", "text": "使用def关键字..."},
                        {"role": "user", "text": "能举个例子吗？"},
                        {"role": "assistant", "text": "当然..."},
                    ],
                },
                metadata={},
            )
            for _ in range(5)
        ],
        metadata={},
    )

    result = extractor.analyze(batch, "general")

    assert result.employee_id == "emp001"
    assert "ai_collaboration" in result.core_capabilities
    assert result.core_capabilities["ai_collaboration"]["score"] > 0


def test_ai_usage_extractor_empty():
    """测试空数据处理"""
    extractor = AIUsageExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp002",
        records=[],
        metadata={},
    )

    result = extractor.analyze(batch, "general")

    assert result.core_capabilities["ai_collaboration"]["level"] == "unknown"


def test_ai_usage_extractor_level_calculation():
    """测试等级计算"""
    extractor = AIUsageExtractor()

    assert extractor._get_level(90) == "excellent"
    assert extractor._get_level(75) == "good"
    assert extractor._get_level(55) == "acceptable"
    assert extractor._get_level(30) == "weak"