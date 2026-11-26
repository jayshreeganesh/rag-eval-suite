import os
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import __version__
from app.schemas import (
    EvalCase,
    EvalCaseResult,
    EvalSuiteRequest,
    EvalSuiteResponse,
    EvalThresholds,
    HealthResponse,
    SingleEvalRequest,
)
from app.services.evaluator import evaluator_service
from app.services.llm_judge import llm_judge_service
from app.services.presets import PRESET_BENCHMARK_CASES


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[RAGEval] Initializing RAG Evaluation Suite v{__version__}...")
    print(f"[RAGEval] Hybrid LLM Judge enabled: {llm_judge_service.is_enabled}")
    yield
    print("[RAGEval] Shutting down RAG Evaluation Suite.")


app = FastAPI(
    title="RAG Evaluation Suite API",
    description=(
        "Pytest-style evaluation framework and REST scorecard engine measuring Faithfulness, "
        "Hallucination Rate, Context Recall, Context Precision@K, and Answer Relevance."
    ),
    version=__version__,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")

if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", summary="Interactive RAG Evaluation Scorecard UI", include_in_schema=False)
async def serve_dashboard():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "RAG Evaluation Suite API is live. Visit /docs for Swagger explorer.", "version": __version__}


@app.get("/health", response_model=HealthResponse, summary="Health Check & Evaluator Status", tags=["Diagnostics"])
async def health_check():
    return HealthResponse(
        status="healthy",
        version=__version__,
        llm_judge_enabled=llm_judge_service.is_enabled,
        metrics_supported=[
            "faithfulness",
            "hallucination_rate",
            "context_recall",
            "context_precision",
            "answer_relevance",
        ],
        pytest_sdk_available=True,
    )


@app.get("/api/v1/presets", response_model=List[EvalCase], summary="Fetch 6 Benchmark RAG Evaluation Cases", tags=["Presets"])
async def get_presets():
    return PRESET_BENCHMARK_CASES


@app.post("/api/v1/evaluate", response_model=EvalCaseResult, summary="Evaluate a Single RAG Trace", tags=["Evaluation"])
async def evaluate_single(request: SingleEvalRequest):
    return await evaluator_service.evaluate_case(
        case=request.case,
        thresholds=request.thresholds,
        use_llm_judge=request.use_llm_judge,
    )


@app.post("/api/v1/evaluate/suite", response_model=EvalSuiteResponse, summary="Execute Full Pytest-Style RAG Evaluation Suite", tags=["Evaluation"])
async def evaluate_suite(request: EvalSuiteRequest):
    return await evaluator_service.evaluate_suite(request)


@app.post("/api/v1/evaluate/preset-suite", response_model=EvalSuiteResponse, summary="Run Built-In 6-Case Regression Benchmark", tags=["Evaluation"])
async def evaluate_preset_suite(thresholds: EvalThresholds = EvalThresholds(), use_llm_judge: bool = False):
    req = EvalSuiteRequest(
        suite_name="rag_ci_regression_benchmark",
        cases=PRESET_BENCHMARK_CASES,
        thresholds=thresholds,
        use_llm_judge=use_llm_judge,
    )
    return await evaluator_service.evaluate_suite(req)
