"""Skill构建器"""
from typing import Optional
from datetime import datetime


class SkillBuilder:
    """能力Skill构建器"""

    def build_training_skill(
        self,
        capability_name: str,
        capability_data: dict,
        source_employee: Optional[str] = None,
    ) -> str:
        """构建培训形态Skill"""
        lines = [
            f"# {capability_name}",
            "",
            "## 学习目标",
            f"完成本模块后，你将掌握 {capability_name} 的核心技能。",
            "",
            "## 核心要点",
        ]

        # 添加核心要点
        if "evidence" in capability_data:
            for evidence in capability_data["evidence"][:5]:
                lines.append(f"- {evidence}")

        lines.extend([
            "",
            "## 评估标准",
            f"- 能力评分: {capability_data.get('score', 'N/A')}/100",
            f"- 能力等级: {capability_data.get('level', 'N/A')}",
        ])

        if source_employee:
            lines.extend([
                "",
                f"**来源**: {source_employee}",
            ])

        return "\n".join(lines)

    def build_knowledge_skill(
        self,
        capability_name: str,
        capability_data: dict,
    ) -> str:
        """构建知识库形态Skill"""
        lines = [
            f"# {capability_name}",
            "",
            f"> 能力等级: {capability_data.get('level', 'N/A')} | 评分: {capability_data.get('score', 'N/A')}/100",
            "",
            "## 概述",
            f"本能力模块描述了 {capability_name} 的核心要素。",
            "",
            "## 关键指标",
        ]

        metrics = capability_data.get("metrics", {})
        for key, value in metrics.items():
            lines.append(f"- **{key}**: {value}")

        return "\n".join(lines)

    def build_handover_skill(
        self,
        employee_id: str,
        employee_name: str,
        analysis_result: dict,
    ) -> str:
        """构建交接形态Skill"""
        lines = [
            f"# {employee_name} 能力交接文档",
            "",
            f"**员工ID**: {employee_id}",
            f"**生成日期**: {datetime.now().strftime('%Y-%m-%d')}",
            "",
            "## 核心能力概览",
            "",
        ]

        core_caps = analysis_result.get("core_capabilities", {})
        for cap_name, cap_data in core_caps.items():
            if isinstance(cap_data, dict):
                score = cap_data.get("score", "N/A")
                level = cap_data.get("level", "N/A")
                lines.append(f"- **{cap_name}**: {score}分 ({level})")

        return "\n".join(lines)