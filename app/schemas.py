from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class EvalCase(BaseModel):
    case_id: Optional[str] = Field(default=None, description="Unique identifier for this evaluation case")
    name: Optional[str] = Field(default=None, description="Human-readable Pytest-style test case name")
    question: str = Field(..., min_length=3, description="User query fed to the RAG pipeline")
    retrieved_contexts: List[str] = Field(..., description="Ranked list of text chunks returned by the vector retriever")
    actual_output: str = Field(..., min_length=1, description="Generated answer produced by the RAG LLM")
    expected_output: Optional[str] = Field(default=None, description="Optional ground-truth reference answer for recall scoring")


class EvalThresholds(BaseModel):
    min_faithfulness: float = Field(default=0.75, ge=0.0, le=1.0)
    max_hallucination: float = Field(default=0.25, ge=0.0, le=1.0)
    min_context_recall: float = Field(default=0.70, ge=0.0, le=1.0)
    min_context_precision: float = Field(default=0.50, ge=0.0, le=1.0)
    min_answer_relevance: float = Field(default=0.65, ge=0.0, le=1.0)


class SingleEvalRequest(BaseModel):
    case: EvalCase
    thresholds: EvalThresholds = Field(default_factory=EvalThresholds)
    use_llm_judge: bool = Field(default=True, description="Blend Gemini 2.0 Flash judge verdicts when GEMINI_API_KEY is active")


class EvalSuiteRequest(BaseModel):
    suite_name: str = Field(default="rag_regression_suite")
    cases: List[EvalCase] = Field(..., min_length=1, max_length=50)
    thresholds: EvalThresholds = Field(default_factory=EvalThresholds)
    use_llm_judge: bool = Field(default=True)


class ClaimVerdict(BaseModel):
    claim: str
    is_supported: bool
    confidence: float = Field(..., ge=0.0, le=1.0)
    supporting_chunk_index: Optional[int] = Field(default=None, description="0-based chunk index supporting the claim")
    reason: str


class MetricBreakdown(BaseModel):
    faithfulness: float = Field(..., ge=0.0, le=1.0)
    hallucination_rate: float = Field(..., ge=0.0, le=1.0)
    context_recall: float = Field(..., ge=0.0, le=1.0)
    context_precision: float = Field(..., ge=0.0, le=1.0)
    answer_relevance: float = Field(..., ge=0.0, le=1.0)
    composite_score: float = Field(..., ge=0.0, le=100.0)


class EvalCaseResult(BaseModel):
    case_id: str
    name: str
    passed: bool
    metrics: MetricBreakdown
    claim_verdicts: List[ClaimVerdict]
    unsupported_claims: List[str]
    failure_reasons: List[str]
    root_cause_diagnosis: str
    evaluator_mode: str
    evaluation_ms: float


class EvalSuiteResponse(BaseModel):
    suite_name: str
    overall_passed: bool
    total_cases: int
    passed_cases: int
    failed_cases: int
    pass_rate_percent: float
    aggregate_metrics: MetricBreakdown
    thresholds: EvalThresholds
    results: List[EvalCaseResult]
    processing_ms: float


class HealthResponse(BaseModel):
    status: str
    version: str
    llm_judge_enabled: bool
    metrics_supported: List[str]
    pytest_sdk_available: bool
