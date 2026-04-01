# tests/test_data_layer/test_standardizer.py
"""测试数据标准化器"""
import pytest
from datetime import datetime

from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType
from data_layer.standardization.standardizer import DataStandardizer


def test_standardizer_process_batch():
    """测试批次数据处理"""
    standardizer = DataStandardizer()

    batch = RawDataBatch(
        source="feishu",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime(2026, 4, 1, 10, 0, 0),
                content={"text": "你好"},
                metadata={},
            ),
        ],
        metadata={},
    )

    result = standardizer.process_batch(batch)

    assert result.employee_id == "emp001"
    assert len(result.records) == 1


def test_standardizer_normalize_timestamp():
    """测试时间戳标准化"""
    standardizer = DataStandardizer()

    # ISO格式字符串转datetime
    ts = standardizer.normalize_timestamp("2026-04-01T10:00:00Z")
    assert ts.year == 2026
    assert ts.month == 4
    assert ts.day == 1

    # datetime直接返回
    original = datetime(2026, 4, 1, 12, 0, 0)
    ts = standardizer.normalize_timestamp(original)
    assert ts == original


def test_standardizer_normalize_text():
    """测试文本标准化"""
    standardizer = DataStandardizer()

    # 清理空白字符
    text = standardizer.normalize_text("  多余空格  \n\n换行  ")
    assert text == "多余空格\n换行"

    # None返回空字符串
    text = standardizer.normalize_text(None)
    assert text == ""


def test_standardizer_merge_batches():
    """测试批次合并"""
    standardizer = DataStandardizer()

    batch1 = RawDataBatch(
        source="feishu",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime(2026, 4, 1, 10, 0, 0),
                content={"text": "消息1"},
                metadata={},
            ),
        ],
        metadata={"source": "feishu"},
    )

    batch2 = RawDataBatch(
        source="email",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.EMAIL,
                source="email",
                timestamp=datetime(2026, 4, 1, 11, 0, 0),
                content={"subject": "邮件1"},
                metadata={},
            ),
        ],
        metadata={"source": "email"},
    )

    merged = standardizer.merge_batches([batch1, batch2])

    assert merged.employee_id == "emp001"
    assert len(merged.records) == 2
    assert merged.metadata["sources"] == ["feishu", "email"]


def test_standardizer_filter_by_type():
    """测试按类型过滤"""
    standardizer = DataStandardizer()

    batch = RawDataBatch(
        source="mixed",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.DOCUMENT,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.EMAIL,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            ),
        ],
        metadata={},
    )

    filtered = standardizer.filter_by_type(batch, [DataType.CHAT_MESSAGE, DataType.EMAIL])

    assert len(filtered.records) == 2
    assert all(r.data_type in [DataType.CHAT_MESSAGE, DataType.EMAIL] for r in filtered.records)