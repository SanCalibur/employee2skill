# data_layer/gateway/base_collector.py
"""采集器基类定义"""
from abc import ABC, abstractmethod
from pydantic import BaseModel
from typing import Any

from data_layer.standardization.data_models import RawDataBatch


class CollectorConfig(BaseModel):
    """采集器配置"""
    name: str
    enabled: bool = True
    params: dict[str, Any] = {}

    def is_enabled(self) -> bool:
        """检查采集器是否启用"""
        return self.enabled


class BaseCollector(ABC):
    """
    所有采集器的统一基类

    子类必须实现:
    - collect(): 执行数据采集
    - get_supported_data_types(): 返回支持的数据类型
    - validate_config(): 验证配置有效性
    """

    def __init__(self, config: CollectorConfig):
        """初始化采集器"""
        self.config = config

    @abstractmethod
    def collect(self, employee_id: str) -> RawDataBatch:
        """
        执行采集，返回原始数据批次

        Args:
            employee_id: 员工唯一标识

        Returns:
            RawDataBatch: 标准化后的数据批次
        """
        pass

    @abstractmethod
    def get_supported_data_types(self) -> list[str]:
        """
        返回该采集器支持的数据类型标签

        Returns:
            list[str]: 数据类型列表，如 ["chat_message", "document"]
        """
        pass

    def validate_config(self) -> bool:
        """
        验证配置是否完整有效

        Returns:
            bool: 配置有效返回True
        """
        return self.config.is_enabled()

    def get_name(self) -> str:
        """获取采集器名称"""
        return self.config.name