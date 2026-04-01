# data_layer/collectors/ai_chat/claude_export_collector.py
"""Claude导出数据采集器"""
import json
from datetime import datetime
from pathlib import Path

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.standardization.data_models import RawDataBatch
from .base_ai_chat_collector import BaseAIChatCollector


class ClaudeExportCollector(BaseAIChatCollector):
    """
    Claude导出数据采集器

    从Claude导出的JSON文件中采集对话数据。

    配置参数:
        data_file: conversations.json 文件路径
    """

    def __init__(self, config: CollectorConfig):
        super().__init__(config)
        self.data_file = Path(config.params.get("data_file", ""))

    def collect(self, employee_id: str) -> RawDataBatch:
        """从Claude导出文件采集对话数据"""
        records = []

        if not self.data_file.exists():
            return RawDataBatch(
                source="claude_export",
                employee_id=employee_id,
                records=[],
                metadata={"error": f"数据文件不存在: {self.data_file}"},
            )

        with open(self.data_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Claude导出格式: 数组，每个元素是一个对话
        for conv in data:
            conv_id = conv.get("uuid", self._generate_conversation_id())
            name = conv.get("name", "")
            created_at = conv.get("created_at", "")

            # 解析时间
            try:
                if created_at:
                    timestamp = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                else:
                    timestamp = datetime.now()
            except ValueError:
                timestamp = datetime.now()

            # 解析消息
            messages = []
            chat_messages = conv.get("chat_messages", [])
            for msg in chat_messages:
                sender = msg.get("sender", "unknown")
                text = msg.get("text", "")
                if text:
                    messages.append({
                        "role": "user" if sender == "human" else "assistant",
                        "text": text,
                    })

            if messages:
                record = self._create_conversation_record(
                    employee_id=employee_id,
                    timestamp=timestamp,
                    conversation_id=conv_id,
                    messages=messages,
                    source="claude_export",
                    title=name,
                )
                records.append(record)

        return RawDataBatch(
            source="claude_export",
            employee_id=employee_id,
            records=records,
            metadata={"data_file": str(self.data_file)},
        )

    def validate_config(self) -> bool:
        """验证配置"""
        if not super().validate_config():
            return False
        return self.data_file.exists()