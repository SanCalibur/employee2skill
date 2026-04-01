# analysis_layer/extractors/core/efficiency_extractor.py
"""效率能力提取器"""
from typing import Any

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class EfficiencyExtractor(BaseAnalyzer):
    """工作效率提取器"""

    def get_supported_dimensions(self) -> list[str]:
        return ["efficiency"]

    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析工作效率"""
        records = batch.records

        if not records:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                core_capabilities={"efficiency": self._empty_result()},
                confidence=0.0,
            )

        # 按类型统计
        type_counts = {}
        for r in records:
            dtype = r.data_type.value
            type_counts[dtype] = type_counts.get(dtype, 0) + 1

        total_count = len(records)

        # 计算效率评分
        score = self._calculate_score(total_count, type_counts)

        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "total_records": total_count,
                "type_distribution": type_counts,
            },
            "evidence": [
                f"共{total_count}条数据记录",
                f"数据类型: {', '.join(type_counts.keys())}",
            ],
        }

        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            core_capabilities={"efficiency": result},
            confidence=min(1.0, total_count / 50),
        )

    def _empty_result(self) -> dict:
        return {"score": 0, "level": "unknown", "metrics": {}, "evidence": ["数据不足"]}

    def _calculate_score(self, total: int, type_counts: dict) -> int:
        base = min(40, total / 5)
        diversity = min(30, len(type_counts) * 10)
        return int(min(100, base + diversity + 30))

    def _get_level(self, score: int) -> str:
        if score >= 85:
            return "excellent"
        elif score >= 70:
            return "good"
        elif score >= 50:
            return "acceptable"
        else:
            return "weak"