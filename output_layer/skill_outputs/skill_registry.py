"""Skill注册表"""
from typing import Optional
from pathlib import Path
import json


class SkillRegistry:
    """Skill注册表，管理所有生成的Skill"""

    def __init__(self, store_path: Optional[Path] = None):
        self.store_path = store_path or Path("skill_store")
        self._skills = {}

    def register(self, skill_id: str, skill_data: dict, category: str = "general"):
        """注册一个Skill"""
        self._skills[skill_id] = {
            "id": skill_id,
            "data": skill_data,
            "category": category,
        }

    def get(self, skill_id: str) -> Optional[dict]:
        """获取Skill"""
        return self._skills.get(skill_id)

    def list_by_category(self, category: str) -> list[dict]:
        """按类别列出Skills"""
        return [s for s in self._skills.values() if s["category"] == category]

    def list_all(self) -> list[dict]:
        """列出所有Skills"""
        return list(self._skills.values())

    def save(self):
        """保存到文件"""
        self.store_path.mkdir(parents=True, exist_ok=True)
        index_path = self.store_path / "index.json"
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump(self._skills, f, ensure_ascii=False, indent=2)

    def load(self):
        """从文件加载"""
        index_path = self.store_path / "index.json"
        if index_path.exists():
            with open(index_path, "r", encoding="utf-8") as f:
                self._skills = json.load(f)