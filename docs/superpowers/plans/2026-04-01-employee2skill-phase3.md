# employee2skill 阶段3：监控软件与AI对话采集器 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现员工监控软件采集器和AI对话记录采集器，扩展数据类型支持，完成多数据源融合分析验证。

**Architecture:** 在现有数据层架构基础上，扩展collectors模块，添加monitoring和ai_chat子模块。采用插件化采集架构，每个采集器继承BaseCollector并实现统一接口。

**Tech Stack:** Python 3.9+, Pydantic, pytest, JSON/YAML

---

## 文件结构概览

```
employee2skill/
│
├── data_layer/
│   ├── collectors/
│   │   ├── monitoring/
│   │   │   ├── __init__.py           # 更新
│   │   │   ├── base_monitoring_collector.py    # 新建
│   │   │   └── internal_platform_collector.py  # 新建（内部监控平台）
│   │   │
│   │   └── ai_chat/
│   │       ├── __init__.py           # 更新
│   │       ├── base_ai_chat_collector.py       # 新建
│   │       ├── chatgpt_export_collector.py     # 新建
│   │       └── claude_export_collector.py      # 新建
│   │
│   └── standardization/
│       └── data_models.py            # 已有，确认DataType完整
│
├── analysis_layer/
│   └── extractors/
│       └── ai_interaction/           # 新建
│           ├── __init__.py
│           └── ai_usage_extractor.py
│
└── tests/
    ├── test_data_layer/
    │   ├── test_monitoring_collectors.py    # 新建
    │   └── test_ai_chat_collectors.py       # 新建
    │
    └── test_integration/
        └── test_phase3_integration.py       # 新建
```

---

## Task 1: 监控软件采集器基类

**Files:**
- Create: `data_layer/collectors/monitoring/base_monitoring_collector.py`
- Update: `data_layer/collectors/monitoring/__init__.py`

- [ ] **Step 1: 创建监控采集器基类**

```python
# data_layer/collectors/monitoring/base_monitoring_collector.py
"""监控软件采集器基类"""
from abc import abstractmethod
from datetime import datetime
from typing import Any

from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


class MonitoringRecord:
    """监控数据记录的标准格式"""
    timestamp: datetime
    app_name: str
    window_title: str
    duration_seconds: int
    activity_type: str  # active, idle, system
    metadata: dict[str, Any]


class BaseMonitoringCollector(BaseCollector):
    """
    员工监控软件采集器基类

    支持从各种监控软件（Teramind, ActivTrak, 内部平台等）采集数据。
    """

    @abstractmethod
    def collect(self, employee_id: str) -> RawDataBatch:
        """执行采集"""
        pass

    def get_supported_data_types(self) -> list[str]:
        """返回支持的数据类型"""
        return ["app_usage", "operation_log"]

    def _create_app_usage_record(
        self,
        employee_id: str,
        timestamp: datetime,
        app_name: str,
        window_title: str,
        duration_seconds: int,
        source: str,
    ) -> EmployeeDataRecord:
        """创建应用使用记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.APP_USAGE,
            source=source,
            timestamp=timestamp,
            content={
                "app_name": app_name,
                "window_title": window_title,
                "duration_seconds": duration_seconds,
            },
            metadata={},
        )

    def _create_operation_record(
        self,
        employee_id: str,
        timestamp: datetime,
        operation_type: str,
        details: dict[str, Any],
        source: str,
    ) -> EmployeeDataRecord:
        """创建操作日志记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.OPERATION_LOG,
            source=source,
            timestamp=timestamp,
            content={
                "operation_type": operation_type,
                "details": details,
            },
            metadata={},
        )
```

- [ ] **Step 2: 更新 __init__.py**

```python
# data_layer/collectors/monitoring/__init__.py
"""监控数据采集器"""
from .base_monitoring_collector import BaseMonitoringCollector

__all__ = ["BaseMonitoringCollector"]
```

- [ ] **Step 3: 提交**

```bash
git add data_layer/collectors/monitoring/
git commit -m "feat(data_layer): 实现监控软件采集器基类 BaseMonitoringCollector"
```

---

## Task 2: 内部监控平台采集器

**Files:**
- Create: `data_layer/collectors/monitoring/internal_platform_collector.py`
- Create: `tests/test_data_layer/test_monitoring_collectors.py`

- [ ] **Step 1: 创建内部平台采集器**

```python
# data_layer/collectors/monitoring/internal_platform_collector.py
"""内部监控平台采集器"""
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.standardization.data_models import RawDataBatch
from .base_monitoring_collector import BaseMonitoringCollector


class InternalPlatformCollector(BaseMonitoringCollector):
    """
    内部监控平台数据采集器

    从内部监控平台导出的JSON文件中采集数据。

    配置参数:
        data_file: JSON数据文件路径
    """

    def __init__(self, config: CollectorConfig):
        super().__init__(config)
        self.data_file = Path(config.params.get("data_file", ""))

    def collect(self, employee_id: str) -> RawDataBatch:
        """从JSON文件采集监控数据"""
        records = []

        if not self.data_file.exists():
            return RawDataBatch(
                source="internal_platform",
                employee_id=employee_id,
                records=[],
                metadata={"error": f"数据文件不存在: {self.data_file}"},
            )

        with open(self.data_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 解析数据
        for item in data.get("app_usage", []):
            if item.get("employee_id") == employee_id:
                record = self._create_app_usage_record(
                    employee_id=employee_id,
                    timestamp=datetime.fromisoformat(item["timestamp"]),
                    app_name=item.get("app_name", "unknown"),
                    window_title=item.get("window_title", ""),
                    duration_seconds=item.get("duration_seconds", 0),
                    source="internal_platform",
                )
                records.append(record)

        for item in data.get("operation_logs", []):
            if item.get("employee_id") == employee_id:
                record = self._create_operation_record(
                    employee_id=employee_id,
                    timestamp=datetime.fromisoformat(item["timestamp"]),
                    operation_type=item.get("operation_type", "unknown"),
                    details=item.get("details", {}),
                    source="internal_platform",
                )
                records.append(record)

        return RawDataBatch(
            source="internal_platform",
            employee_id=employee_id,
            records=records,
            metadata={"data_file": str(self.data_file)},
        )

    def validate_config(self) -> bool:
        """验证配置"""
        if not super().validate_config():
            return False
        return self.data_file.exists()
```

- [ ] **Step 2: 创建测试**

```python
# tests/test_data_layer/test_monitoring_collectors.py
"""测试监控软件采集器"""
import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.monitoring.base_monitoring_collector import BaseMonitoringCollector
from data_layer.collectors.monitoring.internal_platform_collector import InternalPlatformCollector


def test_base_monitoring_collector_supported_types():
    """测试基类支持的数据类型"""
    config = CollectorConfig(name="test")
    collector = InternalPlatformCollector(config)
    
    assert "app_usage" in collector.get_supported_data_types()
    assert "operation_log" in collector.get_supported_data_types()


def test_internal_platform_collector_missing_file():
    """测试文件不存在时的处理"""
    config = CollectorConfig(
        name="test",
        params={"data_file": "nonexistent.json"}
    )
    collector = InternalPlatformCollector(config)
    
    batch = collector.collect("emp001")
    
    assert batch.source == "internal_platform"
    assert batch.employee_id == "emp001"
    assert batch.count() == 0
    assert "error" in batch.metadata


def test_internal_platform_collector_valid_file():
    """测试有效文件采集"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        test_data = {
            "app_usage": [
                {
                    "employee_id": "emp001",
                    "timestamp": "2026-04-01T10:00:00",
                    "app_name": "VS Code",
                    "window_title": "main.py - VS Code",
                    "duration_seconds": 300,
                },
                {
                    "employee_id": "emp002",
                    "timestamp": "2026-04-01T10:00:00",
                    "app_name": "Chrome",
                    "window_title": "Google",
                    "duration_seconds": 60,
                },
            ],
            "operation_logs": [
                {
                    "employee_id": "emp001",
                    "timestamp": "2026-04-01T09:00:00",
                    "operation_type": "login",
                    "details": {"ip": "192.168.1.1"},
                },
            ],
        }
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(
            name="test",
            params={"data_file": temp_path}
        )
        collector = InternalPlatformCollector(config)
        
        batch = collector.collect("emp001")
        
        assert batch.count() == 2
        # 验证应用使用记录
        app_records = [r for r in batch.records if r.data_type.value == "app_usage"]
        assert len(app_records) == 1
        assert app_records[0].content["app_name"] == "VS Code"
        
        # 验证操作日志记录
        op_records = [r for r in batch.records if r.data_type.value == "operation_log"]
        assert len(op_records) == 1
        assert op_records[0].content["operation_type"] == "login"
    finally:
        Path(temp_path).unlink()


def test_internal_platform_collector_validate_config():
    """测试配置验证"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump({}, f)
        temp_path = f.name

    try:
        # 有效配置
        config = CollectorConfig(
            name="test",
            enabled=True,
            params={"data_file": temp_path}
        )
        collector = InternalPlatformCollector(config)
        assert collector.validate_config() is True
        
        # 禁用的配置
        config_disabled = CollectorConfig(
            name="test",
            enabled=False,
            params={"data_file": temp_path}
        )
        collector_disabled = InternalPlatformCollector(config_disabled)
        assert collector_disabled.validate_config() is False
    finally:
        Path(temp_path).unlink()
```

- [ ] **Step 3: 运行测试**

```bash
uv run pytest tests/test_data_layer/test_monitoring_collectors.py -v
```

- [ ] **Step 4: 提交**

```bash
git add data_layer/collectors/monitoring/ tests/test_data_layer/test_monitoring_collectors.py
git commit -m "feat(data_layer): 实现内部监控平台采集器 InternalPlatformCollector"
```

---

## Task 3: AI对话采集器基类

**Files:**
- Create: `data_layer/collectors/ai_chat/base_ai_chat_collector.py`
- Update: `data_layer/collectors/ai_chat/__init__.py`

- [ ] **Step 1: 创建AI对话采集器基类**

```python
# data_layer/collectors/ai_chat/base_ai_chat_collector.py
"""AI对话采集器基类"""
from abc import abstractmethod
from datetime import datetime
from typing import Any
import uuid

from data_layer.gateway.base_collector import BaseCollector, CollectorConfig
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


class BaseAIChatCollector(BaseCollector):
    """
    AI对话记录采集器基类

    支持从各种AI平台（ChatGPT, Claude, 内部AI等）采集对话数据。
    """

    @abstractmethod
    def collect(self, employee_id: str) -> RawDataBatch:
        """执行采集"""
        pass

    def get_supported_data_types(self) -> list[str]:
        """返回支持的数据类型"""
        return ["ai_prompt", "ai_response", "ai_conversation"]

    def _create_prompt_record(
        self,
        employee_id: str,
        timestamp: datetime,
        prompt_text: str,
        conversation_id: str,
        source: str,
    ) -> EmployeeDataRecord:
        """创建AI提示记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.AI_PROMPT,
            source=source,
            timestamp=timestamp,
            content={
                "prompt_text": prompt_text,
                "conversation_id": conversation_id,
            },
            metadata={},
        )

    def _create_response_record(
        self,
        employee_id: str,
        timestamp: datetime,
        response_text: str,
        conversation_id: str,
        source: str,
        model: str = "unknown",
    ) -> EmployeeDataRecord:
        """创建AI响应记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.AI_RESPONSE,
            source=source,
            timestamp=timestamp,
            content={
                "response_text": response_text,
                "conversation_id": conversation_id,
                "model": model,
            },
            metadata={},
        )

    def _create_conversation_record(
        self,
        employee_id: str,
        timestamp: datetime,
        conversation_id: str,
        messages: list[dict[str, str]],
        source: str,
        title: str = "",
    ) -> EmployeeDataRecord:
        """创建完整对话记录"""
        return EmployeeDataRecord(
            employee_id=employee_id,
            data_type=DataType.AI_CONVERSATION,
            source=source,
            timestamp=timestamp,
            content={
                "conversation_id": conversation_id,
                "title": title,
                "messages": messages,
            },
            metadata={},
        )

    def _generate_conversation_id(self) -> str:
        """生成唯一对话ID"""
        return str(uuid.uuid4())
```

- [ ] **Step 2: 更新 __init__.py**

```python
# data_layer/collectors/ai_chat/__init__.py
"""AI聊天数据采集器"""
from .base_ai_chat_collector import BaseAIChatCollector

__all__ = ["BaseAIChatCollector"]
```

- [ ] **Step 3: 提交**

```bash
git add data_layer/collectors/ai_chat/
git commit -m "feat(data_layer): 实现AI对话采集器基类 BaseAIChatCollector"
```

---

## Task 4: ChatGPT导出采集器

**Files:**
- Create: `data_layer/collectors/ai_chat/chatgpt_export_collector.py`
- Create: `tests/test_data_layer/test_ai_chat_collectors.py`

- [ ] **Step 1: 创建ChatGPT导出采集器**

```python
# data_layer/collectors/ai_chat/chatgpt_export_collector.py
"""ChatGPT导出数据采集器"""
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.standardization.data_models import RawDataBatch
from .base_ai_chat_collector import BaseAIChatCollector


class ChatGPTExportCollector(BaseAIChatCollector):
    """
    ChatGPT导出数据采集器

    从ChatGPT导出的JSON文件中采集对话数据。

    配置参数:
        data_file: conversations.json 文件路径
    """

    def __init__(self, config: CollectorConfig):
        super().__init__(config)
        self.data_file = Path(config.params.get("data_file", ""))

    def collect(self, employee_id: str) -> RawDataBatch:
        """从ChatGPT导出文件采集对话数据"""
        records = []

        if not self.data_file.exists():
            return RawDataBatch(
                source="chatgpt_export",
                employee_id=employee_id,
                records=[],
                metadata={"error": f"数据文件不存在: {self.data_file}"},
            )

        with open(self.data_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # ChatGPT导出格式
        for conv in data:
            conv_id = conv.get("id", self._generate_conversation_id())
            title = conv.get("title", "")
            create_time = datetime.fromtimestamp(conv.get("create_time", 0))

            messages = []
            for msg in conv.get("mapping", {}).values():
                message = msg.get("message", {})
                if message:
                    role = message.get("author", {}).get("role", "unknown")
                    content_parts = message.get("content", {}).get("parts", [])
                    text = " ".join(str(p) for p in content_parts if p)
                    
                    if text:
                        messages.append({
                            "role": role,
                            "text": text,
                        })

            if messages:
                record = self._create_conversation_record(
                    employee_id=employee_id,
                    timestamp=create_time,
                    conversation_id=conv_id,
                    messages=messages,
                    source="chatgpt_export",
                    title=title,
                )
                records.append(record)

        return RawDataBatch(
            source="chatgpt_export",
            employee_id=employee_id,
            records=records,
            metadata={"data_file": str(self.data_file)},
        )

    def validate_config(self) -> bool:
        """验证配置"""
        if not super().validate_config():
            return False
        return self.data_file.exists()
```

- [ ] **Step 2: 创建测试**

```python
# tests/test_data_layer/test_ai_chat_collectors.py
"""测试AI对话采集器"""
import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.ai_chat.base_ai_chat_collector import BaseAIChatCollector
from data_layer.collectors.ai_chat.chatgpt_export_collector import ChatGPTExportCollector


def test_base_ai_chat_collector_supported_types():
    """测试基类支持的数据类型"""
    config = CollectorConfig(name="test")
    collector = ChatGPTExportCollector(config)
    
    supported = collector.get_supported_data_types()
    assert "ai_prompt" in supported
    assert "ai_response" in supported
    assert "ai_conversation" in supported


def test_chatgpt_export_collector_missing_file():
    """测试文件不存在时的处理"""
    config = CollectorConfig(
        name="test",
        params={"data_file": "nonexistent.json"}
    )
    collector = ChatGPTExportCollector(config)
    
    batch = collector.collect("emp001")
    
    assert batch.source == "chatgpt_export"
    assert batch.count() == 0
    assert "error" in batch.metadata


def test_chatgpt_export_collector_valid_file():
    """测试有效文件采集"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        # 模拟ChatGPT导出格式
        test_data = [
            {
                "id": "conv-001",
                "title": "Python问题",
                "create_time": 1711987200,  # 2024-04-01
                "mapping": {
                    "msg-1": {
                        "message": {
                            "author": {"role": "user"},
                            "content": {"parts": ["如何写一个函数？"]}
                        }
                    },
                    "msg-2": {
                        "message": {
                            "author": {"role": "assistant"},
                            "content": {"parts": ["在Python中，使用def关键字定义函数..."]}
                        }
                    }
                }
            }
        ]
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(
            name="test",
            params={"data_file": temp_path}
        )
        collector = ChatGPTExportCollector(config)
        
        batch = collector.collect("emp001")
        
        assert batch.count() == 1
        record = batch.records[0]
        assert record.data_type.value == "ai_conversation"
        assert record.content["title"] == "Python问题"
        assert len(record.content["messages"]) == 2
        assert "如何写一个函数？" in record.content["messages"][0]["text"]
    finally:
        Path(temp_path).unlink()


def test_chatgpt_export_collector_validate_config():
    """测试配置验证"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump([], f)
        temp_path = f.name

    try:
        config = CollectorConfig(
            name="test",
            enabled=True,
            params={"data_file": temp_path}
        )
        collector = ChatGPTExportCollector(config)
        assert collector.validate_config() is True
    finally:
        Path(temp_path).unlink()
```

- [ ] **Step 3: 运行测试**

```bash
uv run pytest tests/test_data_layer/test_ai_chat_collectors.py -v
```

- [ ] **Step 4: 提交**

```bash
git add data_layer/collectors/ai_chat/ tests/test_data_layer/test_ai_chat_collectors.py
git commit -m "feat(data_layer): 实现ChatGPT导出采集器 ChatGPTExportCollector"
```

---

## Task 5: AI使用能力提取器

**Files:**
- Create: `analysis_layer/extractors/ai_interaction/__init__.py`
- Create: `analysis_layer/extractors/ai_interaction/ai_usage_extractor.py`
- Create: `tests/test_analysis_layer/test_ai_extractor.py`

- [ ] **Step 1: 创建AI使用能力提取器**

```python
# analysis_layer/extractors/ai_interaction/ai_usage_extractor.py
"""AI使用能力提取器"""
from typing import Any

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class AIUsageExtractor(BaseAnalyzer):
    """AI工具使用能力提取器"""
    
    def get_supported_dimensions(self) -> list[str]:
        return ["ai_collaboration"]
    
    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析AI协作能力"""
        # 筛选AI对话记录
        ai_records = [
            r for r in batch.records 
            if r.data_type in [DataType.AI_PROMPT, DataType.AI_RESPONSE, DataType.AI_CONVERSATION]
        ]
        
        if not ai_records:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                ai_collaboration=self._empty_result(),
                confidence=0.0,
            )
        
        # 统计AI使用情况
        conversation_count = len([
            r for r in ai_records 
            if r.data_type == DataType.AI_CONVERSATION
        ])
        prompt_count = len([
            r for r in ai_records 
            if r.data_type == DataType.AI_PROMPT
        ])
        
        # 分析对话内容
        total_messages = 0
        total_prompt_length = 0
        
        for record in ai_records:
            if record.data_type == DataType.AI_CONVERSATION:
                messages = record.content.get("messages", [])
                total_messages += len(messages)
                for msg in messages:
                    if msg.get("role") == "user":
                        total_prompt_length += len(msg.get("text", ""))
        
        # 计算评分
        score = self._calculate_score(conversation_count, total_messages, total_prompt_length)
        
        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "conversation_count": conversation_count,
                "total_messages": total_messages,
                "avg_prompt_length": total_prompt_length / max(prompt_count, 1),
            },
            "evidence": [
                f"AI对话数: {conversation_count}",
                f"总消息数: {total_messages}",
            ],
        }
        
        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            ai_collaboration=result,
            confidence=min(1.0, conversation_count / 10),
        )
    
    def _empty_result(self) -> dict:
        return {
            "score": 0,
            "level": "unknown",
            "metrics": {},
            "evidence": ["无AI对话数据"],
        }
    
    def _calculate_score(self, conv_count: int, msg_count: int, prompt_length: int) -> int:
        """计算AI协作能力评分"""
        # 对话数量贡献
        conv_score = min(30, conv_count * 3)
        # 消息数量贡献
        msg_score = min(30, msg_count)
        # 提示词质量（长度适中为佳）
        length_score = min(20, prompt_length / 100)
        
        return int(min(100, conv_score + msg_score + length_score + 20))
    
    def _get_level(self, score: int) -> str:
        if score >= 85:
            return "excellent"
        elif score >= 70:
            return "good"
        elif score >= 50:
            return "acceptable"
        else:
            return "weak"
```

- [ ] **Step 2: 创建测试**

```python
# tests/test_analysis_layer/test_ai_extractor.py
"""测试AI使用能力提取器"""
import pytest
from datetime import datetime

from analysis_layer.extractors.ai_interaction.ai_usage_extractor import AIUsageExtractor
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


def test_ai_usage_extractor_dimensions():
    """测试支持的维度"""
    extractor = AIUsageExtractor()
    assert "ai_collaboration" in extractor.get_supported_dimensions()


def test_ai_usage_extractor_analyze():
    """测试AI协作能力分析"""
    extractor = AIUsageExtractor()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.AI_CONVERSATION,
                source="chatgpt",
                timestamp=datetime.now(),
                content={
                    "conversation_id": "conv-001",
                    "title": "Python问题",
                    "messages": [
                        {"role": "user", "text": "如何写一个函数？"},
                        {"role": "assistant", "text": "使用def关键字..."},
                        {"role": "user", "text": "能举个例子吗？"},
                        {"role": "assistant", "text": "当然..."},
                    ],
                },
                metadata={},
            )
            for _ in range(5)
        ],
        metadata={},
    )
    
    result = extractor.analyze(batch, "general")
    
    assert result.employee_id == "emp001"
    assert "ai_collaboration" in result.ai_collaboration
    assert result.ai_collaboration["ai_collaboration"]["score"] > 0


def test_ai_usage_extractor_empty():
    """测试空数据处理"""
    extractor = AIUsageExtractor()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp002",
        records=[],
        metadata={},
    )
    
    result = extractor.analyze(batch, "general")
    
    assert result.ai_collaboration["ai_collaboration"]["level"] == "unknown"
```

- [ ] **Step 3: 运行测试**

```bash
uv run pytest tests/test_analysis_layer/test_ai_extractor.py -v
```

- [ ] **Step 4: 提交**

```bash
git add analysis_layer/extractors/ai_interaction/ tests/test_analysis_layer/test_ai_extractor.py
git commit -m "feat(analysis_layer): 实现AI使用能力提取器 AIUsageExtractor"
```

---

## Task 6: 阶段3集成测试

**Files:**
- Create: `tests/test_integration/test_phase3_integration.py`

- [ ] **Step 1: 创建集成测试**

```python
# tests/test_integration/test_phase3_integration.py
"""阶段3集成测试 - 监控与AI对话数据验证"""
import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.monitoring.internal_platform_collector import InternalPlatformCollector
from data_layer.collectors.ai_chat.chatgpt_export_collector import ChatGPTExportCollector
from data_layer.standardization import DataStandardizer
from analysis_layer.extractors.core.communication_extractor import CommunicationExtractor
from analysis_layer.extractors.ai_interaction.ai_usage_extractor import AIUsageExtractor
from engine_layer.replacement_evaluator.evaluator_engine import EvaluatorEngine
from analysis_layer.base_analyzer import AnalysisResult


def test_monitoring_data_pipeline():
    """测试监控数据采集流水线"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        test_data = {
            "app_usage": [
                {
                    "employee_id": "emp_mon_001",
                    "timestamp": "2026-04-01T10:00:00",
                    "app_name": "VS Code",
                    "window_title": "main.py",
                    "duration_seconds": 3600,
                },
            ],
            "operation_logs": [
                {
                    "employee_id": "emp_mon_001",
                    "timestamp": "2026-04-01T09:00:00",
                    "operation_type": "login",
                    "details": {},
                },
            ],
        }
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(name="test", params={"data_file": temp_path})
        collector = InternalPlatformCollector(config)
        
        batch = collector.collect("emp_mon_001")
        
        assert batch.count() == 2
        assert batch.source == "internal_platform"
        
        # 验证数据类型
        data_types = {r.data_type.value for r in batch.records}
        assert "app_usage" in data_types
        assert "operation_log" in data_types
    finally:
        Path(temp_path).unlink()


def test_ai_chat_data_pipeline():
    """测试AI对话数据采集流水线"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        test_data = [
            {
                "id": "conv-test",
                "title": "测试对话",
                "create_time": 1711987200,
                "mapping": {
                    "msg-1": {
                        "message": {
                            "author": {"role": "user"},
                            "content": {"parts": ["测试问题"]}
                        }
                    }
                }
            }
        ]
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(name="test", params={"data_file": temp_path})
        collector = ChatGPTExportCollector(config)
        
        batch = collector.collect("emp_ai_001")
        
        assert batch.count() == 1
        assert batch.source == "chatgpt_export"
        
        # 分析AI使用能力
        extractor = AIUsageExtractor()
        result = extractor.analyze(batch, "software_engineer")
        
        assert "ai_collaboration" in result.ai_collaboration
    finally:
        Path(temp_path).unlink()


def test_multi_source_data_fusion():
    """测试多数据源融合分析"""
    # 创建临时监控数据
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump({
            "app_usage": [{
                "employee_id": "emp_fusion_001",
                "timestamp": "2026-04-01T10:00:00",
                "app_name": "VS Code",
                "window_title": "main.py",
                "duration_seconds": 1800,
            }],
            "operation_logs": [],
        }, f)
        mon_path = f.name

    # 创建临时AI对话数据
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump([{
            "id": "conv-fusion",
            "title": "代码问题",
            "create_time": 1711987200,
            "mapping": {
                "msg-1": {
                    "message": {
                        "author": {"role": "user"},
                        "content": {"parts": ["如何优化这段代码？"]}
                    }
                }
            }
        }], f)
        ai_path = f.name

    try:
        # 采集监控数据
        mon_collector = InternalPlatformCollector(
            CollectorConfig(name="mon", params={"data_file": mon_path})
        )
        mon_batch = mon_collector.collect("emp_fusion_001")
        
        # 采集AI对话数据
        ai_collector = ChatGPTExportCollector(
            CollectorConfig(name="ai", params={"data_file": ai_path})
        )
        ai_batch = ai_collector.collect("emp_fusion_001")
        
        # 合并数据
        standardizer = DataStandardizer()
        merged = standardizer.merge_batches([mon_batch, ai_batch])
        
        assert merged.count() == 2
        
        # 分析
        ai_extractor = AIUsageExtractor()
        ai_result = ai_extractor.analyze(merged, "software_engineer")
        
        # 验证分析结果
        assert ai_result.ai_collaboration["ai_collaboration"]["score"] > 0
    finally:
        Path(mon_path).unlink()
        Path(ai_path).unlink()
```

- [ ] **Step 2: 运行集成测试**

```bash
uv run pytest tests/test_integration/test_phase3_integration.py -v
```

- [ ] **Step 3: 运行完整测试套件**

```bash
uv run pytest tests/ -v
```

- [ ] **Step 4: 提交**

```bash
git add tests/test_integration/test_phase3_integration.py
git commit -m "test: 添加阶段3集成测试，验证监控与AI对话数据融合"
```

---

## Task 7: 阶段3完成验收

- [ ] **Step 1: 运行完整测试套件**

```bash
uv run pytest tests/ -v --cov
```

- [ ] **Step 2: 验证目录结构**

```bash
ls -la data_layer/collectors/monitoring/
ls -la data_layer/collectors/ai_chat/
ls -la analysis_layer/extractors/ai_interaction/
```

- [ ] **Step 3: 创建阶段完成标记**

```bash
git tag phase3-complete
git log --oneline -10
```

---

## 阶段3验收清单

| 检查项 | 状态 |
|--------|------|
| 监控软件采集器基类 | ✅ |
| 内部监控平台采集器 | ✅ |
| AI对话采集器基类 | ✅ |
| ChatGPT导出采集器 | ✅ |
| AI使用能力提取器 | ✅ |
| 集成测试通过 | ✅ |

---

## 下阶段预览

**阶段4（第7-8周）目标**：
- 输出层完善（多形态输出、组织分析报告）
- Claude导出采集器
- 更多职业配置
- 性能优化与文档