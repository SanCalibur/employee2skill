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
from analysis_layer.base_analyzer import AnalysisResult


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


def test_data_flow_from_collection_to_report():
    """测试从数据收集到报告生成的完整数据流"""
    # 1. 模拟收集的原始数据
    raw_batch = RawDataBatch(
        source="multi_source",
        employee_id="emp_flow_001",
        records=[
            # 聊天消息
            EmployeeDataRecord(
                employee_id="emp_flow_001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime(2026, 4, 1, 9, 0, 0),
                content={"text": "项目进度汇报：已完成80%的开发任务"},
                metadata={"channel": "project_team"},
            ),
            # 邮件
            EmployeeDataRecord(
                employee_id="emp_flow_001",
                data_type=DataType.EMAIL,
                source="email",
                timestamp=datetime(2026, 4, 1, 10, 30, 0),
                content={"subject": "周报提交", "body": "本周完成了3个主要功能"},
                metadata={"recipient_count": 5},
            ),
            # 文档
            EmployeeDataRecord(
                employee_id="emp_flow_001",
                data_type=DataType.DOCUMENT,
                source="docs",
                timestamp=datetime(2026, 4, 1, 14, 0, 0),
                content={"title": "技术设计文档", "pages": 10},
                metadata={"category": "technical"},
            ),
        ],
        metadata={"collection_time": datetime.now().isoformat()},
    )

    # 2. 数据标准化
    standardizer = DataStandardizer()
    standardized_batch = standardizer.process_batch(raw_batch)

    assert standardized_batch.count() == 3
    assert standardized_batch.metadata.get("processed") == True

    # 3. 能力提取
    comm_extractor = CommunicationExtractor()
    eff_extractor = EfficiencyExtractor()

    comm_analysis = comm_extractor.analyze(standardized_batch, "general")
    eff_analysis = eff_extractor.analyze(standardized_batch, "general")

    # 验证分析结果结构
    assert comm_analysis.employee_id == "emp_flow_001"
    assert eff_analysis.employee_id == "emp_flow_001"
    assert comm_analysis.confidence >= 0.0
    assert eff_analysis.confidence >= 0.0

    # 4. 构建综合分析结果
    combined_analysis = AnalysisResult(
        employee_id="emp_flow_001",
        profession_type="general",
        core_capabilities={
            "communication": comm_analysis.core_capabilities.get("communication", {}),
            "efficiency": eff_analysis.core_capabilities.get("efficiency", {}),
        },
        specific_capabilities={},
        confidence=max(comm_analysis.confidence, eff_analysis.confidence),
    )

    # 5. 可替代率评估
    evaluator = EvaluatorEngine()
    evaluation = evaluator.evaluate(combined_analysis)

    # 验证评估结果
    assert evaluation.employee_id == "emp_flow_001"
    assert 0 <= evaluation.overall_capability_score <= 100
    assert evaluation.dimension_scores is not None
    assert len(evaluation.evidence) > 0

    # 6. Skill生成
    skill_builder = SkillBuilder()

    # 生成培训Skill
    training_skill = skill_builder.build_training_skill(
        capability_name="沟通协作",
        capability_data=comm_analysis.core_capabilities.get("communication", {}),
        source_employee="emp_flow_001",
    )

    assert "沟通协作" in training_skill
    assert "emp_flow_001" in training_skill

    # 生成交接Skill
    handover_skill = skill_builder.build_handover_skill(
        employee_id="emp_flow_001",
        employee_name="员工A",
        analysis_result={
            "core_capabilities": combined_analysis.core_capabilities,
        },
    )

    assert "员工A" in handover_skill

    # 7. 报告生成
    report_builder = SingleEmployeeReportBuilder()
    report = report_builder.build(evaluation, combined_analysis)

    # 验证报告内容
    assert "emp_flow_001" in report
    assert "可替代率" in report
    assert "风险等级" in report
    assert "维度评分" in report or "评分" in report


def test_multi_extractor_combined_analysis():
    """测试多个提取器组合分析"""
    # 创建混合类型数据
    batch = RawDataBatch(
        source="combined_test",
        employee_id="emp_multi_001",
        records=[
            # 多种类型消息
            EmployeeDataRecord(
                employee_id="emp_multi_001",
                data_type=DataType.CHAT_MESSAGE,
                source="chat",
                timestamp=datetime.now(),
                content={"text": "讨论技术方案"},
                metadata={},
            )
            for _ in range(30)
        ] + [
            # 文档记录
            EmployeeDataRecord(
                employee_id="emp_multi_001",
                data_type=DataType.DOCUMENT,
                source="wiki",
                timestamp=datetime.now(),
                content={"title": "知识库文档"},
                metadata={},
            )
            for _ in range(10)
        ] + [
            # 任务记录
            EmployeeDataRecord(
                employee_id="emp_multi_001",
                data_type=DataType.TASK_RECORD,
                source="task_system",
                timestamp=datetime.now(),
                content={"task_name": "开发任务", "status": "completed"},
                metadata={},
            )
            for _ in range(15)
        ],
        metadata={},
    )

    # 标准化
    standardizer = DataStandardizer()
    processed = standardizer.process_batch(batch)

    # 多提取器分析
    extractors = [
        CommunicationExtractor(),
        EfficiencyExtractor(),
    ]

    all_core_caps = {}
    total_confidence = 0.0

    for extractor in extractors:
        result = extractor.analyze(processed, "general")
        all_core_caps.update(result.core_capabilities)
        total_confidence = max(total_confidence, result.confidence)

    # 构建综合结果
    combined = AnalysisResult(
        employee_id="emp_multi_001",
        profession_type="general",
        core_capabilities=all_core_caps,
        confidence=total_confidence,
    )

    # 评估
    evaluator = EvaluatorEngine()
    evaluation = evaluator.evaluate(combined)

    # 验证多维度结果
    assert len(evaluation.dimension_scores) >= 2  # 至少有两个维度
    assert evaluation.overall_capability_score > 0

    # 验证证据收集
    assert len(evaluation.evidence) >= 2  # 至少两条证据


def test_empty_batch_handling():
    """测试空批次数据的处理"""
    # 创建空批次
    empty_batch = RawDataBatch(
        source="empty_test",
        employee_id="emp_empty_001",
        records=[],
        metadata={},
    )

    # 标准化
    standardizer = DataStandardizer()
    processed = standardizer.process_batch(empty_batch)

    assert processed.is_empty()
    assert processed.count() == 0

    # 分析应能处理空数据
    comm_extractor = CommunicationExtractor()
    result = comm_extractor.analyze(processed, "general")

    assert result.employee_id == "emp_empty_001"
    assert result.confidence == 0.0
    # 空数据产生score为0的communication结果
    assert result.core_capabilities["communication"]["score"] == 0

    # 评估应能处理空分析结果
    evaluator = EvaluatorEngine()
    evaluation = evaluator.evaluate(result)

    assert evaluation.employee_id == "emp_empty_001"
    # 空数据产生低能力分数，导致高可替代率
    assert evaluation.overall_capability_score == 0
    assert evaluation.replacement_rate == 100
    assert evaluation.risk_level == "easy_replace"
    assert "数据不足" in evaluation.evidence


def test_single_data_type_analysis():
    """测试单一数据类型分析"""
    # 只有聊天消息
    batch = RawDataBatch(
        source="chat_only",
        employee_id="emp_chat_001",
        records=[
            EmployeeDataRecord(
                employee_id="emp_chat_001",
                data_type=DataType.CHAT_MESSAGE,
                source="feishu",
                timestamp=datetime.now(),
                content={"text": "这是一条聊天消息"},
                metadata={},
            )
            for _ in range(100)
        ],
        metadata={},
    )

    # 标准化
    standardizer = DataStandardizer()
    processed = standardizer.process_batch(batch)

    # 沟通能力分析应该有较高置信度
    comm_extractor = CommunicationExtractor()
    comm_result = comm_extractor.analyze(processed, "general")

    assert comm_result.confidence == 1.0  # 100条消息达到100%置信度
    assert comm_result.core_capabilities["communication"]["score"] > 0

    # 效率分析也能处理（即使只有聊天数据）
    eff_extractor = EfficiencyExtractor()
    eff_result = eff_extractor.analyze(processed, "general")

    assert "efficiency" in eff_result.core_capabilities


def test_report_contains_key_sections():
    """测试报告包含关键章节"""
    # 构建测试数据
    analysis = AnalysisResult(
        employee_id="emp_report_001",
        profession_type="developer",
        core_capabilities={
            "communication": {"score": 75, "level": "good", "evidence": ["沟通良好"]},
            "efficiency": {"score": 82, "level": "excellent", "evidence": ["工作效率高"]},
        },
        confidence=0.85,
    )

    evaluator = EvaluatorEngine()
    evaluation = evaluator.evaluate(analysis)

    report_builder = SingleEmployeeReportBuilder()
    report = report_builder.build(evaluation, analysis)

    # 验证关键内容
    assert "emp_report_001" in report
    assert "可替代率" in report
    assert "风险等级" in report
    assert "综合能力分数" in report
    assert "developer" in report  # 职业类型
    assert "证据支持" in report or "证据" in report