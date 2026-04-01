# tests/test_analysis_layer/test_problem_solving_extractor.py
"""测试问题解决能力提取器"""
import pytest
from datetime import datetime

from analysis_layer.extractors.core.problem_solving_extractor import ProblemSolvingExtractor
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


def test_problem_solving_extractor_dimensions():
    """测试支持的维度"""
    extractor = ProblemSolvingExtractor()
    assert "problem_solving" in extractor.get_supported_dimensions()


def test_problem_solving_extractor_analyze():
    """测试问题解决能力分析"""
    extractor = ProblemSolvingExtractor()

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
                        {"role": "user", "text": "如何解决这个bug？"},
                        {"role": "assistant", "text": "你可以尝试..."},
                    ],
                },
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.OPERATION_LOG,
                source="system",
                timestamp=datetime.now(),
                content={"operation_type": "task_complete", "details": {}},
                metadata={},
            ),
        ],
        metadata={},
    )

    result = extractor.analyze(batch, "software_engineer")

    assert result.employee_id == "emp001"
    assert "problem_solving" in result.core_capabilities
    assert result.core_capabilities["problem_solving"]["score"] > 0


def test_problem_solving_extractor_empty():
    """测试空数据处理"""
    extractor = ProblemSolvingExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp002",
        records=[],
        metadata={},
    )

    result = extractor.analyze(batch, "general")

    assert result.core_capabilities["problem_solving"]["level"] == "unknown"


def test_problem_solving_extractor_level():
    """测试等级计算"""
    extractor = ProblemSolvingExtractor()

    assert extractor._get_level(90) == "excellent"
    assert extractor._get_level(75) == "good"
    assert extractor._get_level(55) == "acceptable"
    assert extractor._get_level(30) == "weak"


def test_problem_solving_extractor_multiple_problem_queries():
    """测试多个问题查询"""
    extractor = ProblemSolvingExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp003",
        records=[
            EmployeeDataRecord(
                employee_id="emp003",
                data_type=DataType.AI_PROMPT,
                source="chatgpt",
                timestamp=datetime.now(),
                content={"prompt": "如何解决这个错误？"},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp003",
                data_type=DataType.AI_PROMPT,
                source="chatgpt",
                timestamp=datetime.now(),
                content={"prompt": "why is my code not working?"},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp003",
                data_type=DataType.AI_CONVERSATION,
                source="claude",
                timestamp=datetime.now(),
                content={"text": "帮我看看这个bug怎么修"},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp003",
                data_type=DataType.OPERATION_LOG,
                source="system",
                timestamp=datetime.now(),
                content={"operation_type": "bug_fix", "details": {}},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp003",
                data_type=DataType.OPERATION_LOG,
                source="system",
                timestamp=datetime.now(),
                content={"operation_type": "issue_resolved", "details": {}},
                metadata={},
            ),
        ],
        metadata={},
    )

    result = extractor.analyze(batch, "developer")

    assert result.core_capabilities["problem_solving"]["metrics"]["problem_queries"] == 3
    assert result.core_capabilities["problem_solving"]["metrics"]["task_completions"] == 2
    assert result.core_capabilities["problem_solving"]["score"] > 0


def test_problem_solving_extractor_no_problem_keywords():
    """测试没有问题关键词的情况"""
    extractor = ProblemSolvingExtractor()

    batch = RawDataBatch(
        source="test",
        employee_id="emp004",
        records=[
            EmployeeDataRecord(
                employee_id="emp004",
                data_type=DataType.AI_PROMPT,
                source="chatgpt",
                timestamp=datetime.now(),
                content={"prompt": "请帮我写一首诗"},
                metadata={},
            ),
        ],
        metadata={},
    )

    result = extractor.analyze(batch, "general")

    assert result.core_capabilities["problem_solving"]["metrics"]["problem_queries"] == 0
    assert result.core_capabilities["problem_solving"]["score"] >= 0