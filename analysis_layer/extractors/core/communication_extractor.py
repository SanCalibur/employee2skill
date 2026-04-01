# analysis_layer/extractors/core/communication_extractor.py
"""沟通能力提取器"""
from typing import Any
import re

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class CommunicationExtractor(BaseAnalyzer):
    """沟通表达能力提取器"""

    def get_supported_dimensions(self) -> list[str]:
        return ["communication"]

    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析沟通能力"""
        messages = [r for r in batch.records if r.data_type == DataType.CHAT_MESSAGE]

        if not messages:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                core_capabilities={"communication": self._empty_result()},
                confidence=0.0,
            )

        # 提取沟通特征
        total_messages = len(messages)
        total_length = sum(len(r.content.get("text", "")) for r in messages)
        avg_length = total_length / total_messages if total_messages > 0 else 0

        # 分析回复时间
        timestamps = sorted([r.timestamp for r in messages])

        # 计算沟通评分
        score = self._calculate_score(total_messages, avg_length)

        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "message_count": total_messages,
                "avg_message_length": round(avg_length, 1),
                "total_characters": total_length,
            },
            "evidence": [
                f"共{total_messages}条消息",
                f"平均消息长度{round(avg_length, 1)}字符",
            ],
        }

        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            core_capabilities={"communication": result},
            confidence=min(1.0, total_messages / 100),  # 100条消息达到100%置信度
        )

    def _empty_result(self) -> dict:
        return {
            "score": 0,
            "level": "unknown",
            "metrics": {},
            "evidence": ["数据不足"],
        }

    def _calculate_score(self, message_count: int, avg_length: float) -> int:
        """计算沟通评分"""
        # 基于消息量和平均长度计算
        base = min(50, message_count / 2)  # 消息量贡献
        length_score = min(30, avg_length / 5)  # 平均长度贡献
        return int(min(100, base + length_score + 20))

    def _get_level(self, score: int) -> str:
        if score >= 85:
            return "excellent"
        elif score >= 70:
            return "good"
        elif score >= 50:
            return "acceptable"
        else:
            return "weak"