# analysis_layer/extractors/core/learning_ability_extractor.py
"""学习能力提取器"""

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class LearningAbilityExtractor(BaseAnalyzer):
    """学习能力提取器"""

    def get_supported_dimensions(self) -> list[str]:
        return ["learning_ability"]

    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析学习能力"""
        records = batch.records

        if not records:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                core_capabilities={"learning_ability": self._empty_result()},
                confidence=0.0,
            )

        # 分析学习相关行为
        ai_records = [
            r for r in records
            if r.data_type in [DataType.AI_CONVERSATION, DataType.AI_PROMPT]
        ]

        learning_keywords = ["学习", "教程", "文档", "怎么用", "如何使用", "learn", "tutorial", "example", "指南", "入门"]
        learning_indicators = 0

        for record in ai_records:
            content = str(record.content).lower()
            for keyword in learning_keywords:
                if keyword in content:
                    learning_indicators += 1
                    break

        # 分析文档访问
        doc_records = [r for r in records if r.data_type == DataType.DOCUMENT]
        wiki_records = [r for r in records if r.data_type == DataType.WIKI_PAGE]

        # 计算评分
        score = self._calculate_score(
            learning_indicators,
            len(doc_records),
            len(wiki_records),
            len(records)
        )

        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "learning_queries": learning_indicators,
                "documents_accessed": len(doc_records),
                "wiki_pages_viewed": len(wiki_records),
            },
            "evidence": [
                f"学习相关查询: {learning_indicators}",
                f"文档访问: {len(doc_records)}",
                f"Wiki浏览: {len(wiki_records)}",
            ],
        }

        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            core_capabilities={"learning_ability": result},
            confidence=min(1.0, len(ai_records) / 15),
        )

    def _empty_result(self) -> dict:
        return {
            "score": 0,
            "level": "unknown",
            "metrics": {},
            "evidence": ["数据不足"],
        }

    def _calculate_score(self, queries: int, docs: int, wikis: int, total: int) -> int:
        """计算学习能力评分"""
        query_score = min(25, queries * 3)
        doc_score = min(25, docs * 2)
        wiki_score = min(25, wikis * 2)
        base = min(25, total / 20)
        return int(min(100, query_score + doc_score + wiki_score + base))

    def _get_level(self, score: int) -> str:
        if score >= 85:
            return "excellent"
        elif score >= 70:
            return "good"
        elif score >= 50:
            return "acceptable"
        else:
            return "weak"