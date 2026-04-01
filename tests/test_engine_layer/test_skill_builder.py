"""测试Skill构建器"""
import pytest

from engine_layer.capability_extractor.skill_output.skill_builder import SkillBuilder


def test_skill_builder_build_training_skill():
    """测试构建培训形态Skill"""
    builder = SkillBuilder()

    skill = builder.build_training_skill(
        capability_name="沟通能力",
        capability_data={
            "score": 85,
            "level": "good",
            "evidence": ["消息响应及时", "表达清晰"],
        },
        source_employee="张三",
    )

    assert "# 沟通能力" in skill
    assert "学习目标" in skill
    assert "消息响应及时" in skill
    assert "张三" in skill


def test_skill_builder_build_knowledge_skill():
    """测试构建知识库形态Skill"""
    builder = SkillBuilder()

    skill = builder.build_knowledge_skill(
        capability_name="工作效率",
        capability_data={
            "score": 90,
            "level": "excellent",
            "metrics": {
                "total_records": 150,
                "avg_response_time": "5min",
            },
        },
    )

    assert "# 工作效率" in skill
    assert "excellent" in skill
    assert "150" in skill


def test_skill_builder_build_handover_skill():
    """测试构建交接形态Skill"""
    builder = SkillBuilder()

    skill = builder.build_handover_skill(
        employee_id="emp001",
        employee_name="张三",
        analysis_result={
            "core_capabilities": {
                "communication": {"score": 80, "level": "good"},
                "efficiency": {"score": 75, "level": "good"},
            },
        },
    )

    assert "张三" in skill
    assert "emp001" in skill
    assert "核心能力概览" in skill
    assert "communication" in skill