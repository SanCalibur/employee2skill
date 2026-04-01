# data_layer/collectors/docs/markdown_collector.py
"""Markdown文档采集器"""
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


class MarkdownCollector(BaseCollector):
    """Markdown文档采集器"""

    def get_supported_data_types(self) -> list[str]:
        """返回支持的数据类型"""
        return ["document", "markdown"]

    def validate_config(self) -> bool:
        """验证配置"""
        if not self.config.enabled:
            return False

        params = self.config.params
        has_file = "file_path" in params and Path(params["file_path"]).exists()
        has_dir = "directory" in params and Path(params["directory"]).exists()

        return has_file or has_dir

    def collect(self, employee_id: str) -> RawDataBatch:
        """采集Markdown文档"""
        records = []

        params = self.config.params

        if "file_path" in params:
            records.extend(self._collect_single_file(params["file_path"], employee_id))

        if "directory" in params:
            records.extend(self._collect_directory(params["directory"], employee_id))

        return RawDataBatch(
            source="markdown",
            employee_id=employee_id,
            records=records,
            metadata={"collector": "markdown_collector"},
        )

    def _collect_single_file(self, file_path: str, employee_id: str) -> list[EmployeeDataRecord]:
        """采集单个文件"""
        path = Path(file_path)
        if not path.exists():
            return []

        content = path.read_text(encoding="utf-8")

        return [
            EmployeeDataRecord(
                employee_id=employee_id,
                data_type=DataType.DOCUMENT,
                source="markdown",
                timestamp=datetime.now(),
                content={
                    "text": content,
                    "file_name": path.name,
                    "title": self._extract_title(content),
                    "line_count": len(content.splitlines()),
                },
                raw_content={"original_path": str(path)},
                metadata={"format": "markdown"},
            )
        ]

    def _collect_directory(self, directory: str, employee_id: str) -> list[EmployeeDataRecord]:
        """采集目录下所有Markdown文件"""
        dir_path = Path(directory)
        records = []

        for md_file in dir_path.glob("**/*.md"):
            records.extend(self._collect_single_file(str(md_file), employee_id))

        return records

    def _extract_title(self, content: str) -> str:
        """从Markdown提取标题"""
        lines = content.splitlines()
        for line in lines:
            if line.startswith("#"):
                return line.lstrip("#").strip()
        return "Untitled"