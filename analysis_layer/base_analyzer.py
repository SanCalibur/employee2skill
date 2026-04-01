# analysis_layer/base_analyzer.py
"""分析器基类定义"""
from abc import ABC, abstractmethod
from typing import Any
from pydantic import BaseModel

from data_layer.standardization.data_models import RawDataBatch


class AnalysisResult(BaseModel):
    """分析结果标准格式"""
    employee_id: str
    profession_type: str = "general"
    core_capabilities: dict[str, Any] = {}
    specific_capabilities: dict[str, Any] = {}
    behavior_patterns: dict[str, Any] = {}
    ai_collaboration: dict[str, Any] = {}
    confidence: float = 0.0
    metadata: dict[str, Any] = {}


class BaseAnalyzer(ABC):
    """分析器基类"""

    @abstractmethod
    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """执行分析"""
        pass

    @abstractmethod
    def get_supported_dimensions(self) -> list[str]:
        """返回支持的分析维度"""
        pass