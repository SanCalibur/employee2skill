"""能力提取引擎"""

from typing import Dict, Any, Optional
from datetime import datetime


class CapabilityExtractorEngine:
    """能力提取引擎

    从分析结果中提取能力数据，为Skill生成器提供输入。
    """

    def __init__(self):
        """初始化能力提取引擎"""
        self.extraction_version = "1.0.0"

    def extract_capabilities(
        self,
        analysis_result: Dict[str, Any],
    ) -> Dict[str, Any]:
        """从分析结果中提取能力数据

        Args:
            analysis_result: 分析层输出的结果

        Returns:
            提取后的能力数据字典
        """
        extracted = {
            "extraction_version": self.extraction_version,
            "extraction_time": datetime.now().isoformat(),
            "capabilities": {},
        }

        # 提取核心能力
        core_caps = analysis_result.get("core_capabilities", {})
        if core_caps:
            extracted["capabilities"]["core"] = self._process_capabilities(core_caps)

        # 提取其他能力数据
        for key in ["skill_scores", "dimensions"]:
            if key in analysis_result:
                extracted["capabilities"][key] = analysis_result[key]

        return extracted

    def _process_capabilities(
        self,
        capabilities: Dict[str, Any],
    ) -> Dict[str, Any]:
        """处理能力数据"""
        processed = {}
        for name, data in capabilities.items():
            if isinstance(data, dict):
                processed[name] = {
                    "score": data.get("score", 0),
                    "level": data.get("level", "unknown"),
                    "evidence": data.get("evidence", []),
                    "metrics": data.get("metrics", {}),
                }
        return processed

    def get_capability_for_skill(
        self,
        capability_name: str,
        extracted_data: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """获取单个能力数据用于Skill生成

        Args:
            capability_name: 能力名称
            extracted_data: 提取后的能力数据

        Returns:
            能力数据字典，如果不存在返回None
        """
        capabilities = extracted_data.get("capabilities", {})
        core = capabilities.get("core", {})
        return core.get(capability_name)