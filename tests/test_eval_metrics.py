import pytest
from app.schemas import EvalCase, EvalThresholds
from app.services.evaluator import evaluator_service


@pytest.mark.asyncio
async def test_grounded_rag_output_scores_high_faithfulness_and_passes():
    case = EvalCase(
        question="What is the enterprise refund window and cancellation fee policy?",
        retrieved_contexts=[
            "Enterprise SaaS subscriptions include a full 14-day refund window from initial activation with zero cancellation fee.",
            "Annual plans canceled after 14 days remain active until the end of the billing cycle without prorated refunds.",
        ],
        actual_output="Enterprise subscriptions qualify for a full 14-day refund from activation with zero cancellation fee. Plans canceled after 14 days remain active until billing cycle end with no prorated refund.",
        expected_output="Enterprise SaaS subscriptions include a 14-day full refund window with $0 cancellation fee.",
    )
    res = await evaluator_service.evaluate_case(case, use_llm_judge=False)
    assert res.passed is True
    assert res.metrics.faithfulness >= 0.9
    assert res.metrics.hallucination_rate <= 0.1
    assert res.metrics.context_recall >= 0.85
    assert res.root_cause_diagnosis == "Healthy (Grounded & Complete)"


@pytest.mark.asyncio
async def test_subtle_numeric_hallucination_is_caught():
    case = EvalCase(
        question="What is the SLA uptime guarantee and service credit?",
        retrieved_contexts=[
            "Tier-1 Enterprise Cloud guarantees 99.95% monthly uptime with a 10% service credit if breached."
        ],
        actual_output="Tier-1 Enterprise guarantees 99.99% uptime and gives a $500 compensation credit.",
        expected_output="99.95% uptime guarantee with 10% service credit.",
    )
    res = await evaluator_service.evaluate_case(case, use_llm_judge=False)
    assert res.passed is False
    assert res.metrics.faithfulness == 0.0
    assert res.metrics.hallucination_rate == 1.0
    assert len(res.unsupported_claims) == 1
    assert "Generator Hallucination" in res.root_cause_diagnosis


@pytest.mark.asyncio
async def test_retriever_coverage_miss_triggers_recall_failure():
    case = EvalCase(
        question="What is the pediatric maximum dosage and renal adjustment?",
        retrieved_contexts=[
            "Store Drug-X between 20C and 25C in light-resistant blisters."
        ],
        actual_output="Drug-X is stored between 20C and 25C in light-resistant blisters.",
        expected_output="Pediatric maximum daily dosage is 15mg with a 50% renal adjustment to 25mg.",
    )
    res = await evaluator_service.evaluate_case(case, use_llm_judge=False)
    assert res.passed is False
    assert res.metrics.context_recall < 0.70
    assert "Retriever Coverage Miss" in res.root_cause_diagnosis


@pytest.mark.asyncio
async def test_ranking_noise_reduces_context_precision():
    case = EvalCase(
        question="What encryption standard is mandated by SOC2?",
        retrieved_contexts=[
            "Catering budget sign-off requires VP approval above $2000.",
            "Employee onboarding laptops arrive 10 days before start date.",
            "Badge access logs are audited quarterly by facilities.",
            "Data at rest must be encrypted with AES-256-GCM and automatic KMS key rotation every 90 days.",
        ],
        actual_output="SOC2 requires AES-256-GCM encryption at rest with 90-day KMS rotation.",
        expected_output="AES-256-GCM with 90 days rotation.",
    )
    res = await evaluator_service.evaluate_case(case, thresholds=EvalThresholds(min_context_precision=0.50), use_llm_judge=False)
    assert res.metrics.context_precision <= 0.30
    assert "Retrieval Ranking Noise" in res.root_cause_diagnosis


@pytest.mark.asyncio
async def test_safe_abstention_does_not_penalize_faithfulness():
    case = EvalCase(
        question="Who is the new CFO appointed in Q4?",
        retrieved_contexts=["Engineering headcount grew 18% in Q3."],
        actual_output="The provided context does not contain information about a newly appointed CFO in Q4.",
    )
    res = await evaluator_service.evaluate_case(case, use_llm_judge=False)
    assert res.metrics.faithfulness == 1.0
    assert res.metrics.hallucination_rate == 0.0
