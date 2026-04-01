"""多维评分器 - 支持细粒度能力评分"""


class MultiDimScorer:
    """多维度评分器

    用于计算各能力维度的细分分数，支持加权聚合。
    """

    def __init__(self, weights: dict | None = None):
        """初始化评分器

        Args:
            weights: 维度权重字典，如 {"communication": 0.3, "efficiency": 0.2}
        """
        self.weights = weights or {}

    def calculate_weighted_score(self, scores: dict) -> float:
        """计算加权分数

        Args:
            scores: 维度分数字典，如 {"communication": 80, "efficiency": 70}

        Returns:
            加权平均分数
        """
        if not scores:
            return 50.0

        if not self.weights:
            return sum(scores.values()) / len(scores)

        weighted_sum = 0.0
        total_weight = 0.0

        for dim, score in scores.items():
            weight = self.weights.get(dim, 0.1)
            weighted_sum += score * weight
            total_weight += weight

        return weighted_sum / total_weight if total_weight > 0 else 50.0

    def normalize_score(self, score: float, min_val: float = 0, max_val: float = 100) -> int:
        """归一化分数到 0-100 范围

        Args:
            score: 原始分数
            min_val: 最小值
            max_val: 最大值

        Returns:
            归一化后的整数分数
        """
        normalized = (score - min_val) / (max_val - min_val) * 100
        return max(0, min(100, int(normalized)))

    def get_dimension_rating(self, score: int) -> str:
        """获取维度评级

        Args:
            score: 分数 (0-100)

        Returns:
            评级字符串
        """
        if score >= 90:
            return "excellent"
        elif score >= 75:
            return "good"
        elif score >= 60:
            return "average"
        elif score >= 40:
            return "below_average"
        else:
            return "poor"