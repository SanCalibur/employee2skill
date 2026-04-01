# output_layer/report_outputs/single_employee_report.py
"""单员工评估报告生成器"""
from datetime import datetime
from typing import Optional

from engine_layer.replacement_evaluator.evaluator_engine import ReplacementEvaluation
from analysis_layer.base_analyzer import AnalysisResult


class SingleEmployeeReportBuilder:
    """单员工评估报告构建器"""

    def build(
        self,
        evaluation: ReplacementEvaluation,
        analysis_result: Optional[AnalysisResult] = None,
    ) -> str:
        """生成单员工评估报告"""
        lines = [
            f"# 员工可替代率评估报告",
            "",
            "## 基本信息",
            "",
            f"| 项目 | 内容 |",
            f"|------|------|",
            f"| 员工ID | {evaluation.employee_id} |",
            f"| 评估日期 | {datetime.now().strftime('%Y-%m-%d')} |",
            f"| 职业类型 | {analysis_result.profession_type if analysis_result else 'general'} |",
            "",
            "## 评估结论",
            "",
            f"| 指标 | 结果 |",
            f"|------|------|",
            f"| **可替代率** | {evaluation.replacement_rate}% |",
            f"| **风险等级** | {self._format_risk_level(evaluation.risk_level)} |",
            f"| **综合能力分数** | {evaluation.overall_capability_score}/100 |",
            "",
            "## 维度评分详情",
            "",
            f"| 维度 | 评分 | 等级 |",
            f"|------|------|------|",
        ]

        for dim, score in evaluation.dimension_scores.items():
            level = self._get_level(score)
            lines.append(f"| {dim} | {score} | {level} |")

        if evaluation.evidence:
            lines.extend([
                "",
                "## 证据支持",
                "",
            ])
            for ev in evaluation.evidence[:10]:
                lines.append(f"- {ev}")

        if evaluation.recommendations:
            lines.extend([
                "",
                "## 改进建议",
                "",
            ])
            for rec in evaluation.recommendations[:5]:
                lines.append(f"- {rec}")

        return "\n".join(lines)

    def _format_risk_level(self, level: str) -> str:
        mapping = {
            "irreplaceable": "不可替代",
            "low_risk": "低风险",
            "medium_risk": "中风险",
            "high_risk": "高风险",
            "easy_replace": "易于替代",
        }
        return mapping.get(level, level)

    def _get_level(self, score: int) -> str:
        if score >= 85:
            return "优秀"
        elif score >= 70:
            return "良好"
        elif score >= 50:
            return "合格"
        else:
            return "待提升"