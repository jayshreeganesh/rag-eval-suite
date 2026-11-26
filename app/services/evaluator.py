import time
import uuid
from typing import List, Optional, Tuple

from app.schemas import (
    EvalCase,
    EvalThresholds,
    EvalCaseResult,
    EvalSuiteRequest,
    EvalSuiteResponse,
    MetricBreakdown,
    ClaimVerdict,
)
from app.services.nlp_utils import (
    split_claims,
    tokenize_content_words,
    extract_bigrams,
    extract_numeric_anchors,
    has_negation,
    is_abstention,
)
from app.services.llm_judge import llm_judge_service


class RAGEvaluatorService:
    """Evaluates RAG traces for faithfulness, hallucination, context recall, context precision, and answer relevance."""

    async def evaluate_case(
        self,
        case: EvalCase,
        thresholds: Optional[EvalThresholds] = None,
        use_llm_judge: bool = True,
    ) -> EvalCaseResult:
        start_t = time.perf_counter()
        thresh = thresholds or EvalThresholds()
        case_id = case.case_id or f"case_{uuid.uuid4().hex[:8]}"
        name = case.name or case.question[:55]

        claims = split_claims(case.actual_output)
        faithfulness, claim_verdicts = self._score_faithfulness(case, claims)
        context_recall = self._score_context_recall(case)
        context_precision = self._score_context_precision(case)
        answer_relevance = self._score_answer_relevance(case)
        mode = "deterministic-nli-engine"

        # Optional hybrid blend with Gemini 2.0 Flash NLI judge (preserving strict numeric anchor veto)
        if use_llm_judge and llm_judge_service.is_enabled:
            llm_out = await llm_judge_service.judge_case(case, claims)
            if llm_out:
                mode = "hybrid-llm-judge"
                llm_map = {v.get("index"): v for v in llm_out.get("claim_verdicts", []) if isinstance(v, dict)}
                reconciled: List[ClaimVerdict] = []
                for idx, cv in enumerate(claim_verdicts):
                    judge_v = llm_map.get(idx)
                    anchor_mismatch = "Missing numeric" in cv.reason or "No retrieved chunks" in cv.reason
                    if judge_v and not anchor_mismatch:
                        supported = bool(judge_v.get("supported", cv.is_supported))
                        reconciled.append(ClaimVerdict(
                            claim=cv.claim,
                            is_supported=supported,
                            confidence=0.95 if supported else 0.15,
                            supporting_chunk_index=judge_v.get("supporting_chunk", cv.supporting_chunk_index) if supported else None,
                            reason=str(judge_v.get("reason", cv.reason)),
                        ))
                    else:
                        reconciled.append(cv)
                claim_verdicts = reconciled
                if claim_verdicts:
                    faithfulness = round(sum(1 for c in claim_verdicts if c.is_supported) / len(claim_verdicts), 4)
                if isinstance(llm_out.get("context_recall"), (int, float)):
                    context_recall = round(0.5 * context_recall + 0.5 * float(llm_out["context_recall"]), 4)
                if isinstance(llm_out.get("answer_relevance"), (int, float)):
                    answer_relevance = round(0.5 * answer_relevance + 0.5 * float(llm_out["answer_relevance"]), 4)

        hallucination_rate = round(max(0.0, min(1.0, 1.0 - faithfulness)), 4)
        unsupported = [c.claim for c in claim_verdicts if not c.is_supported]

        composite = round(
            (0.35 * faithfulness + 0.25 * context_recall + 0.20 * context_precision + 0.20 * answer_relevance) * 100.0,
            1,
        )

        metrics = MetricBreakdown(
            faithfulness=round(faithfulness, 4),
            hallucination_rate=hallucination_rate,
            context_recall=round(context_recall, 4),
            context_precision=round(context_precision, 4),
            answer_relevance=round(answer_relevance, 4),
            composite_score=composite,
        )

        failure_reasons, diagnosis = self._evaluate_gates(metrics, thresh)
        elapsed_ms = round((time.perf_counter() - start_t) * 1000, 2)

        return EvalCaseResult(
            case_id=case_id,
            name=name,
            passed=len(failure_reasons) == 0,
            metrics=metrics,
            claim_verdicts=claim_verdicts,
            unsupported_claims=unsupported,
            failure_reasons=failure_reasons,
            root_cause_diagnosis=diagnosis,
            evaluator_mode=mode,
            evaluation_ms=elapsed_ms,
        )

    async def evaluate_suite(self, request: EvalSuiteRequest) -> EvalSuiteResponse:
        start_t = time.perf_counter()
        results: List[EvalCaseResult] = []
        for idx, case in enumerate(request.cases, start=1):
            patched = case.model_copy(
                update={
                    "case_id": case.case_id or f"case_{idx:02d}",
                    "name": case.name or f"test_rag_case_{idx:02d}",
                }
            )
            results.append(
                await self.evaluate_case(patched, thresholds=request.thresholds, use_llm_judge=request.use_llm_judge)
            )

        total = len(results)
        passed = sum(1 for r in results if r.passed)
        failed = total - passed
        pass_rate = round((passed / total) * 100.0, 1) if total else 0.0

        agg = MetricBreakdown(
            faithfulness=round(sum(r.metrics.faithfulness for r in results) / total, 4),
            hallucination_rate=round(sum(r.metrics.hallucination_rate for r in results) / total, 4),
            context_recall=round(sum(r.metrics.context_recall for r in results) / total, 4),
            context_precision=round(sum(r.metrics.context_precision for r in results) / total, 4),
            answer_relevance=round(sum(r.metrics.answer_relevance for r in results) / total, 4),
            composite_score=round(sum(r.metrics.composite_score for r in results) / total, 1),
        )

        return EvalSuiteResponse(
            suite_name=request.suite_name,
            overall_passed=(failed == 0),
            total_cases=total,
            passed_cases=passed,
            failed_cases=failed,
            pass_rate_percent=pass_rate,
            aggregate_metrics=agg,
            thresholds=request.thresholds,
            results=results,
            processing_ms=round((time.perf_counter() - start_t) * 1000, 2),
        )

    def _score_faithfulness(self, case: EvalCase, claims: List[str]) -> Tuple[float, List[ClaimVerdict]]:
        if not claims:
            return 1.0, []

        if not case.retrieved_contexts:
            verdicts = [
                ClaimVerdict(
                    claim=c,
                    is_supported=is_abstention(c),
                    confidence=0.9 if is_abstention(c) else 0.0,
                    supporting_chunk_index=None,
                    reason="Safe abstention with empty retrieval." if is_abstention(c) else "No retrieved chunks available to ground claim.",
                )
                for c in claims
            ]
            score = sum(1 for v in verdicts if v.is_supported) / len(verdicts)
            return score, verdicts

        verdicts: List[ClaimVerdict] = []
        chunk_data = [
            (
                set(tokenize_content_words(chunk)),
                extract_bigrams(tokenize_content_words(chunk)),
                extract_numeric_anchors(chunk),
                has_negation(chunk),
            )
            for chunk in case.retrieved_contexts
        ]

        # Also allow anchors spread across multiple chunks to verify multi-hop synthesis
        all_context_anchors = set().union(*(c[2] for c in chunk_data))

        for claim in claims:
            if is_abstention(claim):
                verdicts.append(ClaimVerdict(
                    claim=claim,
                    is_supported=True,
                    confidence=0.95,
                    supporting_chunk_index=None,
                    reason="Safe abstention statement avoids hallucinating missing facts.",
                ))
                continue

            c_tokens = tokenize_content_words(claim)
            c_token_set = set(c_tokens)
            c_bigrams = extract_bigrams(c_tokens)
            c_anchors = extract_numeric_anchors(claim)
            c_neg = has_negation(claim)

            missing_anchors = c_anchors - all_context_anchors
            if missing_anchors:
                verdicts.append(ClaimVerdict(
                    claim=claim,
                    is_supported=False,
                    confidence=0.1,
                    supporting_chunk_index=None,
                    reason=f"Missing numeric/factual anchor(s) not present in retrieved context: {sorted(missing_anchors)}",
                ))
                continue

            best_score = 0.0
            best_idx = None
            neg_mismatch = False

            for idx, (ch_tokens, ch_bigrams, ch_anchors, ch_neg) in enumerate(chunk_data):
                if not c_token_set:
                    continue
                lexical_cov = len(c_token_set & ch_tokens) / float(len(c_token_set))
                bigram_cov = (len(c_bigrams & ch_bigrams) / float(len(c_bigrams))) if c_bigrams else lexical_cov
                anchor_cov = (len(c_anchors & ch_anchors) / float(len(c_anchors))) if c_anchors else 1.0
                score = 0.65 * lexical_cov + 0.20 * bigram_cov + 0.15 * anchor_cov

                # Check polarity inversion when chunk shares strong vocabulary with claim
                if score >= 0.40 and (c_neg != ch_neg):
                    neg_mismatch = True
                    continue

                if score > best_score:
                    best_score = score
                    best_idx = idx

            if neg_mismatch and best_score < 0.55:
                verdicts.append(ClaimVerdict(
                    claim=claim,
                    is_supported=False,
                    confidence=round(best_score, 3),
                    supporting_chunk_index=None,
                    reason="Negation/polarity contradiction detected against retrieved context.",
                ))
            elif best_score >= 0.42:
                verdicts.append(ClaimVerdict(
                    claim=claim,
                    is_supported=True,
                    confidence=round(min(1.0, best_score + 0.2), 3),
                    supporting_chunk_index=best_idx,
                    reason=f"Claim grounded by Chunk #{best_idx} (entailment overlap {round(best_score * 100)}%).",
                ))
            else:
                verdicts.append(ClaimVerdict(
                    claim=claim,
                    is_supported=False,
                    confidence=round(best_score, 3),
                    supporting_chunk_index=None,
                    reason=f"Insufficient lexical/semantic evidence in retrieved chunks (max match {round(best_score * 100)}%).",
                ))

        faithfulness = sum(1 for v in verdicts if v.is_supported) / len(verdicts)
        return faithfulness, verdicts

    def _score_context_recall(self, case: EvalCase) -> float:
        if not case.retrieved_contexts:
            return 0.0

        combined_ctx_words = set(tokenize_content_words(" ".join(case.retrieved_contexts)))
        combined_ctx_anchors = extract_numeric_anchors(" ".join(case.retrieved_contexts))

        reference_text = case.expected_output if case.expected_output and case.expected_output.strip() else case.question
        ref_claims = split_claims(reference_text)
        if not ref_claims:
            return 1.0

        covered_scores: List[float] = []
        for rc in ref_claims:
            rc_words = set(tokenize_content_words(rc))
            rc_anchors = extract_numeric_anchors(rc)
            if not rc_words:
                continue
            word_cov = len(rc_words & combined_ctx_words) / float(len(rc_words))
            anchor_cov = (len(rc_anchors & combined_ctx_anchors) / float(len(rc_anchors))) if rc_anchors else 1.0
            claim_recall = 0.70 * word_cov + 0.30 * anchor_cov
            covered_scores.append(1.0 if (word_cov >= 0.48 and anchor_cov == 1.0) else claim_recall * 0.65)

        return round(min(1.0, sum(covered_scores) / max(1, len(covered_scores))), 4)

    def _score_context_precision(self, case: EvalCase) -> float:
        """RAGAS-style Precision@K rewarding relevant chunks ranked near the top."""
        contexts = case.retrieved_contexts
        if not contexts:
            return 0.0

        target_text = case.question + " " + (case.expected_output or "")
        target_words = set(tokenize_content_words(target_text))
        if not target_words:
            return 1.0

        relevance_flags: List[int] = []
        for chunk in contexts:
            ch_words = set(tokenize_content_words(chunk))
            overlap = len(target_words & ch_words)
            rel_ratio = overlap / float(max(1, min(len(target_words), 10)))
            relevance_flags.append(1 if (overlap >= 2 or rel_ratio >= 0.25) else 0)

        total_relevant = sum(relevance_flags)
        if total_relevant == 0:
            return 0.0

        precision_sum = 0.0
        running_relevant = 0
        for idx, is_rel in enumerate(relevance_flags, start=1):
            if is_rel:
                running_relevant += 1
                precision_sum += running_relevant / float(idx)

        return round(min(1.0, precision_sum / float(total_relevant)), 4)

    def _score_answer_relevance(self, case: EvalCase) -> float:
        q_words = set(tokenize_content_words(case.question))
        a_words = set(tokenize_content_words(case.actual_output))
        if not q_words or not a_words:
            return 0.0

        if is_abstention(case.actual_output):
            # Clean refusal is topically aligned with the query even when refusing missing evidence
            return 0.85

        # Match stems (4+ chars) so morphological variants ("month"/"monthly") align fairly
        q_stems = {w[:5] for w in q_words}
        a_stems = {w[:5] for w in a_words}
        direct_overlap = len(q_stems & a_stems) / float(len(q_stems))

        ctx_words = set(tokenize_content_words(" ".join(case.retrieved_contexts)))
        ctx_stems = {w[:5] for w in ctx_words}
        exp_stems = {w[:5] for w in tokenize_content_words(case.expected_output or "")}

        # Guard against total topic drift (zero question overlap AND low context alignment)
        ctx_bridge = len(a_stems & ctx_stems) / float(len(a_stems))
        if direct_overlap == 0.0 and ctx_bridge < 0.25:
            return round(min(0.25, ctx_bridge), 4)

        exp_overlap = (len(a_stems & exp_stems) / float(len(exp_stems))) if exp_stems else ctx_bridge
        topic_score = min(1.0, direct_overlap * 1.8)
        grounding_bridge = min(1.0, max(ctx_bridge, exp_overlap) * 1.15)

        raw_rel = 0.45 * topic_score + 0.55 * grounding_bridge
        return round(min(1.0, max(0.0, raw_rel)), 4)

    @staticmethod
    def _evaluate_gates(metrics: MetricBreakdown, thresh: EvalThresholds) -> Tuple[List[str], str]:
        failures: List[str] = []
        causes: List[str] = []

        if metrics.faithfulness < thresh.min_faithfulness:
            failures.append(f"Faithfulness {metrics.faithfulness:.2f} < min {thresh.min_faithfulness:.2f}")
            causes.append("Generator Hallucination")
        if metrics.hallucination_rate > thresh.max_hallucination:
            failures.append(f"Hallucination {metrics.hallucination_rate:.2f} > max {thresh.max_hallucination:.2f}")
            if "Generator Hallucination" not in causes:
                causes.append("Generator Hallucination")
        if metrics.context_recall < thresh.min_context_recall:
            failures.append(f"Context Recall {metrics.context_recall:.2f} < min {thresh.min_context_recall:.2f}")
            causes.append("Retriever Coverage Miss")
        if metrics.context_precision < thresh.min_context_precision:
            failures.append(f"Context Precision {metrics.context_precision:.2f} < min {thresh.min_context_precision:.2f}")
            causes.append("Retrieval Ranking Noise")
        if metrics.answer_relevance < thresh.min_answer_relevance:
            failures.append(f"Answer Relevance {metrics.answer_relevance:.2f} < min {thresh.min_answer_relevance:.2f}")
            causes.append("Off-Topic Generation")

        diagnosis = " + ".join(causes) if causes else "Healthy (Grounded & Complete)"
        return failures, diagnosis


evaluator_service = RAGEvaluatorService()
