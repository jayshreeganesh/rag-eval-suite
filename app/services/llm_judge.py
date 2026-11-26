import os
import json
import logging
from typing import Optional, Dict, Any, List
from app.schemas import EvalCase

logger = logging.getLogger(__name__)


class LLMJudgeService:
    """Optional Gemini 2.0 Flash LLM-as-a-Judge verifier blending semantic NLI with deterministic scores."""

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.client = None
        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"[EvalJudge] Could not initialize Gemini client: {e}")

    @property
    def is_enabled(self) -> bool:
        return self.client is not None

    async def judge_case(self, case: EvalCase, claims: List[str]) -> Optional[Dict[str, Any]]:
        """Runs LLM-as-a-Judge evaluation over claims, recall, and answer relevance."""
        if not self.client:
            return None

        contexts_block = "\n\n".join(f"[Chunk {i}]\n{c}" for i, c in enumerate(case.retrieved_contexts))
        claims_block = "\n".join(f"{i}: {c}" for i, c in enumerate(claims))
        expected_block = case.expected_output or "N/A (evaluate against question coverage)"

        prompt = f"""You are a strict RAG Evaluation Judge performing NLI fact verification.

Question: {case.question}

Retrieved Contexts:
{contexts_block}

Actual RAG Output Claims:
{claims_block}

Expected Reference Answer:
{expected_block}

Evaluate strictly:
1. For each numbered claim, decide if it is 100% entailed by at least one chunk (no fabricated figures or assumptions).
2. Score context_recall (0.0 to 1.0): fraction of Expected Reference facts present in Retrieved Contexts.
3. Score answer_relevance (0.0 to 1.0): how directly Actual RAG Output answers the Question.

Return ONLY valid JSON matching:
{{
  "claim_verdicts": [
    {{"index": 0, "supported": true, "supporting_chunk": 0, "reason": "brief justification"}}
  ],
  "context_recall": 0.9,
  "answer_relevance": 0.95
}}
"""
        try:
            resp = self.client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
                config={"response_mime_type": "application/json", "temperature": 0.0},
            )
            return json.loads(resp.text)
        except Exception as e:
            logger.warning(f"[EvalJudge] Gemini judge failed ({e}); falling back to deterministic NLI engine.")
            return None


llm_judge_service = LLMJudgeService()
