import asyncio
from typing import Optional
from app.schemas import EvalCase, EvalThresholds, EvalCaseResult
from app.services.evaluator import evaluator_service


def evaluate_case_sync(
    case: EvalCase,
    thresholds: Optional[EvalThresholds] = None,
    use_llm_judge: bool = False,
) -> EvalCaseResult:
    """Synchronous helper to evaluate a single RAG test case cleanly inside Pytest tests."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop and loop.is_running():
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as pool:
            return pool.submit(
                asyncio.run,
                evaluator_service.evaluate_case(case, thresholds=thresholds, use_llm_judge=use_llm_judge),
            ).result()

    return asyncio.run(evaluator_service.evaluate_case(case, thresholds=thresholds, use_llm_judge=use_llm_judge))


def assert_rag_test(
    case: EvalCase,
    thresholds: Optional[EvalThresholds] = None,
    use_llm_judge: bool = False,
) -> EvalCaseResult:
    """Pytest-style assertion helper raising descriptive AssertionError when RAG thresholds fail."""
    result = evaluate_case_sync(case, thresholds=thresholds, use_llm_judge=use_llm_judge)
    if not result.passed:
        unsupported_msg = (
            f"\n  Unsupported/Hallucinated Claims: {result.unsupported_claims}"
            if result.unsupported_claims
            else ""
        )
        raise AssertionError(
            f"RAG Eval FAILED [{result.name}] — Diagnosis: {result.root_cause_diagnosis}\n"
            f"  Metrics: {result.metrics.model_dump()}\n"
            f"  Failures: {result.failure_reasons}{unsupported_msg}"
        )
    return result
