"""测试团队摘要报告生成器"""
import pytest

from output_layer.report_outputs.team_summary_report import TeamSummaryReportBuilder


def test_team_report_empty():
    """测试空数据处理"""
    builder = TeamSummaryReportBuilder()
    report = builder.build([])

    assert "暂无数据" in report


def test_team_report_with_data():
    """测试有数据时的报告生成"""
    builder = TeamSummaryReportBuilder()

    evaluations = [
        {"employee_id": "emp001", "risk_level": "irreplaceable", "replacement_rate": 15, "overall_capability_score": 85},
        {"employee_id": "emp002", "risk_level": "low_risk", "replacement_rate": 35, "overall_capability_score": 65},
        {"employee_id": "emp003", "risk_level": "high_risk", "replacement_rate": 75, "overall_capability_score": 25},
    ]

    report = builder.build(evaluations)

    assert "团队人数" in report
    assert "3" in report
    assert "不可替代" in report
    assert "需关注" in report
    assert "emp001" in report
    assert "emp003" in report


def test_team_report_risk_distribution():
    """测试风险等级分布"""
    builder = TeamSummaryReportBuilder()

    evaluations = [
        {"employee_id": "emp001", "risk_level": "irreplaceable", "replacement_rate": 10, "overall_capability_score": 90},
        {"employee_id": "emp002", "risk_level": "irreplaceable", "replacement_rate": 15, "overall_capability_score": 85},
        {"employee_id": "emp003", "risk_level": "medium_risk", "replacement_rate": 50, "overall_capability_score": 50},
    ]

    report = builder.build(evaluations)

    # 不可替代: 2/3 = 66.7%
    assert "66" in report


def test_team_report_average_calculation():
    """测试平均值计算"""
    builder = TeamSummaryReportBuilder()

    evaluations = [
        {"employee_id": "emp001", "risk_level": "low_risk", "replacement_rate": 30, "overall_capability_score": 70},
        {"employee_id": "emp002", "risk_level": "low_risk", "replacement_rate": 40, "overall_capability_score": 60},
    ]

    report = builder.build(evaluations)

    # 平均可替代率: 35%, 平均能力分数: 65
    assert "35.0%" in report
    assert "65.0" in report