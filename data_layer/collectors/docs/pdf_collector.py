# data_layer/collectors/docs/pdf_collector.py
"""PDF文档采集器"""
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


class PDFCollector(BaseCollector):
    """PDF文档采集器

    注意: 完整PDF解析需要额外依赖 (PyPDF2/pdfplumber)
    当前版本仅提供框架，后续迭代完善
    """

    def get_supported_data_types(self) -> list[str]:
        """返回支持的数据类型"""
        return ["document", "pdf"]

    def validate_config(self) -> bool:
        """验证配置"""
        if not self.config.enabled:
            return False

        params = self.config.params
        if "file_path" not in params:
            return False

        path = Path(params["file_path"])
        return path.exists() and path.suffix.lower() == ".pdf"

    def collect(self, employee_id: str) -> RawDataBatch:
        """采集PDF文档

        当前版本: 返回文件元信息，内容解析待后续完善
        """
        records = []

        params = self.config.params

        if "file_path" in params:
            path = Path(params["file_path"])
            if path.exists() and path.suffix.lower() == ".pdf":
                records.append(
                    EmployeeDataRecord(
                        employee_id=employee_id,
                        data_type=DataType.DOCUMENT,
                        source="pdf",
                        timestamp=datetime.now(),
                        content={
                            "file_name": path.name,
                            "file_size": path.stat().st_size,
                            "text": "[PDF内容待解析]",
                            "parse_status": "pending",
                        },
                        raw_content={"original_path": str(path)},
                        metadata={"format": "pdf"},
                    )
                )

        return RawDataBatch(
            source="pdf",
            employee_id=employee_id,
            records=records,
            metadata={"collector": "pdf_collector", "note": "内容解析待完善"},
        )