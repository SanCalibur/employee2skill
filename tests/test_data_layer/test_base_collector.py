# tests/test_data_layer/test_base_collector.py
"""测试采集器基类"""
import pytest
from abc import ABC
from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch


def test_collector_config_creation():
    """测试采集器配置创建"""
    config = CollectorConfig(
        name="test_collector",
        enabled=True,
        params={"api_key": "test123", "limit": 100},
    )

    assert config.name == "test_collector"
    assert config.enabled == True
    assert config.params["api_key"] == "test123"


def test_collector_config_disabled():
    """测试禁用状态的配置"""
    config = CollectorConfig(
        name="disabled_collector",
        enabled=False,
        params={},
    )

    assert config.enabled == False


def test_base_collector_is_abstract():
    """测试BaseCollector是抽象类"""
    assert hasattr(BaseCollector, '__abstractmethods__')
    assert 'collect' in BaseCollector.__abstractmethods__
    assert 'get_supported_data_types' in BaseCollector.__abstractmethods__


def test_base_collector_cannot_instantiate_directly():
    """测试不能直接实例化抽象类"""
    with pytest.raises(TypeError):
        collector = BaseCollector()


def test_base_collector_subclass_implementation():
    """测试子类必须实现抽象方法"""
    class MockCollector(BaseCollector):
        def __init__(self, config: CollectorConfig):
            self.config = config

        def collect(self, employee_id: str) -> RawDataBatch:
            return RawDataBatch(
                source=self.config.name,
                employee_id=employee_id,
                records=[],
                metadata={"mock": True},
            )

        def get_supported_data_types(self) -> list[str]:
            return ["chat_message", "document"]

        def validate_config(self) -> bool:
            return "api_key" in self.config.params

    config = CollectorConfig(name="mock", enabled=True, params={"api_key": "test"})
    collector = MockCollector(config)

    batch = collector.collect("emp001")
    assert batch.source == "mock"
    assert batch.employee_id == "emp001"

    types = collector.get_supported_data_types()
    assert "chat_message" in types

    assert collector.validate_config() == True


def test_base_collector_validate_config_fail():
    """测试配置验证失败"""
    class MockCollector(BaseCollector):
        def __init__(self, config: CollectorConfig):
            self.config = config

        def collect(self, employee_id: str) -> RawDataBatch:
            return RawDataBatch(source="mock", employee_id=employee_id, records=[])

        def get_supported_data_types(self) -> list[str]:
            return []

        def validate_config(self) -> bool:
            return "required_key" in self.config.params

    config = CollectorConfig(name="mock", enabled=True, params={"other_key": "value"})
    collector = MockCollector(config)

    assert collector.validate_config() == False