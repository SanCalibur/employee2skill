# analysis_layer/extractors/core/problem_solving_extractor.py
"""问题解决能力提取器"""
from typing import Any

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class ProblemSolvingExtractor(BaseAnalyzer):
    """问题解决能力提取器"""

    def get_supported_dimensions(self) -> list[str]:
        return ["problem_solving"]

    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析问题解决能力"""
        records = batch.records

        if not records:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                core_capabilities={"problem_solving": self._empty_result()},
                confidence=0.0,
            )

        # 分析AI对话中的问题解决模式
        ai_records = [
            r for r in records
            if r.data_type in [DataType.AI_CONVERSATION, DataType.AI_PROMPT]
        ]

        problem_keywords = ["如何", "怎么", "问题", "错误", "bug", "解决", "help", "why", "error"]
        solution_indicators = 0

        for record in ai_records:
            content = str(record.content).lower()
            for keyword in problem_keywords:
                if keyword in content:
                    solution_indicators += 1
                    break

        # 统计操作日志
        op_records = [r for r in records if r.data_type == DataType.OPERATION_LOG]
        task_completions = sum(
            1 for r in op_records
            if r.content.get("operation_type") in ["task_complete", "issue_resolved", "bug_fix"]
        )

        # 计算评分
        score = self._calculate_score(solution_indicators, task_completions, len(records))

        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "problem_queries": solution_indicators,
                "task_completions": task_completions,
                "total_records": len(records),
            },
            "evidence": [
                f"问题查询次数: {solution_indicators}",
                f"任务完成次数: {task_completions}",
            ],
        }

        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            core_capabilities={"problem_solving": result},
            confidence=min(1.0, len(ai_records) / 20),
        )

    def _empty_result(self) -> dict:
        return {
            "score": 0,
            "level": "unknown",
            "metrics": {},
            "evidence": ["数据不足"],
        }

    def _calculate_score(self, queries: int, completions: int, total: int) -> int:
        """计算问题解决能力评分"""
        query_score = min(30, queries * 2)
        completion_score = min(40, completions * 5)
        base = min(30, total / 10)
        return int(min(100, query_score + completion_score + base))

    def _get_level(self, score: int) -> str:
        if score >= 85:
            return "excellent"
        elif score >= 70:
            return "good"
        elif score >= 50:
            return "acceptable"
        else:
            return "weak"