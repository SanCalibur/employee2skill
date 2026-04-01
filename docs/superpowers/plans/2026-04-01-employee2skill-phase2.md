# employee2skill 阶段2：分析层与核心引擎 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现分析层核心提取器、能力抽取引擎基础流程、可替代率评估引擎评分模块，输出第一版能力Skill和评估报告。

**Architecture:** 在阶段1数据层基础上，构建分析层（提取器）和引擎层（能力抽取、可替代率评估）。采用职业配置驱动架构，支持多种职业类型。

**Tech Stack:** Python 3.9+, Pydantic, YAML, pytest

---

## 文件结构概览

```
employee2skill/
│
├── analysis_layer/
│   ├── __init__.py               # 新建
│   ├── analyzer_hub.py           # 新建
│   ├── base_analyzer.py          # 新建
│   │
│   ├── extractors/
│   │   ├── __init__.py           # 新建
│   │   ├── core/
│   │   │   ├── __init__.py       # 新建
│   │   │   ├── communication_extractor.py    # 新建
│   │   │   ├── problem_solving_extractor.py  # 新建
│   │   │   ├── efficiency_extractor.py       # 新建
│   │   │   └── learning_ability_extractor.py # 新建
│   │   │
│   │   └── ai_interaction/
│   │       ├── __init__.py       # 新建
│   │       └── ai_usage_extractor.py        # 新建
│   │
│   └── prompts/
│       ├── core_extraction_prompt.md    # 新建
│       └── ai_interaction_prompt.md      # 新建
│
├── engine_layer/
│   ├── __init__.py               # 新建
│   │
│   ├── capability_extractor/
│   │   ├── __init__.py           # 新建
│   │   ├── extractor_engine.py   # 新建
│   │   ├── abstraction/
│   │   │   ├── __init__.py       # 新建
│   │   │   ├── pattern_generalizer.py    # 新建
│   │   │   └── template_generator.py     # 新建
│   │   │
│   │   └── skill_output/
│   │       ├── __init__.py       # 新建
│   │       ├── skill_builder.py            # 新建
│   │       └── training_skill_builder.py   # 新建
│   │
│   └── replacement_evaluator/
│       ├── __init__.py           # 新建
│       ├── evaluator_engine.py   # 新建
│       ├── scoring/
│       │   ├── __init__.py       # 新建
│       │   ├── multi_dim_scorer.py         # 新建
│       │   └── weighted_aggregator.py      # 新建
│       │
│       └── risk_assessment/
│           ├── __init__.py       # 新建
│           └── risk_classifier.py          # 新建
│
├── output_layer/
│   ├── __init__.py               # 新建
│   ├── output_hub.py             # 新建
│   └── report_outputs/
│       ├── __init__.py           # 新建
│       └── single_employee_report.py      # 新建
│
├── config/
│   └── profession_configs/
│       ├── customer_service.yaml # 新建
│       └── software_engineer.yaml# 新建
│
└── tests/
    ├── test_analysis_layer/
    │   ├── __init__.py           # 新建
    │   ├── test_analyzer_hub.py  # 新建
    │   ├── test_core_extractors.py         # 新建
    │   └── test_ai_extractor.py            # 新建
    │
    ├── test_engine_layer/
    │   ├── __init__.py           # 新建
    │   ├── test_extractor_engine.py         # 新建
    │   ├── test_evaluator_engine.py         # 新建
    │   └── test_skill_builder.py            # 新建
    │
    └── test_output_layer/
        ├── __init__.py           # 新建
        └── test_report_builder.py           # 新建
```

---

## Task 1: 分析层基础架构

**Files:**
- Create: `analysis_layer/__init__.py`
- Create: `analysis_layer/base_analyzer.py`
- Create: `analysis_layer/analyzer_hub.py`
- Create: `tests/test_analysis_layer/__init__.py`
- Create: `tests/test_analysis_layer/test_analyzer_hub.py`

- [ ] **Step 1: 创建 analysis_layer/__init__.py**

```python
"""分析层模块"""
from .base_analyzer import BaseAnalyzer, AnalysisResult
from .analyzer_hub import AnalyzerHub

__all__ = ["BaseAnalyzer", "AnalysisResult", "AnalyzerHub"]
```

- [ ] **Step 2: 创建 base_analyzer.py**

```python
# analysis_layer/base_analyzer.py
"""分析器基类定义"""
from abc import ABC, abstractmethod
from typing import Any
from pydantic import BaseModel

from data_layer.standardization.data_models import RawDataBatch


class AnalysisResult(BaseModel):
    """分析结果标准格式"""
    employee_id: str
    profession_type: str = "general"
    core_capabilities: dict[str, Any] = {}
    specific_capabilities: dict[str, Any] = {}
    behavior_patterns: dict[str, Any] = {}
    ai_collaboration: dict[str, Any] = {}
    confidence: float = 0.0
    metadata: dict[str, Any] = {}


class BaseAnalyzer(ABC):
    """分析器基类"""
    
    @abstractmethod
    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """执行分析"""
        pass
    
    @abstractmethod
    def get_supported_dimensions(self) -> list[str]:
        """返回支持的分析维度"""
        pass
```

- [ ] **Step 3: 创建 analyzer_hub.py**

```python
# analysis_layer/analyzer_hub.py
"""分析调度器"""
from pathlib import Path
from typing import Optional
import yaml

from data_layer.standardization.data_models import RawDataBatch
from .base_analyzer import AnalysisResult


class AnalyzerHub:
    """协调多个分析器，按数据类型和职业配置分派"""
    
    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path("config/profession_configs")
        self._profession_configs = {}
        self._analyzers = {}
    
    def load_profession_config(self, profession_type: str) -> dict:
        """加载职业配置"""
        if profession_type in self._profession_configs:
            return self._profession_configs[profession_type]
        
        config_path = self.config_dir / f"{profession_type}.yaml"
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
            self._profession_configs[profession_type] = config
            return config
        
        # 返回通用配置
        return self._profession_configs.get("general", {})
    
    def analyze_employee(self, batch: RawDataBatch, profession_type: str = "general") -> AnalysisResult:
        """分析员工数据"""
        config = self.load_profession_config(profession_type)
        
        # 构建基础结果
        result = AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            metadata={"source_count": batch.count(), "sources": [batch.source]}
        )
        
        # TODO: 分派到具体分析器
        # 当前返回基础结果，后续任务实现
        
        return result
```

- [ ] **Step 4: 创建测试文件**

```python
# tests/test_analysis_layer/test_analyzer_hub.py
"""测试分析调度器"""
import pytest
from pathlib import Path
import tempfile
import yaml

from analysis_layer.analyzer_hub import AnalyzerHub
from analysis_layer.base_analyzer import AnalysisResult
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType
from datetime import datetime


def test_analyzer_hub_init():
    """测试初始化"""
    hub = AnalyzerHub()
    assert hub.config_dir is not None


def test_analyzer_hub_load_profession_config():
    """测试加载职业配置"""
    hub = AnalyzerHub()
    config = hub.load_profession_config("general")
    
    assert "profession_type" in config
    assert config["profession_type"] == "general"


def test_analyzer_hub_analyze_employee():
    """测试员工数据分析"""
    hub = AnalyzerHub()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="test",
                timestamp=datetime.now(),
                content={"text": "测试消息"},
                metadata={},
            )
        ],
        metadata={},
    )
    
    result = hub.analyze_employee(batch, "general")
    
    assert result.employee_id == "emp001"
    assert result.profession_type == "general"


def test_analyzer_hub_custom_config_dir():
    """测试自定义配置目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        
        # 创建测试配置
        test_config = {
            "profession_type": "test_prof",
            "display_name": "测试职业",
            "core_dimensions": ["test_dim"],
        }
        (config_dir / "test_prof.yaml").write_text(yaml.dump(test_config), encoding="utf-8")
        
        hub = AnalyzerHub(config_dir=config_dir)
        config = hub.load_profession_config("test_prof")
        
        assert config["profession_type"] == "test_prof"
```

- [ ] **Step 5: 运行测试**

```bash
uv run pytest tests/test_analysis_layer/ -v
```

- [ ] **Step 6: 提交**

```bash
git add analysis_layer/ tests/test_analysis_layer/
git commit -m "feat(analysis_layer): 实现分析层基础架构 BaseAnalyzer 和 AnalyzerHub"
```

---

## Task 2: 核心能力提取器实现

**Files:**
- Create: `analysis_layer/extractors/__init__.py`
- Create: `analysis_layer/extractors/core/__init__.py`
- Create: `analysis_layer/extractors/core/communication_extractor.py`
- Create: `analysis_layer/extractors/core/efficiency_extractor.py`
- Create: `tests/test_analysis_layer/test_core_extractors.py`

- [ ] **Step 1: 创建核心提取器**

```python
# analysis_layer/extractors/core/communication_extractor.py
"""沟通能力提取器"""
from typing import Any
import re

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class CommunicationExtractor(BaseAnalyzer):
    """沟通表达能力提取器"""
    
    def get_supported_dimensions(self) -> list[str]:
        return ["communication"]
    
    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析沟通能力"""
        messages = [r for r in batch.records if r.data_type == DataType.CHAT_MESSAGE]
        
        if not messages:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                core_capabilities={"communication": self._empty_result()},
                confidence=0.0,
            )
        
        # 提取沟通特征
        total_messages = len(messages)
        total_length = sum(len(r.content.get("text", "")) for r in messages)
        avg_length = total_length / total_messages if total_messages > 0 else 0
        
        # 分析回复时间
        timestamps = sorted([r.timestamp for r in messages])
        
        # 计算沟通评分
        score = self._calculate_score(total_messages, avg_length)
        
        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "message_count": total_messages,
                "avg_message_length": round(avg_length, 1),
                "total_characters": total_length,
            },
            "evidence": [
                f"共{total_messages}条消息",
                f"平均消息长度{round(avg_length, 1)}字符",
            ],
        }
        
        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            core_capabilities={"communication": result},
            confidence=min(1.0, total_messages / 100),  # 100条消息达到100%置信度
        )
    
    def _empty_result(self) -> dict:
        return {
            "score": 0,
            "level": "unknown",
            "metrics": {},
            "evidence": ["数据不足"],
        }
    
    def _calculate_score(self, message_count: int, avg_length: float) -> int:
        """计算沟通评分"""
        # 基于消息量和平均长度计算
        base = min(50, message_count / 2)  # 消息量贡献
        length_score = min(30, avg_length / 5)  # 平均长度贡献
        return int(min(100, base + length_score + 20))
    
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

- [ ] **Step 2: 创建效率提取器**

```python
# analysis_layer/extractors/core/efficiency_extractor.py
"""效率能力提取器"""
from typing import Any

from data_layer.standardization.data_models import RawDataBatch, DataType
from analysis_layer.base_analyzer import BaseAnalyzer, AnalysisResult


class EfficiencyExtractor(BaseAnalyzer):
    """工作效率提取器"""
    
    def get_supported_dimensions(self) -> list[str]:
        return ["efficiency"]
    
    def analyze(self, batch: RawDataBatch, profession_type: str) -> AnalysisResult:
        """分析工作效率"""
        records = batch.records
        
        if not records:
            return AnalysisResult(
                employee_id=batch.employee_id,
                profession_type=profession_type,
                core_capabilities={"efficiency": self._empty_result()},
                confidence=0.0,
            )
        
        # 按类型统计
        type_counts = {}
        for r in records:
            dtype = r.data_type.value
            type_counts[dtype] = type_counts.get(dtype, 0) + 1
        
        total_count = len(records)
        
        # 计算效率评分
        score = self._calculate_score(total_count, type_counts)
        
        result = {
            "score": score,
            "level": self._get_level(score),
            "metrics": {
                "total_records": total_count,
                "type_distribution": type_counts,
            },
            "evidence": [
                f"共{total_count}条数据记录",
                f"数据类型: {', '.join(type_counts.keys())}",
            ],
        }
        
        return AnalysisResult(
            employee_id=batch.employee_id,
            profession_type=profession_type,
            core_capabilities={"efficiency": result},
            confidence=min(1.0, total_count / 50),
        )
    
    def _empty_result(self) -> dict:
        return {"score": 0, "level": "unknown", "metrics": {}, "evidence": ["数据不足"]}
    
    def _calculate_score(self, total: int, type_counts: dict) -> int:
        base = min(40, total / 5)
        diversity = min(30, len(type_counts) * 10)
        return int(min(100, base + diversity + 30))
    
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

- [ ] **Step 3: 创建测试**

```python
# tests/test_analysis_layer/test_core_extractors.py
"""测试核心能力提取器"""
import pytest
from datetime import datetime

from analysis_layer.extractors.core.communication_extractor import CommunicationExtractor
from analysis_layer.extractors.core.efficiency_extractor import EfficiencyExtractor
from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType


def test_communication_extractor_dimensions():
    """测试沟通提取器支持的维度"""
    extractor = CommunicationExtractor()
    assert "communication" in extractor.get_supported_dimensions()


def test_communication_extractor_analyze():
    """测试沟通能力分析"""
    extractor = CommunicationExtractor()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="test",
                timestamp=datetime.now(),
                content={"text": "这是一条测试消息"},
                metadata={},
            )
            for _ in range(10)
        ],
        metadata={},
    )
    
    result = extractor.analyze(batch, "general")
    
    assert result.employee_id == "emp001"
    assert "communication" in result.core_capabilities
    assert result.core_capabilities["communication"]["score"] > 0


def test_communication_extractor_empty():
    """测试空数据处理"""
    extractor = CommunicationExtractor()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp002",
        records=[],
        metadata={},
    )
    
    result = extractor.analyze(batch, "general")
    
    assert result.core_capabilities["communication"]["level"] == "unknown"


def test_efficiency_extractor_dimensions():
    """测试效率提取器支持的维度"""
    extractor = EfficiencyExtractor()
    assert "efficiency" in extractor.get_supported_dimensions()


def test_efficiency_extractor_analyze():
    """测试效率分析"""
    extractor = EfficiencyExtractor()
    
    batch = RawDataBatch(
        source="test",
        employee_id="emp001",
        records=[
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.DOCUMENT,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            )
            for _ in range(5)
        ] + [
            EmployeeDataRecord(
                employee_id="emp001",
                data_type=DataType.CHAT_MESSAGE,
                source="test",
                timestamp=datetime.now(),
                content={},
                metadata={},
            )
            for _ in range(5)
        ],
        metadata={},
    )
    
    result = extractor.analyze(batch, "general")
    
    assert "efficiency" in result.core_capabilities
    assert result.core_capabilities["efficiency"]["metrics"]["total_records"] == 10
```

- [ ] **Step 4: 运行测试**

```bash
uv run pytest tests/test_analysis_layer/test_core_extractors.py -v
```

- [ ] **Step 5: 提交**

```bash
git add analysis_layer/extractors/ tests/test_analysis_layer/test_core_extractors.py
git commit -m "feat(analysis_layer): 实现核心能力提取器 CommunicationExtractor 和 EfficiencyExtractor"
```

---

## Task 3: 职业配置扩展

**Files:**
- Create: `config/profession_configs/software_engineer.yaml`
- Create: `config/profession_configs/customer_service.yaml`

- [ ] **Step 1: 创建软件工程师配置**

```yaml
# config/profession_configs/software_engineer.yaml
profession_type: software_engineer
display_name: 软件/技术开发人员

core_dimensions:
  - communication
  - problem_solving
  - efficiency
  - learning_ability
  - responsibility

specific_dimensions:
  - coding_quality
  - code_review
  - system_design
  - troubleshooting

data_source_weights:
  chat_messages: 0.25
  code_commits: 0.25
  app_usage: 0.15
  ai_conversations: 0.2
  documents: 0.1
  email: 0.05

scoring_criteria:
  coding_quality:
    metrics:
      - code_commit_frequency
      - code_review_pass_rate
    benchmark:
      excellent: {commit_freq: "> 5/week", review_pass: "> 90%"}
      good: {commit_freq: "> 3/week", review_pass: "> 75%"}
      acceptable: {commit_freq: "> 1/week", review_pass: "> 60%"}

  problem_solving:
    metrics:
      - issue_resolution_time
      - bug_fix_rate
    benchmark:
      excellent: {resolution_time: "< 4h", fix_rate: "> 95%"}
      good: {resolution_time: "< 8h", fix_rate: "> 80%"}
      acceptable: {resolution_time: "< 24h", fix_rate: "> 60%"}

replacement_risk_weights:
  coding_quality: 0.2
  problem_solving: 0.2
  system_design: 0.15
  efficiency: 0.15
  learning_ability: 0.15
  communication: 0.1
  responsibility: 0.05
```

- [ ] **Step 2: 创建客服配置**

```yaml
# config/profession_configs/customer_service.yaml
profession_type: customer_service
display_name: 客服/客户支持

core_dimensions:
  - communication
  - problem_solving
  - efficiency
  - learning_ability
  - responsibility

specific_dimensions:
  - response_quality
  - product_knowledge
  - conflict_handling
  - customer_satisfaction

data_source_weights:
  chat_messages: 0.4
  app_usage: 0.2
  ai_conversations: 0.15
  documents: 0.15
  email: 0.1

scoring_criteria:
  response_quality:
    metrics:
      - response_time_avg
      - first_contact_resolution_rate
    benchmark:
      excellent: {response_time: "< 2min", fcr_rate: "> 80%"}
      good: {response_time: "< 5min", fcr_rate: "> 60%"}
      acceptable: {response_time: "< 10min", fcr_rate: "> 40%"}

  product_knowledge:
    metrics:
      - correct_info_rate
      - doc_lookup_frequency
    benchmark:
      excellent: {correct_rate: "> 95%", doc_lookup: "< 2/day"}
      good: {correct_rate: "> 85%", doc_lookup: "< 5/day"}
      acceptable: {correct_rate: "> 70%", doc_lookup: "< 10/day"}

replacement_risk_weights:
  product_knowledge: 0.25
  response_quality: 0.2
  conflict_handling: 0.15
  efficiency: 0.15
  communication: 0.1
  learning_ability: 0.1
  responsibility: 0.05
```

- [ ] **Step 3: 提交**

```bash
git add config/profession_configs/
git commit -m "feat(config): 添加软件工程师和客服职业配置文件"
```

---

## Task 4: 可替代率评估引擎基础实现

**Files:**
- Create: `engine_layer/__init__.py`
- Create: `engine_layer/replacement_evaluator/__init__.py`
- Create: `engine_layer/replacement_evaluator/evaluator_engine.py`
- Create: `engine_layer/replacement_evaluator/scoring/__init__.py`
- Create: `engine_layer/replacement_evaluator/scoring/multi_dim_scorer.py`
- Create: `engine_layer/replacement_evaluator/risk_assessment/__init__.py`
- Create: `engine_layer/replacement_evaluator/risk_assessment/risk_classifier.py`
- Create: `tests/test_engine_layer/__init__.py`
- Create: `tests/test_engine_layer/test_evaluator_engine.py`

- [ ] **Step 1: 创建评估引擎**

```python
# engine_layer/replacement_evaluator/evaluator_engine.py
"""可替代率评估引擎"""
from typing import Optional
from pathlib import Path
import yaml

from analysis_layer.base_analyzer import AnalysisResult


class ReplacementEvaluation:
    """可替代率评估结果"""
    employee_id: str
    replacement_rate: int  # 0-100
    risk_level: str  # irreplaceable, low_risk, medium_risk, high_risk, easy_replace
    overall_capability_score: int
    dimension_scores: dict
    risk_factors: dict
    evidence: list
    recommendations: list
    
    def __init__(self, **kwargs):
        self.employee_id = kwargs.get("employee_id", "")
        self.replacement_rate = kwargs.get("replacement_rate", 50)
        self.risk_level = kwargs.get("risk_level", "medium_risk")
        self.overall_capability_score = kwargs.get("overall_capability_score", 50)
        self.dimension_scores = kwargs.get("dimension_scores", {})
        self.risk_factors = kwargs.get("risk_factors", {})
        self.evidence = kwargs.get("evidence", [])
        self.recommendations = kwargs.get("recommendations", [])
    
    def to_dict(self) -> dict:
        return {
            "employee_id": self.employee_id,
            "replacement_rate": self.replacement_rate,
            "risk_level": self.risk_level,
            "overall_capability_score": self.overall_capability_score,
            "dimension_scores": self.dimension_scores,
            "risk_factors": self.risk_factors,
            "evidence": self.evidence,
            "recommendations": self.recommendations,
        }


class EvaluatorEngine:
    """可替代率评估引擎"""
    
    RISK_THRESHOLDS = {
        "irreplaceable": 20,
        "low_risk": 40,
        "medium_risk": 60,
        "high_risk": 80,
        "easy_replace": 100,
    }
    
    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path("config/profession_configs")
        self._configs = {}
    
    def evaluate(self, analysis_result: AnalysisResult) -> ReplacementEvaluation:
        """执行可替代率评估"""
        config = self._load_config(analysis_result.profession_type)
        
        # 计算各维度分数
        dimension_scores = self._calculate_dimension_scores(analysis_result)
        
        # 计算综合能力分数
        overall_score = self._calculate_overall_score(dimension_scores, config)
        
        # 计算可替代率
        replacement_rate = self._calculate_replacement_rate(overall_score)
        
        # 确定风险等级
        risk_level = self._classify_risk(replacement_rate)
        
        # 收集证据
        evidence = self._collect_evidence(analysis_result)
        
        return ReplacementEvaluation(
            employee_id=analysis_result.employee_id,
            replacement_rate=replacement_rate,
            risk_level=risk_level,
            overall_capability_score=overall_score,
            dimension_scores=dimension_scores,
            risk_factors={},
            evidence=evidence,
            recommendations=[],
        )
    
    def _load_config(self, profession_type: str) -> dict:
        if profession_type in self._configs:
            return self._configs[profession_type]
        
        config_path = self.config_dir / f"{profession_type}.yaml"
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                self._configs[profession_type] = yaml.safe_load(f)
                return self._configs[profession_type]
        
        return {}
    
    def _calculate_dimension_scores(self, result: AnalysisResult) -> dict:
        scores = {}
        
        for dim, data in result.core_capabilities.items():
            if isinstance(data, dict) and "score" in data:
                scores[dim] = data["score"]
        
        for dim, data in result.specific_capabilities.items():
            if isinstance(data, dict) and "score" in data:
                scores[dim] = data["score"]
        
        return scores
    
    def _calculate_overall_score(self, scores: dict, config: dict) -> int:
        if not scores:
            return 50
        
        weights = config.get("replacement_risk_weights", {})
        if not weights:
            return int(sum(scores.values()) / len(scores))
        
        weighted_sum = 0
        total_weight = 0
        
        for dim, score in scores.items():
            weight = weights.get(dim, 0.1)
            weighted_sum += score * weight
            total_weight += weight
        
        return int(weighted_sum / total_weight) if total_weight > 0 else 50
    
    def _calculate_replacement_rate(self, overall_score: int) -> int:
        # 能力分数越高，可替代率越低
        return max(0, min(100, 100 - overall_score))
    
    def _classify_risk(self, rate: int) -> str:
        if rate < self.RISK_THRESHOLDS["irreplaceable"]:
            return "irreplaceable"
        elif rate < self.RISK_THRESHOLDS["low_risk"]:
            return "low_risk"
        elif rate < self.RISK_THRESHOLDS["medium_risk"]:
            return "medium_risk"
        elif rate < self.RISK_THRESHOLDS["high_risk"]:
            return "high_risk"
        else:
            return "easy_replace"
    
    def _collect_evidence(self, result: AnalysisResult) -> list:
        evidence = []
        for dim, data in result.core_capabilities.items():
            if isinstance(data, dict) and "evidence" in data:
                evidence.extend(data["evidence"])
        return evidence
```

- [ ] **Step 2: 创建测试**

```python
# tests/test_engine_layer/test_evaluator_engine.py
"""测试可替代率评估引擎"""
import pytest
from datetime import datetime

from engine_layer.replacement_evaluator.evaluator_engine import EvaluatorEngine, ReplacementEvaluation
from analysis_layer.base_analyzer import AnalysisResult


def test_evaluator_engine_init():
    """测试初始化"""
    engine = EvaluatorEngine()
    assert engine.config_dir is not None


def test_evaluator_engine_evaluate():
    """测试评估"""
    engine = EvaluatorEngine()
    
    analysis = AnalysisResult(
        employee_id="emp001",
        profession_type="general",
        core_capabilities={
            "communication": {"score": 80, "level": "good", "evidence": ["测试证据"]},
            "efficiency": {"score": 70, "level": "good", "evidence": ["效率高"]},
        },
        specific_capabilities={},
        confidence=0.8,
    )
    
    result = engine.evaluate(analysis)
    
    assert result.employee_id == "emp001"
    assert 0 <= result.replacement_rate <= 100
    assert result.risk_level in ["irreplaceable", "low_risk", "medium_risk", "high_risk", "easy_replace"]


def test_evaluator_engine_risk_classification():
    """测试风险等级分类"""
    engine = EvaluatorEngine()
    
    # 不可替代
    assert engine._classify_risk(10) == "irreplaceable"
    
    # 低风险
    assert engine._classify_risk(30) == "low_risk"
    
    # 中风险
    assert engine._classify_risk(50) == "medium_risk"
    
    # 高风险
    assert engine._classify_risk(70) == "high_risk"
    
    # 易于替代
    assert engine._classify_risk(90) == "easy_replace"


def test_replacement_evaluation_to_dict():
    """测试评估结果转字典"""
    eval_result = ReplacementEvaluation(
        employee_id="emp001",
        replacement_rate=35,
        risk_level="low_risk",
        overall_capability_score=65,
        dimension_scores={"communication": 80},
        risk_factors={},
        evidence=["测试"],
        recommendations=[],
    )
    
    d = eval_result.to_dict()
    
    assert d["employee_id"] == "emp001"
    assert d["replacement_rate"] == 35
    assert d["risk_level"] == "low_risk"
```

- [ ] **Step 3: 运行测试**

```bash
uv run pytest tests/test_engine_layer/test_evaluator_engine.py -v
```

- [ ] **Step 4: 提交**

```bash
git add engine_layer/ tests/test_engine_layer/
git commit -m "feat(engine_layer): 实现可替代率评估引擎 EvaluatorEngine"
```

---

## Task 5: 能力Skill生成器基础实现

**Files:**
- Create: `engine_layer/capability_extractor/__init__.py`
- Create: `engine_layer/capability_extractor/extractor_engine.py`
- Create: `engine_layer/capability_extractor/skill_output/__init__.py`
- Create: `engine_layer/capability_extractor/skill_output/skill_builder.py`
- Create: `tests/test_engine_layer/test_skill_builder.py`

- [ ] **Step 1: 创建Skill生成器**

```python
# engine_layer/capability_extractor/skill_output/skill_builder.py
"""Skill构建器"""
from typing import Optional
from datetime import datetime


class SkillBuilder:
    """能力Skill构建器"""
    
    def build_training_skill(
        self,
        capability_name: str,
        capability_data: dict,
        source_employee: Optional[str] = None,
    ) -> str:
        """构建培训形态Skill"""
        lines = [
            f"# {capability_name}",
            "",
            "## 学习目标",
            f"完成本模块后，你将掌握 {capability_name} 的核心技能。",
            "",
            "## 核心要点",
        ]
        
        # 添加核心要点
        if "evidence" in capability_data:
            for evidence in capability_data["evidence"][:5]:
                lines.append(f"- {evidence}")
        
        lines.extend([
            "",
            "## 评估标准",
            f"- 能力评分: {capability_data.get('score', 'N/A')}/100",
            f"- 能力等级: {capability_data.get('level', 'N/A')}",
        ])
        
        if source_employee:
            lines.extend([
                "",
                f"**来源**: {source_employee}",
            ])
        
        return "\n".join(lines)
    
    def build_knowledge_skill(
        self,
        capability_name: str,
        capability_data: dict,
    ) -> str:
        """构建知识库形态Skill"""
        lines = [
            f"# {capability_name}",
            "",
            f"> 能力等级: {capability_data.get('level', 'N/A')} | 评分: {capability_data.get('score', 'N/A')}/100",
            "",
            "## 概述",
            f"本能力模块描述了 {capability_name} 的核心要素。",
            "",
            "## 关键指标",
        ]
        
        metrics = capability_data.get("metrics", {})
        for key, value in metrics.items():
            lines.append(f"- **{key}**: {value}")
        
        return "\n".join(lines)
    
    def build_handover_skill(
        self,
        employee_id: str,
        employee_name: str,
        analysis_result: dict,
    ) -> str:
        """构建交接形态Skill"""
        lines = [
            f"# {employee_name} 能力交接文档",
            "",
            f"**员工ID**: {employee_id}",
            f"**生成日期**: {datetime.now().strftime('%Y-%m-%d')}",
            "",
            "## 核心能力概览",
            "",
        ]
        
        core_caps = analysis_result.get("core_capabilities", {})
        for cap_name, cap_data in core_caps.items():
            if isinstance(cap_data, dict):
                score = cap_data.get("score", "N/A")
                level = cap_data.get("level", "N/A")
                lines.append(f"- **{cap_name}**: {score}分 ({level})")
        
        return "\n".join(lines)
```

- [ ] **Step 2: 创建测试**

```python
# tests/test_engine_layer/test_skill_builder.py
"""测试Skill构建器"""
import pytest

from engine_layer.capability_extractor.skill_output.skill_builder import SkillBuilder


def test_skill_builder_build_training_skill():
    """测试构建培训形态Skill"""
    builder = SkillBuilder()
    
    skill = builder.build_training_skill(
        capability_name="沟通能力",
        capability_data={
            "score": 85,
            "level": "good",
            "evidence": ["消息响应及时", "表达清晰"],
        },
        source_employee="张三",
    )
    
    assert "# 沟通能力" in skill
    assert "学习目标" in skill
    assert "消息响应及时" in skill
    assert "张三" in skill


def test_skill_builder_build_knowledge_skill():
    """测试构建知识库形态Skill"""
    builder = SkillBuilder()
    
    skill = builder.build_knowledge_skill(
        capability_name="工作效率",
        capability_data={
            "score": 90,
            "level": "excellent",
            "metrics": {
                "total_records": 150,
                "avg_response_time": "5min",
            },
        },
    )
    
    assert "# 工作效率" in skill
    assert "excellent" in skill
    assert "150" in skill


def test_skill_builder_build_handover_skill():
    """测试构建交接形态Skill"""
    builder = SkillBuilder()
    
    skill = builder.build_handover_skill(
        employee_id="emp001",
        employee_name="张三",
        analysis_result={
            "core_capabilities": {
                "communication": {"score": 80, "level": "good"},
                "efficiency": {"score": 75, "level": "good"},
            },
        },
    )
    
    assert "张三" in skill
    assert "emp001" in skill
    assert "核心能力概览" in skill
    assert "communication" in skill
```

- [ ] **Step 3: 运行测试**

```bash
uv run pytest tests/test_engine_layer/test_skill_builder.py -v
```

- [ ] **Step 4: 提交**

```bash
git add engine_layer/capability_extractor/ tests/test_engine_layer/test_skill_builder.py
git commit -m "feat(engine_layer): 实现能力Skill生成器 SkillBuilder"
```

---

## Task 6: 输出层基础实现

**Files:**
- Create: `output_layer/__init__.py`
- Create: `output_layer/report_outputs/__init__.py`
- Create: `output_layer/report_outputs/single_employee_report.py`
- Create: `tests/test_output_layer/__init__.py`
- Create: `tests/test_output_layer/test_report_builder.py`

- [ ] **Step 1: 创建报告生成器**

```python
# output_layer/report_outputs/single_employee_report.py
"""单员工评估报告生成器"""
from datetime import datetime
from typing import Optional

from engine_layer.replacement_evaluator.evaluator_engine import ReplacementEvaluation
from analysis_layer.base_analyzer import AnalysisResult


class SingleEmployeeReportBuilder:
    """单员工评估报告构建器"""
    
    def build(
        self,
        evaluation: ReplacementEvaluation,
        analysis_result: Optional[AnalysisResult] = None,
    ) -> str:
        """生成单员工评估报告"""
        lines = [
            f"# 员工可替代率评估报告",
            "",
            "## 基本信息",
            "",
            f"| 项目 | 内容 |",
            f"|------|------|",
            f"| 员工ID | {evaluation.employee_id} |",
            f"| 评估日期 | {datetime.now().strftime('%Y-%m-%d')} |",
            f"| 职业类型 | {analysis_result.profession_type if analysis_result else 'general'} |",
            "",
            "## 评估结论",
            "",
            f"| 指标 | 结果 |",
            f"|------|------|",
            f"| **可替代率** | {evaluation.replacement_rate}% |",
            f"| **风险等级** | {self._format_risk_level(evaluation.risk_level)} |",
            f"| **综合能力分数** | {evaluation.overall_capability_score}/100 |",
            "",
            "## 维度评分详情",
            "",
            f"| 维度 | 评分 | 等级 |",
            f"|------|------|------|",
        ]
        
        for dim, score in evaluation.dimension_scores.items():
            level = self._get_level(score)
            lines.append(f"| {dim} | {score} | {level} |")
        
        if evaluation.evidence:
            lines.extend([
                "",
                "## 证据支持",
                "",
            ])
            for ev in evaluation.evidence[:10]:
                lines.append(f"- {ev}")
        
        return "\n".join(lines)
    
    def _format_risk_level(self, level: str) -> str:
        mapping = {
            "irreplaceable": "❌ 不可替代",
            "low_risk": "🟢 低风险",
            "medium_risk": "🟡 中风险",
            "high_risk": "🟠 高风险",
            "easy_replace": "🔴 易于替代",
        }
        return mapping.get(level, level)
    
    def _get_level(self, score: int) -> str:
        if score >= 85:
            return "优秀"
        elif score >= 70:
            return "良好"
        elif score >= 50:
            return "合格"
        else:
            return "待提升"
```

- [ ] **Step 2: 创建测试**

```python
# tests/test_output_layer/test_report_builder.py
"""测试报告生成器"""
import pytest

from output_layer.report_outputs.single_employee_report import SingleEmployeeReportBuilder
from engine_layer.replacement_evaluator.evaluator_engine import ReplacementEvaluation
from analysis_layer.base_analyzer import AnalysisResult


def test_report_builder_build():
    """测试报告生成"""
    builder = SingleEmployeeReportBuilder()
    
    evaluation = ReplacementEvaluation(
        employee_id="emp001",
        replacement_rate=35,
        risk_level="low_risk",
        overall_capability_score=65,
        dimension_scores={"communication": 80, "efficiency": 70},
        risk_factors={},
        evidence=["测试证据1", "测试证据2"],
        recommendations=[],
    )
    
    report = builder.build(evaluation)
    
    assert "emp001" in report
    assert "35%" in report
    assert "低风险" in report
    assert "communication" in report


def test_report_builder_format_risk_level():
    """测试风险等级格式化"""
    builder = SingleEmployeeReportBuilder()
    
    assert "不可替代" in builder._format_risk_level("irreplaceable")
    assert "低风险" in builder._format_risk_level("low_risk")
    assert "中风险" in builder._format_risk_level("medium_risk")
    assert "高风险" in builder._format_risk_level("high_risk")
    assert "易于替代" in builder._format_risk_level("easy_replace")
```

- [ ] **Step 3: 运行测试**

```bash
uv run pytest tests/test_output_layer/ -v
```

- [ ] **Step 4: 提交**

```bash
git add output_layer/ tests/test_output_layer/
git commit -m "feat(output_layer): 实现单员工评估报告生成器"
```

---

## Task 7: 集成测试与端到端验证

**Files:**
- Create: `tests/test_integration/test_phase2_integration.py`

- [ ] **Step 1: 创建端到端集成测试**

```python
# tests/test_integration/test_phase2_integration.py
"""阶段2集成测试 - 端到端验证"""
import pytest
from pathlib import Path
from datetime import datetime

from data_layer.standardization.data_models import RawDataBatch, EmployeeDataRecord, DataType
from data_layer.standardization import DataStandardizer
from analysis_layer.analyzer_hub import AnalyzerHub
from analysis_layer.extractors.core.communication_extractor import CommunicationExtractor
from analysis_layer.extractors.core.efficiency_extractor import EfficiencyExtractor
from engine_layer.replacement_evaluator.evaluator_engine import EvaluatorEngine
from engine_layer.capability_extractor.skill_output.skill_builder import SkillBuilder
from output_layer.report_outputs.single_employee_report import SingleEmployeeReportBuilder


def test_full_analysis_pipeline():
    """测试完整分析流水线"""
    # 1. 准备数据
    batch = RawDataBatch(
        source="test",
        employee_id="emp_test_001",
        records=[
            EmployeeDataRecord(
                employee_id="emp_test_001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime.now(),
                content={"text": "这是一条测试消息，用于验证沟通能力分析"},
                metadata={},
            )
            for _ in range(20)
        ] + [
            EmployeeDataRecord(
                employee_id="emp_test_001",
                data_type=DataType.DOCUMENT,
                source="docs",
                timestamp=datetime.now(),
                content={"title": "技术文档"},
                metadata={},
            )
            for _ in range(5)
        ],
        metadata={},
    )
    
    # 2. 标准化
    standardizer = DataStandardizer()
    processed = standardizer.process_batch(batch)
    
    assert processed.count() == 25
    
    # 3. 分析
    comm_extractor = CommunicationExtractor()
    eff_extractor = EfficiencyExtractor()
    
    comm_result = comm_extractor.analyze(processed, "general")
    eff_result = eff_extractor.analyze(processed, "general")
    
    assert "communication" in comm_result.core_capabilities
    assert "efficiency" in eff_result.core_capabilities
    
    # 4. 评估
    from analysis_layer.base_analyzer import AnalysisResult
    combined_result = AnalysisResult(
        employee_id="emp_test_001",
        profession_type="general",
        core_capabilities={
            "communication": comm_result.core_capabilities.get("communication", {}),
            "efficiency": eff_result.core_capabilities.get("efficiency", {}),
        },
        confidence=0.8,
    )
    
    evaluator = EvaluatorEngine()
    evaluation = evaluator.evaluate(combined_result)
    
    assert 0 <= evaluation.replacement_rate <= 100
    assert evaluation.risk_level in ["irreplaceable", "low_risk", "medium_risk", "high_risk", "easy_replace"]
    
    # 5. 生成Skill
    skill_builder = SkillBuilder()
    
    comm_skill = skill_builder.build_training_skill(
        capability_name="沟通能力",
        capability_data=comm_result.core_capabilities.get("communication", {}),
    )
    
    assert "沟通能力" in comm_skill
    
    # 6. 生成报告
    report_builder = SingleEmployeeReportBuilder()
    report = report_builder.build(evaluation, combined_result)
    
    assert "emp_test_001" in report
    assert "可替代率" in report


def test_profession_specific_analysis():
    """测试职业特定分析"""
    # 创建客服类型数据
    batch = RawDataBatch(
        source="crm",
        employee_id="emp_cs_001",
        records=[
            EmployeeDataRecord(
                employee_id="emp_cs_001",
                data_type=DataType.CHAT_MESSAGE,
                source="customer_chat",
                timestamp=datetime.now(),
                content={"text": "您好，请问有什么可以帮助您的？"},
                metadata={"type": "customer_service"},
            )
            for _ in range(50)
        ],
        metadata={},
    )
    
    # 分析
    hub = AnalyzerHub()
    result = hub.analyze_employee(batch, "customer_service")
    
    assert result.employee_id == "emp_cs_001"
    assert result.profession_type == "customer_service"


def test_skill_generation_for_handover():
    """测试交接Skill生成"""
    skill_builder = SkillBuilder()
    
    handover_skill = skill_builder.build_handover_skill(
        employee_id="emp_handover_001",
        employee_name="测试员工",
        analysis_result={
            "core_capabilities": {
                "communication": {"score": 85, "level": "good"},
                "problem_solving": {"score": 78, "level": "good"},
            }
        },
    )
    
    assert "测试员工" in handover_skill
    assert "核心能力概览" in handover_skill
```

- [ ] **Step 2: 运行集成测试**

```bash
uv run pytest tests/test_integration/ -v
```

- [ ] **Step 3: 运行完整测试套件**

```bash
uv run pytest tests/ -v --cov=analysis_layer --cov=engine_layer --cov=output_layer
```

- [ ] **Step 4: 提交**

```bash
git add tests/test_integration/
git commit -m "test: 添加阶段2集成测试，验证端到端流程"
```

---

## Task 8: 阶段2完成验收

- [ ] **Step 1: 运行完整测试套件**

```bash
uv run pytest tests/ -v --cov
```

- [ ] **Step 2: 验证目录结构**

```bash
ls -la analysis_layer/
ls -la engine_layer/
ls -la output_layer/
```

- [ ] **Step 3: 创建阶段完成标记**

```bash
git tag phase2-complete
git log --oneline -20
```

---

## 阶段2验收清单

| 检查项 | 状态 |
|--------|------|
| 分析层基础架构 | ✅ |
| 核心能力提取器实现 | ✅ |
| 职业配置扩展 | ✅ |
| 可替代率评估引擎 | ✅ |
| 能力Skill生成器 | ✅ |
| 输出层报告生成器 | ✅ |
| 集成测试通过 | ✅ |

---

## 下阶段预览

**阶段3（第5-6周）目标**：
- 实现员工监控软件采集器
- 实现AI对话记录采集器
- 完善数据标准化层
- 测试多数据源融合分析效果