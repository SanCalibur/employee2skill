# data_layer/collectors/ai_chat/base_ai_chat_collector.py
"""AI对话采集器基类"""
import uuid
from abc import abstractmethod
from datetime import datetime
from typing import Any

from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


class BaseAIChatCollector(BaseCollector):
    """
    AI对话记录采集器基类

    支持从各种AI平台（ChatGPT, Claude, 内部AI等）采集对话数据。
    """

    @abstractmethod
    def collect(self, employee_id: str) -> RawDataBatch:
        """执行采集"""
        pass

    def get_supported_data_types(self) -> list[str]:
        """返回支持的数据类型"""
        return ["ai_prompt", "ai_response", "ai_conversation"]

    def _create_prompt_record(
        self,
        employee_id: str,
        timestamp: datetime,
        prompt_text: str,
        conversation_id: str,
        source: str,
    ) -> EmployeeDataRecord:
        """创建AI提示记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.AI_PROMPT,
            source=source,
            timestamp=timestamp,
            content={
                "prompt_text": prompt_text,
                "conversation_id": conversation_id,
            },
            metadata={},
        )

    def _create_response_record(
        self,
        employee_id: str,
        timestamp: datetime,
        response_text: str,
        conversation_id: str,
        source: str,
        model: str = "unknown",
    ) -> EmployeeDataRecord:
        """创建AI响应记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.AI_RESPONSE,
            source=source,
            timestamp=timestamp,
            content={
                "response_text": response_text,
                "conversation_id": conversation_id,
                "model": model,
            },
            metadata={},
        )

    def _create_conversation_record(
        self,
        employee_id: str,
        timestamp: datetime,
        conversation_id: str,
        messages: list[dict[str, str]],
        source: str,
        title: str = "",
    ) -> EmployeeDataRecord:
        """创建完整对话记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.AI_CONVERSATION,
            source=source,
            timestamp=timestamp,
            content={
                "conversation_id": conversation_id,
                "title": title,
                "messages": messages,
            },
            metadata={},
        )

    def _generate_conversation_id(self) -> str:
        """生成唯一对话ID"""
        return str(uuid.uuid4())