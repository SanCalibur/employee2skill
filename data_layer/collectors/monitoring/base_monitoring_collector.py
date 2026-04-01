# data_layer/collectors/monitoring/base_monitoring_collector.py
"""监控软件采集器基类"""
from abc import abstractmethod
from datetime import datetime
from typing import Any

from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


class BaseMonitoringCollector(BaseCollector):
    """
    员工监控软件采集器基类

    支持从各种监控软件（Teramind, ActivTrak, 内部平台等）采集数据。
    """

    @abstractmethod
    def collect(self, employee_id: str) -> RawDataBatch:
        """执行采集"""
        pass

    def get_supported_data_types(self) -> list[str]:
        """返回支持的数据类型"""
        return ["app_usage", "operation_log"]

    def _create_app_usage_record(
        self,
        employee_id: str,
        timestamp: datetime,
        app_name: str,
        window_title: str,
        duration_seconds: int,
        source: str,
    ) -> EmployeeDataRecord:
        """创建应用使用记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.APP_USAGE,
            source=source,
            timestamp=timestamp,
            content={
                "app_name": app_name,
                "window_title": window_title,
                "duration_seconds": duration_seconds,
            },
            metadata={},
        )

    def _create_operation_record(
        self,
        employee_id: str,
        timestamp: datetime,
        operation_type: str,
        details: dict[str, Any],
        source: str,
    ) -> EmployeeDataRecord:
        """创建操作日志记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.OPERATION_LOG,
            source=source,
            timestamp=timestamp,
            content={
                "operation_type": operation_type,
                "details": details,
            },
            metadata={},
        )