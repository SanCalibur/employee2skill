"""测试Skill导出器"""
import pytest
import json
import tempfile
from pathlib import Path

import yaml

from output_layer.skill_outputs.skill_registry import SkillRegistry
from output_layer.skill_outputs.exporters.json_exporter import JSONExporter
from output_layer.skill_outputs.exporters.yaml_exporter import YAMLExporter


def test_skill_registry_register():
    """测试Skill注册"""
    registry = SkillRegistry()
    registry.register("skill-001", {"name": "测试技能"}, category="communication")

    skill = registry.get("skill-001")
    assert skill is not None
    assert skill["data"]["name"] == "测试技能"


def test_skill_registry_list_by_category():
    """测试按类别列出"""
    registry = SkillRegistry()
    registry.register("skill-001", {"name": "技能1"}, category="communication")
    registry.register("skill-002", {"name": "技能2"}, category="efficiency")
    registry.register("skill-003", {"name": "技能3"}, category="communication")

    comm_skills = registry.list_by_category("communication")
    assert len(comm_skills) == 2


def test_json_exporter_export():
    """测试JSON导出"""
    exporter = JSONExporter()

    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "test.json"
        data = {"name": "测试", "score": 85}

        result = exporter.export(data, output_path)

        assert result is True
        assert output_path.exists()

        with open(output_path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        assert loaded["name"] == "测试"


def test_yaml_exporter_export():
    """测试YAML导出"""
    exporter = YAMLExporter()

    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "test.yaml"
        data = {"name": "测试", "score": 85}

        result = exporter.export(data, output_path)

        assert result is True
        assert output_path.exists()

        with open(output_path, "r", encoding="utf-8") as f:
            loaded = yaml.safe_load(f)
        assert loaded["name"] == "测试"


def test_skill_registry_save_load():
    """测试注册表保存和加载"""
    with tempfile.TemporaryDirectory() as tmpdir:
        registry = SkillRegistry(store_path=Path(tmpdir))
        registry.register("skill-001", {"name": "技能1"}, category="test")
        registry.save()

        registry2 = SkillRegistry(store_path=Path(tmpdir))
        registry2.load()

        skill = registry2.get("skill-001")
        assert skill is not None
        assert skill["data"]["name"] == "技能1"