"""测试可替代率评估引擎"""
import pytest
from datetime import datetime

from engine_layer.replacement_evaluator.evaluator_engine import EvaluatorEngine, ReplacementEvaluation
from analysis_layer.base_analyzer import AnalysisResult


def test_evaluator_engine_init():
    """测试初始化"""
    engine = EvaluatorEngine()
    assert engine.config_dir is not None


def test_evaluator_engine_evaluate():
    """测试评估"""
    engine = EvaluatorEngine()

    analysis = AnalysisResult(
        employee_id="emp001",
        profession_type="general",
        core_capabilities={
            "communication": {"score": 80, "level": "good", "evidence": ["测试证据"]},
            "efficiency": {"score": 70, "level": "good", "evidence": ["效率高"]},
        },
        specific_capabilities={},
        confidence=0.8,
    )

    result = engine.evaluate(analysis)

    assert result.employee_id == "emp001"
    assert 0 <= result.replacement_rate <= 100
    assert result.risk_level in ["irreplaceable", "low_risk", "medium_risk", "high_risk", "easy_replace"]


def test_evaluator_engine_risk_classification():
    """测试风险等级分类"""
    engine = EvaluatorEngine()

    # 不可替代
    assert engine._risk_classifier.classify(10) == "irreplaceable"

    # 低风险
    assert engine._risk_classifier.classify(30) == "low_risk"

    # 中风险
    assert engine._risk_classifier.classify(50) == "medium_risk"

    # 高风险
    assert engine._risk_classifier.classify(70) == "high_risk"

    # 易于替代
    assert engine._risk_classifier.classify(90) == "easy_replace"


def test_replacement_evaluation_to_dict():
    """测试评估结果转字典"""
    eval_result = ReplacementEvaluation(
        employee_id="emp001",
        replacement_rate=35,
        risk_level="low_risk",
        overall_capability_score=65,
        dimension_scores={"communication": 80},
        risk_factors={},
        evidence=["测试"],
        recommendations=[],
    )

    d = eval_result.to_dict()

    assert d["employee_id"] == "emp001"
    assert d["replacement_rate"] == 35
    assert d["risk_level"] == "low_risk"


def test_evaluator_engine_dimension_scores():
    """测试维度分数计算"""
    engine = EvaluatorEngine()

    analysis = AnalysisResult(
        employee_id="emp002",
        profession_type="general",
        core_capabilities={
            "communication": {"score": 80, "level": "good", "evidence": []},
            "efficiency": {"score": 60, "level": "average", "evidence": []},
        },
        specific_capabilities={
            "technical": {"score": 90, "level": "excellent", "evidence": []},
        },
        confidence=0.9,
    )

    scores = engine._calculate_dimension_scores(analysis)

    assert "communication" in scores
    assert "efficiency" in scores
    assert "technical" in scores
    assert scores["communication"] == 80
    assert scores["efficiency"] == 60
    assert scores["technical"] == 90


def test_evaluator_engine_overall_score_with_weights():
    """测试带权重的综合分数计算"""
    engine = EvaluatorEngine()

    scores = {"communication": 80, "efficiency": 60}
    config = {
        "replacement_risk_weights": {
            "communication": 0.3,
            "efficiency": 0.2,
        }
    }

    overall = engine._calculate_overall_score(scores, config)

    # 加权平均: (80 * 0.3 + 60 * 0.2) / (0.3 + 0.2) = (24 + 12) / 0.5 = 72
    assert overall == 72


def test_evaluator_engine_overall_score_without_weights():
    """测试无权重的综合分数计算（简单平均）"""
    engine = EvaluatorEngine()

    scores = {"communication": 80, "efficiency": 60}
    config = {}  # 无权重配置

    overall = engine._calculate_overall_score(scores, config)

    # 简单平均: (80 + 60) / 2 = 70
    assert overall == 70


def test_evaluator_engine_replacement_rate_calculation():
    """测试可替代率计算"""
    engine = EvaluatorEngine()

    # 高能力分数 = 低可替代率
    assert engine._calculate_replacement_rate(90) == 10

    # 中等能力分数 = 中等可替代率
    assert engine._calculate_replacement_rate(50) == 50

    # 低能力分数 = 高可替代率
    assert engine._calculate_replacement_rate(20) == 80

    # 边界值测试
    assert engine._calculate_replacement_rate(100) == 0
    assert engine._calculate_replacement_rate(0) == 100


def test_evaluator_engine_evidence_collection():
    """测试证据收集"""
    engine = EvaluatorEngine()

    analysis = AnalysisResult(
        employee_id="emp003",
        profession_type="general",
        core_capabilities={
            "communication": {"score": 80, "evidence": ["证据1", "证据2"]},
            "efficiency": {"score": 60, "evidence": ["证据3"]},
        },
        specific_capabilities={
            "technical": {"score": 90, "evidence": ["证据4"]},
        },
        confidence=0.8,
    )

    evidence = engine._collect_evidence(analysis)

    assert len(evidence) == 4
    assert "证据1" in evidence
    assert "证据2" in evidence
    assert "证据3" in evidence
    assert "证据4" in evidence  # 来自 specific_capabilities


def test_evaluator_engine_empty_analysis():
    """测试空分析结果的处理"""
    engine = EvaluatorEngine()

    analysis = AnalysisResult(
        employee_id="emp004",
        profession_type="general",
        core_capabilities={},
        specific_capabilities={},
        confidence=0.5,
    )

    result = engine.evaluate(analysis)

    assert result.employee_id == "emp004"
    assert result.overall_capability_score == 50  # 默认值
    assert result.replacement_rate == 50  # 100 - 50
    assert result.risk_level == "medium_risk"
    assert result.dimension_scores == {}
    assert result.evidence == []


def test_replacement_evaluation_defaults():
    """测试评估结果的默认值"""
    eval_result = ReplacementEvaluation()

    assert eval_result.employee_id == ""
    assert eval_result.replacement_rate == 50
    assert eval_result.risk_level == "medium_risk"
    assert eval_result.overall_capability_score == 50
    assert eval_result.dimension_scores == {}
    assert eval_result.risk_factors == {}
    assert eval_result.evidence == []
    assert eval_result.recommendations == []


def test_evaluator_engine_returns_recommendations():
    """测试评估返回建议"""
    engine = EvaluatorEngine()

    analysis = AnalysisResult(
        employee_id="emp005",
        profession_type="general",
        core_capabilities={
            "communication": {"score": 70, "level": "good", "evidence": []},
        },
        specific_capabilities={},
        confidence=0.9,
    )

    result = engine.evaluate(analysis)

    # 70分 -> 30%可替代率 -> low_risk
    assert len(result.recommendations) > 0
    assert result.risk_level == "low_risk"


def test_evaluator_engine_returns_risk_factors():
    """测试评估返回风险因素"""
    engine = EvaluatorEngine()

    analysis = AnalysisResult(
        employee_id="emp006",
        profession_type="general",
        core_capabilities={
            "communication": {"score": 30, "level": "weak", "evidence": []},  # 低分维度
            "efficiency": {"score": 85, "level": "excellent", "evidence": []},  # 高分维度
        },
        specific_capabilities={},
        confidence=0.9,
    )

    result = engine.evaluate(analysis)

    # 应该识别出低分维度
    assert "low_score_dimensions" in result.risk_factors
    assert "communication" in result.risk_factors["low_score_dimensions"]
    # 应该识别出高分维度
    assert "high_score_dimensions" in result.risk_factors
    assert "efficiency" in result.risk_factors["high_score_dimensions"]


# RiskClassifier 测试
from engine_layer.replacement_evaluator.risk_assessment.risk_classifier import RiskClassifier


def test_risk_classifier_classify():
    """测试风险分类器"""
    classifier = RiskClassifier()

    assert classifier.classify(15) == "irreplaceable"
    assert classifier.classify(35) == "low_risk"
    assert classifier.classify(55) == "medium_risk"
    assert classifier.classify(75) == "high_risk"
    assert classifier.classify(85) == "easy_replace"


def test_risk_classifier_get_recommendations():
    """测试获取建议"""
    classifier = RiskClassifier()

    recs = classifier.get_recommendations("irreplaceable")
    assert len(recs) > 0
    assert "保留计划" in recs[0]


# MultiDimScorer 测试
from engine_layer.replacement_evaluator.scoring.multi_dim_scorer import MultiDimScorer


def test_multi_dim_scorer_weighted():
    """测试加权评分"""
    scorer = MultiDimScorer(weights={"a": 0.3, "b": 0.2})

    score = scorer.calculate_weighted_score({"a": 80, "b": 60})
    # (80 * 0.3 + 60 * 0.2) / 0.5 = 36 / 0.5 = 72
    assert score == 72.0


def test_multi_dim_scorer_no_weights():
    """测试无权重评分（简单平均）"""
    scorer = MultiDimScorer()

    score = scorer.calculate_weighted_score({"a": 80, "b": 60})
    # (80 + 60) / 2 = 70
    assert score == 70.0


def test_multi_dim_scorer_empty():
    """测试空分数"""
    scorer = MultiDimScorer()

    score = scorer.calculate_weighted_score({})
    assert score == 50.0  # 默认值