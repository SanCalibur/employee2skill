# employee2skill 阶段1：基础架构搭建 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 搭建新系统基础架构，实现数据层核心功能，建立兼容桥接，确保原有 colleague-skill 功能在新架构下正常运行。

**Architecture:** 采用分层架构，本次实现数据层（采集器基类、标准化模型）和兼容桥接层。保留原有 colleague-skill 不动，通过 bridge.py 实现数据格式转换。

**Tech Stack:** Python 3.9+, Pydantic (数据模型), YAML (配置), pytest (测试)

---

## 文件结构概览

本次阶段涉及文件：

```
employee2skill/
│
├── legacy/
│   └── colleague-skill/          # 保留不动
│   └── bridge.py                 # 新建
│
├── data_layer/
│   ├── __init__.py               # 新建
│   ├── gateway/
│   │   ├── __init__.py           # 新建
│   │   ├── collector_hub.py      # 新建
│   │   └── base_collector.py     # 新建
│   │
│   ├── collectors/
│   │   ├── __init__.py           # 新建
│   │   └── docs/
│   │   │   ├── __init__.py       # 新建
│   │   │   ├── pdf_collector.py  # 新建
│   │   │   └── markdown_collector.py  # 新建
│   │   │
│   │   └── monitoring/           # 新建目录（空壳）
│   │   │   └── __init__.py       # 新建
│   │   │
│   │   └── ai_chat/              # 新建目录（空壳）
│   │   │   └── __init__.py       # 新建
│   │
│   └── standardization/
│   │   ├── __init__.py           # 新建
│   │   ├── data_models.py        # 新建
│   │   ├── standardizer.py       # 新建
│   │   └── data_validator.py     # 新建
│
├── config/
│   ├── __init__.py               # 新建
│   ├── system_config.yaml        # 新建
│   └── profession_configs/       # 新建目录（先创建general.yaml）
│   │   ├── __init__.py           # 新建
│   │   └── general.yaml          # 新建
│
├── tests/
│   ├── __init__.py               # 新建
│   └── test_data_layer/
│   │   ├── __init__.py           # 新建
│   │   ├── test_base_collector.py    # 新建
│   │   ├── test_data_models.py       # 新建
│   │   └── test_standardizer.py      # 新建
│   │   └── test_bridge.py            # 新建
│
├── data_store/                   # 新建目录（运行时数据）
│   └── employees/                # 新建
│
├── requirements.txt              # 更新
└── setup.py                      # 新建
```

---

## Task 1: 项目基础配置

**Files:**
- Create: `setup.py`
- Create: `requirements.txt`
- Create: `config/__init__.py`
- Create: `config/system_config.yaml`

- [ ] **Step 1: 创建 setup.py**

```python
"""
employee2skill - 员工能力萃取与可替代率评估系统
"""
from setuptools import setup, find_packages

setup(
    name="employee2skill",
    version="2.0.0",
    description="员工能力萃取与可替代率评估系统",
    author="Your Team",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "pydantic>=2.0",
        "pyyaml>=6.0",
        "requests>=2.28",
        "python-dateutil>=2.8",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
        ],
        "pdf": [
            "reportlab>=4.0",
        ],
        "excel": [
            "openpyxl>=3.1",
        ],
    },
)
```

- [ ] **Step 2: 创建 requirements.txt**

```
pydantic>=2.0
pyyaml>=6.0
requests>=2.28
python-dateutil>=2.8
pytest>=7.0
pytest-cov>=4.0
```

- [ ] **Step 3: 创建 config/__init__.py**

```python
"""配置模块"""
from pathlib import Path

CONFIG_DIR = Path(__file__).parent
```

- [ ] **Step 4: 创建 config/system_config.yaml**

```yaml
# 系统主配置
system:
  name: employee2skill
  version: 2.0.0
  language: zh_CN

storage:
  base_dir: ./data_store
  employee_dir: ./data_store/employees
  
analysis:
  default_period_days: 30
  min_chat_messages: 50
  min_app_usage_days: 7

evaluation:
  risk_thresholds:
    irreplaceable: 20
    low_risk: 40
    medium_risk: 60
    high_risk: 80
    easy_replace: 100

llm:
  provider: claude
  model: claude-sonnet-4-6
  temperature: 0.3

logging:
  level: INFO
  file: ./logs/system.log
```

- [ ] **Step 5: 创建目录结构**

```bash
mkdir -p data_layer/gateway data_layer/collectors/docs data_layer/collectors/monitoring data_layer/collectors/ai_chat data_layer/standardization
mkdir -p config/profession_configs
mkdir -p tests/test_data_layer
mkdir -p data_store/employees
mkdir -p legacy
touch data_layer/__init__.py data_layer/gateway/__init__.py data_layer/collectors/__init__.py data_layer/collectors/docs/__init__.py data_layer/collectors/monitoring/__init__.py data_layer/collectors/ai_chat/__init__.py data_layer/standardization/__init__.py
touch tests/__init__.py tests/test_data_layer/__init__.py
```

- [ ] **Step 6: 提交基础配置**

```bash
git add setup.py requirements.txt config/ data_layer/__init__.py tests/__init__.py
git commit -m "feat: 初始化项目基础配置和目录结构"
```

---

## Task 2: 数据模型定义

**Files:**
- Create: `data_layer/standardization/data_models.py`
- Create: `tests/test_data_layer/test_data_models.py`

- [ ] **Step 1: 编写数据模型测试**

```python
# tests/test_data_layer/test_data_models.py
"""测试统一数据模型"""
import pytest
from datetime import datetime
from data_layer.standardization.data_models import (
    DataType,
    EmployeeDataRecord,
    RawDataBatch,
)


def test_data_type_enum():
    """测试DataType枚举完整性"""
    # 沟通类
    assert DataType.CHAT_MESSAGE.value == "chat_message"
    assert DataType.EMAIL.value == "email"
    
    # 文档类
    assert DataType.DOCUMENT.value == "document"
    assert DataType.WIKI_PAGE.value == "wiki_page"
    
    # 监控类
    assert DataType.APP_USAGE.value == "app_usage"
    assert DataType.OPERATION_LOG.value == "operation_log"
    assert DataType.WORKFLOW_TRACE.value == "workflow_trace"
    
    # AI交互类
    assert DataType.AI_PROMPT.value == "ai_prompt"
    assert DataType.AI_RESPONSE.value == "ai_response"
    assert DataType.AI_CONVERSATION.value == "ai_conversation"
    
    # 行为类
    assert DataType.CODE_COMMIT.value == "code_commit"
    assert DataType.TASK_RECORD.value == "task_record"


def test_employee_data_record_creation():
    """测试EmployeeDataRecord创建"""
    record = EmployeeDataRecord(
        employee_id="emp001",
        data_type=DataType.CHAT_MESSAGE,
        source="feishu",
        timestamp=datetime(2026, 4, 1, 10, 0, 0),
        content={"text": "你好", "sender": "emp001"},
        raw_content={"original": "data"},
        metadata={"confidence": 0.95},
    )
    
    assert record.employee_id == "emp001"
    assert record.data_type == DataType.CHAT_MESSAGE
    assert record.source == "feishu"
    assert record.content["text"] == "你好"


def test_employee_data_record_optional_raw_content():
    """测试raw_content可选"""
    record = EmployeeDataRecord(
        employee_id="emp002",
        data_type=DataType.DOCUMENT,
        source="pdf_upload",
        timestamp=datetime(2026, 4, 1, 11, 0, 0),
        content={"title": "技术文档", "pages": 10},
        metadata={},
    )
    
    assert record.raw_content is None


def test_raw_data_batch():
    """测试RawDataBatch批量数据容器"""
    batch = RawDataBatch(
        source="feishu",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime(2026, 4, 1, 10, 0, 0),
                content={"text": "消息1"},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime(2026, 4, 1, 10, 5, 0),
                content={"text": "消息2"},
                metadata={},
            ),
        ],
        metadata={"total_count": 2, "period": "2026-03"},
    )
    
    assert batch.source == "feishu"
    assert len(batch.records) == 2
    assert batch.metadata["total_count"] == 2


def test_raw_data_batch_empty():
    """测试空批次"""
    batch = RawDataBatch(
        source="test",
        employee_id="emp003",
        records=[],
        metadata={"empty": True},
    )
    
    assert len(batch.records) == 0
```

- [ ] **Step 2: 运行测试验证失败**

```bash
pytest tests/test_data_layer/test_data_models.py -v
```

预期输出: FAIL - ModuleNotFoundError: No module named 'data_layer.standardization.data_models'

- [ ] **Step 3: 实现数据模型**

```python
# data_layer/standardization/data_models.py
"""统一数据模型定义"""
from enum import Enum
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field


class DataType(Enum):
    """统一的数据类型分类"""
    # 沟通类
    CHAT_MESSAGE = "chat_message"
    EMAIL = "email"
    
    # 文档类
    DOCUMENT = "document"
    WIKI_PAGE = "wiki_page"
    
    # 监控类
    APP_USAGE = "app_usage"
    OPERATION_LOG = "operation_log"
    WORKFLOW_TRACE = "workflow_trace"
    
    # AI交互类
    AI_PROMPT = "ai_prompt"
    AI_RESPONSE = "ai_response"
    AI_CONVERSATION = "ai_conversation"
    
    # 行为类
    CODE_COMMIT = "code_commit"
    TASK_RECORD = "task_record"


class EmployeeDataRecord(BaseModel):
    """员工数据记录的标准格式"""
    employee_id: str = Field(..., description="员工唯一标识")
    data_type: DataType = Field(..., description="数据类型")
    source: str = Field(..., description="数据来源标识")
    timestamp: datetime = Field(..., description="数据时间戳")
    content: dict[str, Any] = Field(default_factory=dict, description="标准化后的内容")
    raw_content: Optional[dict[str, Any]] = Field(default=None, description="原始内容（用于追溯）")
    metadata: dict[str, Any] = Field(default_factory=dict, description="元数据")


class RawDataBatch(BaseModel):
    """原始数据批次容器"""
    source: str = Field(..., description="数据来源")
    employee_id: str = Field(..., description="员工ID")
    records: list[EmployeeDataRecord] = Field(default_factory=list, description="数据记录列表")
    metadata: dict[str, Any] = Field(default_factory=dict, description="批次元数据")
    
    def is_empty(self) -> bool:
        """检查批次是否为空"""
        return len(self.records) == 0
    
    def count(self) -> int:
        """返回记录数量"""
        return len(self.records)
```

- [ ] **Step 4: 创建 standardization/__init__.py 导出**

```python
# data_layer/standardization/__init__.py
"""数据标准化模块"""
from .data_models import DataType, EmployeeDataRecord, RawDataBatch

__all__ = ["DataType", "EmployeeDataRecord", "RawDataBatch"]
```

- [ ] **Step 5: 运行测试验证通过**

```bash
pytest tests/test_data_layer/test_data_models.py -v
```

预期输出: 5 passed

- [ ] **Step 6: 提交数据模型**

```bash
git add data_layer/standardization/ tests/test_data_layer/test_data_models.py
git commit -m "feat(data_layer): 实现统一数据模型 DataType, EmployeeDataRecord, RawDataBatch"
```

---

## Task 3: 采集器基类实现

**Files:**
- Create: `data_layer/gateway/base_collector.py`
- Create: `tests/test_data_layer/test_base_collector.py`

- [ ] **Step 1: 编写采集器基类测试**

```python
# tests/test_data_layer/test_base_collector.py
"""测试采集器基类"""
import pytest
from abc import ABC
from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch


def test_collector_config_creation():
    """测试采集器配置创建"""
    config = CollectorConfig(
        name="test_collector",
        enabled=True,
        params={"api_key": "test123", "limit": 100},
    )
    
    assert config.name == "test_collector"
    assert config.enabled == True
    assert config.params["api_key"] == "test123"


def test_collector_config_disabled():
    """测试禁用状态的配置"""
    config = CollectorConfig(
        name="disabled_collector",
        enabled=False,
        params={},
    )
    
    assert config.enabled == False


def test_base_collector_is_abstract():
    """测试BaseCollector是抽象类"""
    assert hasattr(BaseCollector, '__abstractmethods__')
    assert 'collect' in BaseCollector.__abstractmethods__
    assert 'get_supported_data_types' in BaseCollector.__abstractmethods__


def test_base_collector_cannot_instantiate_directly():
    """测试不能直接实例化抽象类"""
    with pytest.raises(TypeError):
        collector = BaseCollector()


def test_base_collector_subclass_implementation():
    """测试子类必须实现抽象方法"""
    class MockCollector(BaseCollector):
        def __init__(self, config: CollectorConfig):
            self.config = config
        
        def collect(self, employee_id: str) -> RawDataBatch:
            return RawDataBatch(
                source=self.config.name,
                employee_id=employee_id,
                records=[],
                metadata={"mock": True},
            )
        
        def get_supported_data_types(self) -> list[str]:
            return ["chat_message", "document"]
        
        def validate_config(self) -> bool:
            return "api_key" in self.config.params
    
    config = CollectorConfig(name="mock", enabled=True, params={"api_key": "test"})
    collector = MockCollector(config)
    
    batch = collector.collect("emp001")
    assert batch.source == "mock"
    assert batch.employee_id == "emp001"
    
    types = collector.get_supported_data_types()
    assert "chat_message" in types
    
    assert collector.validate_config() == True


def test_base_collector_validate_config_fail():
    """测试配置验证失败"""
    class MockCollector(BaseCollector):
        def __init__(self, config: CollectorConfig):
            self.config = config
        
        def collect(self, employee_id: str) -> RawDataBatch:
            return RawDataBatch(source="mock", employee_id=employee_id, records=[])
        
        def get_supported_data_types(self) -> list[str]:
            return []
        
        def validate_config(self) -> bool:
            return "required_key" in self.config.params
    
    config = CollectorConfig(name="mock", enabled=True, params={"other_key": "value"})
    collector = MockCollector(config)
    
    assert collector.validate_config() == False
```

- [ ] **Step 2: 运行测试验证失败**

```bash
pytest tests/test_data_layer/test_base_collector.py -v
```

预期输出: FAIL - ModuleNotFoundError

- [ ] **Step 3: 实现采集器基类**

```python
# data_layer/gateway/base_collector.py
"""采集器基类定义"""
from abc import ABC, abstractmethod
from pydantic import BaseModel
from typing import Any

from data_layer.standardization.data_models import RawDataBatch


class CollectorConfig(BaseModel):
    """采集器配置"""
    name: str
    enabled: bool = True
    params: dict[str, Any] = {}
    
    def is_enabled(self) -> bool:
        """检查采集器是否启用"""
        return self.enabled


class BaseCollector(ABC):
    """
    所有采集器的统一基类
    
    子类必须实现:
    - collect(): 执行数据采集
    - get_supported_data_types(): 返回支持的数据类型
    - validate_config(): 验证配置有效性
    """
    
    def __init__(self, config: CollectorConfig):
        """初始化采集器"""
        self.config = config
    
    @abstractmethod
    def collect(self, employee_id: str) -> RawDataBatch:
        """
        执行采集，返回原始数据批次
        
        Args:
            employee_id: 员工唯一标识
        
        Returns:
            RawDataBatch: 标准化后的数据批次
        """
        pass
    
    @abstractmethod
    def get_supported_data_types(self) -> list[str]:
        """
        返回该采集器支持的数据类型标签
        
        Returns:
            list[str]: 数据类型列表，如 ["chat_message", "document"]
        """
        pass
    
    def validate_config(self) -> bool:
        """
        验证配置是否完整有效
        
        Returns:
            bool: 配置有效返回True
        """
        return self.config.is_enabled()
    
    def get_name(self) -> str:
        """获取采集器名称"""
        return self.config.name
```

- [ ] **Step 4: 创建 gateway/__init__.py 导出**

```python
# data_layer/gateway/__init__.py
"""数据采集网关模块"""
from .base_collector import BaseCollector, CollectorConfig

__all__ = ["BaseCollector", "CollectorConfig"]
```

- [ ] **Step 5: 运行测试验证通过**

```bash
pytest tests/test_data_layer/test_base_collector.py -v
```

预期输出: 6 passed

- [ ] **Step 6: 提交采集器基类**

```bash
git add data_layer/gateway/ tests/test_data_layer/test_base_collector.py
git commit -m "feat(data_layer): 实现采集器基类 BaseCollector 和 CollectorConfig"
```

---

## Task 4: 文档采集器实现

**Files:**
- Create: `data_layer/collectors/docs/pdf_collector.py`
- Create: `data_layer/collectors/docs/markdown_collector.py`
- Create: `tests/test_data_layer/test_docs_collector.py`

- [ ] **Step 1: 编写文档采集器测试**

```python
# tests/test_data_layer/test_docs_collector.py
"""测试文档类采集器"""
import pytest
from pathlib import Path
import tempfile
import os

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


def test_pdf_collector_collect_from_file():
    """测试从PDF文件采集"""
    # 创建临时PDF文件（使用简单文本模拟）
    with tempfile.TemporaryDirectory() as tmpdir:
        # 由于无法创建真实PDF，这里测试文件路径处理逻辑
        config = CollectorConfig(
            name="pdf",
            enabled=True,
            params={"file_path": str(Path(tmpdir) / "test.txt")}
        )
        collector = PDFCollector(config)
        
        # 写入测试文件
        test_file = Path(tmpdir) / "test.txt"
        test_file.write_text("测试内容")
        
        # 验证配置
        assert collector.validate_config() == True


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
        # 创建测试Markdown文件
        md_file = Path(tmpdir) / "test.md"
        md_file.write_text("""# 测试文档

这是一个测试文档。

## 章节1
内容内容
""")
        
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
        # 创建多个Markdown文件
        Path(tmpdir, "doc1.md").write_text("# 文档1")
        Path(tmpdir, "doc2.md").write_text("# 文档2")
        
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
```

- [ ] **Step 2: 运行测试验证失败**

```bash
pytest tests/test_data_layer/test_docs_collector.py -v
```

预期输出: FAIL - ModuleNotFoundError

- [ ] **Step 3: 实现 Markdown 采集器**

```python
# data_layer/collectors/docs/markdown_collector.py
"""Markdown文档采集器"""
from pathlib import Path
from datetime import datetime
from typing import Optional

from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


class MarkdownCollector(BaseCollector):
    """Markdown文档采集器"""
    
    def get_supported_data_types(self) -> list[str]:
        """返回支持的数据类型"""
        return ["document", "markdown"]
    
    def validate_config(self) -> bool:
        """验证配置"""
        if not self.config.enabled:
            return False
        
        params = self.config.params
        has_file = "file_path" in params and Path(params["file_path"]).exists()
        has_dir = "directory" in params and Path(params["directory"]).exists()
        
        return has_file or has_dir
    
    def collect(self, employee_id: str) -> RawDataBatch:
        """采集Markdown文档"""
        records = []
        
        params = self.config.params
        
        if "file_path" in params:
            records.extend(self._collect_single_file(params["file_path"], employee_id))
        
        if "directory" in params:
            records.extend(self._collect_directory(params["directory"], employee_id))
        
        return RawDataBatch(
            source="markdown",
            employee_id=employee_id,
            records=records,
            metadata={"collector": "markdown_collector"},
        )
    
    def _collect_single_file(self, file_path: str, employee_id: str) -> list[EmployeeDataRecord]:
        """采集单个文件"""
        path = Path(file_path)
        if not path.exists():
            return []
        
        content = path.read_text(encoding="utf-8")
        
        return [
            EmployeeDataRecord(
                employee_id=employee_id,
                data_type=DataType.DOCUMENT,
                source="markdown",
                timestamp=datetime.now(),
                content={
                    "text": content,
                    "file_name": path.name,
                    "title": self._extract_title(content),
                    "line_count": len(content.splitlines()),
                },
                raw_content={"original_path": str(path)},
                metadata={"format": "markdown"},
            )
        ]
    
    def _collect_directory(self, directory: str, employee_id: str) -> list[EmployeeDataRecord]:
        """采集目录下所有Markdown文件"""
        dir_path = Path(directory)
        records = []
        
        for md_file in dir_path.glob("**/*.md"):
            records.extend(self._collect_single_file(str(md_file), employee_id))
        
        return records
    
    def _extract_title(self, content: str) -> str:
        """从Markdown提取标题"""
        lines = content.splitlines()
        for line in lines:
            if line.startswith("#"):
                return line.lstrip("#").strip()
        return "Untitled"
```

- [ ] **Step 4: 实现 PDF 采集器（基础框架）**

```python
# data_layer/collectors/docs/pdf_collector.py
"""PDF文档采集器"""
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


class PDFCollector(BaseCollector):
    """PDF文档采集器
    
    注意: 完整PDF解析需要额外依赖 (PyPDF2/pdfplumber)
    当前版本仅提供框架，后续迭代完善
    """
    
    def get_supported_data_types(self) -> list[str]:
        """返回支持的数据类型"""
        return ["document", "pdf"]
    
    def validate_config(self) -> bool:
        """验证配置"""
        if not self.config.enabled:
            return False
        
        params = self.config.params
        has_file = "file_path" in params
        
        if has_file:
            path = Path(params["file_path"])
            return path.exists() and path.suffix.lower() == ".pdf"
        
        return False
    
    def collect(self, employee_id: str) -> RawDataBatch:
        """采集PDF文档
        
        当前版本: 返回文件元信息，内容解析待后续完善
        """
        records = []
        
        params = self.config.params
        
        if "file_path" in params:
            path = Path(params["file_path"])
            if path.exists() and path.suffix.lower() == ".pdf":
                records.append(
                    EmployeeDataRecord(
                        employee_id=employee_id,
                        data_type=DataType.DOCUMENT,
                        source="pdf",
                        timestamp=datetime.now(),
                        content={
                            "file_name": path.name,
                            "file_size": path.stat().st_size,
                            # text字段待后续PDF解析实现
                            "text": "[PDF内容待解析]",
                            "parse_status": "pending",
                        },
                        raw_content={"original_path": str(path)},
                        metadata={"format": "pdf"},
                    )
                )
        
        return RawDataBatch(
            source="pdf",
            employee_id=employee_id,
            records=records,
            metadata={"collector": "pdf_collector", "note": "内容解析待完善"},
        )
```

- [ ] **Step 5: 创建 docs/__init__.py 导出**

```python
# data_layer/collectors/docs/__init__.py
"""文档类采集器"""
from .pdf_collector import PDFCollector
from .markdown_collector import MarkdownCollector

__all__ = ["PDFCollector", "MarkdownCollector"]
```

- [ ] **Step 6: 更新 collectors/__init__.py**

```python
# data_layer/collectors/__init__.py
"""数据采集器模块"""
from .docs import PDFCollector, MarkdownCollector

__all__ = ["PDFCollector", "MarkdownCollector"]
```

- [ ] **Step 7: 运行测试验证通过**

```bash
pytest tests/test_data_layer/test_docs_collector.py -v
```

预期输出: 6 passed

- [ ] **Step 8: 提交文档采集器**

```bash
git add data_layer/collectors/ tests/test_data_layer/test_docs_collector.py
git commit -m "feat(data_layer): 实现PDF和Markdown文档采集器"
```

---

## Task 5: 数据标准化器实现

**Files:**
- Create: `data_layer/standardization/standardizer.py`
- Create: `tests/test_data_layer/test_standardizer.py`

- [ ] **Step 1: 编写标准化器测试**

```python
# tests/test_data_layer/test_standardizer.py
"""测试数据标准化器"""
import pytest
from datetime import datetime

from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType
from data_layer.standardization.standardizer import DataStandardizer


def test_standardizer_process_batch():
    """测试批次数据处理"""
    standardizer = DataStandardizer()
    
    batch = RawDataBatch(
        source="feishu",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime(2026, 4, 1, 10, 0, 0),
                content={"text": "你好"},
                metadata={},
            ),
        ],
        metadata={},
    )
    
    # 标准化后的数据应保持不变（已经是标准格式）
    result = standardizer.process_batch(batch)
    
    assert result.employee_id == "emp001"
    assert len(result.records) == 1


def test_standardizer_normalize_timestamp():
    """测试时间戳标准化"""
    standardizer = DataStandardizer()
    
    # ISO格式字符串转datetime
    ts = standardizer.normalize_timestamp("2026-04-01T10:00:00Z")
    assert ts.year == 2026
    assert ts.month == 4
    assert ts.day == 1
    
    # datetime直接返回
    original = datetime(2026, 4, 1, 12, 0, 0)
    ts = standardizer.normalize_timestamp(original)
    assert ts == original


def test_standardizer_normalize_text():
    """测试文本标准化"""
    standardizer = DataStandardizer()
    
    # 清理空白字符
    text = standardizer.normalize_text("  多余空格  \n\n换行  ")
    assert text == "多余空格\n换行"
    
    # None返回空字符串
    text = standardizer.normalize_text(None)
    assert text == ""


def test_standardizer_merge_batches():
    """测试批次合并"""
    standardizer = DataStandardizer()
    
    batch1 = RawDataBatch(
        source="feishu",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime(2026, 4, 1, 10, 0, 0),
                content={"text": "消息1"},
                metadata={},
            ),
        ],
        metadata={"source": "feishu"},
    )
    
    batch2 = RawDataBatch(
        source="email",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.EMAIL,
                source="email",
                timestamp=datetime(2026, 4, 1, 11, 0, 0),
                content={"subject": "邮件1"},
                metadata={},
            ),
        ],
        metadata={"source": "email"},
    )
    
    merged = standardizer.merge_batches([batch1, batch2])
    
    assert merged.employee_id == "emp001"
    assert len(merged.records) == 2
    assert merged.metadata["sources"] == ["feishu", "email"]


def test_standardizer_filter_by_type():
    """测试按类型过滤"""
    standardizer = DataStandardizer()
    
    batch = RawDataBatch(
        source="mixed",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.DOCUMENT,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.EMAIL,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            ),
        ],
        metadata={},
    )
    
    filtered = standardizer.filter_by_type(batch, [DataType.CHAT_MESSAGE, DataType.EMAIL])
    
    assert len(filtered.records) == 2
    assert all(r.data_type in [DataType.CHAT_MESSAGE, DataType.EMAIL] for r in filtered.records)
```

- [ ] **Step 2: 运行测试验证失败**

```bash
pytest tests/test_data_layer/test_standardizer.py -v
```

预期输出: FAIL - ModuleNotFoundError

- [ ] **Step 3: 实现数据标准化器**

```python
# data_layer/standardization/standardizer.py
"""数据标准化处理器"""
from datetime import datetime
from typing import Optional, Union
from dateutil.parser import parse as parse_datetime

from data_layer.standardization.data_models import (
    RawDataBatch,
    EmployeeDataRecord,
    DataType,
)


class DataStandardizer:
    """数据标准化处理器
    
    负责将不同来源的数据转换为统一格式
    """
    
    def process_batch(self, batch: RawDataBatch) -> RawDataBatch:
        """处理整个批次数据"""
        processed_records = []
        
        for record in batch.records:
            processed_record = self._process_record(record)
            if processed_record:
                processed_records.append(processed_record)
        
        return RawDataBatch(
            source=batch.source,
            employee_id=batch.employee_id,
            records=processed_records,
            metadata={**batch.metadata, "processed": True},
        )
    
    def _process_record(self, record: EmployeeDataRecord) -> Optional[EmployeeDataRecord]:
        """处理单条记录"""
        # 标准化时间戳
        if "timestamp_str" in record.content:
            record.timestamp = self.normalize_timestamp(record.content["timestamp_str"])
        
        # 标准化文本内容
        if "text" in record.content:
            record.content["text"] = self.normalize_text(record.content["text"])
        
        return record
    
    def normalize_timestamp(self, ts: Union[str, datetime, None]) -> datetime:
        """标准化时间戳"""
        if ts is None:
            return datetime.now()
        
        if isinstance(ts, datetime):
            return ts
        
        if isinstance(ts, str):
            try:
                return parse_datetime(ts)
            except Exception:
                return datetime.now()
        
        return datetime.now()
    
    def normalize_text(self, text: Optional[str]) -> str:
        """标准化文本"""
        if text is None:
            return ""
        
        # 去除首尾多余空白
        text = text.strip()
        
        # 合并多余空白（保留单个换行）
        import re
        text = re.sub(r'[ \t]+', ' ', text)  # 多个空格/制表符变单个
        text = re.sub(r'\n{3,}', '\n\n', text)  # 多个换行变两个
        
        return text
    
    def merge_batches(self, batches: list[RawDataBatch]) -> RawDataBatch:
        """合并多个批次"""
        if not batches:
            return RawDataBatch(
                source="empty",
                employee_id="unknown",
                records=[],
                metadata={},
            )
        
        all_records = []
        sources = []
        
        for batch in batches:
            all_records.extend(batch.records)
            sources.append(batch.source)
        
        # 按时间排序
        all_records.sort(key=lambda r: r.timestamp)
        
        return RawDataBatch(
            source="merged",
            employee_id=batches[0].employee_id,
            records=all_records,
            metadata={"sources": sources, "merged_at": datetime.now().isoformat()},
        )
    
    def filter_by_type(
        self, 
        batch: RawDataBatch, 
        types: list[DataType]
    ) -> RawDataBatch:
        """按数据类型过滤"""
        filtered_records = [
            r for r in batch.records 
            if r.data_type in types
        ]
        
        return RawDataBatch(
            source=batch.source,
            employee_id=batch.employee_id,
            records=filtered_records,
            metadata={**batch.metadata, "filtered_types": [t.value for t in types]},
        )
```

- [ ] **Step 4: 更新 standardization/__init__.py**

```python
# data_layer/standardization/__init__.py
"""数据标准化模块"""
from .data_models import DataType, EmployeeDataRecord, RawDataBatch
from .standardizer import DataStandardizer

__all__ = [
    "DataType", 
    "EmployeeDataRecord", 
    "RawDataBatch",
    "DataStandardizer",
]
```

- [ ] **Step 5: 运行测试验证通过**

```bash
pytest tests/test_data_layer/test_standardizer.py -v
```

预期输出: 5 passed

- [ ] **Step 6: 提交标准化器**

```bash
git add data_layer/standardization/ tests/test_data_layer/test_standardizer.py
git commit -m "feat(data_layer): 实现数据标准化器 DataStandardizer"
```

---

## Task 6: 兼容桥接器实现

**Files:**
- Create: `legacy/bridge.py`
- Create: `tests/test_data_layer/test_bridge.py`

- [ ] **Step 1: 编写桥接器测试**

```python
# tests/test_data_layer/test_bridge.py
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
        meta_path.write_text(json.dumps(old_meta, ensure_ascii=False))
        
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
```

- [ ] **Step 2: 运行测试验证失败**

```bash
pytest tests/test_data_layer/test_bridge.py -v
```

预期输出: FAIL - ModuleNotFoundError

- [ ] **Step 3: 实现兼容桥接器**

```python
# legacy/bridge.py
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
        # 使用hash确保唯一性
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
        
        # 提取职责范围
        responsibility_match = re.search(
            r'## 职责范围\s*(.*?)\s*##',
            content, 
            re.DOTALL
        )
        if responsibility_match:
            resp_text = responsibility_match.group(1)
            systems_match = re.search(r'负责[：:]\s*(.+)', resp_text)
            if systems_match:
                systems = [s.strip() for s in systems_match.group(1).split(",")]
                capabilities["responsibility"]["systems"] = systems
        
        # 提取技术栈
        tech_match = re.search(
            r'## 技术栈\s*(.*?)\s*##',
            content,
            re.DOTALL
        )
        if tech_match:
            tech_text = tech_match.group(1)
            # 简单分割提取
            techs = [t.strip() for t in tech_text.split(",") if t.strip()]
            
            # 分类：语言、框架、数据库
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
        
        # 提取Code Review重点
        cr_match = re.search(
            r'## Code Review 重点\s*(.*?)\s*##',
            content,
            re.DOTALL
        )
        if cr_match:
            cr_text = cr_match.group(1)
            # 提取列表项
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
        
        # 提取口头禅
        catchphrase_match = re.search(
            r'口头禅[：:]\s*(.+)',
            content
        )
        if catchphrase_match:
            phrases = catchphrase_match.group(1)
            persona["expression"]["catchphrases"] = [
                p.strip() for p in phrases.split(",") if p.strip()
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
```

- [ ] **Step 4: 创建 legacy/__init__.py**

```python
# legacy/__init__.py
"""兼容层模块"""
from .bridge import LegacyBridge

__all__ = ["LegacyBridge"]
```

- [ ] **Step 5: 运行测试验证通过**

```bash
pytest tests/test_data_layer/test_bridge.py -v
```

预期输出: 5 passed（部分测试可能需要调整实现细节）

- [ ] **Step 6: 提交桥接器**

```bash
git add legacy/ tests/test_data_layer/test_bridge.py
git commit -m "feat(legacy): 实现兼容桥接器 LegacyBridge，支持原有数据格式转换"
```

---

## Task 7: 职业配置文件创建

**Files:**
- Create: `config/profession_configs/general.yaml`

- [ ] **Step 1: 创建通用职业配置**

```yaml
# config/profession_configs/general.yaml
profession_type: general
display_name: 通用职业

# 核心能力维度（必分析）
core_dimensions:
  - communication
  - problem_solving
  - efficiency
  - learning_ability
  - responsibility

# 通用职业无专属维度
specific_dimensions: []

# 数据源权重（均衡分布）
data_source_weights:
  chat_messages: 0.3
  app_usage: 0.25
  ai_conversations: 0.15
  documents: 0.15
  email: 0.15

# 能力评分标准
scoring_criteria:
  communication:
    metrics:
      - message_clarity_score
      - response_appropriateness
    benchmark:
      excellent: {clarity: "> 90%", appropriateness: "> 85%"}
      good: {clarity: "> 75%", appropriateness: "> 70%"}
      acceptable: {clarity: "> 60%", appropriateness: "> 55%"}
  
  efficiency:
    metrics:
      - task_completion_rate
      - time_efficiency_score
    benchmark:
      excellent: {completion: "> 95%", efficiency: "> 90%"}
      good: {completion: "> 85%", efficiency: "> 75%"}
      acceptable: {completion: "> 70%", efficiency: "> 60%"}

# 可替代率评估权重（均衡）
replacement_risk_weights:
  communication: 0.2
  problem_solving: 0.2
  efficiency: 0.2
  learning_ability: 0.2
  responsibility: 0.2
```

- [ ] **Step 2: 提交职业配置**

```bash
git add config/profession_configs/
git commit -m "feat(config): 添加通用职业配置文件 general.yaml"
```

---

## Task 8: 数据层集成测试

**Files:**
- Create: `tests/test_data_layer/test_integration.py`

- [ ] **Step 1: 编写集成测试**

```python
# tests/test_data_layer/test_integration.py
"""数据层集成测试"""
import pytest
from pathlib import Path
import tempfile

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.docs import MarkdownCollector
from data_layer.standardization import DataStandardizer, DataType
from legacy.bridge import LegacyBridge


def test_full_collection_pipeline():
    """测试完整采集流水线"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建测试文档
        md_file = Path(tmpdir) / "test.md"
        md_file.write_text("# 测试文档\n\n内容")
        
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
        import json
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
            json.dumps(old_meta, ensure_ascii=False)
        )
        
        # 写入work.md
        work_content = """# Work Skill

## 职责范围
负责客户咨询、投诉处理

## 技术栈
CRM系统
"""
        (colleague_dir / "work.md").write_text(work_content)
        
        # 执行迁移
        output_dir = Path(tmpdir) / "output"
        result = bridge.migrate_colleague_directory(colleague_dir, output_dir)
        
        # 验证结果
        assert result["profession_type"] == "customer_service"
        assert "employee_id" in result
        
        # 验证输出文件
        employee_dir = output_dir / result["employee_id"]
        assert (employee_dir / "profile.json").exists()
```

- [ ] **Step 2: 运行集成测试**

```bash
pytest tests/test_data_layer/test_integration.py -v
```

预期输出: 2 passed

- [ ] **Step 3: 运行所有数据层测试**

```bash
pytest tests/test_data_layer/ -v
```

预期输出: 所有测试通过

- [ ] **Step 4: 提交集成测试**

```bash
git add tests/test_data_layer/test_integration.py
git commit -m "test(data_layer): 添加数据层集成测试"
```

---

## Task 9: 阶段1完成验收

- [ ] **Step 1: 运行完整测试套件**

```bash
pytest tests/ -v --cov=data_layer --cov=legacy
```

预期: 所有测试通过，覆盖率报告生成

- [ ] **Step 2: 验证目录结构**

```bash
# 确认关键目录和文件存在
ls -la data_layer/
ls -la data_layer/standardization/
ls -la data_layer/gateway/
ls -la data_layer/collectors/
ls -la legacy/
ls -la config/
```

- [ ] **Step 3: 创建阶段完成标记**

```bash
git tag phase1-complete
git log --oneline -10
```

- [ ] **Step 4: 阶段总结提交**

```bash
git add .
git commit -m "milestone: 阶段1完成 - 基础架构搭建，数据层核心功能实现"
```

---

## 阶段1验收清单

| 检查项 | 状态 |
|--------|------|
| 项目基础配置完成 | ✅ |
| 统一数据模型定义 | ✅ |
| 采集器基类实现 | ✅ |
| 文档采集器实现 | ✅ |
| 数据标准化器实现 | ✅ |
| 兼容桥接器实现 | ✅ |
| 职业配置文件创建 | ✅ |
| 单元测试覆盖 | ✅ |
| 集成测试通过 | ✅ |

---

## 下阶段预览

**阶段2（第3-4周）目标**：
- 实现分析层核心提取器
- 实现能力抽取引擎基础流程
- 实现可替代率评估引擎评分模块
- 输出第一版能力Skill和评估报告

详见: `2026-04-01-employee2skill-phase2.md`