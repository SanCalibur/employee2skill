"""可替代率评估引擎"""
from typing import Optional, Any
from pathlib import Path
import yaml

from pydantic import BaseModel, Field

from analysis_layer.base_analyzer import AnalysisResult
from .risk_assessment.risk_classifier import RiskClassifier
from .scoring.multi_dim_scorer import MultiDimScorer


class ReplacementEvaluation(BaseModel):
    """可替代率评估结果"""
    employee_id: str = ""
    replacement_rate: int = Field(default=50, ge=0, le=100)
    risk_level: str = "medium_risk"
    overall_capability_score: int = Field(default=50, ge=0, le=100)
    dimension_scores: dict[str, Any] = {}
    risk_factors: dict[str, Any] = {}
    evidence: list[str] = []
    recommendations: list[str] = []

    def to_dict(self) -> dict:
        return self.model_dump()


class EvaluatorEngine:
    """可替代率评估引擎"""

    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path("config/profession_configs")
        self._configs = {}
        self._risk_classifier = RiskClassifier()
        self._scorer = MultiDimScorer()

    def evaluate(self, analysis_result: AnalysisResult) -> ReplacementEvaluation:
        """执行可替代率评估"""
        config = self._load_config(analysis_result.profession_type)

        # 计算各维度分数
        dimension_scores = self._calculate_dimension_scores(analysis_result)

        # 计算综合能力分数
        overall_score = self._calculate_overall_score(dimension_scores, config)

        # 计算可替代率
        replacement_rate = self._calculate_replacement_rate(overall_score)

        # 确定风险等级
        risk_level = self._risk_classifier.classify(replacement_rate)

        # 收集证据
        evidence = self._collect_evidence(analysis_result)

        # 获取风险因素
        risk_factors = self._risk_classifier.assess_risk_factors(
            dimension_scores, overall_score
        )

        # 获取建议
        recommendations = self._risk_classifier.get_recommendations(risk_level)

        return ReplacementEvaluation(
            employee_id=analysis_result.employee_id,
            replacement_rate=replacement_rate,
            risk_level=risk_level,
            overall_capability_score=overall_score,
            dimension_scores=dimension_scores,
            risk_factors=risk_factors,
            evidence=evidence,
            recommendations=recommendations,
        )

    def _load_config(self, profession_type: str) -> dict:
        if profession_type in self._configs:
            return self._configs[profession_type]

        config_path = self.config_dir / f"{profession_type}.yaml"
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                self._configs[profession_type] = yaml.safe_load(f)
                return self._configs[profession_type]

        return {}

    def _calculate_dimension_scores(self, result: AnalysisResult) -> dict:
        scores = {}

        for dim, data in result.core_capabilities.items():
            if isinstance(data, dict) and "score" in data:
                scores[dim] = data["score"]

        for dim, data in result.specific_capabilities.items():
            if isinstance(data, dict) and "score" in data:
                scores[dim] = data["score"]

        return scores

    def _calculate_overall_score(self, scores: dict, config: dict) -> int:
        weights = config.get("replacement_risk_weights", {})
        self._scorer.weights = weights
        return int(self._scorer.calculate_weighted_score(scores))

    def _calculate_replacement_rate(self, overall_score: int) -> int:
        # 能力分数越高，可替代率越低
        return max(0, min(100, 100 - overall_score))

    def _collect_evidence(self, result: AnalysisResult) -> list:
        evidence = []
        # 从核心能力收集证据
        for dim, data in result.core_capabilities.items():
            if isinstance(data, dict) and "evidence" in data:
                evidence.extend(data["evidence"])
        # 从特定能力收集证据
        for dim, data in result.specific_capabilities.items():
            if isinstance(data, dict) and "evidence" in data:
                evidence.extend(data["evidence"])
        return evidence