# tests/test_data_layer/test_integration.py
"""数据层集成测试"""
import pytest
from pathlib import Path
import tempfile
import json

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.docs import MarkdownCollector
from data_layer.standardization import DataStandardizer, DataType
from legacy.bridge import LegacyBridge


def test_full_collection_pipeline():
    """测试完整采集流水线"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建测试文档
        md_file = Path(tmpdir) / "test.md"
        md_file.write_text("# 测试文档\n\n内容", encoding="utf-8")

        # 1. 采集
        config = CollectorConfig(
            name="markdown",
            enabled=True,
            params={"file_path": str(md_file)}
        )
        collector = MarkdownCollector(config)
        batch = collector.collect("emp001")

        # 2. 标准化
        standardizer = DataStandardizer()
        processed = standardizer.process_batch(batch)

        # 验证结果
        assert processed.employee_id == "emp001"
        assert len(processed.records) == 1
        assert processed.records[0].data_type == DataType.DOCUMENT


def test_bridge_migration_pipeline():
    """测试桥接迁移流水线"""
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


def test_collector_to_standardizer_pipeline():
    """测试采集器到标准化器完整流水线"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建多个文档
        Path(tmpdir, "doc1.md").write_text("# 文档1\n\n内容1", encoding="utf-8")
        Path(tmpdir, "doc2.md").write_text("# 文档2\n\n内容2", encoding="utf-8")

        # 采集
        config = CollectorConfig(
            name="markdown",
            enabled=True,
            params={"directory": tmpdir}
        )
        collector = MarkdownCollector(config)
        batch = collector.collect("emp002")

        # 标准化
        standardizer = DataStandardizer()
        processed = standardizer.process_batch(batch)

        # 过滤
        filtered = standardizer.filter_by_type(processed, [DataType.DOCUMENT])

        assert filtered.count() == 2
        assert filtered.records[0].content.get("title") in ["文档1", "文档2"]


def test_merge_batches_integration():
    """测试批次合并集成"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建两个目录
        dir1 = Path(tmpdir) / "dir1"
        dir2 = Path(tmpdir) / "dir2"
        dir1.mkdir()
        dir2.mkdir()

        Path(dir1, "a.md").write_text("# 文档A", encoding="utf-8")
        Path(dir2, "b.md").write_text("# 文档B", encoding="utf-8")

        # 采集两个批次
        config1 = CollectorConfig(name="md1", enabled=True, params={"directory": str(dir1)})
        config2 = CollectorConfig(name="md2", enabled=True, params={"directory": str(dir2)})

        batch1 = MarkdownCollector(config1).collect("emp003")
        batch2 = MarkdownCollector(config2).collect("emp003")

        # 合并
        standardizer = DataStandardizer()
        merged = standardizer.merge_batches([batch1, batch2])

        assert merged.count() == 2
        assert merged.employee_id == "emp003"