# Life Ops AI — Local LLM Expense Extraction Service

A containerized, asynchronous FastAPI microservice that transforms unstructured financial text (bank SMS alerts, receipts, and expense notes) into strictly validated JSON using a locally hosted LLM (`qwen3:8b` via Ollama) and Eval-Driven Development.

## Architecture & Engineering Decisions

- **Deterministic Structured Outputs:** Uses Pydantic schemas (`ExpenseRecord`) with OpenAI-compatible structured outputs (`response_format`) and `temperature=0` to turn a general-purpose 8B model into a single-purpose extraction engine.
- **Non-Blocking Async I/O:** Built with FastAPI and `AsyncOpenAI` so slow LLM inference calls never block the ASGI event loop.
- **Strict API Contracts:** Pre-inference input validation (`422 Unprocessable Entity`) and resilient upstream error handling (`503 Service Unavailable` when the inference server is unreachable).
- **Decoupled Containerization:** Packaged in a `python:3.12-slim` Docker image using `uv` lockfiles (`--frozen --no-dev`). Inference backend URLs and models are injected at runtime via environment variables—enabling zero-code swaps between local Ollama and cloud LLM providers.

## Eval-Driven Development (EDD) Progression

Every prompt and configuration change is verified against a 10-case tagged golden dataset (`evals/golden_dataset.json`) covering noisy bank SMS alerts, multi-currency inputs, partial dates, and missing dates.

| Iteration | Change | Accuracy | Key Finding |
| :--- | :--- | :---: | :--- |
| **Baseline** | Initial system prompt | 80% (8/10) | Partial dates defaulted to wrong year; missing dates hallucinated. |
| **Prompt v2** | Added strict anti-hallucination rules + `temperature=0` | 40% (4/10) | Over-strict "do not infer" rule caused categories to collapse to `Other`. |
| **Prompt v3** | Scoped grounding rules + injected `today` (`YYYY-MM-DD`) | 80% (8/10) | Model copy-pasted full `today` string on undated direct debits; `Swiggy Instamart` misclassified as `Dining`. |
| **Prompt v4 (Current)** | Injected `current_year` only + crisp category boundaries + 1-shot `null` example | **100% (10/10)** | Deterministic 10/10 pass rate inside production Linux Docker container. |

## Quickstart

### Prerequisites
- [Ollama](https://ollama.com/) running locally with `qwen3:8b` pulled (`ollama pull qwen3:8b`)
- Python 3.12+ & [`uv`](https://docs.astral.sh/uv/) (for local dev/evals)
- Docker Desktop (for containerized execution)

### 1. Run with Docker (Recommended)
```bash
docker build -t life-ops-ai:v1 .

docker run --rm -p 8000:8000 \
  -e LLM_BASE_URL="[http://host.docker.internal:11434/v1](http://host.docker.internal:11434/v1)" \
  -e LLM_API_KEY="ollama" \
  -e LLM_MODEL="qwen3:8b" \
  life-ops-ai:v1