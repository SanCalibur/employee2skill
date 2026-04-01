# tests/test_data_layer/test_docs_collector.py
"""测试文档类采集器"""
import pytest
from pathlib import Path
import tempfile

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.docs.pdf_collector import PDFCollector
from data_layer.collectors.docs.markdown_collector import MarkdownCollector
from data_layer.standardization.data_models import DataType


def test_pdf_collector_supported_types():
    """测试PDF采集器支持的类型"""
    config = CollectorConfig(name="pdf", enabled=True, params={})
    collector = PDFCollector(config)

    types = collector.get_supported_data_types()
    assert "document" in types
    assert "pdf" in types


def test_pdf_collector_validate_config_with_pdf_file():
    """测试PDF文件配置验证"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建假PDF文件
        pdf_file = Path(tmpdir) / "test.pdf"
        pdf_file.write_bytes(b"%PDF-1.4 fake pdf content")

        config = CollectorConfig(
            name="pdf",
            enabled=True,
            params={"file_path": str(pdf_file)}
        )
        collector = PDFCollector(config)

        assert collector.validate_config() == True


def test_pdf_collector_validate_config_with_non_pdf():
    """测试非PDF文件验证失败"""
    with tempfile.TemporaryDirectory() as tmpdir:
        txt_file = Path(tmpdir) / "test.txt"
        txt_file.write_text("not a pdf")

        config = CollectorConfig(
            name="pdf",
            enabled=True,
            params={"file_path": str(txt_file)}
        )
        collector = PDFCollector(config)

        assert collector.validate_config() == False


def test_pdf_collector_collect():
    """测试PDF文件采集"""
    with tempfile.TemporaryDirectory() as tmpdir:
        pdf_file = Path(tmpdir) / "test.pdf"
        pdf_file.write_bytes(b"%PDF-1.4 fake pdf content")

        config = CollectorConfig(
            name="pdf",
            enabled=True,
            params={"file_path": str(pdf_file)}
        )
        collector = PDFCollector(config)

        batch = collector.collect("emp001")

        assert batch.source == "pdf"
        assert batch.employee_id == "emp001"
        assert batch.count() == 1
        assert batch.records[0].data_type == DataType.DOCUMENT
        assert batch.records[0].content["file_name"] == "test.pdf"


def test_markdown_collector_supported_types():
    """测试Markdown采集器支持的类型"""
    config = CollectorConfig(name="markdown", enabled=True, params={})
    collector = MarkdownCollector(config)

    types = collector.get_supported_data_types()
    assert "document" in types
    assert "markdown" in types


def test_markdown_collector_collect_from_file():
    """测试从Markdown文件采集"""
    with tempfile.TemporaryDirectory() as tmpdir:
        md_file = Path(tmpdir) / "test.md"
        md_file.write_text("# 测试文档\n\n这是一个测试文档。\n\n## 章节1\n内容内容\n", encoding="utf-8")

        config = CollectorConfig(
            name="markdown",
            enabled=True,
            params={"file_path": str(md_file)}
        )
        collector = MarkdownCollector(config)

        batch = collector.collect("emp001")

        assert batch.source == "markdown"
        assert batch.employee_id == "emp001"
        assert batch.count() >= 1
        assert batch.records[0].data_type == DataType.DOCUMENT
        assert "# 测试文档" in batch.records[0].content.get("text", "")


def test_markdown_collector_collect_from_directory():
    """测试从目录批量采集Markdown"""
    with tempfile.TemporaryDirectory() as tmpdir:
        Path(tmpdir, "doc1.md").write_text("# 文档1", encoding="utf-8")
        Path(tmpdir, "doc2.md").write_text("# 文档2", encoding="utf-8")

        config = CollectorConfig(
            name="markdown",
            enabled=True,
            params={"directory": tmpdir}
        )
        collector = MarkdownCollector(config)

        batch = collector.collect("emp001")

        assert batch.count() == 2


def test_markdown_collector_invalid_config():
    """测试无效配置"""
    config = CollectorConfig(
        name="markdown",
        enabled=True,
        params={}  # 缺少file_path或directory
    )
    collector = MarkdownCollector(config)

    assert collector.validate_config() == False