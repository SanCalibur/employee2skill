"""YAML导出器"""
import yaml
from pathlib import Path


class YAMLExporter:
    """YAML格式导出器"""

    def export(self, data: dict, output_path: Path) -> bool:
        """导出为YAML文件"""
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
            return True
        except Exception:
            return False

    def export_skill(self, skill_data: dict, skill_id: str, output_dir: Path) -> Path:
        """导出单个Skill"""
        output_path = output_dir / f"{skill_id}.yaml"
        self.export(skill_data, output_path)
        return output_path