import pytest
from app.eval_sdk import assert_rag_test, EvalCase, EvalThresholds


def test_pytest_sdk_assert_rag_test_passes_clean_rag():
    case = EvalCase(
        name="rag_refund_window_check",
        question="What is the SLA uptime threshold?",
        retrieved_contexts=["Our platform guarantees 99.95% uptime every billing month."],
        actual_output="The platform guarantees 99.95% monthly uptime.",
        expected_output="99.95% uptime per month.",
    )
    result = assert_rag_test(case)
    assert result.passed is True


def test_pytest_sdk_assert_rag_test_raises_on_hallucination():
    bad_case = EvalCase(
        name="rag_hallucinated_penalty",
        question="What is the SLA uptime threshold?",
        retrieved_contexts=["Our platform guarantees 99.95% uptime every billing month."],
        actual_output="Our platform guarantees 99.99% uptime and pays a $1000 penalty per outage.",
        expected_output="99.95% uptime per month.",
    )
    with pytest.raises(AssertionError) as exc_info:
        assert_rag_test(bad_case, thresholds=EvalThresholds(min_faithfulness=0.80))

    assert "RAG Eval FAILED" in str(exc_info.value)
    assert "Generator Hallucination" in str(exc_info.value)
