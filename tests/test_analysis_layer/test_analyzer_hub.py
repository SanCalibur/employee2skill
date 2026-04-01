# tests/test_analysis_layer/test_analyzer_hub.py
"""测试分析调度器"""
import pytest
from pathlib import Path
import tempfile
import yaml

from analysis_layer.analyzer_hub import AnalyzerHub
from analysis_layer.base_analyzer import AnalysisResult
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType
from datetime import datetime


def test_analyzer_hub_init():
    """测试初始化"""
    hub = AnalyzerHub()
    assert hub.config_dir is not None


def test_analyzer_hub_load_profession_config():
    """测试加载职业配置"""
    hub = AnalyzerHub()
    config = hub.load_profession_config("general")

    assert "profession_type" in config
    assert config["profession_type"] == "general"


def test_analyzer_hub_analyze_employee():
    """测试员工数据分析"""
    hub = AnalyzerHub()

    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="test",
                timestamp=datetime.now(),
                content={"text": "测试消息"},
                metadata={},
            )
        ],
        metadata={},
    )

    result = hub.analyze_employee(batch, "general")

    assert result.employee_id == "emp001"
    assert result.profession_type == "general"


def test_analyzer_hub_custom_config_dir():
    """测试自定义配置目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)

        test_config = {
            "profession_type": "test_prof",
            "display_name": "测试职业",
            "core_dimensions": ["test_dim"],
        }
        (config_dir / "test_prof.yaml").write_text(yaml.dump(test_config), encoding="utf-8")

        hub = AnalyzerHub(config_dir=config_dir)
        config = hub.load_profession_config("test_prof")

        assert config["profession_type"] == "test_prof"