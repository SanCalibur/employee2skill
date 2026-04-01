# data_layer/standardization/standardizer.py
"""数据标准化处理器"""
from datetime import datetime
from typing import Optional, Union
from dateutil.parser import parse as parse_datetime

from data_layer.standardization.data_models import (
    RawDataBatch,
    EmployeeDataRecord,
    DataType,
)


class DataStandardizer:
    """数据标准化处理器

    负责将不同来源的数据转换为统一格式
    """

    def process_batch(self, batch: RawDataBatch) -> RawDataBatch:
        """处理整个批次数据"""
        processed_records = []

        for record in batch.records:
            processed_record = self._process_record(record)
            if processed_record:
                processed_records.append(processed_record)

        return RawDataBatch(
            source=batch.source,
            employee_id=batch.employee_id,
            records=processed_records,
            metadata={**batch.metadata, "processed": True},
        )

    def _process_record(self, record: EmployeeDataRecord) -> Optional[EmployeeDataRecord]:
        """处理单条记录"""
        # 标准化时间戳
        if "timestamp_str" in record.content:
            record.timestamp = self.normalize_timestamp(record.content["timestamp_str"])

        # 标准化文本内容
        if "text" in record.content:
            record.content["text"] = self.normalize_text(record.content["text"])

        return record

    def normalize_timestamp(self, ts: Union[str, datetime, None]) -> datetime:
        """标准化时间戳"""
        if ts is None:
            return datetime.now()

        if isinstance(ts, datetime):
            return ts

        if isinstance(ts, str):
            try:
                return parse_datetime(ts)
            except Exception:
                return datetime.now()

        return datetime.now()

    def normalize_text(self, text: Optional[str]) -> str:
        """标准化文本"""
        if text is None:
            return ""

        # 去除首尾多余空白
        text = text.strip()

        # 合并多余空白（保留单个换行）
        import re
        text = re.sub(r'[ \t]+', ' ', text)  # 多个空格/制表符变单个
        text = re.sub(r'[ \t]*\n+[ \t]*', '\n', text)  # 移除换行周围的空格，合并多个换行

        return text

    def merge_batches(self, batches: list[RawDataBatch]) -> RawDataBatch:
        """合并多个批次"""
        if not batches:
            return RawDataBatch(
                source="empty",
                employee_id="unknown",
                records=[],
                metadata={},
            )

        all_records = []
        sources = []

        for batch in batches:
            all_records.extend(batch.records)
            sources.append(batch.source)

        # 按时间排序
        all_records.sort(key=lambda r: r.timestamp)

        return RawDataBatch(
            source="merged",
            employee_id=batches[0].employee_id,
            records=all_records,
            metadata={"sources": sources, "merged_at": datetime.now().isoformat()},
        )

    def filter_by_type(
        self,
        batch: RawDataBatch,
        types: list[DataType]
    ) -> RawDataBatch:
        """按数据类型过滤"""
        filtered_records = [
            r for r in batch.records
            if r.data_type in types
        ]

        return RawDataBatch(
            source=batch.source,
            employee_id=batch.employee_id,
            records=filtered_records,
            metadata={**batch.metadata, "filtered_types": [t.value for t in types]},
        )