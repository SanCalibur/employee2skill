# analysis_layer/analyzer_hub.py
"""分析调度器"""
from pathlib import Path
from typing import Optional
import yaml

from data_layer.standardization.data_models import RawDataBatch
from .base_analyzer import AnalysisResult


class AnalyzerHub:
    """协调多个分析器，按数据类型和职业配置分派"""

    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path("config/profession_configs")
        self._profession_configs = {}
        self._analyzers = {}

    def load_profession_config(self, profession_type: str) -> dict:
        """加载职业配置"""
        if profession_type in self._profession_configs:
            return self._profession_configs[profession_type]

        config_path = self.config_dir / f"{profession_type}.yaml"
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
            self._profession_configs[profession_type] = config
            return config

        # 返回通用配置
        return self._profession_configs.get("general", {})

    def analyze_employee(self, batch: RawDataBatch, profession_type: str = "general") -> AnalysisResult:
        """分析员工数据"""
        config = self.load_profession_config(profession_type)

        result = AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            metadata={"source_count": batch.count(), "sources": [batch.source]}
        )

        return result