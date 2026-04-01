"""统一数据模型定义"""
from enum import Enum
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field


class DataType(Enum):
    """统一的数据类型分类"""
    # 沟通类
    CHAT_MESSAGE = "chat_message"
    EMAIL = "email"

    # 文档类
    DOCUMENT = "document"
    WIKI_PAGE = "wiki_page"

    # 监控类
    APP_USAGE = "app_usage"
    OPERATION_LOG = "operation_log"
    WORKFLOW_TRACE = "workflow_trace"

    # AI交互类
    AI_PROMPT = "ai_prompt"
    AI_RESPONSE = "ai_response"
    AI_CONVERSATION = "ai_conversation"

    # 行为类
    CODE_COMMIT = "code_commit"
    TASK_RECORD = "task_record"


class EmployeeDataRecord(BaseModel):
    """员工数据记录的标准格式"""
    employee_id: str = Field(..., description="员工唯一标识")
    data_type: DataType = Field(..., description="数据类型")
    source: str = Field(..., description="数据来源标识")
    timestamp: datetime = Field(..., description="数据时间戳")
    content: dict[str, Any] = Field(default_factory=dict, description="标准化后的内容")
    raw_content: Optional[dict[str, Any]] = Field(default=None, description="原始内容（用于追溯）")
    metadata: dict[str, Any] = Field(default_factory=dict, description="元数据")


class RawDataBatch(BaseModel):
    """原始数据批次容器"""
    source: str = Field(..., description="数据来源")
    employee_id: str = Field(..., description="员工ID")
    records: list[EmployeeDataRecord] = Field(default_factory=list, description="数据记录列表")
    metadata: dict[str, Any] = Field(default_factory=dict, description="批次元数据")

    def is_empty(self) -> bool:
        """检查批次是否为空"""
        return len(self.records) == 0

    def count(self) -> int:
        """返回记录数量"""
        return len(self.records)