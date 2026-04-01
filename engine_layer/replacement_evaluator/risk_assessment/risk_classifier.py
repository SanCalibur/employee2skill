"""风险分类器 - 对员工可替代性风险进行分类"""


class RiskClassifier:
    """风险分类器

    根据可替代率评估结果进行风险等级分类。
    """

    # 风险等级阈值
    RISK_THRESHOLDS = {
        "irreplaceable": 20,    # 可替代率 < 20%：不可替代
        "low_risk": 40,         # 可替代率 20-40%：低风险
        "medium_risk": 60,      # 可替代率 40-60%：中风险
        "high_risk": 80,        # 可替代率 60-80%：高风险
        "easy_replace": 100,    # 可替代率 >= 80%：易于替代
    }

    # 风险等级描述
    RISK_DESCRIPTIONS = {
        "irreplaceable": "员工具有独特能力，极难被替代",
        "low_risk": "员工具有较强专业能力，替代成本较高",
        "medium_risk": "员工能力适中，存在一定替代风险",
        "high_risk": "员工能力一般，替代成本较低",
        "easy_replace": "员工能力可轻易被替代，需关注提升",
    }

    # 风险等级优先级建议
    RISK_RECOMMENDATIONS = {
        "irreplaceable": [
            "建议制定保留计划",
            "识别关键知识传承需求",
            "考虑继任者培养",
        ],
        "low_risk": [
            "持续关注职业发展",
            "激励关键能力提升",
            "建立知识文档化机制",
        ],
        "medium_risk": [
            "制定能力提升计划",
            "识别差异化能力方向",
            "加强专业培训",
        ],
        "high_risk": [
            "紧急制定能力提升计划",
            "识别能力短板并针对性培训",
            "考虑岗位适配性评估",
        ],
        "easy_replace": [
            "重新评估岗位匹配度",
            "制定转岗或能力提升计划",
            "关注员工发展意愿",
        ],
    }

    def classify(self, replacement_rate: int) -> str:
        """根据可替代率分类风险等级

        Args:
            replacement_rate: 可替代率 (0-100)

        Returns:
            风险等级字符串
        """
        if replacement_rate < self.RISK_THRESHOLDS["irreplaceable"]:
            return "irreplaceable"
        elif replacement_rate < self.RISK_THRESHOLDS["low_risk"]:
            return "low_risk"
        elif replacement_rate < self.RISK_THRESHOLDS["medium_risk"]:
            return "medium_risk"
        elif replacement_rate < self.RISK_THRESHOLDS["high_risk"]:
            return "high_risk"
        else:
            return "easy_replace"

    def get_description(self, risk_level: str) -> str:
        """获取风险等级描述

        Args:
            risk_level: 风险等级

        Returns:
            风险描述字符串
        """
        return self.RISK_DESCRIPTIONS.get(risk_level, "未知风险等级")

    def get_recommendations(self, risk_level: str) -> list:
        """获取风险等级对应的建议

        Args:
            risk_level: 风险等级

        Returns:
            建议列表
        """
        return self.RISK_RECOMMENDATIONS.get(risk_level, [])

    def assess_risk_factors(self, dimension_scores: dict, overall_score: int) -> dict:
        """评估风险因素

        Args:
            dimension_scores: 各维度分数
            overall_score: 综合分数

        Returns:
            风险因素字典
        """
        risk_factors = {}

        # 识别低分维度
        low_score_dims = []
        for dim, score in dimension_scores.items():
            if score < 50:
                low_score_dims.append(dim)

        if low_score_dims:
            risk_factors["low_score_dimensions"] = low_score_dims

        # 识别高分维度（优势）
        high_score_dims = []
        for dim, score in dimension_scores.items():
            if score >= 80:
                high_score_dims.append(dim)

        if high_score_dims:
            risk_factors["high_score_dimensions"] = high_score_dims

        # 综合评估
        if overall_score < 40:
            risk_factors["overall_concern"] = "综合能力分数较低，需重点关注"
        elif overall_score >= 80:
            risk_factors["overall_strength"] = "综合能力优秀，是核心人才"

        return risk_factors