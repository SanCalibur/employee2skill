# data_layer/collectors/monitoring/internal_platform_collector.py
"""内部监控平台采集器"""
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.standardization.data_models import RawDataBatch
from .base_monitoring_collector import BaseMonitoringCollector


class InternalPlatformCollector(BaseMonitoringCollector):
    """
    内部监控平台数据采集器

    从内部监控平台导出的JSON文件中采集数据。

    配置参数:
        data_file: JSON数据文件路径
    """

    def __init__(self, config: CollectorConfig):
        super().__init__(config)
        self.data_file = Path(config.params.get("data_file", ""))

    def collect(self, employee_id: str) -> RawDataBatch:
        """从JSON文件采集监控数据"""
        records = []

        if not self.data_file.exists():
            return RawDataBatch(
                source="internal_platform",
                employee_id=employee_id,
                records=[],
                metadata={"error": f"数据文件不存在: {self.data_file}"},
            )

        with open(self.data_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 解析数据
        for item in data.get("app_usage", []):
            if item.get("employee_id") == employee_id:
                record = self._create_app_usage_record(
                    employee_id=employee_id,
                    timestamp=datetime.fromisoformat(item["timestamp"]),
                    app_name=item.get("app_name", "unknown"),
                    window_title=item.get("window_title", ""),
                    duration_seconds=item.get("duration_seconds", 0),
                    source="internal_platform",
                )
                records.append(record)

        for item in data.get("operation_logs", []):
            if item.get("employee_id") == employee_id:
                record = self._create_operation_record(
                    employee_id=employee_id,
                    timestamp=datetime.fromisoformat(item["timestamp"]),
                    operation_type=item.get("operation_type", "unknown"),
                    details=item.get("details", {}),
                    source="internal_platform",
                )
                records.append(record)

        return RawDataBatch(
            source="internal_platform",
            employee_id=employee_id,
            records=records,
            metadata={"data_file": str(self.data_file)},
        )

    def validate_config(self) -> bool:
        """验证配置"""
        if not super().validate_config():
            return False
        return self.data_file.exists()