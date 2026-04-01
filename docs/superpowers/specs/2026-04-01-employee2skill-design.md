# employee2skill 系统设计规范

**版本**: 2.0.0
**日期**: 2026-04-01
**状态**: 已批准

---

## 一、项目概述

### 1.1 核心定位

将现有 `colleague-skill` 项目升级为 `employee2skill` 系统，实现以下功能：

| 功能模块 | 说明 |
|---------|------|
| **员工能力档案系统** | 以"人"为中心，输出每个员工的能力画像 + 可替代率 |
| **能力 Skill 生成器** | **（核心）** 以"能力"为中心，抽取通用能力生成可复用 Skill |
| **组织效能分析平台** | 以"组织"为中心，分析团队能力分布、瓶颈、优化空间 |

### 1.2 新增能力

- 兼容员工监控软件（Teramind/ActivTrak/内部自研平台）
- 支持导入外部及内部 AI 对话记录
- 可替代率综合评估报告（数值评分 + 多维度分析 + 风险等级 + 原因说明 + 改进建议）
- 多形态能力 Skill 输出（培训/Agent/知识库/交接）
- 支持多种职业类型（技术/客服/文职/销售/财务/市场等）

---

## 二、整体架构

系统采用 **4层架构**：

```
┌─────────────────────────────────────────────────────────────┐
│                    输出层 (Output Layer)                     │
│  - 能力 Skill 生成器                                         │
│  - 可替代率评估报告                                           │
│  - 组织分析报告                                               │
└─────────────────────────────────────────────────────────────┘
                          ▲
┌─────────────────────────────────────────────────────────────┐
│                    核心引擎层 (Engine Layer)                  │
│  - 能力抽取引擎                                               │
│  - 可替代率评估引擎                                           │
└─────────────────────────────────────────────────────────────┘
                          ▲
┌─────────────────────────────────────────────────────────────┐
│                    分析层 (Analysis Layer)                   │
│  - Persona 分析器                                             │
│  - Work 能力分析器                                            │
│  - 行为模式分析器                                             │
│  - AI交互分析器                                               │
│  （职业类型配置驱动，支持多种职业）                             │
└─────────────────────────────────────────────────────────────┘
                          ▲
┌─────────────────────────────────────────────────────────────┐
│                    数据层 (Data Layer)                       │
│  - 统一数据采集网关（插件化架构）                              │
│  - 数据标准化层                                               │
│  - 员工数据仓库                                               │
└─────────────────────────────────────────────────────────────┘
```

**核心设计理念**：
- 数据层：所有数据源统一接入，标准化后存储
- 分析层：从标准化数据提取特征，产出结构化分析结果
- 核心引擎层：基于分析结果，执行能力抽取和可替代率评估
- 输出层：将引擎产出格式化为最终交付物

---

## 三、数据层详细设计

### 3.1 统一数据采集网关

采用**插件化采集架构**，每种数据源对应一个采集插件：

```
data_layer/
├── gateway/
│   ├── collector_hub.py        # 统一调度器
│   └── base_collector.py       # 采集器基类
│
├── collectors/
│   ├── feishu_collector.py     # 飞书（复用现有）
│   ├── dingtalk_collector.py   # 钉钉（复用现有）
│   ├── wechat_collector.py     # 微信（复用现有）
│   ├── email_collector.py      # 邮件（复用现有）
│   │
│   ├── monitoring/             # 员工监控软件（新增）
│   │   ├── teramind_collector.py
│   │   ├── activtrak_collector.py
│   │   ├── internal_platform_collector.py
│   │   └── base_monitoring_collector.py
│   │
│   └── ai_chat/                # AI对话记录（新增）
│   │   ├── chatgpt_export_collector.py
│   │   ├── claude_export_collector.py
│   │   ├── internal_ai_collector.py
│   │   └── base_ai_chat_collector.py
│   │
│   └── docs/
│   │   ├── pdf_collector.py
│   │   ├── markdown_collector.py
```

### 3.2 采集器基类接口

```python
class BaseCollector:
    """所有采集器的统一接口"""

    def collect(self, employee_id: str, config: dict) -> RawDataBatch:
        """执行采集，返回原始数据批次"""
        raise NotImplementedError

    def validate_config(self, config: dict) -> bool:
        """验证配置是否完整有效"""
        raise NotImplementedError

    def get_supported_data_types(self) -> list[str]:
        """返回该采集器支持的数据类型标签"""
        raise NotImplementedError
```

### 3.3 统一数据模型

```python
class EmployeeDataRecord:
    """员工数据记录的标准格式"""
    employee_id: str              # 员工唯一标识
    data_type: DataType           # 数据类型枚举
    source: str                   # 数据来源标识
    timestamp: datetime           # 数据时间戳
    content: dict                 # 标准化后的内容
    raw_content: Optional[dict]   # 原始内容（用于追溯）
    metadata: dict                # 元数据

class DataType(Enum):
    """统一的数据类型分类"""
    # 沟通类
    CHAT_MESSAGE = "chat_message"
    EMAIL = "email"

    # 文档类
    DOCUMENT = "document"
    WIKI_PAGE = "wiki_page"

    # 监控类（新增）
    APP_USAGE = "app_usage"
    OPERATION_LOG = "operation_log"
    WORKFLOW_TRACE = "workflow_trace"

    # AI交互类（新增）
    AI_PROMPT = "ai_prompt"
    AI_RESPONSE = "ai_response"
    AI_CONVERSATION = "ai_conversation"

    # 行为类
    CODE_COMMIT = "code_commit"
    TASK_RECORD = "task_record"
```

### 3.4 员工数据仓库结构

```
data_store/
└── employees/
    └── {employee_id}/
        ├── profile.json              # 员工基本信息
        ├── data_index.json           # 数据索引
        │
        ├── raw/                      # 原始数据存档
        │   ├── feishu/
        │   ├── monitoring/
        │   ├── ai_chat/
        │   └── ...
        │
        ├── standardized/             # 标准化数据
        │   ├── chat_messages.json
        │   ├── app_usage.json
        │   ├── ai_conversations.json
        │   ├── documents.json
        │   └── ...
        │
        └── analysis_cache/           # 分析结果缓存
            ├── persona_features.json
            ├── work_capabilities.json
            └── behavior_patterns.json
```

---

## 四、分析层详细设计

### 4.1 职业类型配置驱动架构

分析层采用**职业类型配置驱动**，不同职业加载不同的分析维度：

```
analysis_layer/
├── analyzer_hub.py
├── base_analyzer.py
│
├── profession_configs/            # 职业类型配置
│   ├── software_engineer.yaml
│   ├── customer_service.yaml
│   ├── office_admin.yaml
│   ├── sales.yaml
│   ├── finance.yaml
│   ├── marketing.yaml
│   ├── product_manager.yaml
│   ├── hr.yaml
│   └── general.yaml
│
├── extractors/
│   ├── core/                      # 核心通用提取器
│   │   ├── communication_extractor.py
│   │   ├── problem_solving_extractor.py
│   │   ├── efficiency_extractor.py
│   │   ├── learning_ability_extractor.py
│   │   └── responsibility_extractor.py
│   │
│   ├── profession_specific/       # 职业专属提取器
│   │   ├── tech/
│   │   ├── customer_service/
│   │   ├── admin/
│   │   ├── sales/
│   │   └── ...
│   │
│   └── ai_interaction/            # AI协作能力（通用）
│   │   ├── ai_usage_extractor.py
│   │   ├── prompt_quality_extractor.py
│   │   └── ai_skill_transfer_extractor.py
│   │
└── prompts/
```

### 4.2 职业配置文件结构

每个职业类型配置定义：

```yaml
profession_type: customer_service
display_name: 客服/客户支持

# 核心能力维度（必分析）
core_dimensions:
  - communication
  - problem_solving
  - efficiency
  - learning_ability
  - responsibility
  - emotional_control      # 客服特重要

# 职业专属维度
specific_dimensions:
  - response_quality
  - conflict_handling
  - product_knowledge
  - customer_satisfaction

# 数据源权重
data_source_weights:
  chat_messages: 0.4
  app_usage: 0.2
  ai_conversations: 0.15
  documents: 0.1
  operation_logs: 0.15

# 能力评分标准
scoring_criteria:
  response_quality:
    metrics:
      - response_time_avg
      - first_contact_resolution_rate
      - tone_appropriateness_score
    benchmark:
      excellent: {response_time_avg: "< 2min", fcr_rate: "> 80%"}
      good: {response_time_avg: "< 5min", fcr_rate: "> 60%"}
      acceptable: {response_time_avg: "< 10min", fcr_rate: "> 40%"}

# 可替代率评估权重
replacement_risk_weights:
  product_knowledge: 0.25
  response_quality: 0.2
  conflict_handling: 0.15
  efficiency: 0.15
  communication: 0.1
  learning_ability: 0.1
  emotional_control: 0.05
```

### 4.3 分析输出通用格式

```json
{
  "employee_id": "emp_001",
  "profession_type": "customer_service",
  "analysis_timestamp": "2026-04-01T10:00:00Z",

  "core_capabilities": {
    "communication": {
      "score": 85,
      "level": "good",
      "evidence": ["平均响应时间3分钟"],
      "improvement_areas": ["复杂问题解释能力可提升"]
    },
    "efficiency": {
      "score": 90,
      "level": "excellent",
      "evidence": ["日均处理工单45个，超基准20%"]
    }
  },

  "specific_capabilities": {
    "product_knowledge": {
      "score": 65,
      "level": "acceptable",
      "evidence": ["正确信息率82%", "日均查文档6次"]
    }
  },

  "behavior_patterns": {
    "app_usage": {"primary_apps": [{"name": "CRM系统", "hours": 6}]},
    "workflow_sequences": [{"name": "处理投诉工单", "avg_duration": 15}]
  },

  "ai_collaboration": {
    "usage_frequency": 8,
    "primary_use_cases": ["响应模板生成", "话术优化"]
  }
}
```

---

## 五、核心引擎层详细设计

### 5.1 能力抽取引擎

```
engine_layer/
└── capability_extractor/
    ├── extractor_engine.py        # 抽取引擎主逻辑
    │
    ├── abstraction/               # 能力抽象模块
    │   ├── pattern_generalizer.py
    │   ├── context_remover.py
    │   ├── template_generator.py
    │   └── skill_formatter.py
    │
    ├── aggregation/               # 能力聚合模块
    │   ├── multi_source_merger.py
    │   ├── best_practice_selector.py
    │   └── conflict_resolver.py
    │
    ├── validation/                # 能力验证模块
    │   ├── completeness_checker.py
    │   ├── executability_tester.py
    │   └── relevance_filter.py
    │
    ├── skill_output/              # Skill输出模块
    │   ├── training_skill_builder.py
    │   ├── agent_skill_builder.py
    │   ├── knowledge_skill_builder.py
    │   └── handover_skill_builder.py
    │
    └── prompts/
```

### 5.2 能力抽取核心流程

```
输入：单个/多个员工的分析结果
        ↓
Step 1: 能力识别
  - 从分析结果中识别出具体的能力表现
        ↓
Step 2: 能力抽象
  - 去除个人特定信息
  - 泛化为通用模式
  - 提取关键步骤和判断点
        ↓
Step 3: 能力聚合（多员工时）
  - 多个员工的同一能力合并，取最优实践
  - 冲突处理：不同做法标注为可选方案
        ↓
Step 4: 能力验证
  - 检查完整性可执行性
  - 过滤过于模糊的能力
        ↓
Step 5: Skill输出
  - 按目标用途生成不同形态
```

### 5.3 Skill多形态输出

四种形态：

| 形态 | 用途 | 特点 |
|------|------|------|
| **培训形态** | 新员工培训 | 教学式，带步骤讲解、检查点、练习任务、评估标准 |
| **Agent形态** | 工作自动化 | 可执行，带触发条件、执行流程、输出格式 |
| **知识库形态** | 知识沉淀 | 可查询，带索引、FAQ、相关能力链接 |
| **交接形态** | 离职交接 | 带完整上下文、个人经验要点、未完成事项 |

### 5.4 可替代率评估引擎

```
engine_layer/
└── replacement_evaluator/
    ├── evaluator_engine.py

    ├── scoring/                   # 评分模块
    │   ├── multi_dim_scorer.py
    │   ├── benchmark_comparator.py
    │   ├── weighted_aggregator.py
    │   └── trend_analyzer.py
    │
    ├── risk_assessment/           # 风险评估模块
    │   ├── risk_classifier.py
    │   ├── risk_factor_analyzer.py
    │   ├── rarity_detector.py
    │   └── team_impact_estimator.py
    │
    ├── explanation/               # 可解释性模块
    │   ├── evidence_tracer.py
    │   ├── reason_generator.py
    │   └── counter_example_finder.py
    │
    ├── recommendation/            # 改进建议模块
    │   ├── gap_analyzer.py
    │   ├── action_planner.py
    │   ├── resource_estimator.py
    │   └── timeline_predictor.py
    │
    ├── report_builder/
    │   ├── single_employee_report.py
    │   ├── team_summary_report.py
    │   └── comparison_report.py
    │
    └── prompts/
```

### 5.5 可替代率计算公式

```python
def calculate_replacement_rate(employee_analysis, profession_config):
    # 1. 综合能力分数
    capability_score = weighted_aggregate(
        employee_analysis.capabilities,
        profession_config.weights
    )

    # 2. 稀缺能力检测
    rarity_score = detect_rare_capabilities(employee_analysis)

    # 3. 团队依赖度
    team_dependency = estimate_team_impact(employee_analysis)

    # 4. 学习曲线
    learning_curve = employee_analysis.learning_ability.score

    # 5. 最终计算
    base_rate = 100 - capability_score
    learning_factor = normalize(learning_curve, 0.5, 1.5)
    rarity_reduction = rarity_score * 10
    dependency_reduction = team_dependency * 5

    replacement_rate = base_rate * learning_factor
                      - rarity_reduction
                      - dependency_reduction

    return clamp(replacement_rate, 0, 100)
```

### 5.6 风险等级分类

| 风险等级 | 可替代率范围 | 说明 |
|---------|-------------|------|
| **不可替代** | < 20% | 掌握关键稀缺能力，离职影响大 |
| **低风险** | 20-40% | 能力较强，有一定稀缺性 |
| **中风险** | 40-60% | 能力中等，替代成本适中 |
| **高风险** | 60-80% | 能力一般，较容易替代 |
| **易于替代** | > 80% | 能力较弱或普遍，替代成本低 |

### 5.7 证据追溯机制

每条评估结论必须能追溯到原始数据：

```json
{
  "conclusion": "产品知识掌握度65分",
  "evidence_chain": [
    {"layer": "评估结论", "content": "产品知识65分"},
    {"layer": "分析结果", "content": "正确信息率82%，查文档6次/天"},
    {"layer": "标准化数据", "content": "来源于ai_conversations.json"},
    {"layer": "原始数据", "content": "AI对话500条，CRM日志30天"}
  ]
}
```

---

## 六、输出层详细设计

### 6.1 输出层架构

```
output_layer/
├── output_hub.py

├── skill_outputs/
│   ├── skill_registry.py
│   ├── builders/
│   │   ├── training_skill_builder.py
│   │   ├── agent_skill_builder.py
│   │   ├── knowledge_skill_builder.py
│   │   ├── handover_skill_builder.py
│   │   └── composite_skill_builder.py
│   ├── templates/
│   ├── exporters/
│   │   ├── markdown_exporter.py
│   │   ├── json_exporter.py
│   │   ├── yaml_exporter.py
│   │   └── pdf_exporter.py
│   └── skill_store/
│   │   ├── file_store.py
│   │   └── skill_index.py
│   └── prompts/
│
├── report_outputs/
│   ├── templates/
│   │   ├── single_employee_report.md
│   │   ├── team_summary_report.md
│   │   ├── comparison_report.md
│   │   └── executive_summary_report.md
│   ├── exporters/
│   │   ├── html_report_exporter.py
│   │   ├── pdf_report_exporter.py
│   │   ├── json_report_exporter.py
│   │   └── excel_report_exporter.py
│   └── prompts/
│
└── org_analysis_outputs/
    ├── org_report_builder.py
    ├── capability_heatmap.py
    ├── team_capability_profile.py
    ├── gap_analysis_report.py
    └── optimization_suggestion.py
```

### 6.2 Skill存储结构

```
skill_store/
├── index.json                     # Skill总索引
│
├── by_capability/                 # 按能力分类
│   ├── communication/
│   ├── problem_solving/
│   ├── customer_handling/
│   └── ...
│
├── by_profession/                 # 按职业分类
│   ├── customer_service/
│   ├── software_engineer/
│   └── ...
│
├── by_employee/                   # 按员工来源（交接形态）
│   ├── emp001/
│   └── ...
│
└── templates/                     # 通用能力模板
```

### 6.3 评估报告输出格式

完整评估报告包含：

- 基本信息
- 总体评估摘要（可替代率、风险等级、一句话总结）
- 维度评分详情（核心维度 + 职业专属维度）
- 风险因素分析（稀缺能力、团队依赖、备份状态）
- 证据支持（数据来源、关键发现与证据）
- 改进建议（能力提升建议、管理建议）
- 附录（评估方法说明、团队对比）

---

## 七、兼容层与迁移策略

### 7.1 兼容层设计

保留原有 `colleague-skill` 作为兼容层：

```
employee2skill/
├── legacy/
│   └── colleague-skill/           # 原项目完整保留
│   └── bridge.py                  # 数据转换桥接器
│
├── data_layer/                    # 新架构
├── analysis_layer/
├── engine_layer/
├── output_layer/
│
├── config/
├── cli/
└── docs/
```

### 7.2 命令迁移映射

| 原有命令 | 新系统命令 |
|---------|-----------|
| `/create-colleague` | `/create-employee-profile` |
| `/list-colleagues` | `/list-employees` |
| `/{slug}` | `/employee-{id}` |
| — | `/evaluate-replacement {id}` |
| — | `/generate-skill {id}` |
| — | `/analyze-team {team}` |

### 7.3 迁移执行计划

| 阶段 | 时间 | 目标 |
|------|------|------|
| **阶段1** | 第1-2周 | 兼容运行，原有功能不受影响 |
| **阶段2** | 第3-4周 | 核心引擎开发，能力抽取和评估可用 |
| **阶段3** | 第5-6周 | 数据源扩展，监控软件和AI对话接入 |
| **阶段4** | 第7-8周 | 输出层完善，多形态输出和组织分析 |

---

## 八、技术选型

| 模块 | 技术选型 |
|------|---------|
| 编程语言 | Python 3.9+ |
| LLM调用 | Claude API（主）/ OpenAI（备） |
| 数据存储 | 文件系统（JSON/YAML） |
| 配置管理 | YAML |
| PDF生成 | ReportLab / WeasyPrint |
| Excel导出 | openpyxl |
| 数据采集 | Playwright + requests |
| 命令行CLI | argparse / click |

---

## 九、项目目录结构

```
employee2skill/
├── legacy/                        # 兼容层
├── data_layer/                    # 数据层
├── analysis_layer/                # 分析层
├── engine_layer/                  # 核心引擎层
├── output_layer/                  # 输出层
├── config/                        # 全局配置
├── cli/                           # 命令行入口
├── data_store/                    # 数据存储（运行时）
├── skill_store/                   # Skill存储（运行时）
├── reports/                       # 报告存档（运行时）
├── logs/                          # 日志（运行时）
├── docs/                          # 文档
├── tests/                         # 测试
├── SKILL.md                       # Skill入口
├── requirements.txt
├── setup.py
└── README.md
```

---

## 十、后续迭代点

以下功能在当前版本暂不实现，后续迭代：

- 权限管理体系（分级权限、数据脱敏）
- 实时数据同步（而非周期性采集）
- Web界面（当前仅CLI）
- 数据库存储升级（当前为文件系统）
- 多语言支持（当前仅中文）