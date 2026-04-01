# tests/test_output_layer/test_report_builder.py
"""测试报告生成器"""
import pytest

from output_layer.report_outputs.single_employee_report import SingleEmployeeReportBuilder
from engine_layer.replacement_evaluator.evaluator_engine import ReplacementEvaluation
from analysis_layer.base_analyzer import AnalysisResult


def test_report_builder_build():
    """测试报告生成"""
    builder = SingleEmployeeReportBuilder()

    evaluation = ReplacementEvaluation(
        employee_id="emp001",
        replacement_rate=35,
        risk_level="low_risk",
        overall_capability_score=65,
        dimension_scores={"communication": 80, "efficiency": 70},
        risk_factors={},
        evidence=["测试证据1", "测试证据2"],
        recommendations=["建议1", "建议2"],
    )

    report = builder.build(evaluation)

    assert "emp001" in report
    assert "35%" in report
    assert "低风险" in report
    assert "communication" in report


def test_report_builder_format_risk_level():
    """测试风险等级格式化"""
    builder = SingleEmployeeReportBuilder()

    assert "不可替代" in builder._format_risk_level("irreplaceable")
    assert "低风险" in builder._format_risk_level("low_risk")
    assert "中风险" in builder._format_risk_level("medium_risk")
    assert "高风险" in builder._format_risk_level("high_risk")
    assert "易于替代" in builder._format_risk_level("easy_replace")


def test_report_builder_with_analysis_result():
    """测试带分析结果的报告生成"""
    builder = SingleEmployeeReportBuilder()

    evaluation = ReplacementEvaluation(
        employee_id="emp002",
        replacement_rate=50,
        risk_level="medium_risk",
        overall_capability_score=50,
        dimension_scores={"communication": 60},
        risk_factors={},
        evidence=[],
        recommendations=[],
    )

    analysis = AnalysisResult(
        employee_id="emp002",
        profession_type="software_engineer",
        core_capabilities={},
        confidence=0.8,
    )

    report = builder.build(evaluation, analysis)

    assert "software_engineer" in report