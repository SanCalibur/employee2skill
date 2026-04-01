# data_layer/collectors/ai_chat/chatgpt_export_collector.py
"""ChatGPT导出数据采集器"""
import json
from datetime import datetime
from pathlib import Path

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.standardization.data_models import RawDataBatch
from .base_ai_chat_collector import BaseAIChatCollector


class ChatGPTExportCollector(BaseAIChatCollector):
    """
    ChatGPT导出数据采集器

    从ChatGPT导出的JSON文件中采集对话数据。

    配置参数:
        data_file: conversations.json 文件路径
    """

    def __init__(self, config: CollectorConfig):
        super().__init__(config)
        self.data_file = Path(config.params.get("data_file", ""))

    def collect(self, employee_id: str) -> RawDataBatch:
        """从ChatGPT导出文件采集对话数据"""
        records = []

        if not self.data_file.exists():
            return RawDataBatch(
                source="chatgpt_export",
                employee_id=employee_id,
                records=[],
                metadata={"error": f"数据文件不存在: {self.data_file}"},
            )

        with open(self.data_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # ChatGPT导出格式: 数组，每个元素是一个对话
        for conv in data:
            conv_id = conv.get("id", self._generate_conversation_id())
            title = conv.get("title", "")
            create_time = datetime.fromtimestamp(conv.get("create_time", 0))

            messages = []
            for msg in conv.get("mapping", {}).values():
                message = msg.get("message", {})
                if message:
                    role = message.get("author", {}).get("role", "unknown")
                    content_parts = message.get("content", {}).get("parts", [])
                    text = " ".join(str(p) for p in content_parts if p)

                    if text:
                        messages.append({
                            "role": role,
                            "text": text,
                        })

            if messages:
                record = self._create_conversation_record(
                    employee_id=employee_id,
                    timestamp=create_time,
                    conversation_id=conv_id,
                    messages=messages,
                    source="chatgpt_export",
                    title=title,
                )
                records.append(record)

        return RawDataBatch(
            source="chatgpt_export",
            employee_id=employee_id,
            records=records,
            metadata={"data_file": str(self.data_file)},
        )

    def validate_config(self) -> bool:
        """验证配置"""
        if not super().validate_config():
            return False
        return self.data_file.exists()