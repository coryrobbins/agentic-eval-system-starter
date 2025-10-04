# from ~/Projects/agentic-eval-starter
cat > README.md <<'MD'
# agentic-eval-system-starter

[![Build](https://github.com/coryrobbins/agentic-eval-system-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/coryrobbins/agentic-eval-system-starter/actions/workflows/ci.yml)

A provider-agnostic starter for **LLM evaluation with Design of Experiments (DOE)**.  
- Decoding sweep over `temperature`, `top_p`, `top_k`, `typical_p`, repetition/presence/frequency penalties, `max_new_tokens`
- **Sobol / Halton** samplers, **noise factors** (seeds, batch size, etc.), robust aggregation
- Pluggable adapters: **local**, **OpenAI**, **Hugging Face**, stubs for **AWS Bedrock** / **GCP Vertex**
- YAML config with **\${ENV:default}** expansion; unit tests included
- Pareto visualization (quality vs latency) + CSV outputs
- Minimal CI workflow (pytest + tiny DOE demo + artifacts)

---

## Flow

```mermaid
flowchart LR
  A[CLI: agentic_eval.cli] --> B[Load YAML config]
  B --> C["Env Settings (.env)"]
  C --> D["Select Adapter (local / openai / hf / bedrock / vertex)"]
  B --> E["Load Dataset (JSONL)"]
  B --> F["DOE Sampler (Sobol / Halton)"]
  D --> G["Loop: configs × noise × seeds × prompts"]
  E --> G
  F --> G
  G --> H["adapter.generate(...)"]
  H --> I["Compute Metrics (quality, distinct-n, repetition, latency, tokens)"]
  I --> J["Aggregate (mean / std / robust)"]
  J --> K["Pareto Plot (quality vs latency)"]
  K --> L["Write outputs/ (CSV + PNG)"]
```

---

## **Quickstart**

`python -m venv .venv`
`source .venv/bin/activate`
`pip install -e .                      # base install (no torch)`
`# Optional extras:`
`# pip install -e ".[doe]"             # SciPy for Sobol`
`# pip install -e ".[hf]"              # Transformers + torch (Python 3.11 recommended)`

`cp .env.example .env`
`export $(grep -v '^#' .env | xargs)`
`python -m agentic_eval.cli --config configs/defaults.yaml --n-points 32`

Outputs:

* `outputs/raw_runs.csv`
* `outputs/agg_sorted.csv`
* `outputs/pareto_quality_vs_latency.png`


## **`🧭 Project Overview`**

`This template provides a Design-of-Experiments (DOE) evaluation framework for any agentic or LLM-driven workflow — whether it’s a chatbot, blueprint extractor, document parser, or retrieval-augmented (RAG) system.`

`Unlike static LLM benchmarking, this framework treats decoding configuration (e.g., temperature, top-p, top-k) as experimental variables and measures system behavior under controlled conditions.`  
 `It produces aggregated metrics and Pareto visualizations for quick comparison of quality vs. latency.`

---

## **`🧩 Why “Agentic Eval”?`**

`Traditional “LLM eval” frameworks focus only on model output correctness (matching ground truth).`  
 `Agentic Eval extends that by also measuring:`

| `Dimension` | `Description` |
| ----- | ----- |
| `Deterministic vs stochastic behavior` | `How consistent the agent’s reasoning and responses are across seeds and decoding settings.` |
| `Operational metrics` | `Latency, token usage, throughput — critical for deployed bots and automation pipelines.` |
| `Task-specific quality` | `Optional scoring functions (e.g., BLEU, ROUGE, semantic similarity) to compare against ground truth.` |
| `Human-in-the-loop readiness` | `Built-in support for noise factors (e.g., user input variability, context drift).` |

`This allows you to evaluate agentic pipelines — not just raw LLMs — where multiple reasoning or retrieval steps combine.`

---

## **`🧱 Makefile Commands`**

| `Command` | `Description` |
| ----- | ----- |
| `make run` | `Runs the DOE pipeline with the config in configs/defaults.yaml` |
| `make report` | `Generates an HTML dashboard (outputs/report.html)` |
| `make test` | `Executes all unit tests (pytest)` |
| `make clean` | `Clears outputs/ artifacts` |

---

## **`🚀 How to Extend This Template`**

`Each new project (e.g., blueprint reader, Telegram concierge, receipt parser) can reuse this evaluation backbone:`

* `gh repo create blueprint-eval --template coryrobbins/agentic-eval-starter`  
* `cd blueprint-eval`

`Then:`

* `Add your domain dataset under datasets/`  
* `Implement your model or API adapter in src/adapters/`  
* `Adjust metrics in src/agentic_eval/metrics.py`  
* `Run make run && make report to visualize results`

`Example extensions:`

* `🧱 Blueprint Reader — evaluate LLM/vision hybrid extraction quality (Textract + GPT).`  
* `💬 Telegram Concierge — measure response accuracy, latency, and coherence.`  
* `📂 Receipt Parser — evaluate OCR → metadata extraction → classification accuracy.`  
  ---

  ## **`🧠 Future Directions`**

* `Add human evaluation loops for subjective quality metrics.`  
* `Integrate with AWS Lambda or Vertex AI for cost and latency logging.`  
* `Extend the Pareto dashboard to Plotly or Streamlit for interactive use.`
