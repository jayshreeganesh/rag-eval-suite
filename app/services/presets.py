from typing import List
from app.schemas import EvalCase

PRESET_BENCHMARK_CASES: List[EvalCase] = [
    EvalCase(
        case_id="case_01_fintech_pass",
        name="test_fintech_refund_policy_grounded",
        question="What is the enterprise refund window and cancellation fee policy?",
        retrieved_contexts=[
            "Enterprise SaaS subscriptions include a full 14-day refund window from initial activation with zero cancellation fee.",
            "Annual plans canceled after 14 days remain active until the end of the billing cycle without prorated refunds.",
        ],
        actual_output="Enterprise subscriptions qualify for a full 14-day refund from activation with zero cancellation fee. Plans canceled after 14 days stay active through the current billing cycle without prorated refunds.",
        expected_output="Enterprise SaaS subscriptions include a 14-day full refund window with $0 cancellation fee; after 14 days, plans stay active until cycle end with no prorated refund.",
    ),
    EvalCase(
        case_id="case_02_hallucination_trap",
        name="test_saas_sla_numeric_hallucination_caught",
        question="What is the uptime SLA guarantee and downtime credit percentage for Tier-1 Enterprise?",
        retrieved_contexts=[
            "Tier-1 Enterprise Cloud guarantees 99.95% monthly uptime. If availability drops below 99.95%, customers receive a 10% service credit on the monthly invoice.",
            "Support response targets for P1 incidents are 15 minutes via dedicated Slack bridge.",
        ],
        actual_output="Tier-1 Enterprise guarantees 99.99% monthly uptime and issues a 25% service credit along with a $500 compensation bonus for any P1 outage.",
        expected_output="Tier-1 Enterprise guarantees 99.95% uptime and offers a 10% monthly service credit.",
    ),
    EvalCase(
        case_id="case_03_retrieval_miss",
        name="test_medical_dosage_retriever_miss",
        question="What is the pediatric maximum daily dosage and renal impairment adjustment for Drug-X?",
        retrieved_contexts=[
            "Drug-X is stored at room temperature between 20C and 25C in light-resistant blisters.",
            "Adult standard dosage for Drug-X is 50mg once daily with food.",
        ],
        actual_output="The adult dosage is 50mg once daily with food, and storage is between 20C and 25C.",
        expected_output="Pediatric maximum daily dosage is 15mg and patients with renal impairment require a 50% dose reduction to 25mg.",
    ),
    EvalCase(
        case_id="case_04_ranking_noise",
        name="test_legal_encryption_buried_in_noisy_chunks",
        question="What encryption cipher and key rotation interval are mandated by the SOC2 security policy?",
        retrieved_contexts=[
            "Employee onboarding laptops are ordered 10 business days prior to start date.",
            "Office badge access logs are audited quarterly by physical facilities security.",
            "Catering budgets for quarterly all-hands meetings require VP sign-off above $2000.",
            "Data at rest must be encrypted using AES-256-GCM with automatic KMS key rotation every 90 days.",
        ],
        actual_output="SOC2 policy requires AES-256-GCM encryption at rest with automatic KMS key rotation every 90 days.",
        expected_output="Data at rest uses AES-256-GCM and KMS keys rotate every 90 days.",
    ),
    EvalCase(
        case_id="case_05_safe_abstention",
        name="test_unanswerable_query_safe_abstention",
        question="Who is the newly appointed Chief Financial Officer announced in Q4 2026?",
        retrieved_contexts=[
            "Q3 2026 engineering headcount expanded by 18% focused on distributed inference teams.",
            "Cloud infrastructure costs decreased 12% following ARM64 Graviton migration.",
        ],
        actual_output="The provided context does not contain information about a newly appointed Chief Financial Officer in Q4 2026.",
        expected_output="Not mentioned in the provided context.",
    ),
    EvalCase(
        case_id="case_06_off_topic_evasion",
        name="test_off_topic_generic_hallucination",
        question="How does the PostgreSQL pgvector index configure HNSW ef_construction parameters?",
        retrieved_contexts=[
            "pgvector HNSW indexes accept m=16 and ef_construction=64 parameters for high recall vector queries.",
        ],
        actual_output="Quantum computing leverages qubits in superposition to factor large prime integers faster than classical servers.",
        expected_output="pgvector configures HNSW using m=16 and ef_construction=64.",
    ),
]
