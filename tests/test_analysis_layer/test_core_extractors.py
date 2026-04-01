# tests/test_analysis_layer/test_core_extractors.py
"""测试核心能力提取器"""
import pytest
from datetime import datetime

from analysis_layer.extractors.core.communication_extractor import CommunicationExtractor
from analysis_layer.extractors.core.efficiency_extractor import EfficiencyExtractor
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


def test_communication_extractor_dimensions():
    """测试沟通提取器支持的维度"""
    extractor = CommunicationExtractor()
    assert "communication" in extractor.get_supported_dimensions()


def test_communication_extractor_analyze():
    """测试沟通能力分析"""
    extractor = CommunicationExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="test",
                timestamp=datetime.now(),
                content={"text": "这是一条测试消息"},
                metadata={},
            )
            for _ in range(10)
        ],
        metadata={},
    )

    result = extractor.analyze(batch, "general")

    assert result.employee_id == "emp001"
    assert "communication" in result.core_capabilities
    assert result.core_capabilities["communication"]["score"] > 0


def test_communication_extractor_empty():
    """测试空数据处理"""
    extractor = CommunicationExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp002",
        records=[],
        metadata={},
    )

    result = extractor.analyze(batch, "general")

    assert result.core_capabilities["communication"]["level"] == "unknown"


def test_efficiency_extractor_dimensions():
    """测试效率提取器支持的维度"""
    extractor = EfficiencyExtractor()
    assert "efficiency" in extractor.get_supported_dimensions()


def test_efficiency_extractor_analyze():
    """测试效率分析"""
    extractor = EfficiencyExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.DOCUMENT,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            )
            for _ in range(5)
        ] + [
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            )
            for _ in range(5)
        ],
        metadata={},
    )

    result = extractor.analyze(batch, "general")

    assert "efficiency" in result.core_capabilities
    assert result.core_capabilities["efficiency"]["metrics"]["total_records"] == 10


def test_efficiency_extractor_empty():
    """测试效率提取器空数据处理"""
    extractor = EfficiencyExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp003",
        records=[],
        metadata={},
    )

    result = extractor.analyze(batch, "general")

    assert result.core_capabilities["efficiency"]["level"] == "unknown"
    assert result.confidence == 0.0