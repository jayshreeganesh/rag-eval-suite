# 🧪 RAG Evaluation Suite

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Gemini 2.0 Flash](https://img.shields.io/badge/Hybrid%20Judge-Gemini%202.0%20Flash-4285F4.svg?logo=google)](https://ai.google.dev/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/pytest-10%20passed-brightgreen.svg?logo=pytest)](tests/)
[![Render](https://img.shields.io/badge/Render-Live%20Demo-46E3B7.svg?logo=render&logoColor=white)](https://rag-eval-suite.onrender.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A **Pytest-style Automated RAG Evaluation Suite & Scorecard Engine** that tests LLM applications before production deployment—measuring **Faithfulness, Hallucination Rate, Context Recall, Context Precision@K, and Answer Relevance**, with automated **root-cause failure diagnosis**.

---

## 🌟 Key Capabilities

- **⚖️ Claim-by-Claim Faithfulness & Numeric Anchor Veto:** Splits LLM outputs into atomic claims and verifies each statement against retrieved vector chunks—catching fabricated numbers (`$500` vs `$0`, `99.99%` vs `99.95%`) and negation inversions that fool naive cosine similarity.
- **🔎 Context Recall & Precision@K Ranking:** Separates **Generator Hallucinations** from **Retriever Coverage Misses** and **Retrieval Ranking Noise** (MAP@K positional scoring).
- **🛡️ Safe Abstention Recognition:** Rewards grounded refusals (`"The provided context does not contain..."`) instead of forcing models to guess.
- **🐍 Pytest Assertion SDK (`app/eval_sdk.py`):** Drop-in `assert_rag_test(EvalCase(...), thresholds=EvalThresholds(...))` raising CI-friendly failure reports with exact unsupported claims.
- **🎨 Interactive Scorecard Dashboard:** Dark-mode web UI with Single Trace Lab, 6-Case Regression Suite Runner, live threshold sliders, claim-level highlighting, and Pytest code generation.

---

## 💻 Pytest SDK Usage

```python
from app.eval_sdk import assert_rag_test, EvalCase, EvalThresholds

def test_enterprise_refund_rag():
    assert_rag_test(
        EvalCase(
            question="What is the enterprise refund window?",
            retrieved_contexts=[
                "Enterprise plans include a 14-day full refund window with $0 fee."
            ],
            actual_output="Enterprise subscriptions include a 14-day full refund with zero fee.",
            expected_output="14-day full refund with $0 fee."
        ),
        thresholds=EvalThresholds(
            min_faithfulness=0.80,
            max_hallucination=0.20,
            min_context_recall=0.75,
        ),
    )
```

---

## 📡 REST API Endpoints

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/` | `GET` | Interactive RAG Evaluation Scorecard Playground |
| `/api/v1/evaluate` | `POST` | Evaluate a single RAG trace with claim verdicts |
| `/api/v1/evaluate/suite` | `POST` | Run batch regression suite with aggregate metrics |
| `/api/v1/evaluate/preset-suite` | `POST` | Execute the 6-case benchmark regression suite |
| `/api/v1/presets` | `GET` | Fetch preset FinTech, SaaS SLA, Medical & Legal RAG cases |
| `/health` | `GET` | Evaluator mode and supported metrics diagnostics |

---

## 🚀 Quick Start & Tests

Access the live deployment or run locally:
- **Live Cloud Scorecard UI:** [https://rag-eval-suite.onrender.com/](https://rag-eval-suite.onrender.com/)
- **Live Swagger API Docs:** [https://rag-eval-suite.onrender.com/docs](https://rag-eval-suite.onrender.com/docs)

```bash
git clone https://github.com/jayshreeganesh/rag-eval-suite.git
cd rag-eval-suite

python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1
# Linux/macOS: source venv/bin/activate

pip install -r requirements.txt
pytest tests -v
uvicorn app.main:app --reload --port 8000
```

---

## 📄 License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.
