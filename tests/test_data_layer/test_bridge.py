"""测试兼容桥接器"""
import pytest
from pathlib import Path
import tempfile
import json

from legacy.bridge import LegacyBridge


def test_bridge_infer_profession():
    """测试职业类型推断"""
    bridge = LegacyBridge()

    # 技术类
    assert bridge.infer_profession("后端工程师") == "software_engineer"
    assert bridge.infer_profession("前端开发") == "software_engineer"
    assert bridge.infer_profession("算法工程师") == "software_engineer"

    # 客服类
    assert bridge.infer_profession("客服专员") == "customer_service"
    assert bridge.infer_profession("售后支持") == "customer_service"

    # 文职类
    assert bridge.infer_profession("行政助理") == "office_admin"
    assert bridge.infer_profession("文职人员") == "office_admin"

    # 未知类型
    assert bridge.infer_profession("其他职位") == "general"


def test_bridge_generate_employee_id():
    """测试员工ID生成"""
    bridge = LegacyBridge()

    id1 = bridge.generate_employee_id("zhangsan")
    assert id1.startswith("emp_")
    assert "zhangsan" in id1

    id2 = bridge.generate_employee_id("test_slug")
    assert id2.startswith("emp_")

    # 同一slug生成相同ID
    id3 = bridge.generate_employee_id("zhangsan")
    assert id3 == id1


def test_bridge_migrate_colleague_meta():
    """测试从原有meta.json转换"""
    bridge = LegacyBridge()

    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建原有格式的meta.json
        old_meta = {
            "name": "张三",
            "slug": "zhangsan",
            "profile": {
                "company": "字节跳动",
                "level": "2-1",
                "role": "后端工程师",
            },
            "tags": {
                "personality": ["甩锅高手", "话少"],
                "culture": ["字节范"],
            },
        }

        meta_path = Path(tmpdir) / "meta.json"
        meta_path.write_text(json.dumps(old_meta, ensure_ascii=False), encoding="utf-8")

        # 转换
        result = bridge.migrate_colleague_meta(meta_path)

        assert result["name"] == "张三"
        assert result["profession_type"] == "software_engineer"
        assert result["company"] == "字节跳动"
        assert result["level"] == "2-1"


def test_bridge_parse_work_md():
    """测试解析work.md"""
    bridge = LegacyBridge()

    work_content = """# 张三 — Work Skill

## 职责范围
负责订单服务、支付模块

## 技术栈
Go, MySQL, Redis

## Code Review 重点
- N+1查询
- 并发安全
"""

    result = bridge.parse_work_md(work_content)

    assert "capabilities" in result
    assert result["capabilities"]["responsibility"]["systems"] == ["订单服务", "支付模块"]
    assert result["capabilities"]["tech_stack"]["languages"] == ["Go"]


def test_bridge_parse_persona_md():
    """测试解析persona.md"""
    bridge = LegacyBridge()

    persona_content = """# 张三 — Persona

## Layer 0 — 硬覆盖层
遇到问题第一反应是找外部原因

## 表达风格
口头禅：对齐一下、这块我看看
"""

    result = bridge.parse_persona_md(persona_content)

    assert "expression" in result
    assert "对齐一下" in result["expression"].get("catchphrases", [])


def test_bridge_migrate_colleague_directory():
    """测试完整目录迁移"""
    bridge = LegacyBridge()

    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建原有格式目录
        colleague_dir = Path(tmpdir) / "colleagues" / "test_user"
        colleague_dir.mkdir(parents=True)

        # 写入原有meta
        old_meta = {
            "name": "测试用户",
            "slug": "test_user",
            "profile": {
                "company": "测试公司",
                "role": "客服专员",
            },
            "tags": {},
        }
        (colleague_dir / "meta.json").write_text(
            json.dumps(old_meta, ensure_ascii=False), encoding="utf-8"
        )

        # 写入work.md
        work_content = """# Work Skill

## 职责范围
负责客户咨询、投诉处理

## 技术栈
CRM系统
"""
        (colleague_dir / "work.md").write_text(work_content, encoding="utf-8")

        # 执行迁移
        output_dir = Path(tmpdir) / "output"
        result = bridge.migrate_colleague_directory(colleague_dir, output_dir)

        # 验证结果
        assert result["profession_type"] == "customer_service"
        assert "employee_id" in result

        # 验证输出文件
        employee_dir = output_dir / result["employee_id"]
        assert (employee_dir / "profile.json").exists()