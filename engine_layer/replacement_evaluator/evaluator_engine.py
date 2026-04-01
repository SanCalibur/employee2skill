"""可替代率评估引擎"""
from typing import Optional
from pathlib import Path
import yaml

from analysis_layer.base_analyzer import AnalysisResult


class ReplacementEvaluation:
    """可替代率评估结果"""
    employee_id: str
    replacement_rate: int  # 0-100
    risk_level: str  # irreplaceable, low_risk, medium_risk, high_risk, easy_replace
    overall_capability_score: int
    dimension_scores: dict
    risk_factors: dict
    evidence: list
    recommendations: list

    def __init__(self, **kwargs):
        self.employee_id = kwargs.get("employee_id", "")
        self.replacement_rate = kwargs.get("replacement_rate", 50)
        self.risk_level = kwargs.get("risk_level", "medium_risk")
        self.overall_capability_score = kwargs.get("overall_capability_score", 50)
        self.dimension_scores = kwargs.get("dimension_scores", {})
        self.risk_factors = kwargs.get("risk_factors", {})
        self.evidence = kwargs.get("evidence", [])
        self.recommendations = kwargs.get("recommendations", [])

    def to_dict(self) -> dict:
        return {
            "employee_id": self.employee_id,
            "replacement_rate": self.replacement_rate,
            "risk_level": self.risk_level,
            "overall_capability_score": self.overall_capability_score,
            "dimension_scores": self.dimension_scores,
            "risk_factors": self.risk_factors,
            "evidence": self.evidence,
            "recommendations": self.recommendations,
        }


class EvaluatorEngine:
    """可替代率评估引擎"""

    RISK_THRESHOLDS = {
        "irreplaceable": 20,
        "low_risk": 40,
        "medium_risk": 60,
        "high_risk": 80,
        "easy_replace": 100,
    }

    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path("config/profession_configs")
        self._configs = {}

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
        risk_level = self._classify_risk(replacement_rate)

        # 收集证据
        evidence = self._collect_evidence(analysis_result)

        return ReplacementEvaluation(
            employee_id=analysis_result.employee_id,
            replacement_rate=replacement_rate,
            risk_level=risk_level,
            overall_capability_score=overall_score,
            dimension_scores=dimension_scores,
            risk_factors={},
            evidence=evidence,
            recommendations=[],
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
        if not scores:
            return 50

        weights = config.get("replacement_risk_weights", {})
        if not weights:
            return int(sum(scores.values()) / len(scores))

        weighted_sum = 0
        total_weight = 0

        for dim, score in scores.items():
            weight = weights.get(dim, 0.1)
            weighted_sum += score * weight
            total_weight += weight

        return int(weighted_sum / total_weight) if total_weight > 0 else 50

    def _calculate_replacement_rate(self, overall_score: int) -> int:
        # 能力分数越高，可替代率越低
        return max(0, min(100, 100 - overall_score))

    def _classify_risk(self, rate: int) -> str:
        if rate < self.RISK_THRESHOLDS["irreplaceable"]:
            return "irreplaceable"
        elif rate < self.RISK_THRESHOLDS["low_risk"]:
            return "low_risk"
        elif rate < self.RISK_THRESHOLDS["medium_risk"]:
            return "medium_risk"
        elif rate < self.RISK_THRESHOLDS["high_risk"]:
            return "high_risk"
        else:
            return "easy_replace"

    def _collect_evidence(self, result: AnalysisResult) -> list:
        evidence = []
        for dim, data in result.core_capabilities.items():
            if isinstance(data, dict) and "evidence" in data:
                evidence.extend(data["evidence"])
        return evidence