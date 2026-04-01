"""
兼容桥接器

将原有 colleague-skill 数据格式转换为新系统格式
"""
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Optional
import hashlib


class LegacyBridge:
    """原有colleague-skill数据转换桥接"""

    def infer_profession(self, role: str) -> str:
        """从原有role推断职业类型"""
        if not role:
            return "general"

        role_lower = role.lower()

        # 技术类
        tech_keywords = ["工程师", "开发", "后端", "前端", "算法", "架构", "运维", "测试", "qa", "devops"]
        if any(kw in role_lower for kw in tech_keywords):
            return "software_engineer"

        # 客服类
        cs_keywords = ["客服", "支持", "售后", "客户服务", "客服专员"]
        if any(kw in role_lower for kw in cs_keywords):
            return "customer_service"

        # 文职类
        admin_keywords = ["行政", "文职", "助理", "秘书", "前台", "办公室"]
        if any(kw in role_lower for kw in admin_keywords):
            return "office_admin"

        # 产品类
        pm_keywords = ["产品", "pm", "产品经理"]
        if any(kw in role_lower for kw in pm_keywords):
            return "product_manager"

        # 运营市场类
        mkt_keywords = ["运营", "市场", "营销", "推广", "品牌"]
        if any(kw in role_lower for kw in mkt_keywords):
            return "marketing"

        # 销售类
        sales_keywords = ["销售", "业务", "商务", "bd"]
        if any(kw in role_lower for kw in sales_keywords):
            return "sales"

        # 财务类
        fin_keywords = ["财务", "会计", "出纳", "审计"]
        if any(kw in role_lower for kw in fin_keywords):
            return "finance"

        # HR类
        hr_keywords = ["人力", "hr", "招聘", "人事"]
        if any(kw in role_lower for kw in hr_keywords):
            return "hr"

        return "general"

    def generate_employee_id(self, slug: str) -> str:
        """从slug生成员工ID"""
        hash_part = hashlib.md5(slug.encode()).hexdigest()[:8]
        return f"emp_{slug}_{hash_part}"

    def migrate_colleague_meta(self, meta_path: Path) -> dict:
        """转换原有meta.json"""
        old_meta = json.loads(meta_path.read_text(encoding="utf-8"))

        profile = old_meta.get("profile", {})

        return {
            "name": old_meta.get("name", ""),
            "slug": old_meta.get("slug", ""),
            "employee_id": self.generate_employee_id(old_meta.get("slug", "unknown")),
            "profession_type": self.infer_profession(profile.get("role", "")),
            "company": profile.get("company"),
            "level": profile.get("level"),
            "role": profile.get("role"),
            "gender": profile.get("gender"),
            "mbti": profile.get("mbti"),
            "tags": old_meta.get("tags", {}),
            "impression": old_meta.get("impression", ""),
            "source": "legacy_migration",
            "migrated_at": datetime.now().isoformat(),
        }

    def parse_work_md(self, content: str) -> dict:
        """解析work.md内容"""
        capabilities = {
            "responsibility": {"systems": [], "documents": [], "boundary": ""},
            "tech_stack": {"languages": [], "frameworks": [], "databases": []},
            "workflow": {},
            "code_review_focus": [],
            "knowledge": [],
        }

        # 提取职责范围 - 支持没有后续##的情况，处理可能的缩进
        responsibility_match = re.search(
            r'## 职责范围\s*(.*?)(?=\n\s*##|\Z)',
            content,
            re.DOTALL
        )
        if responsibility_match:
            resp_text = responsibility_match.group(1).strip()
            # 支持有冒号和无冒号的格式
            systems_match = re.search(r'负责[：:]?\s*(.+)', resp_text)
            if systems_match:
                # 支持中文顿号和英文逗号分隔
                systems_text = systems_match.group(1)
                systems = re.split(r'[、,，]', systems_text)
                systems = [s.strip() for s in systems if s.strip()]
                capabilities["responsibility"]["systems"] = systems

        # 提取技术栈 - 支持没有后续##的情况，处理可能的缩进
        tech_match = re.search(
            r'## 技术栈\s*(.*?)(?=\n\s*##|\Z)',
            content,
            re.DOTALL
        )
        if tech_match:
            tech_text = tech_match.group(1).strip()
            # 支持中文顿号和英文逗号分隔
            techs = re.split(r'[、,，]', tech_text)
            techs = [t.strip() for t in techs if t.strip()]

            lang_keywords = ["go", "python", "java", "javascript", "typescript", "c++", "rust"]
            db_keywords = ["mysql", "redis", "postgresql", "mongodb", "elasticsearch"]

            for tech in techs:
                tech_lower = tech.lower()
                if any(kw in tech_lower for kw in lang_keywords):
                    capabilities["tech_stack"]["languages"].append(tech)
                elif any(kw in tech_lower for kw in db_keywords):
                    capabilities["tech_stack"]["databases"].append(tech)
                else:
                    capabilities["tech_stack"]["frameworks"].append(tech)

        # 提取Code Review重点 - 支持没有后续##的情况，处理可能的缩进
        cr_match = re.search(
            r'## Code Review 重点\s*(.*?)(?=\n\s*##|\Z)',
            content,
            re.DOTALL
        )
        if cr_match:
            cr_text = cr_match.group(1)
            items = re.findall(r'[-\*]\s*(.+)', cr_text)
            capabilities["code_review_focus"] = items

        return {"capabilities": capabilities}

    def parse_persona_md(self, content: str) -> dict:
        """解析persona.md内容"""
        persona = {
            "hard_rules": [],
            "expression": {"catchphrases": [], "formality_level": 3},
            "decision": {},
            "interpersonal": {},
        }

        # 提取硬覆盖层
        layer0_match = re.search(
            r'## Layer 0.*?硬覆盖层\s*(.*?)\s*##',
            content,
            re.DOTALL
        )
        if layer0_match:
            rules = layer0_match.group(1).strip()
            if rules:
                persona["hard_rules"].append(rules)

        # 提取口头禅 - 支持中文顿号和英文逗号分隔
        catchphrase_match = re.search(
            r'口头禅[：:]\s*(.+)',
            content
        )
        if catchphrase_match:
            phrases = catchphrase_match.group(1)
            # 支持中文顿号、英文逗号和中文逗号分隔
            persona["expression"]["catchphrases"] = [
                p.strip() for p in re.split(r'[、,，]', phrases) if p.strip()
            ]

        return persona

    def migrate_colleague_directory(
        self,
        colleague_dir: Path,
        output_dir: Path
    ) -> dict:
        """完整迁移一个colleague目录"""
        if not colleague_dir.exists():
            raise ValueError(f"目录不存在: {colleague_dir}")

        meta_path = colleague_dir / "meta.json"
        work_path = colleague_dir / "work.md"
        persona_path = colleague_dir / "persona.md"

        # 转换meta
        employee_meta = self.migrate_colleague_meta(meta_path)
        employee_id = employee_meta["employee_id"]

        # 创建输出目录
        employee_dir = output_dir / employee_id
        employee_dir.mkdir(parents=True, exist_ok=True)

        # 转换work.md
        work_analysis = {}
        if work_path.exists():
            work_content = work_path.read_text(encoding="utf-8")
            work_analysis = self.parse_work_md(work_content)

        # 转换persona.md
        persona_analysis = {}
        if persona_path.exists():
            persona_content = persona_path.read_text(encoding="utf-8")
            persona_analysis = self.parse_persona_md(persona_content)

        # 写入新的profile.json
        profile = {
            **employee_meta,
            "analysis_result": {
                "profession_type": employee_meta["profession_type"],
                "core_capabilities": work_analysis.get("capabilities", {}),
                "persona": persona_analysis,
            },
        }

        (employee_dir / "profile.json").write_text(
            json.dumps(profile, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        return profile