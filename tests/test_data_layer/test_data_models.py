"""测试统一数据模型"""
import pytest
from datetime import datetime
from data_layer.standardization.data_models import (
    DataType,
    EmployeeDataRecord,
    RawDataBatch,
)


def test_data_type_enum():
    """测试DataType枚举完整性"""
    # 沟通类
    assert DataType.CHAT_MESSAGE.value == "chat_message"
    assert DataType.EMAIL.value == "email"

    # 文档类
    assert DataType.DOCUMENT.value == "document"
    assert DataType.WIKI_PAGE.value == "wiki_page"

    # 监控类
    assert DataType.APP_USAGE.value == "app_usage"
    assert DataType.OPERATION_LOG.value == "operation_log"
    assert DataType.WORKFLOW_TRACE.value == "workflow_trace"

    # AI交互类
    assert DataType.AI_PROMPT.value == "ai_prompt"
    assert DataType.AI_RESPONSE.value == "ai_response"
    assert DataType.AI_CONVERSATION.value == "ai_conversation"

    # 行为类
    assert DataType.CODE_COMMIT.value == "code_commit"
    assert DataType.TASK_RECORD.value == "task_record"


def test_employee_data_record_creation():
    """测试EmployeeDataRecord创建"""
    record = EmployeeDataRecord(
        employee_id="emp001",
        data_type=DataType.CHAT_MESSAGE,
        source="feishu",
        timestamp=datetime(2026, 4, 1, 10, 0, 0),
        content={"text": "你好", "sender": "emp001"},
        raw_content={"original": "data"},
        metadata={"confidence": 0.95},
    )

    assert record.employee_id == "emp001"
    assert record.data_type == DataType.CHAT_MESSAGE
    assert record.source == "feishu"
    assert record.content["text"] == "你好"


def test_employee_data_record_optional_raw_content():
    """测试raw_content可选"""
    record = EmployeeDataRecord(
        employee_id="emp002",
        data_type=DataType.DOCUMENT,
        source="pdf_upload",
        timestamp=datetime(2026, 4, 1, 11, 0, 0),
        content={"title": "技术文档", "pages": 10},
        metadata={},
    )

    assert record.raw_content is None


def test_raw_data_batch():
    """测试RawDataBatch批量数据容器"""
    batch = RawDataBatch(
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
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime(2026, 4, 1, 10, 5, 0),
                content={"text": "消息2"},
                metadata={},
            ),
        ],
        metadata={"total_count": 2, "period": "2026-03"},
    )

    assert batch.source == "feishu"
    assert len(batch.records) == 2
    assert batch.metadata["total_count"] == 2


def test_raw_data_batch_empty():
    """测试空批次"""
    batch = RawDataBatch(
        source="test",
        employee_id="emp003",
        records=[],
        metadata={"empty": True},
    )

    assert len(batch.records) == 0