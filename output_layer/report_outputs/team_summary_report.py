"""团队摘要报告生成器"""
from datetime import datetime
from typing import Any
from collections import defaultdict


class TeamSummaryReportBuilder:
    """团队摘要报告构建器"""

    def build(self, evaluations: list[dict]) -> str:
        """生成团队摘要报告"""
        if not evaluations:
            return "# 团队能力摘要报告\n\n暂无数据"

        lines = [
            "# 团队能力摘要报告",
            "",
            f"**生成日期**: {datetime.now().strftime('%Y-%m-%d')}",
            f"**团队人数**: {len(evaluations)}",
            "",
            "## 整体概况",
            "",
        ]

        # 统计风险分布
        risk_counts = defaultdict(int)
        for ev in evaluations:
            risk_counts[ev.get("risk_level", "unknown")] += 1

        lines.extend([
            "### 风险等级分布",
            "",
            "| 风险等级 | 人数 | 占比 |",
            "|----------|------|------|",
        ])

        risk_labels = {
            "irreplaceable": "不可替代",
            "low_risk": "低风险",
            "medium_risk": "中风险",
            "high_risk": "高风险",
            "easy_replace": "易于替代",
        }

        for level, label in risk_labels.items():
            count = risk_counts.get(level, 0)
            pct = count / len(evaluations) * 100 if evaluations else 0
            lines.append(f"| {label} | {count} | {pct:.1f}% |")

        # 统计平均能力
        lines.extend(["", "### 能力指标", ""])

        avg_replacement = sum(ev.get("replacement_rate", 0) for ev in evaluations) / len(evaluations)
        avg_capability = sum(ev.get("overall_capability_score", 0) for ev in evaluations) / len(evaluations)

        lines.extend([
            f"- **平均可替代率**: {avg_replacement:.1f}%",
            f"- **平均能力分数**: {avg_capability:.1f}/100",
        ])

        # 关键员工
        lines.extend(["", "## 关键员工", "", "### 不可替代员工", ""])
        irreplaceable = [ev for ev in evaluations if ev.get("risk_level") == "irreplaceable"]
        if irreplaceable:
            for ev in irreplaceable[:5]:
                lines.append(f"- {ev.get('employee_id', 'unknown')} (能力分数: {ev.get('overall_capability_score', 0)})")
        else:
            lines.append("暂无")

        # 高风险员工
        lines.extend(["", "### 需关注员工", ""])
        high_risk = [ev for ev in evaluations if ev.get("risk_level") in ["high_risk", "easy_replace"]]
        if high_risk:
            for ev in high_risk[:5]:
                lines.append(f"- {ev.get('employee_id', 'unknown')} (可替代率: {ev.get('replacement_rate', 0)}%)")
        else:
            lines.append("暂无")

        return "\n".join(lines)