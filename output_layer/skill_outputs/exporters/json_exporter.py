"""JSON导出器"""
import json
from pathlib import Path


class JSONExporter:
    """JSON格式导出器"""

    def export(self, data: dict, output_path: Path) -> bool:
        """导出为JSON文件"""
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False

    def export_skill(self, skill_data: dict, skill_id: str, output_dir: Path) -> Path:
        """导出单个Skill"""
        output_path = output_dir / f"{skill_id}.json"
        self.export(skill_data, output_path)
        return output_path