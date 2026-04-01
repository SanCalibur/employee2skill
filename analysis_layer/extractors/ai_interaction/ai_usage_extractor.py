"""AI使用能力提取器"""
from typing import Any

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class AIUsageExtractor(BaseAnalyzer):
    """AI工具使用能力提取器"""

    def get_supported_dimensions(self) -> list[str]:
        return ["ai_collaboration"]

    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析AI协作能力"""
        # 筛选AI对话记录
        ai_records = [
            r for r in batch.records
            if r.data_type in [DataType.AI_PROMPT, DataType.AI_RESPONSE, DataType.AI_CONVERSATION]
        ]

        if not ai_records:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                core_capabilities={"ai_collaboration": self._empty_result()},
                confidence=0.0,
            )

        # 统计AI使用情况
        conversation_count = len([
            r for r in ai_records
            if r.data_type == DataType.AI_CONVERSATION
        ])
        prompt_count = len([
            r for r in ai_records
            if r.data_type == DataType.AI_PROMPT
        ])

        # 分析对话内容
        total_messages = 0
        total_prompt_length = 0

        for record in ai_records:
            if record.data_type == DataType.AI_CONVERSATION:
                messages = record.content.get("messages", [])
                total_messages += len(messages)
                for msg in messages:
                    if msg.get("role") == "user":
                        total_prompt_length += len(msg.get("text", ""))

        # 计算评分
        score = self._calculate_score(conversation_count, total_messages, total_prompt_length)

        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "conversation_count": conversation_count,
                "total_messages": total_messages,
                "avg_prompt_length": total_prompt_length / max(prompt_count, 1),
            },
            "evidence": [
                f"AI对话数: {conversation_count}",
                f"总消息数: {total_messages}",
            ],
        }

        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            core_capabilities={"ai_collaboration": result},
            confidence=min(1.0, conversation_count / 10),
        )

    def _empty_result(self) -> dict:
        return {
            "score": 0,
            "level": "unknown",
            "metrics": {},
            "evidence": ["无AI对话数据"],
        }

    def _calculate_score(self, conv_count: int, msg_count: int, prompt_length: int) -> int:
        """计算AI协作能力评分"""
        # 对话数量贡献
        conv_score = min(30, conv_count * 3)
        # 消息数量贡献
        msg_score = min(30, msg_count)
        # 提示词质量（长度适中为佳）
        length_score = min(20, prompt_length / 100)

        return int(min(100, conv_score + msg_score + length_score + 20))

    def _get_level(self, score: int) -> str:
        if score >= 85:
            return "excellent"
        elif score >= 70:
            return "good"
        elif score >= 50:
            return "acceptable"
        else:
            return "weak"