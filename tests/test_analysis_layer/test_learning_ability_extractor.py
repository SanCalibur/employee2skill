# tests/test_analysis_layer/test_learning_ability_extractor.py
"""测试学习能力提取器"""

import pytest
from datetime import datetime

from analysis_layer.extractors.core.learning_ability_extractor import LearningAbilityExtractor
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


def test_learning_ability_extractor_dimensions():
    """测试支持的维度"""
    extractor = LearningAbilityExtractor()
    assert "learning_ability" in extractor.get_supported_dimensions()


def test_learning_ability_extractor_analyze():
    """测试学习能力分析"""
    extractor = LearningAbilityExtractor()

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
                    "messages": [
                        {"role": "user", "text": "如何学习Python？"},
                        {"role": "assistant", "text": "建议从基础开始..."},
                    ],
                },
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.DOCUMENT,
                source="docs",
                timestamp=datetime.now(),
                content={"title": "Python教程"},
                metadata={},
            ),
        ],
        metadata={},
    )

    result = extractor.analyze(batch, "software_engineer")

    assert result.employee_id == "emp001"
    assert "learning_ability" in result.core_capabilities
    assert result.core_capabilities["learning_ability"]["score"] > 0


def test_learning_ability_extractor_empty():
    """测试空数据处理"""
    extractor = LearningAbilityExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp002",
        records=[],
        metadata={},
    )

    result = extractor.analyze(batch, "general")

    assert result.core_capabilities["learning_ability"]["level"] == "unknown"


def test_learning_ability_extractor_level():
    """测试等级计算"""
    extractor = LearningAbilityExtractor()

    assert extractor._get_level(90) == "excellent"
    assert extractor._get_level(75) == "good"
    assert extractor._get_level(55) == "acceptable"
    assert extractor._get_level(30) == "weak"


def test_learning_ability_extractor_wiki_learning():
    """测试Wiki浏览学习行为"""
    extractor = LearningAbilityExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp003",
        records=[
            EmployeeDataRecord(
                employee_id="emp003",
                data_type=DataType.WIKI_PAGE,
                source="confluence",
                timestamp=datetime.now(),
                content={"title": "入门指南"},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp003",
                data_type=DataType.AI_PROMPT,
                source="copilot",
                timestamp=datetime.now(),
                content={"prompt": "learn docker tutorial"},
                metadata={},
            ),
        ],
        metadata={},
    )

    result = extractor.analyze(batch, "devops")

    assert result.employee_id == "emp003"
    assert result.core_capabilities["learning_ability"]["metrics"]["wiki_pages_viewed"] == 1
    assert result.core_capabilities["learning_ability"]["metrics"]["learning_queries"] == 1


def test_learning_ability_extractor_score_calculation():
    """测试评分计算"""
    extractor = LearningAbilityExtractor()

    # 测试评分上限
    score = extractor._calculate_score(queries=100, docs=100, wikis=100, total=1000)
    assert score == 100  # 应该被限制在100

    # 测试正常情况
    score = extractor._calculate_score(queries=5, docs=10, wikis=5, total=100)
    assert 0 < score < 100

    # 测试零值情况
    score = extractor._calculate_score(queries=0, docs=0, wikis=0, total=0)
    assert score == 0