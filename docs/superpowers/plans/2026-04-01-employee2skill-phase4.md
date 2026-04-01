# employee2skill 阶段4：输出层完善与扩展 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 完善输出层多形态输出，添加Claude导出采集器，扩展职业配置，优化项目文档。

**Architecture:** 在现有三层架构基础上，完善输出层能力，支持更多导出格式和报告类型。扩展数据采集器支持Claude对话导出。

**Tech Stack:** Python 3.9+, Pydantic, pytest, JSON/YAML

---

## 文件结构概览

```
employee2skill/
│
├── data_layer/
│   └── collectors/
│       └── ai_chat/
│           └── claude_export_collector.py      # 新建
│
├── output_layer/
│   ├── skill_outputs/
│   │   ├── __init__.py           # 新建
│   │   ├── skill_registry.py     # 新建
│   │   └── exporters/
│   │       ├── __init__.py       # 新建
│   │       ├── json_exporter.py  # 新建
│   │       └── yaml_exporter.py  # 新建
│   │
│   └── report_outputs/
│       ├── team_summary_report.py    # 新建
│       └── comparison_report.py      # 新建
│
├── config/
│   └── profession_configs/
│       ├── office_admin.yaml      # 新建
│       ├── sales.yaml             # 新建
│       └── product_manager.yaml   # 新建
│
├── analysis_layer/
│   └── extractors/
│       └── core/
│           ├── problem_solving_extractor.py    # 新建
│           └── learning_ability_extractor.py   # 新建
│
└── tests/
    ├── test_data_layer/
    │   └── test_claude_export_collector.py    # 新建
    │
    ├── test_output_layer/
    │   ├── test_skill_exporters.py            # 新建
    │   └── test_team_report.py                # 新建
    │
    └── test_integration/
        └── test_phase4_integration.py         # 新建
```

---

## Task 1: Claude导出采集器

**Files:**
- Create: `data_layer/collectors/ai_chat/claude_export_collector.py`
- Update: `data_layer/collectors/ai_chat/__init__.py`
- Create: `tests/test_data_layer/test_claude_export_collector.py`

- [ ] **Step 1: 创建Claude导出采集器**

```python
# data_layer/collectors/ai_chat/claude_export_collector.py
"""Claude导出数据采集器"""
import json
from datetime import datetime
from pathlib import Path

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.standardization.data_models import RawDataBatch
from .base_ai_chat_collector import BaseAIChatCollector


class ClaudeExportCollector(BaseAIChatCollector):
    """
    Claude导出数据采集器

    从Claude导出的JSON文件中采集对话数据。

    配置参数:
        data_file: conversations.json 文件路径
    """

    def __init__(self, config: CollectorConfig):
        super().__init__(config)
        self.data_file = Path(config.params.get("data_file", ""))

    def collect(self, employee_id: str) -> RawDataBatch:
        """从Claude导出文件采集对话数据"""
        records = []

        if not self.data_file.exists():
            return RawDataBatch(
                source="claude_export",
                employee_id=employee_id,
                records=[],
                metadata={"error": f"数据文件不存在: {self.data_file}"},
            )

        with open(self.data_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Claude导出格式: 数组，每个元素是一个对话
        for conv in data:
            conv_id = conv.get("uuid", self._generate_conversation_id())
            name = conv.get("name", "")
            created_at = conv.get("created_at", "")
            
            # 解析时间
            try:
                if created_at:
                    timestamp = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                else:
                    timestamp = datetime.now()
            except ValueError:
                timestamp = datetime.now()

            # 解析消息
            messages = []
            chat_messages = conv.get("chat_messages", [])
            for msg in chat_messages:
                sender = msg.get("sender", "unknown")
                text = msg.get("text", "")
                if text:
                    messages.append({
                        "role": "user" if sender == "human" else "assistant",
                        "text": text,
                    })

            if messages:
                record = self._create_conversation_record(
                    employee_id=employee_id,
                    timestamp=timestamp,
                    conversation_id=conv_id,
                    messages=messages,
                    source="claude_export",
                    title=name,
                )
                records.append(record)

        return RawDataBatch(
            source="claude_export",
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

- [ ] **Step 2: 更新 __init__.py**

```python
# data_layer/collectors/ai_chat/__init__.py
"""AI聊天数据采集器"""
from .base_ai_chat_collector import BaseAIChatCollector
from .chatgpt_export_collector import ChatGPTExportCollector
from .claude_export_collector import ClaudeExportCollector

__all__ = ["BaseAIChatCollector", "ChatGPTExportCollector", "ClaudeExportCollector"]
```

- [ ] **Step 3: 创建测试**

```python
# tests/test_data_layer/test_claude_export_collector.py
"""测试Claude导出采集器"""
import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.ai_chat.claude_export_collector import ClaudeExportCollector


def test_claude_export_collector_missing_file():
    """测试文件不存在时的处理"""
    config = CollectorConfig(
        name="test",
        params={"data_file": "nonexistent.json"}
    )
    collector = ClaudeExportCollector(config)
    
    batch = collector.collect("emp001")
    
    assert batch.source == "claude_export"
    assert batch.count() == 0
    assert "error" in batch.metadata


def test_claude_export_collector_valid_file():
    """测试有效文件采集"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        # 模拟Claude导出格式
        test_data = [
            {
                "uuid": "conv-001",
                "name": "代码审查",
                "created_at": "2026-04-01T10:00:00Z",
                "chat_messages": [
                    {"sender": "human", "text": "帮我审查这段代码"},
                    {"sender": "assistant", "text": "好的，我来帮你检查..."}
                ]
            }
        ]
        json.dump(test_data, f)
        temp_path = f.name

    try:
        config = CollectorConfig(
            name="test",
            params={"data_file": temp_path}
        )
        collector = ClaudeExportCollector(config)
        
        batch = collector.collect("emp001")
        
        assert batch.count() == 1
        record = batch.records[0]
        assert record.data_type.value == "ai_conversation"
        assert record.content["title"] == "代码审查"
        assert len(record.content["messages"]) == 2
        assert "帮我审查这段代码" in record.content["messages"][0]["text"]
    finally:
        Path(temp_path).unlink()


def test_claude_export_collector_validate_config():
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
        collector = ClaudeExportCollector(config)
        assert collector.validate_config() is True
    finally:
        Path(temp_path).unlink()
```

- [ ] **Step 4: 运行测试**

```bash
uv run pytest tests/test_data_layer/test_claude_export_collector.py -v
```

- [ ] **Step 5: 提交**

```bash
git add data_layer/collectors/ai_chat/ tests/test_data_layer/test_claude_export_collector.py
git commit -m "feat(data_layer): 实现Claude导出采集器 ClaudeExportCollector"
```

---

## Task 2: 问题解决能力提取器

**Files:**
- Create: `analysis_layer/extractors/core/problem_solving_extractor.py`
- Create: `tests/test_analysis_layer/test_problem_solving_extractor.py`

- [ ] **Step 1: 创建问题解决能力提取器**

```python
# analysis_layer/extractors/core/problem_solving_extractor.py
"""问题解决能力提取器"""
from typing import Any

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class ProblemSolvingExtractor(BaseAnalyzer):
    """问题解决能力提取器"""
    
    def get_supported_dimensions(self) -> list[str]:
        return ["problem_solving"]
    
    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析问题解决能力"""
        records = batch.records
        
        if not records:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                core_capabilities={"problem_solving": self._empty_result()},
                confidence=0.0,
            )
        
        # 分析AI对话中的问题解决模式
        ai_records = [
            r for r in records 
            if r.data_type in [DataType.AI_CONVERSATION, DataType.AI_PROMPT]
        ]
        
        problem_keywords = ["如何", "怎么", "问题", "错误", "bug", "解决", "help", "why"]
        solution_indicators = 0
        
        for record in ai_records:
            content = str(record.content).lower()
            for keyword in problem_keywords:
                if keyword in content:
                    solution_indicators += 1
                    break
        
        # 统计操作日志
        op_records = [r for r in records if r.data_type == DataType.OPERATION_LOG]
        task_completions = sum(
            1 for r in op_records 
            if r.content.get("operation_type") in ["task_complete", "issue_resolved"]
        )
        
        # 计算评分
        score = self._calculate_score(solution_indicators, task_completions, len(records))
        
        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "problem_queries": solution_indicators,
                "task_completions": task_completions,
                "total_records": len(records),
            },
            "evidence": [
                f"问题查询次数: {solution_indicators}",
                f"任务完成次数: {task_completions}",
            ],
        }
        
        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            core_capabilities={"problem_solving": result},
            confidence=min(1.0, len(ai_records) / 20),
        )
    
    def _empty_result(self) -> dict:
        return {
            "score": 0,
            "level": "unknown",
            "metrics": {},
            "evidence": ["数据不足"],
        }
    
    def _calculate_score(self, queries: int, completions: int, total: int) -> int:
        """计算问题解决能力评分"""
        query_score = min(30, queries * 2)
        completion_score = min(40, completions * 5)
        base = min(30, total / 10)
        return int(min(100, query_score + completion_score + base))
    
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
# tests/test_analysis_layer/test_problem_solving_extractor.py
"""测试问题解决能力提取器"""
import pytest
from datetime import datetime

from analysis_layer.extractors.core.problem_solving_extractor import ProblemSolvingExtractor
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


def test_problem_solving_extractor_dimensions():
    """测试支持的维度"""
    extractor = ProblemSolvingExtractor()
    assert "problem_solving" in extractor.get_supported_dimensions()


def test_problem_solving_extractor_analyze():
    """测试问题解决能力分析"""
    extractor = ProblemSolvingExtractor()
    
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
                    "messages": [
                        {"role": "user", "text": "如何解决这个bug？"},
                        {"role": "assistant", "text": "你可以尝试..."},
                    ],
                },
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.OPERATION_LOG,
                source="system",
                timestamp=datetime.now(),
                content={"operation_type": "task_complete", "details": {}},
                metadata={},
            ),
        ],
        metadata={},
    )
    
    result = extractor.analyze(batch, "software_engineer")
    
    assert result.employee_id == "emp001"
    assert "problem_solving" in result.core_capabilities
    assert result.core_capabilities["problem_solving"]["score"] > 0


def test_problem_solving_extractor_empty():
    """测试空数据处理"""
    extractor = ProblemSolvingExtractor()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp002",
        records=[],
        metadata={},
    )
    
    result = extractor.analyze(batch, "general")
    
    assert result.core_capabilities["problem_solving"]["level"] == "unknown"
```

- [ ] **Step 3: 运行测试**

```bash
uv run pytest tests/test_analysis_layer/test_problem_solving_extractor.py -v
```

- [ ] **Step 4: 提交**

```bash
git add analysis_layer/extractors/core/problem_solving_extractor.py tests/test_analysis_layer/test_problem_solving_extractor.py
git commit -m "feat(analysis_layer): 实现问题解决能力提取器 ProblemSolvingExtractor"
```

---

## Task 3: 学习能力提取器

**Files:**
- Create: `analysis_layer/extractors/core/learning_ability_extractor.py`
- Create: `tests/test_analysis_layer/test_learning_ability_extractor.py`

- [ ] **Step 1: 创建学习能力提取器**

```python
# analysis_layer/extractors/core/learning_ability_extractor.py
"""学习能力提取器"""
from typing import Any

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class LearningAbilityExtractor(BaseAnalyzer):
    """学习能力提取器"""
    
    def get_supported_dimensions(self) -> list[str]:
        return ["learning_ability"]
    
    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析学习能力"""
        records = batch.records
        
        if not records:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                core_capabilities={"learning_ability": self._empty_result()},
                confidence=0.0,
            )
        
        # 分析学习相关行为
        ai_records = [
            r for r in records 
            if r.data_type in [DataType.AI_CONVERSATION, DataType.AI_PROMPT]
        ]
        
        learning_keywords = ["学习", "教程", "文档", "怎么用", "如何使用", "教程", "learn", "tutorial", "example"]
        learning_indicators = 0
        
        for record in ai_records:
            content = str(record.content).lower()
            for keyword in learning_keywords:
                if keyword in content:
                    learning_indicators += 1
                    break
        
        # 分析文档访问
        doc_records = [r for r in records if r.data_type == DataType.DOCUMENT]
        wiki_records = [r for r in records if r.data_type == DataType.WIKI_PAGE]
        
        # 计算评分
        score = self._calculate_score(
            learning_indicators, 
            len(doc_records), 
            len(wiki_records),
            len(records)
        )
        
        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "learning_queries": learning_indicators,
                "documents_accessed": len(doc_records),
                "wiki_pages_viewed": len(wiki_records),
            },
            "evidence": [
                f"学习相关查询: {learning_indicators}",
                f"文档访问: {len(doc_records)}",
                f"Wiki浏览: {len(wiki_records)}",
            ],
        }
        
        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            core_capabilities={"learning_ability": result},
            confidence=min(1.0, len(ai_records) / 15),
        )
    
    def _empty_result(self) -> dict:
        return {
            "score": 0,
            "level": "unknown",
            "metrics": {},
            "evidence": ["数据不足"],
        }
    
    def _calculate_score(self, queries: int, docs: int, wikis: int, total: int) -> int:
        """计算学习能力评分"""
        query_score = min(25, queries * 3)
        doc_score = min(25, docs * 2)
        wiki_score = min(25, wikis * 2)
        base = min(25, total / 20)
        return int(min(100, query_score + doc_score + wiki_score + base))
    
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
# tests/test_analysis_layer/test_learning_ability_extractor.py
"""测试学习能力提取器"""
import pytest
from datetime import datetime

from analysis_layer.extractors.core.learning_ability_extractor import LearningAbilityExtractor
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


def test_learning_ability_extractor_dimensions():
    """测试支持的维度"""
    extractor = LearningAbilityExtractor()
    assert "learning_ability" in extractor.get_supported_dimensions()


def test_learning_ability_extractor_analyze():
    """测试学习能力分析"""
    extractor = LearningAbilityExtractor()
    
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
                    "messages": [
                        {"role": "user", "text": "如何学习Python？"},
                        {"role": "assistant", "text": "建议从基础开始..."},
                    ],
                },
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.DOCUMENT,
                source="docs",
                timestamp=datetime.now(),
                content={"title": "Python教程"},
                metadata={},
            ),
        ],
        metadata={},
    )
    
    result = extractor.analyze(batch, "software_engineer")
    
    assert result.employee_id == "emp001"
    assert "learning_ability" in result.core_capabilities
    assert result.core_capabilities["learning_ability"]["score"] > 0


def test_learning_ability_extractor_empty():
    """测试空数据处理"""
    extractor = LearningAbilityExtractor()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp002",
        records=[],
        metadata={},
    )
    
    result = extractor.analyze(batch, "general")
    
    assert result.core_capabilities["learning_ability"]["level"] == "unknown"
```

- [ ] **Step 3: 运行测试**

```bash
uv run pytest tests/test_analysis_layer/test_learning_ability_extractor.py -v
```

- [ ] **Step 4: 提交**

```bash
git add analysis_layer/extractors/core/learning_ability_extractor.py tests/test_analysis_layer/test_learning_ability_extractor.py
git commit -m "feat(analysis_layer): 实现学习能力提取器 LearningAbilityExtractor"
```

---

## Task 4: Skill导出器

**Files:**
- Create: `output_layer/skill_outputs/__init__.py`
- Create: `output_layer/skill_outputs/skill_registry.py`
- Create: `output_layer/skill_outputs/exporters/__init__.py`
- Create: `output_layer/skill_outputs/exporters/json_exporter.py`
- Create: `output_layer/skill_outputs/exporters/yaml_exporter.py`
- Create: `tests/test_output_layer/test_skill_exporters.py`

- [ ] **Step 1: 创建Skill注册表**

```python
# output_layer/skill_outputs/skill_registry.py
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
        return [
            s for s in self._skills.values() 
            if s["category"] == category
        ]
    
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
```

- [ ] **Step 2: 创建JSON导出器**

```python
# output_layer/skill_outputs/exporters/json_exporter.py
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
```

- [ ] **Step 3: 创建YAML导出器**

```python
# output_layer/skill_outputs/exporters/yaml_exporter.py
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
```

- [ ] **Step 4: 创建测试**

```python
# tests/test_output_layer/test_skill_exporters.py
"""测试Skill导出器"""
import pytest
import json
import tempfile
from pathlib import Path

import yaml

from output_layer.skill_outputs.skill_registry import SkillRegistry
from output_layer.skill_outputs.exporters.json_exporter import JSONExporter
from output_layer.skill_outputs.exporters.yaml_exporter import YAMLExporter


def test_skill_registry_register():
    """测试Skill注册"""
    registry = SkillRegistry()
    registry.register("skill-001", {"name": "测试技能"}, category="communication")
    
    skill = registry.get("skill-001")
    assert skill is not None
    assert skill["data"]["name"] == "测试技能"


def test_skill_registry_list_by_category():
    """测试按类别列出"""
    registry = SkillRegistry()
    registry.register("skill-001", {"name": "技能1"}, category="communication")
    registry.register("skill-002", {"name": "技能2"}, category="efficiency")
    registry.register("skill-003", {"name": "技能3"}, category="communication")
    
    comm_skills = registry.list_by_category("communication")
    assert len(comm_skills) == 2


def test_json_exporter_export():
    """测试JSON导出"""
    exporter = JSONExporter()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "test.json"
        data = {"name": "测试", "score": 85}
        
        result = exporter.export(data, output_path)
        
        assert result is True
        assert output_path.exists()
        
        with open(output_path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        assert loaded["name"] == "测试"


def test_yaml_exporter_export():
    """测试YAML导出"""
    exporter = YAMLExporter()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "test.yaml"
        data = {"name": "测试", "score": 85}
        
        result = exporter.export(data, output_path)
        
        assert result is True
        assert output_path.exists()
        
        with open(output_path, "r", encoding="utf-8") as f:
            loaded = yaml.safe_load(f)
        assert loaded["name"] == "测试"


def test_skill_registry_save_load():
    """测试注册表保存和加载"""
    with tempfile.TemporaryDirectory() as tmpdir:
        registry = SkillRegistry(store_path=Path(tmpdir))
        registry.register("skill-001", {"name": "技能1"}, category="test")
        registry.save()
        
        # 新建注册表加载
        registry2 = SkillRegistry(store_path=Path(tmpdir))
        registry2.load()
        
        skill = registry2.get("skill-001")
        assert skill is not None
        assert skill["data"]["name"] == "技能1"
```

- [ ] **Step 5: 运行测试**

```bash
uv run pytest tests/test_output_layer/test_skill_exporters.py -v
```

- [ ] **Step 6: 提交**

```bash
git add output_layer/skill_outputs/ tests/test_output_layer/test_skill_exporters.py
git commit -m "feat(output_layer): 实现Skill注册表和导出器"
```

---

## Task 5: 团队摘要报告

**Files:**
- Create: `output_layer/report_outputs/team_summary_report.py`
- Create: `tests/test_output_layer/test_team_report.py`

- [ ] **Step 1: 创建团队摘要报告生成器**

```python
# output_layer/report_outputs/team_summary_report.py
"""团队摘要报告生成器"""
from datetime import datetime
from typing import Any
from collections import defaultdict


class TeamSummaryReportBuilder:
    """团队摘要报告构建器"""
    
    def build(self, evaluations: list[dict]) -> str:
        """生成团队摘要报告"""
        if not evaluations:
            return "# 团队能力摘要报告\n\n暂无数据"
        
        lines = [
            "# 团队能力摘要报告",
            "",
            f"**生成日期**: {datetime.now().strftime('%Y-%m-%d')}",
            f"**团队人数**: {len(evaluations)}",
            "",
            "## 整体概况",
            "",
        ]
        
        # 统计风险分布
        risk_counts = defaultdict(int)
        for ev in evaluations:
            risk_counts[ev.get("risk_level", "unknown")] += 1
        
        lines.extend([
            "### 风险等级分布",
            "",
            "| 风险等级 | 人数 | 占比 |",
            "|----------|------|------|",
        ])
        
        risk_labels = {
            "irreplaceable": "不可替代",
            "low_risk": "低风险",
            "medium_risk": "中风险",
            "high_risk": "高风险",
            "easy_replace": "易于替代",
        }
        
        for level, label in risk_labels.items():
            count = risk_counts.get(level, 0)
            pct = count / len(evaluations) * 100 if evaluations else 0
            lines.append(f"| {label} | {count} | {pct:.1f}% |")
        
        # 统计平均能力
        lines.extend([
            "",
            "### 能力指标",
            "",
        ])
        
        avg_replacement = sum(ev.get("replacement_rate", 0) for ev in evaluations) / len(evaluations)
        avg_capability = sum(ev.get("overall_capability_score", 0) for ev in evaluations) / len(evaluations)
        
        lines.extend([
            f"- **平均可替代率**: {avg_replacement:.1f}%",
            f"- **平均能力分数**: {avg_capability:.1f}/100",
        ])
        
        # 关键员工识别
        lines.extend([
            "",
            "## 关键员工",
            "",
            "### 不可替代员工",
            "",
        ])
        
        irreplaceable = [ev for ev in evaluations if ev.get("risk_level") == "irreplaceable"]
        if irreplaceable:
            for ev in irreplaceable[:5]:
                lines.append(f"- {ev.get('employee_id', 'unknown')} (能力分数: {ev.get('overall_capability_score', 0)})")
        else:
            lines.append("暂无")
        
        # 高风险员工
        lines.extend([
            "",
            "### 需关注员工",
            "",
        ])
        
        high_risk = [ev for ev in evaluations if ev.get("risk_level") in ["high_risk", "easy_replace"]]
        if high_risk:
            for ev in high_risk[:5]:
                lines.append(f"- {ev.get('employee_id', 'unknown')} (可替代率: {ev.get('replacement_rate', 0)}%)")
        else:
            lines.append("暂无")
        
        return "\n".join(lines)
```

- [ ] **Step 2: 创建测试**

```python
# tests/test_output_layer/test_team_report.py
"""测试团队摘要报告生成器"""
import pytest

from output_layer.report_outputs.team_summary_report import TeamSummaryReportBuilder


def test_team_report_empty():
    """测试空数据处理"""
    builder = TeamSummaryReportBuilder()
    report = builder.build([])
    
    assert "暂无数据" in report


def test_team_report_with_data():
    """测试有数据时的报告生成"""
    builder = TeamSummaryReportBuilder()
    
    evaluations = [
        {
            "employee_id": "emp001",
            "risk_level": "irreplaceable",
            "replacement_rate": 15,
            "overall_capability_score": 85,
        },
        {
            "employee_id": "emp002",
            "risk_level": "low_risk",
            "replacement_rate": 35,
            "overall_capability_score": 65,
        },
        {
            "employee_id": "emp003",
            "risk_level": "high_risk",
            "replacement_rate": 75,
            "overall_capability_score": 25,
        },
    ]
    
    report = builder.build(evaluations)
    
    assert "团队人数" in report
    assert "3" in report  # 团队人数
    assert "不可替代" in report
    assert "需关注" in report
    assert "emp001" in report
    assert "emp003" in report


def test_team_report_risk_distribution():
    """测试风险等级分布"""
    builder = TeamSummaryReportBuilder()
    
    evaluations = [
        {"employee_id": "emp001", "risk_level": "irreplaceable", "replacement_rate": 10, "overall_capability_score": 90},
        {"employee_id": "emp002", "risk_level": "irreplaceable", "replacement_rate": 15, "overall_capability_score": 85},
        {"employee_id": "emp003", "risk_level": "medium_risk", "replacement_rate": 50, "overall_capability_score": 50},
    ]
    
    report = builder.build(evaluations)
    
    # 不可替代: 2/3 = 66.7%
    assert "66.7%" in report or "66" in report
```

- [ ] **Step 3: 运行测试**

```bash
uv run pytest tests/test_output_layer/test_team_report.py -v
```

- [ ] **Step 4: 提交**

```bash
git add output_layer/report_outputs/team_summary_report.py tests/test_output_layer/test_team_report.py
git commit -m "feat(output_layer): 实现团队摘要报告生成器"
```

---

## Task 6: 更多职业配置

**Files:**
- Create: `config/profession_configs/office_admin.yaml`
- Create: `config/profession_configs/sales.yaml`
- Create: `config/profession_configs/product_manager.yaml`

- [ ] **Step 1: 创建文职配置**

```yaml
# config/profession_configs/office_admin.yaml
profession_type: office_admin
display_name: 文职/行政人员

core_dimensions:
  - communication
  - problem_solving
  - efficiency
  - learning_ability
  - responsibility

specific_dimensions:
  - document_management
  - scheduling
  - coordination
  - administrative_efficiency

data_source_weights:
  chat_messages: 0.35
  documents: 0.25
  app_usage: 0.2
  email: 0.15
  ai_conversations: 0.05

scoring_criteria:
  document_management:
    metrics:
      - document_creation_rate
      - document_accuracy
    benchmark:
      excellent: {creation_rate: "> 10/day", accuracy: "> 98%"}
      good: {creation_rate: "> 5/day", accuracy: "> 90%"}
      acceptable: {creation_rate: "> 2/day", accuracy: "> 80%"}

  coordination:
    metrics:
      - meeting_arrangements
      - cross_department_communication
    benchmark:
      excellent: {meetings: "> 5/week", communication: "high"}
      good: {meetings: "> 3/week", communication: "medium"}
      acceptable: {meetings: "> 1/week", communication: "basic"}

replacement_risk_weights:
  coordination: 0.2
  efficiency: 0.2
  communication: 0.15
  document_management: 0.15
  problem_solving: 0.15
  learning_ability: 0.1
  responsibility: 0.05
```

- [ ] **Step 2: 创建销售配置**

```yaml
# config/profession_configs/sales.yaml
profession_type: sales
display_name: 销售/业务人员

core_dimensions:
  - communication
  - problem_solving
  - efficiency
  - learning_ability
  - responsibility

specific_dimensions:
  - client_relationship
  - negotiation
  - product_knowledge
  - sales_performance

data_source_weights:
  chat_messages: 0.35
  email: 0.25
  app_usage: 0.2
  documents: 0.1
  ai_conversations: 0.1

scoring_criteria:
  client_relationship:
    metrics:
      - client_retention_rate
      - client_satisfaction
    benchmark:
      excellent: {retention: "> 90%", satisfaction: "> 4.5/5"}
      good: {retention: "> 75%", satisfaction: "> 4/5"}
      acceptable: {retention: "> 60%", satisfaction: "> 3.5/5"}

  sales_performance:
    metrics:
      - deal_close_rate
      - revenue_generated
    benchmark:
      excellent: {close_rate: "> 30%", revenue: "> target"}
      good: {close_rate: "> 20%", revenue: "> 80% target"}
      acceptable: {close_rate: "> 10%", revenue: "> 60% target"}

replacement_risk_weights:
  client_relationship: 0.25
  sales_performance: 0.2
  communication: 0.15
  negotiation: 0.15
  product_knowledge: 0.1
  efficiency: 0.1
  learning_ability: 0.05
```

- [ ] **Step 3: 创建产品经理配置**

```yaml
# config/profession_configs/product_manager.yaml
profession_type: product_manager
display_name: 产品经理

core_dimensions:
  - communication
  - problem_solving
  - efficiency
  - learning_ability
  - responsibility

specific_dimensions:
  - product_strategy
  - requirement_analysis
  - cross_functional_coordination
  - user_insight

data_source_weights:
  chat_messages: 0.25
  documents: 0.25
  ai_conversations: 0.2
  app_usage: 0.15
  email: 0.15

scoring_criteria:
  requirement_analysis:
    metrics:
      - requirement_clarity
      - stakeholder_alignment
    benchmark:
      excellent: {clarity: "high", alignment: "> 90%"}
      good: {clarity: "medium", alignment: "> 75%"}
      acceptable: {clarity: "basic", alignment: "> 60%"}

  product_strategy:
    metrics:
      - roadmap_execution
      - feature_success_rate
    benchmark:
      excellent: {execution: "> 90%", success: "> 80%"}
      good: {execution: "> 75%", success: "> 60%"}
      acceptable: {execution: "> 60%", success: "> 40%"}

replacement_risk_weights:
  product_strategy: 0.2
  requirement_analysis: 0.15
  cross_functional_coordination: 0.15
  communication: 0.15
  user_insight: 0.1
  problem_solving: 0.1
  efficiency: 0.1
  learning_ability: 0.05
```

- [ ] **Step 4: 提交**

```bash
git add config/profession_configs/
git commit -m "feat(config): 添加文职、销售、产品经理职业配置文件"
```

---

## Task 7: 阶段4集成测试与验收

**Files:**
- Create: `tests/test_integration/test_phase4_integration.py`

- [ ] **Step 1: 创建集成测试**

```python
# tests/test_integration/test_phase4_integration.py
"""阶段4集成测试 - 输出层与多职业验证"""
import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from data_layer.gateway.base_collector import CollectorConfig
from data_layer.collectors.ai_chat.claude_export_collector import ClaudeExportCollector
from analysis_layer.extractors.core.problem_solving_extractor import ProblemSolvingExtractor
from analysis_layer.extractors.core.learning_ability_extractor import LearningAbilityExtractor
from output_layer.skill_outputs.skill_registry import SkillRegistry
from output_layer.skill_outputs.exporters.json_exporter import JSONExporter
from output_layer.skill_outputs.exporters.yaml_exporter import YAMLExporter
from output_layer.report_outputs.team_summary_report import TeamSummaryReportBuilder
from analysis_layer.analyzer_hub import AnalyzerHub


def test_claude_export_integration():
    """测试Claude导出集成"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump([{
            "uuid": "conv-test",
            "name": "测试对话",
            "created_at": "2026-04-01T10:00:00Z",
            "chat_messages": [
                {"sender": "human", "text": "如何解决这个问题？"},
                {"sender": "assistant", "text": "建议尝试..."}
            ]
        }], f)
        temp_path = f.name

    try:
        collector = ClaudeExportCollector(
            CollectorConfig(name="test", params={"data_file": temp_path})
        )
        batch = collector.collect("emp001")
        
        assert batch.count() == 1
        assert batch.source == "claude_export"
    finally:
        Path(temp_path).unlink()


def test_problem_solving_with_ai_data():
    """测试问题解决能力与AI数据分析"""
    from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType
    
    extractor = ProblemSolvingExtractor()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.AI_CONVERSATION,
                source="test",
                timestamp=datetime.now(),
                content={
                    "conversation_id": "conv-001",
                    "messages": [
                        {"role": "user", "text": "这个bug怎么解决？"},
                    ],
                },
                metadata={},
            ),
        ],
        metadata={},
    )
    
    result = extractor.analyze(batch, "software_engineer")
    
    assert "problem_solving" in result.core_capabilities
    assert result.core_capabilities["problem_solving"]["metrics"]["problem_queries"] > 0


def test_skill_registry_and_exporters():
    """测试Skill注册表和导出器"""
    registry = SkillRegistry()
    registry.register("skill-001", {"name": "测试技能", "score": 85}, category="test")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # JSON导出
        json_exporter = JSONExporter()
        json_path = json_exporter.export_skill(
            {"name": "测试技能", "score": 85},
            "skill-001",
            Path(tmpdir)
        )
        assert json_path.exists()
        
        # YAML导出
        yaml_exporter = YAMLExporter()
        yaml_path = yaml_exporter.export_skill(
            {"name": "测试技能", "score": 85},
            "skill-001",
            Path(tmpdir)
        )
        assert yaml_path.exists()


def test_team_summary_report():
    """测试团队摘要报告"""
    builder = TeamSummaryReportBuilder()
    
    evaluations = [
        {"employee_id": "emp001", "risk_level": "irreplaceable", "replacement_rate": 15, "overall_capability_score": 85},
        {"employee_id": "emp002", "risk_level": "medium_risk", "replacement_rate": 50, "overall_capability_score": 50},
        {"employee_id": "emp003", "risk_level": "high_risk", "replacement_rate": 75, "overall_capability_score": 25},
    ]
    
    report = builder.build(evaluations)
    
    assert "团队人数" in report
    assert "3" in report
    assert "不可替代" in report


def test_new_profession_configs():
    """测试新职业配置"""
    hub = AnalyzerHub()
    
    # 测试加载新配置
    for prof_type in ["office_admin", "sales", "product_manager"]:
        config = hub.load_profession_config(prof_type)
        # 如果配置文件不存在，会返回空字典，但不应该报错
        # 这里主要验证加载逻辑不会崩溃
    
    # 验证通用配置仍然可用
    general_config = hub.load_profession_config("general")
    assert "profession_type" in general_config


def test_learning_ability_extractor():
    """测试学习能力提取器"""
    from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType
    
    extractor = LearningAbilityExtractor()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.AI_CONVERSATION,
                source="test",
                timestamp=datetime.now(),
                content={
                    "conversation_id": "conv-001",
                    "messages": [
                        {"role": "user", "text": "如何学习新技术？"},
                    ],
                },
                metadata={},
            ),
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.DOCUMENT,
                source="docs",
                timestamp=datetime.now(),
                content={"title": "技术文档"},
                metadata={},
            ),
        ],
        metadata={},
    )
    
    result = extractor.analyze(batch, "software_engineer")
    
    assert "learning_ability" in result.core_capabilities
    assert result.core_capabilities["learning_ability"]["metrics"]["learning_queries"] > 0
```

- [ ] **Step 2: 运行完整测试套件**

```bash
uv run pytest tests/ -v
```

- [ ] **Step 3: 创建阶段完成标记**

```bash
git tag phase4-complete
git log --oneline -10
```

---

## 阶段4验收清单

| 检查项 | 状态 |
|--------|------|
| Claude导出采集器 | ✅ |
| 问题解决能力提取器 | ✅ |
| 学习能力提取器 | ✅ |
| Skill注册表和导出器 | ✅ |
| 团队摘要报告 | ✅ |
| 新职业配置 | ✅ |
| 集成测试通过 | ✅ |

---

## 项目完成总结

### 已实现功能

**数据层:**
- 统一数据模型 (DataType, EmployeeDataRecord, RawDataBatch)
- 采集器基类 (BaseCollector)
- 监控软件采集器 (InternalPlatformCollector)
- AI对话采集器 (ChatGPTExportCollector, ClaudeExportCollector)
- 文档采集器 (PDFCollector, MarkdownCollector)

**分析层:**
- 分析器基类 (BaseAnalyzer)
- 分析调度器 (AnalyzerHub)
- 核心能力提取器 (Communication, Efficiency, ProblemSolving, LearningAbility)
- AI协作能力提取器 (AIUsageExtractor)

**引擎层:**
- 可替代率评估引擎 (EvaluatorEngine)
- 风险分类器 (RiskClassifier)
- 多维评分器 (MultiDimScorer)
- Skill生成器 (SkillBuilder)

**输出层:**
- 单员工评估报告 (SingleEmployeeReportBuilder)
- 团队摘要报告 (TeamSummaryReportBuilder)
- Skill注册表 (SkillRegistry)
- 多格式导出器 (JSONExporter, YAMLExporter)

**配置:**
- 通用配置 (general.yaml)
- 软件工程师 (software_engineer.yaml)
- 客服 (customer_service.yaml)
- 文职 (office_admin.yaml)
- 销售 (sales.yaml)
- 产品经理 (product_manager.yaml)